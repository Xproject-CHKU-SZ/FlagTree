"""Assemble a standalone, hash-checked F06 selector from the 14 December run."""
import ast
import base64
import copy
import hashlib
import json
import os
import sys
import tempfile
from scripts.log_archive import LogPath as Path
import stock_release as stock

HERE = Path(__file__).resolve().parent
BASE = Path('work/2026-12-14/f06-retest-749')
HARNESS = Path('work/2026-12-19/pr32-f06-749/unified/followup15/trial1')
RUNNERS = 'a3e4385b71c57de24d34aececcb3967de7952126a7d90e5d13c9d27969bee020'
FEATURES = '67d9ea6e8dcf0e54489ca1c9e2f89c7ae1ce350046e8f9bc02da375b234ffcef'
PROFILE = 'segmented14-n16n14'
VERSION = stock.VERSION
WHEEL = stock.PINS['wheel']
LIB = '5dc0915cf652e0d16f6886b99cc888ae08aa1660e2927a2de157e6e9fe299432'


def splice(text, first, after, body):
    if text.count(first) != 1 or text.count(after) != 1:
        raise ValueError('Ambiguous harness entry '+first)
    begin = text.index(first)
    return text[:begin] + body + text[text.index(after, begin):]


def definitions(src, *names):
    """Reuse only pure input/score helpers. Import no competing search backends."""
    found = {n.name: ast.get_source_segment(src, n) for n in ast.parse(src).body
             if isinstance(n, ast.FunctionDef) and n.name in names}
    return '\n\n'.join(found[name] for name in names)+'\n'


def sources(base=BASE):
    if str(HERE.parent/'length_search') not in sys.path:
        sys.path.insert(0, str(HERE.parent/'length_search'))
    import build_length
    base = Path(base)
    pins = json.loads(stock.checked(base/'runner-files.json', RUNNERS))
    raw = stock.checked(base/f'f06_p800-{VERSION}-py3-none-any.whl', WHEEL)
    files = {k: stock.checked(base/k, v).decode() for k, v in pins.items()}
    files['scoring_features.py'] = stock.checked(base/'scoring_features.py', FEATURES).decode()
    # A payload is a flat mapping of UTF-8 sources. Ship the actual wheel,
    # including its dist-info, without trusting the pre-installed v26 site.
    files['wheel14.py'] = ('VERSION = '+repr(VERSION)+'\nSHA256 = '+repr(WHEEL)
                           +'\nARCHIVE = '+repr(base64.b64encode(raw))+'\n')
    files['segmented14.py'] = (HERE/'segmented14.py').read_text()
    harness = build_length.build(HARNESS)
    files['score14.py'] = (
        'from decimal import Decimal\nimport hashlib, json, math\nfrom pathlib import Path\n'
        + definitions(harness['model_policy.py'], 'digest', 'official_score')
        + definitions(harness['model_search.py'], 'batch_plan')
        + 'def fingerprint(entry, values):\n'
        + '    if entry == "encode_images":\n        import numpy as np\n        from PIL import Image\n'
        + definitions(harness['length_runner.py'], 'fingerprint').split('\n',1)[1])
    src = harness['assess.py']
    src = splice(src, " import torch,triton,f06", " from triton._C import libtriton", """ from segmented14 import activate, observe, run, prepare_probe, check_providers
 rec.update(transport_wheel=info['wheel'],profile='segmented14-n16n14')
 info = activate(out,info,job)
 import torch,triton,f06
""")
    src = splice(src, " def check():", "  mod=sys.modules.get('flag_gems')", """ def check():
  check_providers()
""")
    src = splice(src, ' with torch.no_grad():exec(', " if data.get('_stack_stop'):", """ with torch.no_grad(), observe(write):
  exec(prepare_probe(probe),data)
""")
    src = splice(src, ' import model_search\n', ' prof=ctypes.CDLL(None)', '')
    src = splice(src, ' from length_runner import run\n', " check()\n phase('done')", """ with torch.no_grad():
  run(m,data,prof,out,config,rec,write,phase,check)
""")
    files['assess.py'] = src
    for name, code in files.items():
        compile(code, name, 'exec')
    return files


