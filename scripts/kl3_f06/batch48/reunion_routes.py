"""Archived masked calls, exact static layouts, live schedules and FX covers in one bank."""
from collections import Counter
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
from copy import deepcopy
from unittest.mock import patch
import types
import time

import torch

from bucket_entry import BucketComparison
from bucket_policy import VENDOR, executed
from ft_runtime import _current
from legacy_routes import LegacyBank, proposals, validate, warm
from length_runner import reject_or_raise
from model_policy import digest
from masked14 import _MaskedSequence, _sequence_shapes
from schedule_competition import key_for


def anchors(space):
    """Protect families by graph topology, independent of the beam or previous winners."""
    f = space.families
    rows, parallel, gelu = (f.get(k, 0) for k in ('row', 'parallel', 'gelu'))
    yield from (rows, parallel, parallel | gelu, space.limit)
    bits = [1 << i for i in range(len(space.regions)) if (1 << i) & rows]
    for part in (bits[:len(bits)//2], bits[len(bits)//2:]):
        if part:
            yield sum(part)
            yield sum(part) | gelu
    for i in range(len(space.regions)):
        if parallel & (1 << i):
            yield parallel ^ (1 << i)


SUMS = 'bucket14-sums'
FP32_SUMS = 'bucket14-accumulate'
REDUCTIONS = (SUMS, FP32_SUMS)
_use_sums = ContextVar('native_masked_sums', default=None)


def widen_means(gm, matched):
    """Offer the fused FP32 accumulator semantics, preserving the public cast.

    The two opaque sums are already proven to share a zero-stride mask.
    Only project a single column for the denominator. Cast that column
    just as the original does, even for non-boolean integral masks.
    """
    from triton.experimental.graph_fusion._model_inductor import _value

    targets = {m['node'] for m in matched}
    graph = gm.graph
    changed = []
    for div in list(graph.nodes):
        if div.name not in targets:
            continue
        num, floor = div.args
        den = floor if floor.target == num.target else floor.args[0]
        dtype = getattr(_value(div), 'dtype', None)
        if (den.target != num.target or dtype not in (torch.float16, torch.bfloat16)
                or any(r.kwargs.get('dtype') is not None for r in (num, den))
                or any(len(n.users) != 1 for n in (num, den, floor))
                or any(getattr(_value(n), 'dtype', None) != dtype for n in (num, den, floor))
                or (floor is not den and any(isinstance(x, torch.fx.Node)
                    for x in (*floor.args[1:], *floor.kwargs.values())))):
            continue
        cast = den.args[0]
        with graph.inserting_before(den):
            raw = cast.args[0]
            narrow = graph.call_function(torch.ops.aten.slice.Tensor, (raw, 2, 0, 1))
            col = graph.node_copy(cast, lambda x: narrow if x is raw else x)
            for k in ('example_value', 'val', 'tensor_meta'):
                col.meta.pop(k, None)
        den.replace_input_with(cast, col)
        for r in (num, den):
            r.kwargs = dict(dtype=torch.float32)
        users = list(div.users)
        with graph.inserting_after(div):
            rounded = graph.call_method('to', (div, dtype))
        rounded.meta = div.meta.copy()
        for n in set((num, den, floor, div)):
            # Changed rank extents and dtypes must be inferred again by AOT.
            for k in ('example_value', 'val', 'tensor_meta'):
                n.meta.pop(k, None)
        for user in users:
            user.replace_input_with(div, rounded)
        changed.append(div.name)
    if changed:
        graph.lint()
        gm.recompile()
    return changed


def sum_variant(gm):
    # Match the original cast before the explicit-rounding pass can wrap
    # it in retain_storage_round. Both versions then run the normal passes.
    from triton.experimental.graph_fusion._p800_model_schedule import preserve_masked_mean_sums
    if not any(n.target in ('sum', torch.sum, torch.ops.aten.sum.dim_IntList) for n in gm.graph.nodes):
        return None, []
    variant = deepcopy(gm)
    matched = preserve_masked_mean_sums(variant)
    return (variant if matched else None), matched


def bucket_graph_key(entry, gm, examples, requested, environment):
    """A hint is local to an already matched, sealed workload. Never store code or tensors."""
    spec = []
    for x in examples:
        if isinstance(x, torch.Tensor) and x.layout == torch.strided:
            layout = (*x.shape, *x.stride(), x.storage_offset())
            if not all(type(n) is int for n in layout):
                return None
            spec.append([str(x.device), str(x.dtype), list(x.shape), list(x.stride()),
                         x.storage_offset(), x.requires_grad])
        elif type(x) in (int, bool, str, type(None)):
            spec.append([type(x).__name__, x])
        else:
            return None
    return digest([entry, environment, gm.code, sorted(requested), spec])


class Masked(BucketComparison):
    def __init__(self, shapes, hints=None, reductions=None):
        super().__init__(shapes)
        self.hints = hints or {}
        self.reductions = reductions
        self.graphs = []
        self.frames = Counter()
        self.variants = {}
        self.sum_frames = Counter()
        self.hooks = {}
        self.count = Counter()

    def winners(self):
        result = {}
        for key, record, menu in self.graphs:
            route = record.get('route')
            if (record.get('state') == 'selected' and record.get('validated_against')
                    and route in menu):
                # A shared frame with conflicting winners must be searched again.
                if result.setdefault(key, route) != route:
                    result[key] = None
        return {k:v for k,v in result.items() if v}

    def selector(self, entry, select):
        def choose(gm, examples, requested, tolerance, environment, audit, on_device, prepare,
                   *, protect_rounding=False):
            # Only narrow a default FP32 menu *inside* the original protected
            # selector. Passing candidate_names to inductor_backend instead
            # changes its explicit-rounding semantics. Native-only selection
            # also skips the graph oracle, so is never used for this shortcut.
            key = None
            if on_device and protect_rounding and not prepare:
                key = bucket_graph_key(entry, gm, examples, requested, environment)
            hint = self.hints.get(key) if key else None
            narrowed = hint in ('inductor_p800_tuned', 'inductor_p800_subgraph_layout') and hint in requested
            before = len(audit)
            fn = select(gm, examples, {hint} if narrowed else requested, tolerance,
                        environment, audit, on_device, prepare, protect_rounding=protect_rounding)
            if key and len(audit) == before + 1:
                record = audit[-1]
                record.update(bucket_key=key, reused_menu=narrowed)
                menu = {'inductor_p800_tuned', 'inductor_p800_subgraph_layout'}
                self.graphs.append((key, record, menu.intersection(record.get('compiled_candidates', ()))))
            return fn
        return choose

    def storage_selector(self, engine, entry, variant, gm, examples, fn):
        """Keep mixed-precision lowering intact. Reuse only the guarded calibration decision."""
        if (type(fn) is not engine._SelectGraph or not fn.record.get('p800_inputs')
                or fn.selected is not None or fn.retry or fn.propose or fn.retain_valid or fn.cache_path
                or fn.prepare_comparison or fn.preferred_valid or fn.record.get('calibration_mutable_attributes')
                or getattr(fn.reference, '_f06_storage_reference', None) is None):
            return fn
        # A route may be deferred, absent on this build, or require its own guard.
        # Leave such graphs on the original selector, including its calibration.
        menu = set(fn.candidates).intersection(fn.record.get('candidate_regions', {}))
        key = bucket_graph_key(entry, gm, examples, menu,
                               ['storage', variant, fn.record.get('environment_key')])
        if not key:
            return fn
        hint = self.hints.get(key)
        fn.record.update(bucket_key=key, reused_menu=hint in menu)
        self.graphs.append((key, fn.record, menu))
        if hint not in menu:
            return fn
        # The same F06 validator recomputes the FP32 oracle, dtype and storage
        # checks. A rejection aborts warm qualification and starts a cold search.
        return engine._SelectGraph({hint:fn.candidates[hint]}, fn.reference, fn.tolerance,
                                   fn.record, preferred_valid=hint)

    def compile(self, entry, model, *, dynamic=False, masked_sequence_buckets=None, **options):
        from triton.experimental.graph_fusion import _model_inductor as engine
        from triton.experimental.graph_fusion._model import compile_model

        if dynamic != (masked_sequence_buckets is not None):
            raise ValueError('Incomplete sequence declaration')
        original = engine.inductor_backend

        def factory(**kwargs):
            lower = original(**kwargs)
            def instrument(gm, examples, **kw):
                self.count[entry, 'builds'] += 1
                ident = self.count[entry, 'builds']
                info = self.variants.setdefault(entry, {})[ident] = {}
                alt, candidate = {}, None
                try:
                    candidate, info['matches'] = sum_variant(gm)
                except Exception as exc:
                    reject_or_raise(exc)
                    info['rejected'] = str(exc)[-800:]
                with patch.object(engine, '_select_p800_graph', self.selector(entry, engine._select_p800_graph)):
                    fn = lower(gm, examples, **kw)
                fn = self.storage_selector(engine, entry, 'bucket14', gm, examples, fn)
                if candidate is not None:
                    for name in REDUCTIONS:
                        if self.reductions is not None and name not in self.reductions.get(entry, ()):
                            continue
                        detail = info[name] = {}
                        try:
                            graph = deepcopy(candidate)
                            if name == FP32_SUMS:
                                detail['widened'] = widen_means(graph, info['matches'])
                                if not detail['widened']:
                                    continue
                            audit = detail['graphs'] = []
                            other = original(**dict(kwargs, audit=audit))(graph, examples, **kw)
                            other = self.storage_selector(engine, entry, name, graph, examples, other)
                            if bool(getattr(other, '_boxed_call', False)) != bool(getattr(fn, '_boxed_call', False)):
                                raise ValueError('Incompatible call ABI')
                            alt[name] = other
                            detail['built'] = True
                        except Exception as exc:
                            reject_or_raise(exc)
                            detail['rejected'] = str(exc)[-800:]
                def call(*args, **named):
                    self.count[entry, 'calls'] += 1
                    self.frames[entry, ident] += 1
                    version = alt.get(_use_sums.get())
                    if version is not None:
                        self.sum_frames[entry, ident] += 1
                        return version(*args, **named)
                    return fn(*args, **named)
                if getattr(fn, '_boxed_call', False):
                    call._boxed_call = True
                return call
            return instrument

        # Give each static capture its own guarded frame within the existing
        # Dynamo limit, as in the archived resource capture.
        class Frame(torch.nn.Module):
            def __init__(self, obj):
                super().__init__()
                self.obj = obj

            def forward(self, *a, **kw):
                return self.obj(*a, **kw)
        f = Frame.forward
        Frame.forward = types.FunctionType(f.__code__.replace(), f.__globals__, f.__name__)
        with patch.object(engine, 'inductor_backend', factory):
            compiled = compile_model(Frame(model).eval(), dynamic=False, **options)
        if dynamic:
            compiled = _MaskedSequence(model, compiled, _sequence_shapes(masked_sequence_buckets)).eval()
        return compiled

    def apply(self, bank, entry, method, event, *args, **kwargs):
        if entry not in self.hooks:
            self.hooks[entry] = self._bind(bank.adapter, entry)
        expected, fn = self.hooks[entry]
        if expected != method:
            raise ValueError('Incompatible tensor boundary')
        prior = len(self.observations)
        previous = self.frames.copy()
        calls = self.count[entry, 'calls']
        builds = self.count[entry, 'builds']
        before = bank.prof.pr32_count()
        route = event['route']
        previous_sums = self.sum_frames.copy()
        token = _use_sums.set(route)
        try:
            result = fn(*args, **kwargs)
        finally:
            _use_sums.reset(token)
        ran = self.count[entry, 'calls'] - calls
        if (len(self.observations) != prior + 1 or not ran
                or self.observations[-1]['mode'] == 'bypass'
                or self.observations[-1]['shape'] != event['shape']):
            raise ValueError('Masked call did not execute the requested graph')
        frames = sorted((i,n-previous[e,i]) for (e,i),n in self.frames.items()
                        if e==entry and n>previous[e,i])
        used = sorted(i for (e,i),n in self.sum_frames.items() if e == entry and n > previous_sums[e,i])
        if bool(used) != (route in REDUCTIONS):
            raise ValueError('Requested masked sum schedule did not run')
        event.update(bucket=self.observations[-1]['bucket'], applied=route, sum_frames=used,
                     graph_count=len(frames), subgraphs=frames)
        event['inside'] += bank.prof.pr32_count() - before
        event['builds'] += self.count[entry, 'builds'] - builds
        event['calls'] += ran
        return result


class Bank(LegacyBank):
    recording = False

    def bucket(self, entry, method, event, *args, **kwargs):
        return self.masked.apply(self, entry, method, event, *args, **kwargs)

    def run(self, *args, **kwargs):
        # Catch cold work even while the native launch counter is off.
        session = _current.get()
        cold = session.counts['calibration_windows']
        out, event = super().run(*args, **kwargs)
        event['tuning'] += session.counts['calibration_windows'] - cold
        return out, event

    @contextmanager
    def evidence(self):
        if self.recording:
            raise ValueError('Nested replay')
        self.recording = True
        try:
            yield
        finally:
            self.recording = False


def probe_symbolic(run, entry, values, route, stats):
    """After a successful fullgraph call, probe the original guards before tracing.

    The schedule backend permits exactly one graph. A second trace would
    unconditionally fail there. Keep trying the existing graph on every
    input, since a rejected input says nothing about the next one's guards.
    This context is confined to qualification, never timed inference.
    """
    import torch
    first = not stats['qualified_calls']
    start = time.monotonic()
    try:
        with (nullcontext() if first else torch.compiler.set_stance('fail_on_recompile')):
            result = run(entry, values, route)
    except Exception as exc:
        if not first and isinstance(exc, RuntimeError) and str(exc).startswith(
                "Detected recompile when torch.compile stance is 'fail_on_recompile'."):
            stats['guard_misses'] += 1
            raise ValueError('Existing symbolic graph rejected the input guards') from exc
        raise
    else:
        stats['qualified_calls'] += 1
        return result
    finally:
        stats['probe_s'] += time.monotonic() - start


def scheduling(task, check, saved=None):
    bank = task.bank
    probes = bank.report['symbolic_probes'] = {}
    run = bank.run
    def qualify(*args, **kwargs):
        if len(args) == 3 and not kwargs and isinstance(args[2], str) and args[2].startswith('symbolic/'):
            entry, values, route = args
            stats = probes.setdefault(entry+'|'+route, dict(qualified_calls=0, guard_misses=0, probe_s=0.))
            return probe_symbolic(run, entry, values, route, stats)
        return run(*args, **kwargs)
    with patch.object(bank, 'run', qualify):
        offers = proposals(task, check, saved=saved)
    for key, report in bank.report['fixed'].items():
        for route in report.get('qualified', []):
            offers.setdefault(route.partition('@')[0], {})[key] = route
    offers['bucket14'] = {}
    offers.update({key: {} for key in REDUCTIONS})
    records = bank.report['bucket14'] = {}
    started = time.monotonic()
    shapes = {e: [t['shape'] for t in task.trace if t['entry'] == e] for e in task.counts}
    reductions = None
    if saved:
        reductions = {e: {route for key, route in saved.items() if key.startswith(e+'/')
                          and route in REDUCTIONS} for e in shapes}
    bank.masked = Masked(shapes, getattr(bank, 'bucket_hints', None) if saved else None, reductions)
    for entry, shape, (_, values) in task.warm_inputs:
        key = key_for(entry, shape, bank.hot)
        if saved and saved[key] not in ('bucket14', *REDUCTIONS):
            continue
        record = records[key] = {}
        task.phase('masked preflight ' + key)
        try:
            native, _ = bank.run(entry, values)
            ref = getattr(task.data['native_fp32_adapter'], entry)(values)
            for route in ([saved[key]] if saved else ['bucket14', *REDUCTIONS]):
                if route in REDUCTIONS and not saved:
                    ids = record.get('event', {}).get('subgraphs', ())
                    if ids and not any(bank.masked.variants[entry][i].get(route, {}).get('built') for i, _ in ids):
                        continue
                detail = record if route == 'bucket14' else record.setdefault(route, {})
                try:
                    out, ev = bank.run(entry, values, route)
                    detail.update(event=ev, comparison=validate(bank,out,ref,native,ev,route,shape))
                    _, again = bank.run(entry, values, route)
                    warm(again, route)
                    if again['bucket'] != ev['bucket'] or again['sum_frames'] != ev['sum_frames']:
                        raise ValueError('Unstable mask bucket or reduction boundary')
                    offers[route][key] = route
                except Exception as exc:
                    reject_or_raise(exc)
                    detail['rejected'] = str(exc)[-800:]
                    if saved:
                        raise
        except Exception as exc:
            reject_or_raise(exc)
            record['rejected'] = str(exc)[-800:]
            if saved:
                raise ValueError('Cached masked recipe no longer qualifies') from exc
        check()
    bank.report['bucket14_s'] = time.monotonic() - started
    task.write('bucket14-audit.json', dict(plans=bank.masked.entries, graphs=bank.masked.audit,
                                            graph_winners=bank.masked.winners(),
                                            alternatives=bank.masked.variants, samples=records))
    return {k:v for k,v in offers.items() if v}
