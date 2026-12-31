"""Device-free checks and historical replay for the F06 KL3 proposal gate."""
import argparse
import ast
import json
import os
import statistics
import sys
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from f06_kl3_tile_cost import LIMITS, tile_cost
from ft_cost_release import HERE, MODULE, _tiles, overlay


@contextmanager
def host(source):
    # Use the actual XPU Config and generator arithmetic, without importing
    # any device libraries. The target is the only mocked generator input.
    path = HERE.parents[2] / 'third_party/xpu/python/triton/runtime/autotuner.py'
    ctx = dict(os=os, driver=NS(active=NS(get_current_target=lambda: NS(arch=3))))
    tree = ast.parse(path.read_text())
    tree.body = [x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == 'Config'
                 or isinstance(x, ast.FunctionDef)]
    exec(compile(tree, str(path), 'exec'), ctx)
    triton = NS(Config=ctx['Config'], language=NS(constexpr=None), jit=lambda **kw: lambda fn: fn)
    runtime = NS(autotuner=NS(**ctx))
    modules = {'triton': triton, 'triton.language': triton.language,
               'triton.runtime': runtime, 'triton.runtime.autotuner': runtime.autotuner}
    with patch.dict(sys.modules, modules), patch.dict(os.environ, XMLIR_MATMUL_FAST_MODE='0', TRITONXPU_HP_MODE='0'):
        exec(compile(source, 'ft_tiles.py', 'exec'), ctx)
        yield ctx


def request(m, n, k, dtype='torch.float16', kind='linear_bias', transposed=True, planes=1):
    x = NS(dtype=dtype, element_size=lambda: 4 if dtype == 'torch.float32' else 2)
    return NS(x=x, b=x, m=m, n=n, k=k, kind=kind, planes=planes, transposed=transposed,
              proposal_kind='linear_bias' if kind == 'linear_gelu' else kind)


def menu(ctx, req, enabled):
    log = {}
    with patch.dict(os.environ, F06_THREE_STAGE=str(int(enabled))):
        result = ctx['request_proposals'](req, log)
    assert ('tile_cost' in log) == enabled
    return [cfg.all_kwargs() for cfg in result], log


def checks(ctx):
    config = ctx['Config']
    # Cross-check the ABI, cache units and target constants against the generator.
    with patch.dict(ctx, _build_2d_configs=lambda arch, *args: arch):
        req = request(256, 256, 512)
        hw = ctx['block_size_candidates'](dict(A=req.x, B=req.b, M=256, N=256, K=512), 'mm', '', '', '', '')
        assert LIMITS == dict(sram_bytes=hw['mem'][0], dcache_elements=hw['dcache'], wcache_elements=hw['wcache'])
    def model(dtype='torch.float16'):
        return tile_cost(3, dtype, 1_000_000, 256, 592*38, 1, 'mm', False, False, False, None)
    f = model()
    assert f.audit['logical_bytes'] > LIMITS['sram_bytes']
    assert not f.exceeds(256, 256, 592, 2)
    assert f.rows[256, 256, 592]['sram_bytes'] == LIMITS['sram_bytes']
    assert f.exceeds(256, 256, 608, 2) and not f.exceeds(256, 256, 608, 1)
    assert f.exceeds(1024, 16, 784, 1) and 'dcache_elements' in f.audit['candidates'][-1]['over']
    assert f.exceeds(16, 2048, 656, 1) and 'wcache_elements' in f.audit['candidates'][-1]['over']
    assert model('torch.bfloat16').exceeds(256, 256, 592, 2)
    with patch.dict(os.environ, XMLIR_MATMUL_FAST_MODE='1', TRITONXPU_HP_MODE='0'):
        assert not model('torch.bfloat16').exceeds(256, 256, 592, 2)
        os.environ['TRITONXPU_HP_MODE'] = '1'
        assert model('torch.bfloat16').exceeds(256, 256, 592, 2)
    assert tile_cost(4, 'torch.float32', 5, 32, 16, 1, 'mm', False, False, False, {}) is None
    b = tile_cost(3, 'torch.float16', 17, 64, 32, 3, 'bmm', False, False, False, None)
    assert not b.exceeds(16, 32, 16, 2)
    assert b.audit['matmul_flops'] == 2*3*17*64*32
    assert b.rows[16, 32, 16]['tile_bytes'] == 2*3*(17*32*2 + 32*64*2 + 17*64)

    # A rejected tile cannot consume one of three slots or shadow a single-buffer variant.
    req = request(129, 256, 608)
    def cfg(m, stages=2):
        return config(dict(BLOCK_SIZE_M=m, BLOCK_SIZE_N=256, BLOCK_SIZE_K=608), num_stages=stages)
    with patch.dict(ctx, block_size_candidates=lambda *args: [cfg(256), cfg(128), cfg(64), cfg(32)]):
        original, _ = menu(ctx, req, False)
        eligible, log = menu(ctx, req, True)
        assert [v['BLOCK_M'] for v in original] == [256, 128, 64]
        assert sorted(v['BLOCK_M'] for v in eligible) == [32, 64, 128]
        assert log['tile_cost']['rejected'] == 1 and original[0] not in eligible
    with patch.dict(ctx, block_size_candidates=lambda *args: [cfg(256), cfg(256, 1)]):
        kept, _ = menu(ctx, req, True)
        assert len(kept) == 1 and kept[0]['num_stages'] == 1
    with patch.dict(ctx, block_size_candidates=lambda *args: [cfg(256)]):
        assert menu(ctx, req, True)[0] == []
        req.extend_menu = lambda tiles: [config(dict(SDK=True)), *tiles]
        assert menu(ctx, req, True)[0] == [config(dict(SDK=True)).all_kwargs()]

    # A supported training shape can skip one trial. Unsupported writeback
    # and extrapolation beyond the calibration range cannot.
    for dtype in ('torch.float16', 'torch.float32'):
        req = request(7248, 512, 2048, dtype, 'linear')
        original, _ = menu(ctx, req, False)
        eligible, log = menu(ctx, req, True)
        assert len(original) == 3 and len(eligible) == 2 and 'early_stop' in log['tile_cost']
        req.fusion_only = True
        assert len(menu(ctx, req, True)[0]) == 3
        req.fusion_only = False
        req.m += 1
        assert len(menu(ctx, req, True)[0]) == 3
    print('PASS KL3 budgets, equality, BF16, BMM, shortlist, fallback, SDK, calibrated early stop')


