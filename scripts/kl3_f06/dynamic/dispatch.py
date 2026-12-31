"""Versioned retests using the existing SQLite queue and P800 guard, from project root."""
import contextlib
import json
import os
import subprocess
import sys
import time
import traceback
from unittest.mock import patch
sys.path.insert(0, os.getcwd())
from scripts.log_archive import LogPath as Path

HERE = Path(__file__).resolve().parent
BASE = Path.cwd()/'work/2026-12-19/pr32-f06-749/unified'
HOME = BASE/'dynamic'
OLD = BASE/'model-queue'
sys.path.insert(0, str(OLD))
import model_jobs as jobs
import catalog
import run_one as worker
import build_dynamic
from durable import Queue, encode, fingerprint
from catalog import read, sh, now, save, once_json
from run_one import lock

OUT = catalog.RESULT/'diagnosis/dynamic'
RELEASE = HOME/'runner'
POOL = HOME/'plans'
PINS = HOME/'replay-verification.json'
OWNER = 'dynamic'
SERVICE = HOME/'dispatcher.lock'


def cases():
    selected = [v for v in jobs.issues().values()
                if v['issue'] in ('M200', 'M208') or v['id'] == 'm010-float32']
    assert len({v['case'] for v in selected}) == len(selected) == 23
    return selected


@contextlib.contextmanager
def release():
    # This process only. The original service uses the original hashes.
    with patch.object(catalog, 'RELEASE', RELEASE), patch.object(catalog, 'POOL', POOL):
        yield


def ticket(v):
    t = jobs.inventory()[v['case']]
    priority = {'m010-float32': 110, 'm034-float16': 109, 'm042-float16': 108,
                'm003-float16': 107, 'm002-float32': 106}.get(v['id'], 90)
    mode = jobs.mode_for(t['case'])
    with release():
        signature = catalog.identity(t, mode)
    return dict(t=t, purpose='dynamic', mode=mode, signature=signature,
                hosts=jobs.available(t), priority=priority, owner=OWNER,
                detail=dict(issue=v['issue'], release=sh(RELEASE/'runner.json')))


def make_plan(row, host):
    assert row['owner'] == OWNER
    with release():
        plan, root, pool = catalog.job_plan(row, host)
    item, = plan['entries']
    gas = item['job']
    gas['env']['F06_DYNAMO_DYNAMIC'] = 'none'
    assert gas['env']['F06_RETEST_MODE'] == row['mode']
    assert all(gas['files'][n] == h == sh(RELEASE/n) for n, h in read(RELEASE/'runner.json')['files'].items())
    assert all(sh(POOL/'assets'/h) == h for h in gas['files'].values())
    return plan, root, pool


def plan_id(row, host):
    return row['label']+'-h'+str(host)


def verified_plan(row, host):
    result = make_plan(row, host)
    assert fingerprint(result[0]) == read(PINS)['inputs'][plan_id(row, host)]
    return result


def prepare():
    catalog.validate()
    (POOL/'assets').mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    built = build_dynamic.publish(jobs.q.R, RELEASE)
    proof = read(HOME/'cpu.json')
    assert proof['wheel'] == built['wheel'] == jobs.q.wheel and proof['limits'] == [8, 256]
    assert proof['dynamic']['warm'] == 319 and not proof['warnings']
    assert proof['native']['warm'] == 9 and proof['private_trials'] == 12
    for name, sha in proof['files'].items():
        assert sha == sh((HERE if name == 'check_cpu.py' else RELEASE)/name)
    inputs = {}
    for v in cases():
        t = ticket(v)
        row = dict(t, sample=v['case'], label=v['id'], hosts=encode(t['hosts']))
        for h in t['hosts']:
            plan = make_plan(row, h)[0]
            inputs[plan_id(row, h)] = fingerprint(plan)
            _, old = jobs.recipes()[row['sample']]
            new, = plan['entries']
            for k in ('argv','bitcode','lib','tree','timeout','sdk','package_manifest'):
                assert new['job'][k] == old['job'][k]
            assert set(new['job']['files']) - set(old['job']['files']) <= set(built['files'])
            assert new['case'] == old['case']
    once_json(PINS, dict(inputs=inputs, targets=len(cases()), cpu=sh(HOME/'cpu.json'),
                         runner=sh(RELEASE/'runner.json'), parent=sh(OLD/'pinned.json')))
    print('pinned', len(cases()), len(inputs), sh(RELEASE/'runner.json'))


