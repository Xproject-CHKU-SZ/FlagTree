"""Retained i1 masks must predicate actual transfers, not just diagnostics."""
import argparse
import json
from pathlib import Path

import pytest
import torch
import triton
import triton.language as tl


@triton.jit(do_not_specialize=['ROWS'])
def masked_row_sum(X, P, Y, ROWS, COLS: tl.constexpr, XB: tl.constexpr, RB: tl.constexpr,
                   BEFORE: tl.constexpr = False, STRIDE: tl.constexpr = 1, BASE: tl.constexpr = 0):
    row = tl.program_id(0)*XB + tl.arange(0, XB)[:, None]
    col = tl.arange(0, RB)[None, :]
    if BEFORE:
        tl.device_assert(tl.load(P) > 0, 'independent diagnostic must survive an empty store domain')
    active = (row < ROWS) & (col < COLS)
    value = tl.load(X + BASE + STRIDE*(row*COLS + col), active, other=2.5)
    if not BEFORE:
        tl.device_assert(tl.load(P) > 0, 'independent diagnostic must survive an empty store domain')
    total = tl.sum(value, 1)[:, None]
    tl.store(Y + row*COLS + col, value + total, (row < ROWS) & (col < COLS))


def require_xpu():
    if not torch.cuda.is_available() or triton.runtime.driver.active.get_current_target().backend != 'xpu':
        pytest.skip('Requires real XPU')


@pytest.mark.parametrize('before', [False, True])
@pytest.mark.parametrize('rows', [0, 1, 7, 9])
@pytest.mark.parametrize('columns', [17, 384, 513])
@pytest.mark.parametrize('xb', [1, 4])
def test_boolean_mask_other_and_store_domain(tmp_path, monkeypatch, rows, columns, xb, before):
    require_xpu()
    monkeypatch.setenv('TRITON_CACHE_DIR', str(tmp_path/'triton-cache'))
    capacity = rows+128
    source = (torch.arange(capacity*columns, device='cuda').reshape(capacity, columns) % 113).float()/32
    output = torch.full_like(source, -777.)
    flag = torch.ones(1, device='cuda')
    block = triton.next_power_of_2(columns)
    kernel = masked_row_sum[(triton.cdiv(rows, xb)+2,)](source, flag, output, rows, columns, xb, block, before,
                                                       num_warps=4, num_stages=1, debug=True)
    torch.cuda.synchronize()
    expected = source[:rows] + source[:rows].sum(1, keepdim=True) + (block-columns)*2.5
    torch.testing.assert_close(output[:rows], expected, atol=0, rtol=0)
    assert bool((output[rows:] == -777).all()), 'Inactive rows were overwritten'
    assert kernel.metadata.is_sdnn is False


@pytest.mark.parametrize('stride', [2, -3])
@pytest.mark.parametrize('rows', [1, 9])
@pytest.mark.parametrize('columns', [384, 513])
@pytest.mark.parametrize('xb', [1, 4])
def test_boolean_dma_strided_source(tmp_path, monkeypatch, stride, rows, columns, xb):
    require_xpu()
    monkeypatch.setenv('TRITON_CACHE_DIR', str(tmp_path/'triton-cache'))
    capacity = rows+128
    physical = (torch.arange(capacity*columns*abs(stride), device='cuda') % 113).float()/32
    base = 0 if stride > 0 else physical.numel()-1
    indices = base + torch.arange(capacity*columns, device='cuda')*stride
    source = physical[indices].reshape(capacity, columns)
    output = torch.full_like(source, -777.)
    flag = torch.ones(1, device='cuda')
    block = triton.next_power_of_2(columns)
    kernel = masked_row_sum[(triton.cdiv(rows, xb)+2,)](
        physical, flag, output, rows, columns, xb, block, False, stride, base,
        num_warps=4, num_stages=1, debug=True)
    torch.cuda.synchronize()
    expected = source[:rows] + source[:rows].sum(1, keepdim=True) + (block-columns)*2.5
    torch.testing.assert_close(output[:rows], expected, atol=0, rtol=0)
    assert bool((output[rows:] == -777).all()), 'Inactive rows were overwritten'
    assert kernel.metadata.is_sdnn is False


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--negative-rows', type=int, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False)
    report = {'negative_rows': args.negative_rows, 'status': 'failed'}
    try:
        source = torch.ones((128, 384), device='cuda')
        output = torch.full_like(source, -777.)
        flag = -torch.ones(1, device='cuda')
        masked_row_sum[(2,)](source, flag, output, args.negative_rows, 384, 1, 512,
                             num_warps=4, num_stages=1, debug=True)
        torch.cuda.synchronize()
        report['status'] = 'negative_assert_silently_succeeded'
        raise SystemExit(2)
    except torch.AcceleratorError as error:
        report['status'] = 'device_error_observed'
        report['error'] = str(error)
        print(json.dumps(report), flush=True)
        raise SystemExit(1)
    finally:
        (args.output/'report.json').write_text(json.dumps(report, indent=2))