def replay(ctx, manifest, holdout):
    from calibrate_ft_cost import cases, tile, valid_tiles
    from scripts.log_archive import LogPath
    sums = Counter()
    errors, regrets, initial = [], [], []
    for name, events in cases(LogPath(manifest), holdout):
        stats = Counter()
        for event in events:
            kind, _, dtype, transposed, planes, _, n, k = event['key'][:8]
            req = request(event['m'], n, k, dtype, kind, transposed, planes)
            old, off = menu(ctx, req, False)
            new, on = menu(ctx, req, True)
            measured = [x['config'] for x in event['measurements'] if 'BLOCK_M' in x['config']]
            assert old == measured and off['generated'] == on['generated'] == event['generated']
            cost = on['tile_cost']
            stopped = cost.get('early_stop')
            if stopped:
                assert kind == 'linear' and len(new) == 2 and tile(new[0]) != tile(new[1])
                assert stopped['support'] >= 5 and stopped['ratio'] > stopped['threshold']
            stats.update(events=1, checked=len(cost['candidates']), rejected=cost['rejected'],
                         old=len(old), new=len(new), early_stops=int(bool(stopped)),
                         removed=sum(cfg not in new for cfg in old),
                         replacements=sum(cfg not in old for cfg in new))
            winner = event.get('winner')
            if winner in old:
                stats['tile_winners'] += 1
                stats['lost_winners'] += int(winner not in new)
            times = {tile(cfg): us for cfg, us in valid_tiles(event)}
            predictions = {tuple(x['tile']): x['estimated_us'] for x in cost['candidates'] if 'estimated_us' in x}
            assert not any(list(tile(cfg)) == x['tile'] and x['stages'] == cfg['num_stages']
                           for cfg in new for x in cost['candidates'] if x.get('over'))
            # Never impute latency for a replacement absent from historical timings.
            ranked = list(map(tile, new)) + ([tuple(stopped['tile'])] if stopped else [])
            if (len(new) < 2 or cost['order'] != 'estimated_us' or
                    set(ranked) != set(times) or len(times) != len(old)):
                continue
            if stopped:
                assert times[ranked[-1]] > min(times.values())
            errors.extend(abs(predictions[t] / times[t] - 1) for t in ranked)
            initial.append(times[tile(old[0])] / min(times.values()) - 1)
            regrets.append(times[ranked[0]] / min(times.values()) - 1)
            stats.update(comparable=1, original_first=int(initial[-1] == 0), predicted_first=int(regrets[-1] == 0))
        print(name, dict(stats))
        sums.update(stats)
    assert regrets
    print(json.dumps(dict(sums, median_abs_relative_error=statistics.median(errors),
                          mean_original_regret=statistics.mean(initial), mean_predicted_regret=statistics.mean(regrets))))
    assert not sums['lost_winners']