def verify():
    catalog.validate()
    pins = read(PINS)
    src = read(HOME/'source.json')
    assert all(sh(HERE/k) == h for k, h in src['files'].items())
    assert src['plans'] == sh(PINS) and pins['runner'] == sh(RELEASE/'runner.json')
    assert pins['parent'] == sh(OLD/'pinned.json') and pins['cpu'] == sh(HOME/'cpu.json')
    assert all(sh(RELEASE/k) == h for k, h in read(RELEASE/'runner.json')['files'].items())
    assert all(sh(HOME/k) == h for k, h in src['proofs'].items())
    assert read(HOME/'queue-test.json')['version'] == sh(HERE/'dispatch.py')
    assert read(HOME/'queue-test.json')['replayed'] == len(pins['inputs'])
    for name in ('m010-control-01.json', 'trial01.json'):
        test = read(HOME/name)
        assert not test['warnings']
        assert all(sh(RELEASE/k) == sha for k, sha in test['files'].items() if (RELEASE/k).is_file())


def register(db, specs):
    # Keep historical rows and every full-plan reservation. Only replace an
    # unclaimed review for the same input, never claimed, running or delegated.
    ids = {}
    with db.write():
        assert db.halted() is None
        for spec in specs:
            key = db.insert(**spec)
            row = db.job(key)
            assert row['owner'] == OWNER
            ids[row['label']] = key
            pending = db.db.execute("""SELECT id FROM jobs WHERE sample=? AND purpose='repair'
                         AND state='waiting' AND owner='queue'""", (row['sample'],)).fetchall()
            for old in pending:
                change = dict(replaced_by=key, prior=db.job(old['id']))
                db.db.execute("UPDATE jobs SET state='superseded',detail=?,updated=? WHERE id=?",
                              (encode(change), time.time(), old['id']))
                db.event(old['id'], 'superseded', change)
    return ids


def claim(db, host, card, base):
    with db.write():
        if db.halted() is not None:
            return
        if db.db.execute("""SELECT 1 FROM jobs WHERE host=? AND card=? AND
                       state IN ('claimed','running','delegated')""", (host, card)).fetchone():
            return
        rows = db.db.execute("""SELECT * FROM jobs j WHERE owner=? AND state='waiting' AND ready<=?
              AND NOT EXISTS (SELECT 1 FROM jobs r WHERE r.sample=j.sample AND
                  (r.state IN ('claimed','running','delegated') OR (r.purpose='full' AND r.state='waiting')))
              ORDER BY priority DESC,rowid""", (OWNER, time.time()))
        for row in rows:
            if host not in json.loads(row['hosts']):
                continue
            folder = base/('remote32-%d-%d' % (host, time.time_ns()))
            folder.mkdir(parents=True, exist_ok=False)
            info = dict(host=host, card=card, phase='claimed', at=now(), directory=str(folder))
            key = row['id']
            db.db.execute("""UPDATE jobs SET state='delegated',detail=?,host=?,card=?,directory=?,
                attempts=attempts+1,updated=? WHERE id=?""",
                (encode(info), host, card, str(folder), time.time(), key))
            db.event(key, 'delegated', info)
            request = db.job(key)
            once_json(folder/'request.json', request)
            return request


class Delegation:
    """Keep an active external owner visible to the original dispatcher's de-duplication."""
    def __init__(self, db):
        self.db = db

    def halted(self):
        return self.db.halted()

    def job(self, key):
        r = self.db.job(key)
        assert r['owner'] == OWNER
        if r['state'] == 'delegated':
            r['state'] = json.loads(r['detail'])['phase']
        return r

    def update(self, key, old, state, detail, folder=None, delay=0):
        prior = self.job(key)['state']
        assert prior in old and not (prior == 'running' and state == 'waiting')
        if state == 'running':
            state, detail = 'delegated', dict(detail, phase='running')
        self.db.update(key, ['delegated'], state, detail, folder, delay)


def stopped(db):
    with patch.object(worker, 'B', OLD):
        jobs.stop_check(db)
    if (HOME/'pause').exists() or not jobs.q.held(jobs.LOCK):
        raise RuntimeError("Dynamic or original scheduler paused")
    if jobs.parent_status() == 'awaiting_parent_mirror':
        raise RuntimeError('No full-plan reservation mirror')
    for f in (HOME/'runs').glob('remote32-*/latest.json'):
        r = read(f)
        if r.get('stop') or r.get('phase') == 'stopped':
            raise RuntimeError('P800 guard stopped '+str(f))


