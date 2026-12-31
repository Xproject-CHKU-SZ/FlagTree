"""CPU regression using the exact vendor schema, positive and negative controls."""
import torch
from rope_alias import SCHEMA, protect_rope


def exercise():
    # Dedicated process, no model monkey patch or device implementation.
    lib = torch.library.Library('custom_ops', 'FRAGMENT')
    if not hasattr(torch.ops.custom_ops, 'fused_rope_forward'):
        lib.define(SCHEMA.split('::')[1])
    op = torch.ops.custom_ops.fused_rope_forward
    assert str(op.default._schema) == SCHEMA
    name = 'custom_ops::fused_rope_forward'

    def cpu(q, k, freqs, cos, sin, cu_seqlens, layout, interleaved, *, q_emb, k_emb):
        assert layout == 'BLHD' and not interleaved
        q_emb.copy_(q + 2)
        if k is not None:
            k_emb.copy_(k - 1)
        return q_emb, k_emb

    def meta(*args, **kwargs):
        return kwargs['q_emb'], kwargs['k_emb']

    for kind, kernel in [('CPU', cpu), ('Meta', meta)]:
        if not torch._C._dispatch_has_kernel_for_dispatch_key(name, kind):
            lib.impl('fused_rope_forward', kernel, kind)

    def apply(q, k, read, c, s):
        qa = torch.empty_like(q).fill_(0)
        ka = torch.empty(0, dtype=q.dtype) if k is None else torch.empty_like(k).fill_(0)
        result = op(q, k, None, c, s, None, 'BLHD', False, q_emb=qa, k_emb=ka)
        if read:
            return result[0] * 3, result[-1] * 7
        return qa, ka

    def external(q, k, a, b):
        op(q, k, None, None, None, None, 'BLHD', False, q_emb=a, k_emb=b)
        return a, b

    def shared(q, k):
        a = torch.empty_like(q).fill_(0)
        return op(q, k, None, None, None, None, 'BLHD', False, q_emb=a, k_emb=a)

    def observed(q, k):
        a = torch.empty_like(q).fill_(0)
        b = torch.empty_like(k).fill_(0)
        before = a + 1
        op(q, k, None, None, None, None, 'BLHD', False, q_emb=a, k_emb=b)
        return before, a, b

    def tuple_user(q, k):
        a = torch.empty_like(q).fill_(0)
        b = torch.empty_like(k).fill_(0)
        return op(q, k, None, None, None, None, 'BLHD', False, q_emb=a, k_emb=b)

    for fn in [external, shared, observed, tuple_user]:
        gm = torch.fx.symbolic_trace(fn)
        assert protect_rope(gm) == 0

    rows = []
    aot = torch._dynamo.backends.registry.lookup_backend('aot_eager')

    def lower(gm, args):
        assert protect_rope(gm) == 1, gm.code
        assert protect_rope(gm) == 0
        return aot(gm, args)

    for dtype in (torch.float32, torch.float16):
        for key, read in [(True, False), (True, True), (False, False)]:
            torch._dynamo.reset()
            x = torch.arange(48, dtype=dtype).reshape(1, 3, 4, 4)
            y = x[:, :, :2].contiguous() if key else None
            angle = (torch.arange(12, dtype=dtype) * .025).reshape(1, 3, 1, 4)
            args = (x, y, read, angle.cos(), angle.sin())
            expected = apply(*args)
            assert expected[0].abs().sum() > 0
            fn = torch.compile(apply, fullgraph=True, backend=lower)
            actual = fn(*args)
            torch.testing.assert_close(expected, actual, atol=0, rtol=0)
            rows.append(dict(dtype=str(dtype), key=key, aliases_read=read, equal=True))
    return dict(vendor_cpu=torch._C._dispatch_dump(name).find("cpu/fused_rope_forward.cpp") != -1, rows=rows, rejected=4, schema=SCHEMA)
