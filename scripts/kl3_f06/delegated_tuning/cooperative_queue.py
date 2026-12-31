"""Versioned extension of the existing P800 dispatcher. Run from FlagTree root."""
import os
import sys
import subprocess
import time
import json
import sqlite3
import tempfile
from unittest.mock import patch
sys.path.insert(0, os.getcwd())
from scripts.log_archive import LogPath as Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'dynamic'))
import dispatch as parent
import build_cooperative

jobs = parent.jobs
catalog = parent.catalog
read, sh, now = parent.read, parent.sh, parent.now
BASE = parent.HOME
HOME = BASE.parent/'delegated-tuning'
OUT = parent.OUT.parent/'delegated-tuning'
OLD_TICKETS = BASE/'tickets.json'
OWNER = 'flagtree'
Queue = parent.Queue
parent.HOME, parent.OUT, parent.OWNER = HOME, OUT, OWNER
parent.RELEASE, parent.POOL = HOME/'runner', HOME/'plans'
parent.PINS, parent.SERVICE = HOME/'replay-verification.json', HOME/'dispatcher.lock'
TASKS = parent.cases()
PROOFS = ('trial02.json','m010-01.json','numeric01.json','compile02.json')


def ticket(case):
    spec = parent.ticket(case)
    spec['purpose'] = 'flagtree'
    return spec


def register(db, specs):
    """Publish atomically, replacing only unclaimed dynamic tickets."""
    replaced, keys = [], {}
    prior = read(OLD_TICKETS)
    with db.write():
        assert db.halted() is None
        for spec in specs:
            key = db.insert(**spec)
            item = db.job(key)
            label = item['label']
            keys[label] = key
            old = db.job(prior[label])
            assert old['sample']==item['sample'] and old['owner']=='dynamic'
            if old['state']=='waiting' and not old['directory'] and not old['attempts']:
                detail = dict(previous=old, replaced_by=key)
                db.db.execute("UPDATE jobs SET state='replaced',detail=?,updated=? WHERE id=? AND state='waiting'",
                              (parent.encode(detail), time.time(), old['id']))
                db.event(old['id'], 'replaced', detail)
                replaced.append(label)
        assert len(keys)==len(TASKS)==23
    return keys, replaced


def check_tests(manifest):
    test = read(HOME/'trial02.json')
    gemma = read(HOME/'m010-01.json')
    offline = read(HOME/'compile02.json')
    numeric = read(HOME/'numeric01.json')
    assert manifest['wheel']==test['wheel']==jobs.q.wheel and not test['warnings']
    assert test['autotuner']==offline['autotuner']==read(jobs.q.Y/'replica/unified.json')['triton/runtime/autotuner.py']['sha']
    assert offline['compiler']==jobs.inventory()[TASKS[0]['case']]['lib']
    assert test['controls']['fault'] and test['controls']['guard']
    assert test['controls']['wrong']['counters']['vendor_calls']==1
    assert test['integration']['stats']['counters']['hits']==21
    assert test['generated'][0]['winner']=='3'
    assert len(gemma['calls'])==1 and gemma['trace']['rewrites']['linear']==218
    assert gemma['exact']==gemma['sequence'] and len(gemma['exact'])==4
    assert numeric['source']==offline['source']==manifest['files']['ft_tiles.py']
    assert len(numeric['rows'])==39 and all(r['passed'] and r['guards'] for r in numeric['rows'])
    assert len(offline['rows'])==56 and all(r['ok'] for r in offline['rows'])
    for proof in (test,gemma):
        for k,h in proof['files'].items():
            if k in manifest['files']:
                assert h == manifest['files'][k]
    for filename in ('tensor_entry.py','model_search.py','ft_runtime.py','ft_generated.py','ft_tiles.py'):
        assert manifest['files'][filename]==test['files'][filename]


