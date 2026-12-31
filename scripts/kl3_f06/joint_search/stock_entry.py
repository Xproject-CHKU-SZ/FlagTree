"""Entry inside the P800 worker. The parent owns the device and both health gates."""
import hashlib
from importlib.util import find_spec
import json
import os
from pathlib import Path
import runpy
import sys

BLOCKED = frozenset(('flag_gems','flaggems','ft_tiles','ft_generated','ft_runtime','joint_ft',
                     'joint_searcher','joint_graph','joint_cuts','joint_runner','legacy_runner',
                     'legacy_routes','schedule_competition','live_extent','row_fusion',
                     'row_kernel','residual_rows','gated_regions','weighted_rms','model_search'))


def deny_if_experimental(module):
    # The official evaluator imports this helper even with FlagGems off.
    # The helper's optional import of the actual provider stays forbidden.
    if module == 'x_benchmark.flag_gems':
        return
    # Project files are imported as top-level modules or under kl3_f06.
    # A framework can have an unrelated file with the same basename, e.g.
    # torch._inductor.fx_passes.joint_graph.
    parts = module.split('.')
    if (parts[0] in BLOCKED or {'flaggems','flag_gems'}.intersection(parts)
            or ('kl3_f06' in parts and BLOCKED.intersection(parts))):
        raise ImportError('Disabled in historical operator profile: ' + module)


def select_legacy_backend(env):
    # The packaged XPU backend is registered via entry points. The newer
    # in-tree walker mistakes the legacy _tables data directory for a backend.
    env.pop('TRITON_BACKENDS_IN_TREE', None)


class Guard:
    @staticmethod
    def find_spec(fullname,path=None,target=None):
        deny_if_experimental(fullname)
        return None


def check_inputs(stage,out,env):
    def read(p):
        return json.loads(p.read_bytes())
    def require(ok,why):
        if not ok:
            raise ValueError(why)
    if not __debug__:
        raise RuntimeError('Historical validation requires enabled Python assertions')
    case = read(out/'case.json')
    stock = read(stage/'stock.json')
    for key, expected in stock['pins'].items():
        require(case[key]==expected, 'Wrong runtime pin '+key)
    require(stock['delegate'] is False and stock['flag_gems'] is False, 'Unexpected operator provider')
    require(Path(case['dest']).resolve()==out and out!=stage, 'Expected a new isolated output directory')
    require(not (out/'receipt.json').exists(), 'Refusing to overwrite a completed or partial run')
    require(env.get('BENCH_CLEAN_TIMING')=='1' and env.get('XMLIR_LAYER_NORM_ALIGN_GPU')=='1',
            'Missing original timing guard or September alignment')
    require(env.get('F06_EXPECTED_NATIVE_SHA256')==case['native_sha256'], 'Wrong native library')
    require(env.get('F06_ACCEPTANCE_POLICY')=='a100_task_score', 'Incorrect evaluation policy')
    require(env.get('F06_MODEL_EXECUTION','inductor')=='inductor' and
            env.get('F06_DYNAMO_DYNAMIC','false')=='false', 'Unexpected capture policy')
    for key in ('F06_ROUTE_CACHE_DIR','TORCHINDUCTOR_CACHE_DIR','TRITON_CACHE_DIR'):
        require(Path(env[key]).resolve().is_relative_to(out), 'Foreign cache '+key)
    require(env.get('LD_PRELOAD') and Path(env['LD_PRELOAD']).resolve()==stage/'trace.so',
            'Expected the original observer')
    for k in env:
        require(not k.startswith(('FLAGGEMS_','BENCH_GEMS','FLAGTREE_P800_TILE_FUSION',
                                  'FLAGTREE_P800_ENGINE_SCHEDULE')), 'Unexpected override '+k)
    for name in ('CUDA_VISIBLE_DEVICES','XPU_VISIBLE_DEVICES','BENCH_PHYSICAL_CARD'):
        require(env.get(name)==str(case['physical_card']), 'Device mismatch')
    # These receipts are written by the existing P800 worker before it starts
    # the evaluator. Never acquire or repair a device here.
    lease = read(out/'lease.json')
    gate = read(out/'pre-run.json')
    health = read(out/'native-health.json')
    require(lease['slot'] and lease['card']==case['physical_card']==gate['physical_card'] and gate['lease']
            and gate['batch']==lease['batch'] and gate['reservation']==lease['coordinator']
            and gate['checks'] and all(gate['checks'].values()),'Invalid reservation or occupancy')
    require(health['rc']==0 and health['health.json']['state']=='passed' and
            health['health-progress.json']['state']=='passed','Missing native preflight')
    require(not any(p.exists() for p in (out/'release.json', out/'health-stop.json',out.parent/'STOP.json')),
            'Closed or stopped lease')
    for name,h in stock['files'].items():
        require(hashlib.sha256((stage/name).read_bytes()).hexdigest()==h, 'Changed file '+name)
    return case,stock


def main():
    stage = Path(__file__).resolve().parent
    out = Path(os.environ['BENCH_OUT']).resolve()
    select_legacy_backend(os.environ)
    case,stock = check_inputs(stage,out,os.environ)
    for module in tuple(sys.modules):
        deny_if_experimental(module)
    sys.meta_path.insert(0,Guard())
    sys.path[:0] = [str(stage/'site'),str(stage)]
    import f06
    if (stage/'site' not in Path(f06.__file__).resolve().parents or f06.__version__!=stock['version']
            or f06.verify()!=stock['manifest_files']):
        raise RuntimeError('Wrong F06 distribution')
    # Keep the private overlay's package path. Its __init__.py is a symlink
    # into the base runtime, whose original bitcode must not be used here.
    root, = find_spec('triton').submodule_search_locations
    bitcode = Path(root)/'backends/xpu/xpu3/lib/libdevice-xpu3.bc'
    if hashlib.sha256(bitcode.read_bytes()).hexdigest()!=stock['pins']['cluster_libdevice']:
        raise RuntimeError('Wrong Cluster bitcode')
    # The archived observer checks the live libtriton, September libraries,
    # DMA executable and runner manifests before it enters the original call.
    runpy.run_path(str(stage/'observe.py'),run_name='__main__')
    for module in tuple(sys.modules):
        deny_if_experimental(module)
    receipt = json.loads((out/'receipt.json').read_bytes())
    task = receipt.get('task') or {}
    if receipt['phase']!='done' or receipt['revision']!=case['revision'] or task.get('baseline')!=case['a100']:
        raise RuntimeError('Historical evaluation incomplete')
    summary = dict(phase='done',status='Success',policy=receipt['selection']['route'],
                   score=task['score'],passed=task['passed_5pct'],provider='F06 + vendor',
                   wheel=case['wheel'],lib=case['native_sha256'],delegate=False,flag_gems=False,
                   windows='fixed public request',calls=task['calls'])
    (out/'execution.json').write_text(json.dumps(summary,sort_keys=True)+'\n')


if __name__=='__main__':
    main()
