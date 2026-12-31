"""Offline contract checks and optional replay of original, unmodified launch traces."""
import argparse
import ast
import hashlib
import json
import tempfile
from scripts.log_archive import LogPath as Path

import build_joint
import vendor_audit as audit
import vendor_release as release


def reject(function, *args):
    try:
        function(*args)
    except (ImportError, ValueError, RuntimeError):
        return
    raise AssertionError('Policy failed to reject an invalid input')


def check(root):
    cfg = release.verify(root)
    files = build_joint.build_vendor(None)
    assert files == build_joint.build_rows(None) == release.sources()
    scope = {'__name__': 'check_only'}
    exec(compile(files['assess.py'], 'assess.py', 'exec'), scope)
    deny = scope['deny_if_experimental']
    assert not {Path(n).stem for n in files} & scope['BLOCKED']
    for name, text in files.items():
        if not name.endswith('.py'):
            continue
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.ImportFrom) and node.module:
                deny(node.module)
            if isinstance(node, ast.Import):
                for item in node.names:
                    deny(item.name)
    for mod in scope['BLOCKED']:
        for prefix in ('', 'scripts.kl3_f06.joint_search.'):
            reject(deny, prefix + mod)
    deny('torch._inductor.fx_passes.joint_graph')
    deny('x_benchmark.flag_gems')
    for k, value in [('delegate', True), ('flag_gems', True), ('generated_kernels', True),
                     ('provider', 'mixed'), ('allowed_routes', ['vendor_eager', 'ft'])]:
        reject(release.verify_policy, dict(cfg, **{k: value}))
    reject(release.verify_policy, dict(cfg, environment=dict(cfg['environment'], FLAGGEMS_ENABLED='1')))
    # A stale search result or compiler cache must fail *before* reading a lease.
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        case = dict(cfg['pins'], dest=str(out.resolve()))
        (out/'case.json').write_text(json.dumps(case))
        env = dict(cfg['environment'])
        for k in ('F06_ROUTE_CACHE_DIR', 'TRITON_CACHE_DIR', 'TORCHINDUCTOR_CACHE_DIR'):
            env[k] = str(out/k)
            (out/k).mkdir()
        for key in ('F06_ROUTE_CACHE_DIR', 'TRITON_CACHE_DIR', 'TORCHINDUCTOR_CACHE_DIR'):
            reject(scope['check_inputs'], root, out, dict(env, **{key: str(root)}))
            foreign = out/key/'old-plan.json'
            foreign.write_text('{}')
            reject(scope['check_inputs'], root, out, env)
            foreign.unlink()
    assert 'vendor.tower(' in files['measure.py'] and 'select = vendor.select' in files['measure.py']
    assert 'selected_task_backend(' not in files['measure.py']
    assert 'select_segmented(adapter,' in files['model_probe.py']
    return dict(manifest=release.stock.sha((root/'stock.json').read_bytes()),
                default_entry_points=2, blocked_modules=sorted(scope['BLOCKED']),
                wrong_profile_checks=6, stale_cache_checks=6, device=False)


def replay(previous):
    # Only classify existing evidence. A historical trace is never marked as
    # having run under the new loader, guards, or library verification.
    out = []
    for f in sorted(previous.glob('runs/*/raw/receipt.json')):
        r = json.loads(f.read_bytes())
        if r.get('phase') != 'done' or not r.get('stream', {}).get('full'):
            continue
        text = (f.parent/'stdout.txt').read_bytes()
        checked = audit.inspect_trace(text.decode(errors='replace').splitlines(),
                                      {audit.BUNDLE+n: h for n, h in audit.LIBRARIES.items()})
        rows = checked['batches']
        assert rows == list(range(1, r['task']['calls']['batches'] + 1))
        assert len(checked['triton_prefix_batches']) == r['score_launches']['batches_with_triton']
        assert checked['unverified_batches']
        out.append(dict(receipt=str(f), stdout_sha256=hashlib.sha256(text).hexdigest(),
                        model=r['model'], dtype=r['dtype'], total=len(rows),
                        triton_prefix=len(checked['triton_prefix_batches']),
                        excluded=len(checked['unverified_batches']),
                        excluded_symbols=sorted(checked['unverified'])))
    assert len(out) == 6
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    parser.add_argument('--replay', type=Path)
    args = parser.parse_args()
    result = check(args.release)
    if args.replay:
        result['historical_replay'] = replay(args.replay)
    print(json.dumps(result, indent=2))