def prepare():
    catalog.validate()
    OUT.mkdir(parents=True,exist_ok=True)
    (parent.POOL/'assets').mkdir(parents=True,exist_ok=True)
    manifest=build_cooperative.publish(jobs.q.R,parent.RELEASE)
    check_tests(manifest)
    digests = {}
    for case in TASKS:
        t = ticket(case)
        r = dict(t, sample=case['case'], label=case['id'], hosts=parent.encode(t['hosts']))
        for h in t['hosts']:
            plan = parent.make_plan(r,h)[0]
            _, prior = jobs.recipes()[case['case']]
            entry, = plan['entries']
            assert all(prior['job'][k]==entry['job'][k] for k in (
                'lib','bitcode','tree','timeout','sdk','package_manifest','argv'))
            assert entry['case']==prior['case']
            assert all(entry['job']['files'][k]==v for k,v in manifest['files'].items())
            digests[parent.plan_id(r,h)] = parent.fingerprint(plan)
    parent.once_json(parent.PINS,dict(inputs=digests,runner=sh(parent.RELEASE/'runner.json'),
                       previous=sh(OLD_TICKETS),evidence={n:sh(HOME/n) for n in PROOFS}))
    with tempfile.TemporaryDirectory(dir=HOME) as temp:
        tmp=Path(temp)
        db=Queue(tmp/'copy.db')
        with sqlite3.connect('file:'+str(catalog.DB)+'?mode=ro',uri=True) as active:
            active.backup(db.db)
        old={r['id']:r for r in db.rows()}
        specs=[ticket(c)for c in TASKS]
        keys, replaced=register(db,specs)
        assert register(db,specs)==(keys,[])
        changes=[r for r in old.values() if r!=db.job(r['id'])]
        assert all(r['state']=='waiting' and r['owner']=='dynamic' for r in changes)
        assert len(changes)==len(replaced)
        for key in keys.values():
            r=db.job(key)
            for h in json.loads(r['hosts']):
                parent.verified_plan(r,h)
        assert len(digests)==69
        r=parent.claim(db,0,7,tmp/'dry')
        assert r and r['owner']==OWNER and not parent.claim(db,0,7,tmp/'dry')
        with patch.object(jobs.q, 'held',return_value=True):
            active=parent.Delegation(db)
            active.update(r['id'],['claimed'],'running',{})
            assert db.job(r['id'])['state']=='delegated'
            assert not parent.claim(db,0,7,tmp/'dry')
            active.update(r['id'],['running'],'review',{})
        db.halt(dict(reason='guard test'))
        assert not parent.claim(db,0,6,tmp/'dry')
        db.db.close()
        proof=dict(program=sh(HERE/'cooperative_queue.py'),dispatch=sh(parent.HERE/'dispatch.py'),
                   plans=sh(parent.PINS),count=len(digests),idempotent=True,halt_test=True,
                   full_unchanged=sum(r['purpose']=='full'for r in old.values()),moved=len(changes))
        parent.once_json(HOME/'queue-test.json',proof)
        print(proof)


def verify():
    catalog.validate()
    src=read(HOME/'source.json')
    pins=read(parent.PINS)
    assert src['pins']==sh(parent.PINS) and src['proof']==sh(HOME/'queue-test.json')
    assert all(sh(HERE/n)==h for n,h in src['files'].items())
    assert all(sh(HOME/n)==h for n,h in pins['evidence'].items())
    assert sh(parent.HERE/'dispatch.py')==read(HOME/'queue-test.json')['dispatch']
    assert pins['runner']==sh(parent.RELEASE/'runner.json') and pins['previous']==sh(OLD_TICKETS)
    runner=read(parent.RELEASE/'runner.json')
    assert all(sh(parent.RELEASE/n)==h for n,h in runner['files'].items())
    check_tests(runner)


def audit_receipt(folder, sample, judge):
    status, info = catalog.record(folder,sample,judge)
    receipt=folder/'raw/flagtree-tuning.json'
    if not receipt.exists():
        info['delegation']='missing'
        return ('review' if status=='passed' else status),info
    ft=read(receipt)
    counts=ft.get('task_counts',{})
    report=dict(sha=sh(receipt),generated=len(ft.get('generated',[])),
                rewritten=ft.get('rewrites',{}),searches=ft.get('counters',{}).get('ft_searches',0),
                task=counts,measured=ft.get('task_submissions'),calibration=ft.get('task_calibration'))
    info['delegation']=report
    if status=='passed':
        batches=read(folder/'raw/f06-batches.json')['batches']
        if (not report['searches'] and not report['generated'] or
            sum(b['inside']for b in batches)!=report['measured'] or
            sum(b.get('tuning',0)for b in batches)!=report['calibration'] or
            any(b['inside']+b.get('tuning',0)>b['triton'] for b in batches)):
            status='review'
            info['reason']='Delegation or non-calibration dispatch proof incomplete'
    return status,info


def child(*args,log):
    return subprocess.Popen([sys.executable,'scripts/log_archive.py','run','--log',str(log),'--',
        sys.executable,'-Bu',str(HERE/'cooperative_queue.py'),*args], start_new_session=True,
        stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,close_fds=True)


def start():
    verify()
    db=Queue(catalog.DB)
    parent.stopped(db)
    assert not jobs.q.held(parent.SERVICE)
    before={r['id']:r['signature']for r in db.rows()if r['purpose']=='full'}
    keys,replaced=register(db,[ticket(v)for v in TASKS])
    assert before=={r['id']:r['signature']for r in db.rows()if r['purpose']=='full'}
    parent.once_json(HOME/'tickets.json',keys)
    log=catalog.RESULT/('flagtree-tuning-'+str(time.time_ns())+'.log')
    proc=child('serve',log=log)
    parent.save(HOME/'service.json',dict(at=now(),pid=proc.pid,log=str(log),
                active_parent=jobs.TAG,replaced=replaced,full=len(before),full_signature=parent.fingerprint(before)))
    for _ in range(40):
        if jobs.q.held(parent.SERVICE) or proc.poll() is not None:
            break
        time.sleep(.5)
    assert jobs.q.held(parent.SERVICE),log
    print(now(),len(keys),'registered',len(replaced),'undispatched replaced',proc.pid)


if __name__=='__main__':
    parent.verify=verify
    parent.start_child=child
    if sys.argv[1]=='work':
        with patch.object(parent.worker,'record',audit_receipt):
            parent.work(sys.argv[2])
    else:
        {'prepare':prepare,'start':start,'serve':parent.loop}[sys.argv[1]]()
