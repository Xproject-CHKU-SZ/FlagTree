"""Rank executable bindings. Cache only recipes verified by complete x-bench runs."""
from decimal import Decimal
from pathlib import Path
import hashlib
import json
import math
import os
import tempfile


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def local_passed(proof):
    """Local diagnostic only. It does not determine the x-bench score."""
    rows = proof.get('complete_outputs') or []
    return (proof.get('contract_passed') is True and proof.get('numerical_passed') is True
            and proof.get('prestore_verified') is True and bool(rows)
            and all(row.get('passed') is True
                    and row.get('elements_outside_uncast_tolerance', 0) == 0
                    and row.get('nonfinite_mismatches', 0) == 0 for row in rows))


def eligible(proof):
    """Executable public contract. Task accuracy is unknown until scoring."""
    return proof.get('contract_passed') is True


def official_score(score, baseline):
    """Same-batch x-bench. Require an absolute relative difference strictly below 5%."""
    if (type(baseline) not in (float, int) or not math.isfinite(baseline) or baseline <= 0):
        return dict(status='incomparable', passed=None)
    if type(score) not in (float, int) or not math.isfinite(score):
        return dict(status='pending', passed=None)
    s, b = Decimal(str(score)), Decimal(str(baseline))
    threshold = Decimal('.95') * b
    return dict(status='scored', passed=abs(s-b) < Decimal('.05') * b, score=score, baseline=baseline,
                score_floor=float(threshold), relative_loss=float((b-s)/b))


def acceptable_task(result):
    """A reusable F06 policy needs independent score and execution evidence."""
    if not result or not all(result.get(k) is True for k in (
            'completed', 'matched', 'public', 'bound', 'batches_complete', 'no_errors')):
        return False
    count = result.get('calls')
    if type(count) is not int or count <= 0 or result.get('covered') != count:
        return False
    return official_score(result.get('score'), result.get('baseline'))['passed'] is True


def sealed(folder, *, require_binary=True):
    """Only reuse a completed, released job, after the independent P800 guard."""
    def read(name):
        return json.loads((folder / (name + '.json')).read_bytes())

    try:
        seal = read('sealed')
        done = read('completion')
        lease = read('lease')
        closed = read('release')
        if ((folder / 'health-stop.json').exists() or seal.get('failure') or seal.get('deferred')
                or seal.get('name') != folder.name or seal['rc'] != 0 or not seal.get('archive')
                or done['rc'] != 0 or done.get('fatal') or done['binary_count'] < int(require_binary)
                or not closed['closed'] or closed['card'] != lease['card'] or closed['host'] != lease['host']):
            return False
        for name in ('native-health', 'native-health-after'):
            row = read(name)
            if row['rc'] != 0 or row['health-progress.json']['state'] != 'passed':
                return False
        for name in ('before', 'pre-run', 'post-run', 'after'):
            row = read(name)
            if (not row['lease'] or row['native'] or row['physical_card'] != lease['card']
                    or not row['checks'] or not all(row['checks'].values())):
                return False
        return True
    except (OSError, TypeError, KeyError, ValueError, AttributeError):
        return False


class PolicyCache:
    """One policy per complete workload identity. Never use a batch-local FX cache as evidence."""
    def __init__(self, root, identity, plans):
        self.root = Path(root)
        self.names = tuple(v['id'] if isinstance(v, dict) else v for v in plans)
        self.key = digest(dict(version=2, criterion='x-bench-gte-95pct', workload=identity, plans=plans))
        self.file = self.root / 'validated-models' / (self.key + '.json')
        self.status = 'miss'
        self.source = None

    def lookup(self):
        self.source = None
        try:
            data = json.loads(self.file.read_bytes())
            origin = data['origin']
            if (not isinstance(origin, str) or not origin or Path(origin).name != origin or origin in ('.', '..')
                    or data['key'] != self.key or data['route'] not in self.names
                    or not acceptable_task(data['task'])):
                self.status = 'invalid'
                return None
            stamp = self.file.with_suffix('.' + digest(data) + '.revoked')
            if stamp.exists():
                self.status = 'revoked'
                return None
            folder = self.root / origin
            if not sealed(folder):
                self.status = 'unsealed'
                return None
            # The decision must be present in the original job's final receipt.
            meta = json.loads((folder / 'execution.json').read_bytes())
            if meta['phase'] != 'done' or meta['policy'] != data['route'] or meta['model_policy'] != data:
                self.status = 'receipt_mismatch'
                return None
            evaluation = json.loads((folder / 'eval.json').read_bytes())
            if (evaluation.get('status') != 'Success' or evaluation.get('main_score') != data['task']['score']
                    or meta['a100'] != data['task']['baseline'] or meta['xbench']['passed'] is not True
                    or meta['task_calls'] != data['task']['calls'] or meta['covered_batches'] != meta['task_calls']
                    or not meta['task_triton_launches']):
                self.status = 'receipt_mismatch'
                return None
            self.status = 'revalidate'
            self.source = stamp
            return data['route']
        except FileNotFoundError:
            return None
        except (OSError, TypeError, KeyError, ValueError, AttributeError):
            self.status = 'invalid'
            return None

    def invalidate(self):
        # Revoke this exact receipt. A concurrent successful run can publish
        # a fresh decision without deleting or changing either original job.
        if self.source is not None:
            self.source.touch(exist_ok=True)
            self.status = 'revoked'

    def save(self, decision):
        if (decision['key'] != self.key or decision['route'] not in self.names
                or not acceptable_task(decision['task'])):
            raise ValueError('Unqualified model policy')
        tmp = None
        try:
            self.file.parent.mkdir(exist_ok=True, parents=True)
            with tempfile.NamedTemporaryFile(mode='w', dir=self.file.parent, delete=False) as f:
                tmp = Path(f.name)
                json.dump(decision, f, allow_nan=False)
            os.replace(tmp, self.file)
            self.status = 'awaiting_post_run_guard'
        except OSError:
            self.status = 'write_unavailable'
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)


