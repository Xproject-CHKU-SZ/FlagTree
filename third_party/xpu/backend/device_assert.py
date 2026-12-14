"""Lower device assertion calls through the matching XTDK LLVM19 frontend.

The public LLVM22 frontend has no XPULowerPrintfAssert pass. Its external
__assert_fail declaration must be expanded before llc emits the target object;
it is not a function provided by the final device runtime archive.
"""
from pathlib import Path
import re
import subprocess
import tempfile


_ASSERT_CALL = re.compile(
    r"(?m)^\s*(?:(?:tail|musttail|notail)\s+)?(?:call|invoke)\b[^\n]*@__assert_fail\s*\(")


def needs_device_assert_lowering(ir_text):
    return bool(_ASSERT_CALL.search(ir_text))


def lower_device_asserts(ir_text, clang, arch, env, evidence=None):
    """Preserve assertion semantics using the vendor's actual device pass.

    No assertion is disabled or replaced by a stub. The consuming toolchain
    provides the printf protocol and trap expansion for both legal and illegal
    inputs. Compile failure remains a failure, never a fallback to input IR.
    """
    if not needs_device_assert_lowering(ir_text):
        return ir_text
    if arch != 3:
        raise ValueError(f"Unqualified XPU device assertion architecture: {arch}")
    clang = Path(clang)
    if not clang.is_file():
        raise RuntimeError(f"XPU device assertion lowering requires matching SDK clang: {clang}")
    with tempfile.TemporaryDirectory(prefix="xpu-assert-lowering-") as directory:
        source = Path(directory) / "input.ll"
        result = Path(directory) / "lowered.ll"
        source.write_text(ir_text)
        command = [str(clang), f"--target=xpu{arch}-baidu-none-gnu", "-x", "ir",
                   "-O2", "-S", "-emit-llvm", str(source), "-o", str(result)]
        process = subprocess.run(command, env=env, capture_output=True, text=True, timeout=120)
        if evidence is not None:
            evidence.update(argv=command, exit_code=process.returncode,
                            stdout=process.stdout, stderr=process.stderr)
        if process.returncode != 0 or not result.is_file():
            raise RuntimeError(f"XPU device assertion pass failed ({process.returncode}): "
                               f"{process.stderr}\n{process.stdout}")
        lowered = result.read_text()
        if evidence is not None:
            # Keep the exact pair needed to reproduce and audit the vendor pass.
            # The temporary directory is removed on return, so callers must
            # persist these strings before leaving the compile path.
            evidence.update(input_ir=ir_text, lowered_ir=lowered)
    if "@__assert_fail" in lowered:
        raise RuntimeError("XPU SDK did not lower __assert_fail; assertion support is unqualified")
    if "@llvm.trap" not in lowered or "@__xpuprintf_" not in lowered:
        raise RuntimeError("XPU SDK assertion lowering omitted diagnostic/trap semantics")
    return lowered