def work(key):
    db = Queue(catalog.DB)
    view = Delegation(db)
    row = view.job(key)
    jobs.d.L = POOL
    folder = Path(row['directory'])
    try:
        # Reuse the exact lease, native pre/post checks, isolated deployment,
        # recovery, score, archive and release implementation in run_one.py.
        with patch.multiple(worker, B=HOME, job_plan=verified_plan, validate=verify,
                            stop_check=stopped):
            worker.run(view, row)
    except BaseException:
        error = dict(at=now(), id=key, folder=str(folder), error=traceback.format_exc()[-1700:])
        save(folder/('inspection-'+str(time.time_ns())+'.json'), error)
        if (folder/'dispatch.json').exists() or (folder/'lease.json').exists():
            db.halt(error)
        raise


def start_child(*args, log):
    return subprocess.Popen([sys.executable, 'scripts/log_archive.py', 'run', '--log', str(log), '--',
        sys.executable, '-Bu', str(HERE/'dispatch.py'), *args], start_new_session=True,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, close_fds=True)


def spawn(row, children):
    stamp = str(time.time_ns())
    folder = Path(row['directory'])
    log = catalog.RESULT/'logs'/(folder.name+'-dynamic-'+stamp+'.log')
    proc = start_child('work', row['id'], log=log)
    children[row['id']] = proc
    save(folder/('local-'+stamp+'.json'), dict(log=str(log), pid=proc.pid, at=now()))


def loop():
    db = Queue(catalog.DB)
    children = {}
    jobs.d.L = POOL
    with lock(SERVICE):
        verify()
        while True:
            for key, proc in list(children.items()):
                if proc.poll() is None:
                    continue
                del children[key]
                if proc.returncode or db.job(key)['state'] == 'delegated':
                    save(OUT/'inspection.json', dict(id=key, code=proc.returncode, at=now()))
                    return
            rows = [r for r in db.rows() if r['owner'] == OWNER]
            waiting = [r for r in rows if r['state'] == 'waiting']
            active = [r for r in rows if r['state'] == 'delegated']
            for row in active:
                if row['id'] not in children and not jobs.q.held(Path(row['directory'])/'worker.lock'):
                    folder = Path(row['directory'])
                    if db.halted() or (HOME/'pause').exists() or (OLD/'pause').exists():
                        continue
                    if (folder/'lease.json').exists() and not (folder/'dispatch.json').exists():
                        raise RuntimeError('Inspect prior reservation '+str(folder))
                    spawn(row, children)
            scan = []
            paused = (HOME/'pause').exists() or (OLD/'pause').exists() or not jobs.q.held(jobs.LOCK)
            if waiting and not paused and not db.halted() and jobs.parent_status() != 'awaiting_parent_mirror':
                stopped(db)
                scan = jobs.d.scan15()
                for report in scan:
                    if not report.get('error'):
                        for card in report['eligible']:
                            stopped(db)
                            row = claim(db, report['host'], card, HOME/'runs')
                            if row:
                                spawn(row, children)
            counts = {}
            tasks = []
            for row in db.rows():
                if row['owner'] == OWNER:
                    state = row['state']
                    counts[state] = counts.get(state, 0)+1
                    tasks.append({k: row[k] for k in ('label', 'state', 'id', 'directory', 'host', 'card')})
            result = dict(at=now(), counts=counts, paused=paused, halt=db.halted(), tasks=tasks, scan=scan)
            save(OUT/'monitor.json', result)
            print(result['at'], counts, 'paused', paused, 'halt', bool(db.halted()), flush=True)
            if not children and (db.halted() or not (waiting or active)):
                break
            time.sleep(30)


def start():
    verify()
    db = Queue(catalog.DB)
    stopped(db)
    assert not jobs.q.held(SERVICE)
    ids = register(db, [ticket(v) for v in cases()])
    assert len(ids) == 23
    once_json(HOME/'tickets.json', ids)
    log = catalog.RESULT/('dynamic-'+str(time.time_ns())+'.log')
    service = start_child('serve', log=log)
    save(HOME/'service.json', dict(at=now(), pid=service.pid, log=str(log), source=sh(HERE/'dispatch.py')))
    for _ in range(40):
        if jobs.q.held(SERVICE) or service.poll() is not None:
            break
        time.sleep(.5)
    assert jobs.q.held(SERVICE), log
    print('active', service.pid, log, len(ids))


if __name__ == '__main__':
    if sys.argv[1] == 'work':
        work(sys.argv[2])
    else:
        {'prepare': prepare, 'serve': loop, 'start': start}[sys.argv[1]]()