def manifest(files):
    return dict(profile=PROFILE, wheel=WHEEL, version=VERSION, runners=RUNNERS, lib=LIB,
                mode='inductor', fullgraph=False, dynamic=False,
                files={n: hashlib.sha256(s.encode()).hexdigest() for n, s in sorted(files.items())})


def task_fields(parent_fields, release):
    """Wrap a 749 input factory *before* the controller seals a new job.

    Keep the per-host transport, launcher, hardware gates and model identity.
    The mounted transport wheel is never the import location for this profile.
    """
    files = sources()
    verify(release, files)
    additions = {k:v.encode() for k,v in files.items()}

    def fields(key, machine):
        old, blobs, transport = parent_fields(key, machine)
        model = json.loads(blobs['model.json'])
        if (model['machine'] != machine or model['lib'] != LIB or old['lib'] != LIB
                or old['tree'] != model['integration'] or old['argv'][1:] != ['-Bu','assess.py']
                or json.loads(blobs['wheel.json']) != transport):
            raise ValueError('Mismatched task template')
        job = copy.deepcopy(old)
        job['env'].update(F06_MODEL_EXECUTION='inductor', F06_DYNAMO_DYNAMIC='false',
                          F06_ACCEPTANCE_POLICY='a100_task_score', F06_SEARCH_PRUNING='calibrated',
                          FLAGTREE_P800_ENGINE_SCHEDULE='auto', FLAGTREE_P800_TILE_FUSION='auto')
        # Remove obsolete search modules from the new payload. Retain all model,
        # profiler, pinning, driver and health inputs. Recompute file hashes below.
        removed = {'attention_mask','bucket_entry','bucket_policy','ft_generated','ft_runtime',
                   'input_leaves','precision_gate','rope_alias','task_compat','vendor_sdpa',
                   'ft_tiles','gated_regions','joint_cuts','joint_ft','joint_graph','joint_runner',
                   'joint_searcher','legacy_routes','legacy_runner','length_runner','live_extent',
                   'lt_plan','lt_resources','masked14','metadata_shapes','model_policy','model_search',
                   'reduction_boundary','residual_rows','reunion','reunion_routes','reunion_timing',
                   'row_fusion','row_kernel','schedule_competition','shape_binding','shape_routes',
                   'source_plans','tensor_entry','vendor_projections','weighted_rms','whole_controls'}
        payload = {n:b for n,b in blobs.items() if n.removesuffix('.py') not in removed}
        payload.update(additions)
        if hashlib.sha256(payload['published_replay.py']).hexdigest() != stock.PUBLISHED:
            raise ValueError('Unexpected sparse feature adapter')
        job['files'] = {k:hashlib.sha256(v).hexdigest() for k,v in payload.items()}
        return job, payload, transport
    return fields


def verify(folder, files=None):
    folder = Path(folder)
    expected = manifest(sources() if files is None else files)
    if json.loads((folder/'release14.json').read_bytes()) != expected:
        raise ValueError('Wrong release manifest')
    if {f.name for f in folder.iterdir()} != set(expected['files']) | {'release14.json'}:
        raise ValueError('Unexpected payload entries')
    for name, h in expected['files'].items():
        if (folder/name).is_symlink():
            raise ValueError('Unexpected payload link')
        stock.checked(folder/name, h)
    return expected


def publish(folder):
    folder = Path(folder)
    files = sources()
    if folder.exists():
        return verify(folder, files)
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp)/'release'
        stage.mkdir()
        for name, data in files.items():
            (stage/name).write_bytes(data.encode())
        (stage/'release14.json').write_text(json.dumps(manifest(files),indent=2,sort_keys=True)+'\n')
        verify(stage, files)
        os.rename(stage, folder)
    return verify(folder, files)
