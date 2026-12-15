# Copyright (c) Huawei Technologies Co., Ltd. 2025. All rights reserved.
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Tests for the IR rewrites that make the LLVM 22 output of Triton parsable
by the LLVM 19 based bishengir toolchain of CANN.

The tests only look at text, they do not need a device.
"""

import os
import subprocess
import tempfile
from pathlib import Path

import pytest

from triton.backends.ascend.compiler import (_downgrade_bufferization_to_buffer, _downgrade_mlir_syntax,
                                             _get_bishengir_opt_path, _strip_llvm_intr_assume)

# The spelling that the LLVM 22 based Triton emits.
TO_BUFFER_LLVM_22 = """\
    %index_4 = bufferization.to_buffer %index_2 : tensor<1xi64> to memref<1xi64, strided<[1]>> loc(#loc8)
"""

# The spelling that the LLVM 19 based bishengir understands.
TO_MEMREF_LLVM_19 = """\
    %index_4 = bufferization.to_memref %index_2 : memref<1xi64, strided<[1]>> loc(#loc8)
"""


def test_to_buffer_is_rewritten_to_to_memref():
    assert _downgrade_bufferization_to_buffer(TO_BUFFER_LLVM_22) == TO_MEMREF_LLVM_19


def test_to_memref_is_left_alone():
    assert _downgrade_bufferization_to_buffer(TO_MEMREF_LLVM_19) == TO_MEMREF_LLVM_19


@pytest.mark.parametrize("memref_type", [
    "memref<1xi64>",
    "memref<1xi64, strided<[1]>>",
    "memref<1xi64, strided<[1], offset: ?>>",
    "memref<?xi64>",
    "memref<*xi64>",
])
def test_to_buffer_keeps_the_target_type(memref_type):
    source = f"    %r = bufferization.to_buffer %t : tensor<1xi64> to {memref_type} loc(#loc)\n"
    expected = f"    %r = bufferization.to_memref %t : {memref_type} loc(#loc)\n"
    assert _downgrade_bufferization_to_buffer(source) == expected


def test_to_buffer_keeps_the_optional_attributes():
    source = ("    %r = bufferization.to_buffer %t read_only {foo = 1 : i32} : tensor<1xi64>"
              " to memref<1xi64> loc(#loc)\n")
    expected = ("    %r = bufferization.to_memref %t read_only {foo = 1 : i32} : memref<1xi64> loc(#loc)\n")
    assert _downgrade_bufferization_to_buffer(source) == expected


def test_to_tensor_loses_the_explicit_result_type():
    source = "    %t = bufferization.to_tensor %m restrict writable : memref<1024xf32> to tensor<1024xf32>\n"
    expected = "    %t = bufferization.to_tensor %m restrict writable : memref<1024xf32>\n"
    assert _downgrade_mlir_syntax(source) == expected


def test_assume_is_dropped():
    source = "    llvm.intr.assume %true : i1 loc(#loc)\n    %1 = arith.constant 1 : i32\n"
    expected = "    %1 = arith.constant 1 : i32\n"
    assert _strip_llvm_intr_assume(source) == expected


def test_assume_with_a_quoted_name_is_dropped():
    source = '    "llvm.intr.assume"(%true) : (i1) -> ()\n'
    assert _strip_llvm_intr_assume(source) == ""


MODULE_WITH_THE_NEW_SPELLINGS = """\
module {
  func.func @kernel(%index_ptr: memref<?xi64>, %in_ptr0: memref<?xf32>) {
    %index = arith.constant 1 : i64
    %index_1 = tensor.empty() : tensor<1xi64>
    %index_2 = linalg.fill ins(%index : i64) outs(%index_1 : tensor<1xi64>) -> tensor<1xi64>
    %index_3 = memref.reinterpret_cast %index_ptr to offset: [0], sizes: [1], strides: [1] : memref<?xi64> to memref<1xi64, strided<[1]>>
    %index_4 = bufferization.to_buffer %index_2 : tensor<1xi64> to memref<1xi64, strided<[1]>>
    %index_5 = memref.alloc() : memref<1xi64>
    memref.copy %index_3, %index_5 : memref<1xi64, strided<[1]>> to memref<1xi64>
    %index_6 = bufferization.to_tensor %index_5 restrict writable : memref<1xi64> to tensor<1xi64>
    hfusion.atomic_rmw ins(%index_4 : memref<1xi64, strided<[1]>>) outs(%index_3 : memref<1xi64, strided<[1]>>) atomic_kind = <add>
    return
  }
}
"""


def test_the_rewritten_module_is_accepted_by_bishengir_opt():
    bishengir_opt_path, env = _get_bishengir_opt_path()
    if not os.path.exists(bishengir_opt_path):
        pytest.skip(f"{bishengir_opt_path} is not available")

    rewritten = _strip_llvm_intr_assume(
        _downgrade_bufferization_to_buffer(_downgrade_mlir_syntax(MODULE_WITH_THE_NEW_SPELLINGS)))
    with tempfile.TemporaryDirectory() as tmpdir:
        source_path = os.path.join(tmpdir, "kernel.ttadapter.mlir")
        Path(source_path).write_text(rewritten)
        result = subprocess.run([bishengir_opt_path, source_path, "-o", os.path.join(tmpdir, "out.mlir")],
                                env=env,
                                capture_output=True,
                                text=True)
    assert result.returncode == 0, result.stderr