class NoQualifiedPlan(RuntimeError):
    pass


def reject_or_raise(exc):
    """Propagate device faults across the entire search, including wrapped errors."""
    from triton.experimental.graph_fusion._resource_benchmark import raise_if_device_fault
    from torch._dynamo.exc import BackendCompilerFailed, Unsupported
    current = exc
    seen = set()
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        raise_if_device_fault(current)
        text = str(current).lower()
        if ('noc' in text and ('timeout' in text or 'time out' in text)) or any(word in text for word in ('device lost',
                                         'device is lost', 'device unavailable', 'device-side assert',
                                         'illegal memory access', 'kernel timeout', 'out of memory',
                                         'device fault', 'xpuerr_', 'klrm', 'no such device')):
            raise exc
        current = current.__cause__ or current.__context__
    # Only after walking the cause chain for device errors. This is
    # a candidate's subgraph oracle, not failure of a selected task.
    if type(exc) is RuntimeError and str(exc).startswith('No whole-graph candidate passed FP32 validation:'):
        return
    if not isinstance(exc, (ValueError, AssertionError, BackendCompilerFailed, Unsupported)):
        raise exc


def search(factories, inputs, measure, audit, cached=None, prior_order=None):
    """Search real bindings. A cache hit must pass the same validation on this run.

    Each factory returns a trial with validate(inputs) and call(inputs).
    Validation is outside the timer. The trial retains exactly the binding
    which will be used by the task. A bad cached route falls through to search.
    """
    from triton.experimental.graph_fusion._whole_model_selection import ModelRoute, select_whole_model

    attempts = audit['attempts'] = {}
    prepared = {}
    audit.update(state='checking', cache_hit=False)
    audit.pop('route', None)
    if not factories:
        audit.update(state='no_valid_route')
        raise NoQualifiedPlan('No candidate matches the execution contract')

    def check(name, trial):
        report = trial.validate(inputs)
        attempts[name].setdefault('checks', []).append(report)
        if not report or 'forward' not in report or not all(eligible(p) for p in report.values()):
            raise ValueError('Invalid public output contract')
        return trial

    def prepare(name):
        entry = attempts[name] = {}
        try:
            trial = check(name, factories[name]())
        except Exception as exc:
            reject_or_raise(exc)
            entry.update(state='rejected', reason=str(exc)[:600])
            return None
        entry.update(state='eligible')
        return trial

    if prior_order is not None:
        # After a failed x-bench score try the next measured binding. Do not
        # rerun the race or promote a plan that failed initial preparation.
        for name in prior_order:
            if name in factories:
                trial = prepare(name)
                if trial is not None:
                    audit.update(state='selected', route=name, order=prior_order, reused_ranking=True)
                    return trial
        audit.update(state='no_valid_route')
        raise NoQualifiedPlan('No measured route left after full task verification')
    if cached in factories:
        hit = prepare(cached)
        if hit is not None:
            audit.update(state='selected', route=cached, cache_hit=True)
            return hit
        audit['cache_rejected'] = cached
    for name in factories:
        if name not in attempts:
            trial = prepare(name)
            if trial is not None:
                prepared[name] = trial
    if not prepared:
        audit.update(state='no_valid_route')
        raise NoQualifiedPlan('Every candidate failed full model precision or binding checks')

    # Use the F06 alternating-order timer. These are provisional rankings
    # until a candidate completes the real x-bench task.
    def verify(name, output, args, kwargs):
        row = prepared[name].verify(output)
        attempts[name]['repeat'] = row
        if not eligible(row):
            raise ValueError('Repeated public check failed')

    ranking = audit['timing'] = {}
    try:
        select_whole_model(
            {name: ModelRoute(trial.call) for name, trial in prepared.items()},
            validation_inputs=[((inputs,), {})], validate=verify, measure=measure,
            record=ranking, minimum_gain=0.0)
    except RuntimeError as exc:
        if ranking.get('state') != 'no_valid_route':
            raise
        audit.update(state='no_valid_route')
        raise NoQualifiedPlan('Every prepared candidate failed repeat validation') from exc
    order = sorted(ranking['mean_seconds'], key=ranking['mean_seconds'].get)
    audit['order'] = order
    for name in order:
        try:
            winner = check(name, prepared[name])
        except Exception as exc:
            reject_or_raise(exc)
            attempts[name].update(state='rejected_after_timing', reason=str(exc)[:600])
            continue
        audit.update(state='selected', route=name)
        return winner
    audit.update(state='no_valid_route')
    raise NoQualifiedPlan('No candidate retained its output contract after timing')
