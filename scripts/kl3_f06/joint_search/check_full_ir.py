"""CPU-only replay of both GraphLowering phases, using actual Inductor compilation."""
import torch
from torch._inductor import config
from torch._inductor.graph import GraphLowering
from torch._inductor.compile_fx import compile_fx
from f06_ir_plan import Rates
from f06_full_ir import lowering
from f06_total_plan import alternative
from triton.experimental.graph_fusion import _model_inductor as ind


def sample(x, w, b, c, s, y):
    z = torch.nn.functional.linear(x, w, b)
    q = torch.nn.functional.gelu(z)
    t = q + y
    a = torch.nn.functional.layer_norm(t, [128], c, s)
    return a, t * 2.


def attention(x, w, b, c, s, y):
    q = torch.nn.functional.linear(x, w, b).view(x.shape[0], 2, -1, 32)
    z = torch.nn.functional.scaled_dot_product_attention(q, q, q)
    return torch.nn.functional.layer_norm(z.reshape_as(x) + y, [128], c, s)


def scores(x, w, b, c, s, y):
    a = x.reshape(x.shape[0], 2, -1, 32)
    scores = torch.matmul(a, a.transpose(-2, -1))
    mask = y[:, :1, :12].reshape(-1, 1, 1, 12)
    return torch.softmax(scores / 2. + mask, -1)


def reject(x, w, b, c, s, y):
    t = torch.add(x, y[:1], alpha=2.)
    return torch.nn.functional.layer_norm(t, [128], c, s)


def run():
    old = GraphLowering.run
    torch.manual_seed(1057)
    for fn in (sample, attention, reject, scores):
        for alt in (False, True):
            torch._dynamo.reset()
            records = []

            def backend(gm, values):
                token = alternative.set(alt)
                try:
                    with lowering(records, Rates()):
                        ind.expose_linear(gm)
                        return compile_fx(gm, values)
                finally:
                    alternative.reset(token)

            compiled = torch.compile(fn, fullgraph=True, dynamic=True, backend=backend)
            for rows in (3, 17):
                x = torch.randn(rows, 6, 128)
                w = torch.randn(128, 128)
                b, c, s = torch.randn(3, 128)
                args = (x, w, b, c, s, torch.randn_like(x))
                for t in args:
                    torch._dynamo.mark_static(t, -1)
                torch.testing.assert_close(compiled(*args), fn(*args))
            assert GraphLowering.run is old and all(r["full"] for r in records) and records
            for record in records:
                full = record['full']
                assert full['trace'][2]['digest'] == full['trace'][3]['digest']
                assert len(full['values']) == full['trace'][0]['values']
                assert all(n not in full['operations'] for n in ('ExternKernel', 'TemplateBuffer'))
            log = records[0]['full']
            print(fn.__name__, alt, log['operations'], log['selected']['offered'], log['emitted'], flush=True)
            assert [t['phase'] for t in log['trace']] == [
                'complete_ir', 'offers', 'global_cover', 'materialize', 'scheduled_input']
            assert not log['trace'][0]['extern_bindings']
            assert log['trace'][2]['digest'] == log['trace'][3]['digest']
            if fn is sample:
                assert log['emitted'].get('sdk_linear_gelu') == 1
                assert 'packed_pair' in log['selected']['offered']
            if fn is attention:
                assert log['emitted']['sdpa'] == 1
            if fn is scores:
                assert log['selected']['selected'].get("masked_softmax") == 1
            if fn is reject:
                assert 'packed' not in log['selected']['offered']
    print("PASS unbound IR, two complete covers, attention, public residual and guarded fallback")


if __name__ == '__main__':
    with torch.no_grad(), config.patch(force_disable_caches=True):
        run()