def package(payload):
    src = {p.name: p.read_text() for p in payload.glob('*.py')}
    original = src.copy()
    out = overlay(src)
    assert src == original and set(out) == set(src) | {MODULE}
    for name, source in out.items():
        compile(source, name, 'exec')
    old, new = src['ft_tiles.py'], out['ft_tiles.py']
    assert old[:old.index('def proposals(')] == new[:new.index('def request_proposals(')]
    assert old[old.index('def launch('):] == new[new.index('def launch('):]
    assert 'ROUND_MM=round_mm' in new and 'if family_grid else m' in new
    print('PASS overlay, original JIT, rounded writeback and family grid', len(out))
    return out


def cpu_sessions(ctx, files):
    """Run the deployed request, cache and seed logic on real CPU tensor metadata."""
    from collections import OrderedDict
    from dataclasses import dataclass
    import time
    import torch

    def select(req, configs, bench, log, owner):
        assert len(configs) == 1 and configs[0].kwargs['BLOCK_M'] == 128
        return configs[0].all_kwargs(), 'checked'

    scope = dict(torch=torch, triton=ctx['triton'], ft_tiles=NS(**ctx), digest=lambda key: key,
                 device_bench=None, dataclass=dataclass, time=time, contextmanager=contextmanager,
                 OrderedDict=OrderedDict, Counter=Counter, select=select)
    for name in ('ft_runtime.py', 'joint_ft.py', 'live_extent.py'):
        tree = ast.parse(files[name])
        tree.body = [x for x in tree.body if isinstance(x, ast.ClassDef)
                     and x.name in ('Product', 'Session', 'JointProduct', 'JointSession', 'HalfWriteback', 'Runtime')]
        exec(compile(tree, name, 'exec'), scope)
    x, w, bias = [torch.empty(shape, dtype=torch.float16) for shape in [(129, 608), (256, 608), (256,)]]
    req = scope['HalfWriteback']('linear_bias', x, w, bias)
    assert req.prepare() is None and req.planes == 1 and req.kind == 'linear_bias' and req.transposed
    owner, live = scope['JointSession']({}), scope['Runtime']({})
    live.state = owner
    tiles = [ctx['Config'](dict(BLOCK_SIZE_M=m, BLOCK_SIZE_N=256, BLOCK_SIZE_K=608)) for m in (256, 128)]
    stale = ctx['Config'](dict(BLOCK_M=256, BLOCK_N=256, BLOCK_K=608)).all_kwargs()
    owner.seeds = {req.key: stale, ('fp16-rounded-writeback-v1', req.key): stale}
    with patch.dict(ctx, block_size_candidates=lambda *args: tiles), patch.dict(os.environ, F06_THREE_STAGE='1'):
        assert owner.product(req.kind, x, w, bias) == 'checked'
        assert owner.events[0]['tile_cost']['rejected'] == 1 and not owner.counts['seed_trials']
        cfg = live.half_config(req)
        assert cfg['BLOCK_M'] == 128 and not live.counts['restored_tiles']
        assert live.half_config(req) == cfg and live.counts['tile_hits'] == 1
        assert live.report['tiles'][0]['tile_cost']['order'] == 'generator'
    assert not torch.cuda.is_initialized()
    print('PASS CPU Product.prepare, JointSession and HalfWriteback stale seeds, live tile reuse')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--payload', type=Path)
    parser.add_argument('--cpu', action='store_true', help='also use CPU torch with the deployed --payload')
    parser.add_argument('--verified', type=Path)
    parser.add_argument('--holdout', type=Path)
    args = parser.parse_args()
    if args.cpu and not args.payload:
        parser.error('--cpu requires --payload')
    files = package(args.payload) if args.payload else {}
    with host(files['ft_tiles.py'] if files else _tiles((HERE / 'ft_tiles.py').read_text())) as context:
        checks(context)
        if args.cpu:
            cpu_sessions(context, files)
        if args.verified:
            replay(context, args.verified, False)
        if args.holdout:
            replay(context, args.holdout, True)
