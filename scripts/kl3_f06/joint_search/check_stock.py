"""Offline release checks. No lease, device access, mock device result or stored timing."""
import ast
import importlib
import json
import sys
from scripts.log_archive import LogPath as Path
import build_joint
import stock_release as stock
import stock_entry as entry


def check(root):
    meta = stock.verify(root)
    files = build_joint.build_stock(None)
    assert files == stock.sources()
    assert not {Path(n).stem for n in files} & entry.BLOCKED
    origins = {}
    for name, source in files.items():
        assert (root/name).read_bytes() == source.encode()
        if name.endswith('.py'):
            for node in ast.walk(ast.parse(source)):
                if isinstance(node,ast.ImportFrom) and node.module:
                    entry.deny_if_experimental(node.module)
                if isinstance(node,ast.Import):
                    for item in node.names:
                        entry.deny_if_experimental(item.name)
        origins[name] = stock.sha(source.encode())
    assert 'select_p800_inference_paths(' in files['segmented_execution.py']
    assert 'task_adapter.forward=tracked(runtime[\'call\'])' in files['measure.py']
    assert 'bench.paired_end_to_end(' in files['measure.py']
    assert 'from task_paths import selected_task_backend' in files['measure.py']
    assert 'ft_runtime' not in sys.modules and 'torch' not in sys.modules
    guard = entry.Guard()
    assert guard.find_spec('x_benchmark.flag_gems') is None
    assert guard.find_spec('torch._inductor.fx_passes.joint_graph') is None
    for name in entry.BLOCKED - {'flag_gems','flaggems'}:
        assert guard.find_spec('torch._inductor.fx_passes.' + name) is None
    for module in ('flag_gems', 'flag_gems.ops', 'flaggems', 'other.flag_gems',
                   'x_benchmark.flag_gems.ops', 'ft_generated.x_benchmark.flag_gems',
                   'joint_graph', 'joint_graph.ops', 'scripts.kl3_f06.joint_search.joint_graph'):
        try:
            guard.find_spec(module)
        except ImportError:
            continue
        raise AssertionError(module)
    env = {'TRITON_BACKENDS_IN_TREE':'1', 'FLAGTREE_BACKEND':'xpu'}
    entry.select_legacy_backend(env)
    entry.select_legacy_backend(env)
    assert env == {'FLAGTREE_BACKEND':'xpu'}
    sys.meta_path.insert(0,guard)
    sys.path.insert(0,str(root/'site'))
    try:
        f06 = importlib.import_module('f06')
        assert Path(f06.__file__).resolve().parent == (root/'site/f06').resolve()
        assert f06.verify()==141 and f06.__version__==stock.VERSION
        for module in entry.BLOCKED:
            try:
                importlib.import_module(module)
            except ImportError as exc:
                assert 'Disabled in historical operator profile' in str(exc)
            else:
                raise AssertionError(module)
    finally:
        sys.path.pop(0)
        sys.meta_path.remove(guard)
    assert not (set(sys.modules) & entry.BLOCKED)
    # Confirm that the original strict A100 boundary survives the rollback.
    scope = {}
    exec(compile(files['score_policy.py'],'score_policy.py','exec'),scope)
    score = scope['score_result']
    assert score(.951,1)['passed_5pct'] and not score(.95,1)['passed_5pct']
    assert not score(1.05,1)['passed_5pct'] and score(1.049,1)['passed_5pct']
    assert not score(None,1)['passed_5pct'] and not score(.5,0)['passed_5pct']
    return dict(version=meta['version'],pins=meta['pins'],wheel_checks=141,runner_files=origins,
                denied_imports=sorted(entry.BLOCKED),score_checks=6,release_files=len(meta['files']),
                historical_paths_equal=True,device=False)

if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1])),sort_keys=True))
