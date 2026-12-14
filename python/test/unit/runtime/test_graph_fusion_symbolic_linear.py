import pytest
import torch
from torch._subclasses.fake_tensor import FakeTensorMode
from torch.fx.experimental.symbolic_shapes import ShapeEnv
from triton.experimental.graph_fusion import _model_inductor as models
from triton.experimental.graph_fusion import _p800_inductor_gelu


@pytest.mark.parametrize('overload', [False, True])
def test_tuned_symbolic_fake_propagation_normalizes_both_linear_aliases(monkeypatch, overload):
    # The vendor operator's Python implementation asks the actual P800 matmul
    # for numel on this symbolic activation; normalized aten.linear is fake-safe.
    registry = torch.library.Library('_dynamo_workaround', 'FRAGMENT')
    if not hasattr(torch.ops._dynamo_workaround, 'linear'):
        registry.define('linear(Tensor input, Tensor weight, Tensor? bias=None) -> Tensor')
        # FX may keep an OpOverloadPacket after this test returns.
        # Keep its schema alive for the lifetime of this test module.
        global _linear_test_schema
        _linear_test_schema = registry
    packet = torch.ops._dynamo_workaround.linear
    target = packet.default if overload else packet
    gm = torch.fx.symbolic_trace(lambda x,w: target(x,w,None))
    mode = FakeTensorMode(shape_env=ShapeEnv())
    tokens = mode.shape_env.create_unbacked_symint()
    with mode:
        x = torch.empty((2,tokens,8),device='cuda')
        w = torch.empty((24,8),device='cuda')
        result = torch.empty((2,tokens,24),device='cuda')
    for node in gm.graph.nodes:
        if node.op=='placeholder':
            node.meta['example_value'] = x if node.target=='x' else w
        elif node.op == 'call_function':
            node.meta['example_value'] = result
    class Propagated(Exception):
        pass
    original = models.refresh_graph_metadata
    def check(protected, inputs):
        assert not any(n.target in (packet, packet.default) for n in protected.graph.nodes)
        original(protected, inputs)
        out = next(n for n in protected.graph.nodes if n.op=='output')
        assert models._value(out).shape[-1]==24
        raise Propagated
    monkeypatch.setattr(models, 'refresh_graph_metadata', check)
    monkeypatch.setattr(_p800_inductor_gelu, '_on_p800', lambda _:True)
    monkeypatch.setattr(torch._inductor.lowering, 'make_fallback', lambda *args,**kw:None)
    backend = models.inductor_backend(tolerance={'atol':0.0003,'rtol':0.0003},environment_key='symbolic',
              audit=[],precision_policy='fuse_fp32_internals',resource_policy='cluster',
              precision_options={'linear_schedule':'inductor','matmul_policy':'tuned','require_compiled':True})
    with pytest.raises(Propagated):
        backend(gm,[x,w])
    assert any(n.target is target for n in gm.graph.nodes)


@pytest.mark.parametrize('wshape,bshape,dtype,valid', [
    ((24,8),(24,),torch.float32,True), ((24,8),(1,),torch.float32,True), ((24,7),(24,),torch.float32,False),
    ((24,8),(23,),torch.float32,False), ((24,8),(24,),torch.float16,False),
])
def test_symbolic_metadata_uses_standard_linear_contract(monkeypatch,wshape,bshape,dtype,valid):
    gm=torch.fx.symbolic_trace(lambda x,w,b:torch.ops.aten.linear.default(x,w,b))
    mode=FakeTensorMode(shape_env=ShapeEnv())
    tokens=mode.shape_env.create_unbacked_symint()
    with mode:
        args=[torch.empty((2,tokens,8),device='cuda'),torch.empty(wshape,device='cuda',dtype=dtype),
              torch.empty(bshape,device='cuda')]
    monkeypatch.setattr(_p800_inductor_gelu,'_on_p800',lambda _:True)
    if valid:
        models.refresh_graph_metadata(gm,args)
        out=next(n for n in gm.graph.nodes if n.op=='output')
        assert models._value(out).shape == (2,tokens,24)
    else:
        with pytest.raises(RuntimeError,match='linear (contraction|bias|input)'):
            models.refresh_graph_metadata(gm,args)
