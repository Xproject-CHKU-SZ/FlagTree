"""Run the published adapter, but compile only its tensor operation.

Dynamo must not guard raw strings, token values, or the host-side sort order.
The encoder sees the original, unpadded features prepared by the publisher.
Accounting wraps the executable returned by the F06 backend, not its compiler.
"""
import ctypes
import functools
import hashlib
import torch

class Evidence:
    def __init__(self, profiler):
        self.counter = profiler.pr32_count
        self.counter.argtypes = []
        self.counter.restype = ctypes.c_uint64
        self.graphs = []
        self.batch = None
        self.batches = []

    def instrument(self, lower, entry, audit):
        def backend(graph, examples):
            start = len(audit)
            compiled = lower(graph, examples)
            serial = len(self.graphs)
            gpu = any(isinstance(x,torch.Tensor) and x.is_cuda for x in examples)
            routes = [r.get('route') for r in audit[start:]]
            self.graphs.append(dict(entry=entry, id=serial, cuda=gpu, routes=routes,
                fx=hashlib.sha256(graph.code.encode()).hexdigest(),
                shapes=[list(map(str,x.shape)) for x in examples if isinstance(x,torch.Tensor) and x.ndim==2][:4]))
            def execute(*args, **kwargs):
                frame = self.batch
                if frame is None or not gpu:
                    return compiled(*args, **kwargs)
                from ft_runtime import _current
                stats = _current.get().counts
                tuning = stats['calibration_submissions']
                before = self.counter()
                result = compiled(*args, **kwargs)
                measured = stats['calibration_submissions'] - tuning
                delta = self.counter() - before - measured
                assert measured >= 0 and delta >= 0
                frame['tuning'] = frame.get('tuning', 0) + measured
                frame['graphs'][serial] = frame['graphs'].get(serial,0)+1
                frame['inside'] += delta
                if delta:
                    frame['submitters'][serial] = frame['submitters'].get(serial,0)+delta
                return result
            if getattr(compiled,'_boxed_call',False):
                execute._boxed_call = True
            return execute
        return backend

    def begin(self, entry, args):
        assert self.batch is None
        self.batch=dict(entry=entry, ordinal=len(self.batches)+1, graphs={}, submitters={}, inside=0,
                        items=len(args[0]) if args and hasattr(args[0],'__len__') else None)

    def end(self, totals, sample):
        row=self.batch
        self.batch=None
        row.update(triton=int(totals[1]),failed=int(totals[3]),sample=sample.value.decode(errors='replace'))
        assert 0<=row['inside']<=row['triton']
        self.batches.append(row)
        return row['inside']>0

def tensor_root(adapter):
    model = getattr(adapter,'model',None)
    if model is None:return None
    if type(adapter).__name__ in ('EmbeddingModel','MultiVectorEmbeddingModel','MultimodalEmbeddingModel'):
        if isinstance(model,torch.nn.Module) and callable(getattr(model,'encode',None)):
            return model
    if type(adapter).__name__=='RerankerModel':
        inner=getattr(model,'model',None)
        if isinstance(inner,torch.nn.Module) and callable(getattr(model,'predict',None)):
            return inner
    return None


def bind(adapter, entry, backend, record):
    from shape_binding import make_binding
    invoke, module = make_binding(adapter, entry, backend, record, tensor_root)
    from vendor_sdpa import bind_attention
    return bind_attention(invoke, record[entry])
