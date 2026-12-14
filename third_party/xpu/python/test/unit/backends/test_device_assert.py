"""SDK assertion expansion is mandatory, fail-closed and not a no-op stub."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

FILE = Path(__file__).resolve().parents[4] / "backend/device_assert.py"
SPEC = importlib.util.spec_from_file_location("device_assert_fixture", FILE)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)
INPUT = 'define void @f() {\n tail call void @__assert_fail(ptr null,ptr null,i32 1,ptr null)\n unreachable\n}'
LOWERED = 'define void @f() {\n call void @__xpuprintf_init__()\n call void @llvm.trap()\n unreachable\n}'


@pytest.mark.parametrize("text", ["define void @f() { ret void }", "declare void @__assert_fail()",
    '; call void @__assert_fail()\n', '@s = constant [1 x i8] c"call @__assert_fail("'])
def test_non_assert_ir_does_not_invoke_a_tool(text):
    with patch.object(module.subprocess, "run") as run:
        assert module.lower_device_asserts(text, "/missing/clang", 3, {}) == text
    run.assert_not_called()


def test_valid_lowering_uses_explicit_target_and_records_evidence(tmp_path):
    clang = tmp_path / "clang"
    clang.touch()
    evidence = {}

    def sdk(command, **kwargs):
        assert "--target=xpu3-baidu-none-gnu" in command
        assert kwargs["env"] == {"SDK": "fixed"}
        assert kwargs["timeout"] == 120
        assert Path(command[-3]).read_text() == INPUT
        Path(command[-1]).write_text(LOWERED)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    with patch.object(module.subprocess, "run", side_effect=sdk):
        assert module.lower_device_asserts(INPUT, clang, 3, {"SDK": "fixed"}, evidence) == LOWERED
    assert evidence["exit_code"] == 0
    assert evidence["input_ir"] == INPUT
    assert evidence["lowered_ir"] == LOWERED


def test_missing_sdk_is_a_failure_not_an_input_ir_fallback():
    with pytest.raises(RuntimeError, match="requires matching SDK clang"):
        module.lower_device_asserts(INPUT, "/missing/clang", 3, {})


def test_unqualified_architecture_rejected():
    with pytest.raises(ValueError, match="Unqualified"):
        module.lower_device_asserts(INPUT, "/missing/clang", 4, {})


@pytest.mark.parametrize("result,code,expected", [(LOWERED, 1, "pass failed"),
    (INPUT, 0, "did not lower"), ("define void @f() {ret void}", 0, "omitted diagnostic/trap")])
def test_sdk_failure_or_missing_failure_semantics_is_rejected(tmp_path, result, code, expected):
    clang = tmp_path / "clang"
    clang.touch()

    def sdk(command, **kwargs):
        Path(command[-1]).write_text(result)
        return SimpleNamespace(returncode=code, stdout="", stderr="SDK failure" if code else "")

    with patch.object(module.subprocess, "run", side_effect=sdk), pytest.raises(RuntimeError, match=expected):
        module.lower_device_asserts(INPUT, clang, 3, {})
