"""CPU control flow with real build5 Autotuner and deterministic, non-device timings."""
import os
import json
from types import SimpleNamespace as NS
from unittest.mock import patch
import torch
import triton
from triton.runtime import autotuner
from triton.backends.compiler import GPUTarget
import ft_runtime as rt
import ft_generated
import ft_tiles
import hashlib

torch.manual_seed(36)
torch.set_grad_enabled(False)
torch.set_num_threads(1)
assert not os.environ['XPU_VISIBLE_DEVICES'] and not os.environ['CUDA_VISIBLE_DEVICES']
assert not torch.cuda.is_initialized()
chip = NS(active=NS(get_current_target=lambda:GPUTarget('cuda',3,1)))


class Weights(torch.nn.Module):
    def forward(self, x, w, b):
        return (torch.nn.functional.linear(x,w,b), torch.nn.functional.linear(x,w),
                torch.mm(x,w.T), torch.addmm(b,x,w.T), torch.addmm(b,x,w.T,beta=2))


def fixture():
    invokes = []
    def run(a, b, out, bias, m, n, k, planes, transposed, config):
        invokes.append(config['BLOCK_M'])
        out.copy_(a @ b)
        if bias is not None:
            out.add_(bias)

    def timer(call, quantiles):
        # Force a known winner. These numbers are not hardware measurements.
        before = len(invokes)
        call()
        return [1.0 if len(invokes)>before else 20.0]*len(quantiles)

    model = Weights()
    w = torch.randn(128,128)*.1
    bias = torch.randn(128)*.1
    captures=[]
    def lower(gm, examples):
        original = gm.code
        trial = rt.delegate(gm, examples, cpu_test=True)
        assert gm.code == original
        assert trial.code.count("torch.ops.kl3_f06.product.default(")==4, trial.code
        captures.append(hashlib.sha256(trial.code.encode()).hexdigest())
        return trial.forward

    report = {}
    with patch.object(autotuner, 'driver',chip), patch.object(ft_tiles,'launch',run), rt.session(report,bench=timer) as s:
        f = torch.compile(model,backend=lower,dynamic=True,fullgraph=True)
        for m in (97,105,107,109,113,115,120,121,123,127,128,97):
            x = torch.randn(m,128)*.1
            want = model(x,w,bias)
            got = f(x,w,bias)
            torch.testing.assert_close(got,want,rtol=.0003,atol=.0003)
            assert all(t.storage_offset()==0 for t in got)
        assert s.counts['ft_calls']==48 and s.counts['ft_searches']==4 and s.counts['hits']==44, s.counts
        assert len(captures)==1
        assert len(s.cache)==4
        # New row class and layout are independent. Unsupported output
        # scaling, view semantics and unaligned dimensions use the original op.
        x = torch.randn(170,128)*.1
        s.product('mm',x,w.T,None)
        s.product('mm',x,w,None)
        assert s.counts['ft_searches']==6
        assert torch.equal(s.product('mm',x[:,:47],w[:47],None),x[:,:47]@w[:47])
        batch=torch.randn(3,111,128)*.1
        weights=torch.randn(3,128,128)*.1
        out=s.product('bmm',batch,weights,None)
        torch.testing.assert_close(out,torch.bmm(batch,weights))
        assert s.counts['ft_searches']==7
        # A fast but wrong tile must not be promoted.
        bad = {}
        def corrupt(*args):
            args[2].zero_()
        with patch.object(ft_tiles,'launch',corrupt), rt.session(bad,bench=timer) as wrong:
            y=wrong.product('mm',x,w,None)
            assert torch.equal(y,x@w)
            assert wrong.counts['vendor_calls']==1 and wrong.counts['ft_calls']==0
            assert any(not v['valid'] for v in bad['tuning'][0]['measurements'])
        assert rt._current.get() is s
        def fault(*args):
            raise RuntimeError('NoC timeout')
        with patch.object(ft_tiles,'launch',fault), rt.session({},bench=timer) as guarded:
            try:
                guarded.product('mm',x,w,None)
            except RuntimeError as e:
                assert str(e)=='NoC timeout'
                assert not guarded.cache
            else:
                raise AssertionError('device fault swallowed')
        def overrun(*args):
            out=args[2]
            out.as_strided((1,), (1,), storage_offset=0).fill_(0)
        with patch.object(ft_tiles,'launch',overrun), rt.session({},bench=timer) as guarded:
            try:
                guarded.product('mm',x,w,None)
            except RuntimeError as e:
                assert 'output guard' in str(e)
            else:
                raise AssertionError('bad canary accepted')
    assert not s.cache and rt._current.get() is None
    return dict(captures=captures, report=report,wrong=bad,fault=True,guard=True)


def launches():
    from torch._inductor.runtime.triton_heuristics import CachingAutotuner
    before = CachingAutotuner.autotune_to_one_config
    source = NS(launchers=[NS(config=i,cache_hash=str(i)) for i in [25,3,5]],
                bench=lambda fn,x,**kw:fn.config*x, custom_kernel=False,
                coordesc_tuner=NS(cache_benchmark_result=lambda c,v:None),
                precompile_time_taken_ns=3, inductor_meta={'kernel_name':'test_red'})
    calls=[]
    source.reset_to_zero_args=lambda *args,**kw:calls.append('reset')
    source.save_cache_hook=lambda c,t,**kw:calls.append([c,kw['triton_cache_hash']])
    report={}
    with rt.session(report), ft_generated.selection_scope():
        CachingAutotuner.autotune_to_one_config(source, 3)
    assert source.launchers[0].config==3 and calls==['reset',[3,'3']]
    assert CachingAutotuner.autotune_to_one_config is before
    return report['generated']


if __name__=='__main__':
    print(json.dumps(dict(cpu=True, timings='controlled ordering only', torch=torch.__version__,
                          autotuner=hashlib.sha256(open(autotuner.__file__,'rb').read()).hexdigest(),
                          test=fixture(),generated=launches())))
