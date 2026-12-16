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
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

import os

import pytest
import torch

# The generalization cases read their shape constants (NUMEL, XS, YS, ...)
# as plain module level globals from inside a @triton.jit'ed kernel. Triton
# only allows that when the non-constexpr globals are enabled, otherwise the
# compilation fails with "Cannot access global variable NUMEL ...". The
# CommonIR cases of this repository already set the variable themselves, see
# test/CommonIR/Ascend/success_case/native_matmul.py.
os.environ.setdefault("TRITON_ALLOW_NON_CONSTEXPR_GLOBALS", "1")


@pytest.fixture(scope="session", autouse=True)
def assign_npu(worker_id):
    npu_count = torch.npu.device_count()
    if worker_id == "master":
        npu_id = 0
    else:
        idx = int(worker_id.replace("gw", ""))
        npu_id = idx % npu_count
    torch.npu.set_device(npu_id)


def pytest_addoption(parser):
    parser.addoption("--kernel", action="append", default=None,
                     help="run only specified kernel(s); can be supplied multiple times")
