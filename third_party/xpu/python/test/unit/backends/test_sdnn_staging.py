"""The SDNN import ABI must track the actual contents of the cached objects."""
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
import os
import subprocess
import shutil
import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "python/setup_tools/utils/xpu.py").is_file())


def test_install_replaces_old_contents_once(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    spec = spec_from_file_location("xpu_setup", ROOT / "python/setup_tools/utils/xpu.py")
    utils = module_from_spec(spec)
    spec.loader.exec_module(utils)
    package = tmp_path / "pkg"
    tree = tmp_path / "src"
    dest = tree / "third_party/xpu"
    obj = Path("lib/Conversion/TritonSDNNToLLVM/TritonSDNNToLLVM.cpp.o")
    for rel in [
            obj,
            Path("lib/Dialect/TritonSDNN/Transforms/DSACopy.cpp.o"),
            Path("lib/Analysis/SDNN/libTritonXPUAnalysisSDNN.a")
    ]:
        (package / rel).parent.mkdir(parents=True, exist_ok=True)
        (package / rel).write_bytes(b"new")
        os.utime(package / rel, (1, 1))
    (dest / obj).parent.mkdir(parents=True, exist_ok=True)
    (dest / obj).write_bytes(b"old")
    os.utime(dest / obj, (2, 2))
    utils.install_sdnn_objects(package, tree)
    stamp = (dest / obj).stat().st_mtime_ns
    assert stamp > 2_000_000_000 and (dest / obj).read_bytes() == b"new"
    utils.install_sdnn_objects(package, tree)
    assert (dest / obj).stat().st_mtime_ns == stamp


@pytest.mark.parametrize("by_reference", [True, False])
def test_sdnn_import_abi(tmp_path, by_reference):
    if not all(shutil.which(cmd) for cmd in ["c++", "nm", "cmake"]):
        pytest.skip("requires native compiler tools")
    source = tmp_path / "example.cc"
    arg = "ValueRange&" if by_reference else "ValueRange"
    source.write_text("namespace mlir { struct ValueRange {}; namespace LLVM { namespace XPU {"
                      "void createDeviceCall(" + arg + "); } } }"
                      "void call(mlir::ValueRange x){ mlir::LLVM::XPU::createDeviceCall(x); }")
    subprocess.run(["c++", "-c", source, "-o", tmp_path / "TritonSDNNToLLVM.cpp.o"], check=True)
    cm = ROOT / "third_party/xpu/lib/Conversion/TritonSDNNToLLVM/CMakeLists.txt"
    (tmp_path / "CMakeLists.txt").write_text("cmake_minimum_required(VERSION 3.20)\nproject(check LANGUAGES CXX)\n"
                                             "function(add_xpu_sdnn_object)\nendfunction()\n" + cm.read_text())
    proc = subprocess.run(["cmake", "-S", tmp_path, "-B", tmp_path / "build"], capture_output=True, text=True)
    assert (proc.returncode != 0) == by_reference, proc.stderr
    assert ("Stale SDNN createDeviceCall ABI" in proc.stderr) == by_reference
