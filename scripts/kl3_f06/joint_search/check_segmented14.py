"""Offline tests. Use in a fresh 3.10 interpreter with the local torch and build13."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from types import SimpleNamespace
from contextlib import nullcontext
from unittest.mock import patch
from scripts.log_archive import LogPath as Path

import build_joint
import segmented14_release as release


def refused(fn):
    try:
        fn()
    except (ValueError, RuntimeError):
        return 1
    raise AssertionError('Expected rejection')


def check(folder):
    files = build_joint.build()
    identity = release.verify(folder)
    assert identity == release.manifest(files)
    assert 'reunion.py' not in files and 'tensor_entry.py' not in files
    assert files['assess.py'].index('info = activate(') < files['assess.py'].index('import torch,triton,f06')
    assert 'select_segmented(adapter, segment_entries' in files['model_probe.py']
    assert 'select_p800_inference_paths' in files['segmented_execution.py']
    assert 'pr32_count' not in files['assess.py']
    pins = json.loads((release.BASE/'runner-files.json').read_bytes())
    assert len(pins)==10 and all(identity['files'][k]==v for k,v in pins.items())
    sys.path.insert(0, str(folder.resolve()))
    import segmented14 as impl
    import score14
    assert score14.official_score(.95,1.)['passed'] is False
    assert score14.official_score(1.05,1.)['passed'] is False
    assert score14.official_score(.951,1.)['passed'] is True
    assert score14.official_score(.6,0)['passed'] is None
    impl.prepare_probe(folder/'model_probe.py')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        routes = root/'routes'
        routes.mkdir()
        os.environ.update(F06_EXPECTED_NATIVE_SHA256=release.LIB,F06_ROUTE_CACHE_DIR=str(routes),
                          F06_MODEL_EXECUTION='whole',F06_DYNAMO_DYNAMIC='none')
        invalid = refused(lambda:impl.install(root,b'bad',release.WHEEL))
        invalid += refused(lambda:impl.activate(root,{},dict(lib='wrong')))
        (routes/'old').write_bytes(b'1')
        invalid += refused(lambda:impl.activate(root,{},dict(lib=release.LIB)))
        (routes/'old').unlink()
        with patch.dict(sys.modules,{'agent_ops':object()}):
            invalid += refused(impl.check_providers)
        info=impl.activate(root,dict(wheel='other'),dict(lib=release.LIB))
        import f06, torch
        f06.activate()
        from triton._C import libtriton
        from triton.experimental.graph_fusion import _model_inductor as ind
        from triton.experimental.graph_fusion._p800_candidate_capture import shared_candidate_capture
        import segmented_execution as seg
        assert hashlib.sha256(Path(libtriton.__file__).read_bytes()).hexdigest()==release.LIB
        assert f06.verify()==141 and info['wheel']==identity['wheel']
        assert Path(info['site']).resolve() in Path(ind.__file__).resolve().parents
        assert os.environ['F06_DYNAMO_DYNAMIC']=='false' and os.environ['F06_MODEL_EXECUTION']=='inductor'
        invalid += refused(lambda:impl.activate(root,{},dict(lib=release.LIB)))
        original=seg._select_segmented_path
        with impl.observe(lambda *a:None):
            assert original is not seg._select_segmented_path
        assert original is seg._select_segmented_path
        class Adapter:
            def forward(self,x):
                h=torch.relu(x+1)
                torch._dynamo.graph_break()
                return h[:,0]*2
        adapter = Adapter()
        graph_counts={}
        for dtype in (torch.float16,torch.float32):
            # The compiler here returns the FX callable. Dynamo, adapter boundaries
            # and sharing between policies are the real archived implementations.
            torch._dynamo.reset()
            graphs={0:[],1:[]}
            def lowering(index):
                def lower(graph, examples):
                    graphs[index].append(graph.code)
                    return graph.forward
                return lower
            with torch.no_grad(), shared_candidate_capture():
                paths=[seg.segmented_call(adapter.forward,None,{},[],backend=lowering(i),dynamic=False)
                       for i in graphs]
                for width in (4,7,4):
                    batch=torch.arange(3*width,dtype=dtype).reshape(3,width)
                    for path in paths:
                        assert torch.equal(adapter.forward(batch),path(batch))
                assert graphs[0]==graphs[1] and len(graphs[0])==4
                assert 'relu' in graphs[0][0] and 'getitem' in graphs[0][1]
                graph_counts[str(dtype)] = len(graphs[0])
            # The chosen callable has to work after the shared search scope closes.
            assert torch.equal(paths[1](batch),adapter.forward(batch))
        class Tower(Adapter):
            encode_images = encode_texts = Adapter.forward
        state=dict(execution_mode='inductor',f06_admitted=True,segmented_execution=dict(
            dynamic=False,fullgraph=False,public_selection=dict(route='selected')),
            numerical_validation=dict(atol=.003,rtol=.003))
        data=dict(adapter=Tower(),selected=paths[1],state=state,a=SimpleNamespace(key='entry'))
        observed=[]
        def lower(s,i,t,ref,tol,audit,key):
            assert ref['selection']['route']=='selected'
            return key
        def compile_entry(fn,**kw):
            observed.append(kw)
            return fn
        with patch.object(seg,'_compile_forward',compile_entry):
            calls,policy,audit=impl.bind(data,ind,seg,lower)
        assert policy=='selected' and calls['forward'] is data['selected']
        assert observed==[dict(backend='entry-'+k,fullgraph=False,dynamic=False)
                          for k in ('encode_images','encode_texts')]
        assert set(audit)=={'encode_images','encode_texts'}
        invalid+=refused(lambda:impl.bind(dict(data,selected=None),ind,seg,lower))
        class Profiler:
            def pr32_begin(self):pass
            def pr32_end(self,counts,sample):pass
        class Stub:
            def forward(self,x):return x
        def score(label, a):
            for x in ['a','abc']:
                assert a.forward([x])==[x]
            return dict(datasets=['data'],main_score=.91)
        def trial(evaluate):
            return impl.paired_stream(Stub(),Stub(),{'forward':Stub().forward},{'forward':2},
                                      lambda:None,evaluate,Profiler(),lambda *a:None)
        paired=trial(score)
        assert paired['covered_batches']==0 and len(paired['rounds']['f06'])==2
        def changed(label,a):
            if label=='b-f06':
                a.forward(['x'])
                a.forward(['abc'])
                return dict(datasets=['data'],main_score=.91)
            return score(label,a)
        invalid+=refused(lambda:trial(changed))
        invalid+=refused(lambda:trial(lambda label,a:dict(datasets=[],main_score=.91)))
        capabilities=dict.fromkeys(['forward','encode_images','encode_texts'])
        vr=dict(tasks=['Vidore3ComputerScienceRetrieval.v2'],variant='vidore',batch_size=8)
        assert impl.task_plan(vr,capabilities)=={'encode_texts':27,'encode_images':170}
        assert impl.task_plan(vr,{'forward':None})=={}
        assert impl.task_plan(dict(vr,variant='vidore_rerank',top_k=20,batch_size=4),capabilities)=={'forward':1075}
        # Full scoring and timing harness on a deterministic synthetic stream.
        # Use a stub evaluator, never an alternate candidate generator.
        class Model:
            def __init__(self):
                self.model=torch.nn.Linear(1,1)
            def forward(self, values):
                return list(values)
            def apply_fp16(self, enabled):
                self.model.half()
                return 'OK'
        config=dict(tasks=['NanoMSMARCORetrieval'],batch_size=16,main_metric='ndcg_at_10')
        def eval_cpu(a, config, dest, device):
            for i in range(320):
                assert a.forward([i])==[i]
            return dict(status='Success',main_score=.9,main_metric='ndcg_at_10',
                        tasks=config['tasks'],datasets=['fixture'])
        modules={'x_benchmark.eval.runner':SimpleNamespace(load_eval_config=lambda p:config,run_eval=eval_cpu),
                 'scoring_features':SimpleNamespace(verified_sparse_features=nullcontext)}
        phases=[]
        with patch.dict(sys.modules,modules), patch.object(torch.cuda,'synchronize',lambda:None):
            for dtype in ('float32','float16'):
                vendor=Model()
                subject=Model()
                if dtype=='float16':subject.apply_fp16(True)
                fixture=dict(data,adapter=subject,selected=subject.forward,native_fp32_adapter=vendor,
                             state=dict(state,model='fixture',dtype=dtype,checkpoint=dict(revision='rev'),
                                        input_manifest=[],complete_output_validation={'passed':True,'contract_passed':True},
                                        cold_seconds=1,audit=[]))
                m=dict(input_sha256=score14.digest([]),revision='rev',model='fixture',
                       config=config,dtype=dtype,a100=.9)
                rec={}
                impl.run(m,fixture,Profiler(),root,root,rec,lambda *a:None,phases.append,lambda:None)
                assert rec['official']['passed'] and rec['batches']==320 and rec['covered_batches']==0
                assert rec['vendor_official']['passed'] and rec['status']=='Success'
            assert len(phases)==14
        return dict(profile=identity['profile'],torch=torch.__version__,wheel=info['wheel'],
                    compiler=release.LIB,manifest=f06.verify(),original_runners=len(pins),
                    graphs_per_policy=graph_counts,policies=2,shapes=[4,7,4],towers=len(audit),
                    rejections=invalid,coverage_required=False,device_test=False,
                    synthetic_passes=len(phases),synthetic_batches_per_pass=320)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    report=check(args.folder)
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(report)
