"""Offline contract tests. Use the historical Dynamo wrapper with a counting CPU backend."""
import os
import sys
import json
from unittest.mock import patch
from pathlib import Path


def check(plans):
    import assess
    for key in ('flag_gems', 'agent_ops', 'agent_kernels', 'kl3_f06.ft_tiles'):
        try:
            assess.deny_if_experimental(key)
        except ImportError:
            continue
        raise AssertionError(key)
    sys.meta_path.insert(0, assess.Guard())
    import f06
    f06.activate()
    import torch
    import triton
    import triton.backends.xpu.compiler as backend
    from triton.experimental.graph_fusion import _model, _model_inductor
    from torch._dynamo.testing import CompileCounter
    from bucket_entry import BucketComparison, sequence_plan
    from stream import compile_observer
    import time
    diagnostics = {}
    with compile_observer(diagnostics, 'select', interval=0.01):
        record = diagnostics['compile_diagnostics']['select']
        end = time.monotonic()+4
        while not record['snapshots'] and time.monotonic() < end:
            time.sleep(0.01)
    assert record['stopped'] and record['snapshots'] and not record['errors']
    try:
        with compile_observer(diagnostics, 'score'):
            raise ValueError('simulated evaluator error')
    except ValueError as e:
        assert str(e) == 'simulated evaluator error'
    assert diagnostics['compile_diagnostics']['score']['stopped']
    assert os.environ['XPU_VISIBLE_DEVICES'] == os.environ['CUDA_VISIBLE_DEVICES'] == ''
    assert Path(_model.__file__).resolve().is_relative_to(Path(f06.__file__).resolve().parent)
    assert Path(triton.__file__).resolve().parent == Path(os.environ['CANDIDATE_STAGE'])/'runtime/triton'
    assert torch._dynamo.config.recompile_limit==8
    assert backend.XPUOptions(arch=3).extern_libs
    grids = {}
    for label, entries in plans.items():
        for key, shapes in entries.items():
            if all(len(x)==4 for x in shapes):
                continue
            grid = sequence_plan(shapes, 8)
            assert len(grid)<=8 and all(any(b==n and w<=size for n,size in grid) for b,w in shapes)
            grids[label]=grid
    class Encoder(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.scale = torch.nn.Parameter(torch.ones(1))
        def encode(self, f):
            return self.forward(f)['sentence_embedding']
        def forward(self, f):
            value = f['input_ids'] + f.get('token_type_ids', 0)
            return dict(sentence_embedding=(value*f['attention_mask']).sum(1)*self.scale)
        def get_text_features(self, input_ids, attention_mask):
            return (input_ids * attention_mask).sum(1)*self.scale
        def get_image_features(self, pixel_values):
            return pixel_values.mean((2,3))*self.scale
    class Adapter:
        def __init__(self):
            self.model=Encoder().eval()
        def forward(self, f):
            return self.model.encode(f)
        def encode_texts(self, batch):
            return self.model.get_text_features(**batch)
        def encode_images(self, batch):
            return self.model.get_image_features(pixel_values=batch)
    adapter=Adapter()
    counter=CompileCounter()
    with torch.no_grad(), patch.object(_model, 'enable_vendor_capture', return_value='disabled'), \
            patch.object(_model_inductor, 'inductor_backend',return_value=counter):
        epochs=[]
        for types in (True,False):
            shape={'forward':[(4,7),(4,9),(4,21),(2,8)]}
            slot=BucketComparison(shape)
            run=slot.task(adapter)
            start=counter.frame_count
            for n in range(2):
                for batch, length in ((4,7),(4,9),(4,21),(2,8),(4,22),(1,8)):
                    t=torch.arange(batch*length).view(batch,length)
                    features=dict(input_ids=t,attention_mask=torch.ones_like(t))
                    if types:
                        features['token_type_ids']=torch.ones_like(t)
                    got=run(features)
                    snapshot=slot.snapshot()
                    assert torch.equal(got,adapter.forward(features)) and not any(slot.delta(snapshot).values())
                if not n:
                    first=counter.frame_count
            assert counter.frame_count==first==start+3 and slot.stats=={'masked':8,'bypass':4}
            epochs.append(slot.counts())
        slot=BucketComparison({'encode_texts':[(4,8),(4,21)]})
        slot.task(adapter)
        for key,inputs in [('encode_texts',dict(input_ids=t,attention_mask=t)),
                           ('encode_images',torch.randn(1,3,6,6))]:
            fn=slot.tower(adapter, key, [])
            if key=='encode_texts':
                inputs={k:x.expand(4,-1) for k,x in inputs.items()}
            assert torch.equal(getattr(adapter,key)(inputs), fn(inputs))
        assert slot.stats=={'masked':1,'exact':1}
    return dict(grids=grids, passed=True, device=False, epochs=epochs, launches=counter.frame_count, **diagnostics,
                files=f06.verify(), torch=torch.__version__, stage=os.environ['CANDIDATE_STAGE'])


if __name__=='__main__':
    print('PROOF', json.dumps(check(json.loads(sys.argv[1]))))
