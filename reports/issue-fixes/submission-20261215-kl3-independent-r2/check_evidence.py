"""Check local receipts and gate decisions without running any tests or accessing a device."""
import csv,json,hashlib,zipfile,re,sys
from pathlib import Path as Native
sys.path.insert(0,str(Native.cwd()))
try:
    from scripts.log_archive import LogPath as Path
except ImportError:
    from pathlib import Path
P=Path(__file__).resolve().parent
E=P/'evidence'
def read(p):return json.loads(p.read_bytes())
def table(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def digest(blob):return hashlib.sha256(blob).hexdigest()
def h(path):return digest(path.read_bytes())
def files(d):return {str(p.relative_to(P))for p in (P/d).glob('*.md')}
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    manifests={s[66:]:s[:64]for s in(P/'SHA256SUMS').read_text().splitlines()}
    assert len(manifests)==len((P/'SHA256SUMS').read_text().splitlines())
    for name,val in manifests.items():assert h(P/name)==val,name
    assert set(manifests)=={str(p.relative_to(P)) for p in P.rglob('*')if p.is_file()}-{'SHA256SUMS'}
    g=read(E/'compatibility.json')
    assert len(g['patches'])==80 and len(g['checks'])==110
    for n,v in g['patches'].items():assert h(P/'patches'/n)==v
    for k,r in g['checks'].items():
        assert (P/'series'/(k+'.series')).read_text().splitlines()==['patches/'+p for p in r['series']],k
    paths=set().union(*(files(d) for d in ['prs','review','updates','vendor','issues']))
    entries=table(P/'draft-audit.csv')
    scr=table(P/'screening.csv')
    assert len(entries)==len(paths)==113 and paths=={x['终稿']for x in entries}
    assert len(scr)==len({x['编号']for x in scr})==343
    assert paths=={x[k]for x in scr for k in ['PR 稿','Issue 稿'] if x[k]}
    for r in scr:
        if r['本轮凭据']:assert (P/r['本轮凭据']).is_file()
    for r in entries:assert h(P/r['终稿'])==r['终稿哈希']
    for p in P.rglob('*.md'):
        for name in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if not name.startswith(('https://','http://','#')):assert (p.parent/name.split('#')[0]).exists(),(p,name)
        for name,value in re.findall(r'\]\(\.\./patches/([^)]+)\) SHA-256 .?([0-9a-f]{64})',p.read_text()):
            assert g['patches'][name]==value,(p,name)
    for x in read(P/'submission.json')['rows']:
        for doc in x['texts'].values():
            assert (P/doc['path']).read_text().split('\n\n',1)[1].strip()==doc['body'].strip(),doc['path']
    prs=table(P/'pr-patches.csv');vr=table(E/'pr-verification.csv')
    assert len(vr)==45 and len(prs)==44 and set(v['PR 稿'] for v in vr)=={p for p in paths if p.endswith('-pr.md')}
    pairs=table(E/'pr-pairs.csv');names={v['组'] for v in vr if v['目标']=='FlagTree'}
    assert len(pairs)==1892 and {(q['first'],q['second'])for q in pairs}=={(i,j)for i in names for j in names if i!=j}
    for r in table(E/'new-results.csv'):assert h(P/r['回执路径'])==r['原始 SHA-256'],r['运行']
    for k in ['M159','M198','F18','F19','F32','F33','U08b','U15','U26a','U27b','U28','N25','M58']:
        for n,val in read(E/'remaining'/(k+'.json'))['files'].items():assert h(E/n)==val,(k,n)
    for z in P.rglob('*.zip'):
        with zipfile.ZipFile(z)as f:assert f.testzip()is None,z
    passed=[];hardware=0
    with zipfile.ZipFile(E/'independent-inputs.zip') as ins,zipfile.ZipFile(E/'independent-logs.zip') as logs:
        for name in ins.namelist():assert digest(ins.read(name))==name
        for v in vr:
            k=v['组']
            if k=='F28':
                assert v['目标']=='XDNN'and v['状态']=='厂商提案';continue
            p=P/v['回执'];f=p.parent
            rec=read(p);b=read(f/'success.json')
            r,=[x for x in prs if x['PR 稿']==v['PR 稿']]
            spec=g['checks'][r['核验组合']]
            assert b['base']==g['base']==v['基线']
            assert b['base_tree']==v['基线树']=='4cecdb3fa8956abdc5c6cda50491fd072f4429b7'
            assert b['tree']==v['应用树']==rec['tree']==spec['tree']==r['期望 Git 树']==r['实测树']
            assert b['lib']==v['libtriton.so']==rec['lib']and b['bitcode']==v['libdevice']
            assert b['patches']=={n:g['patches'][n]for n in spec['series']}
            assert ' '.join(b['patches'].values())==v['有序 SHA-256']==r['完整顺序 SHA-256']
            assert digest(logs.read('build/'+rec['native']))==rec['native_sha256']
            accepted=v['状态']=='通过'
            assert accepted==(v['PR 稿'].split('/')[0]in ('prs','updates'))==(rec['status']=='通过')
            if accepted:passed.append(k)
            for trial in f.glob('*/test.json'):
                t=read(trial);name=trial.parent.name
                src=logs.read('tests/'+k+'/'+name+'.log')
                assert digest(src)==t['sha256']
                for q in [t['harness'],*t['inputs'].values()]:assert q in ins.namelist()
                if accepted and name not in rec.get('superseded',[]):
                    assert t['rc']==0 and b['lib'] in t['loaded']
            if accepted and not rec['device'] and not rec['closeout']:assert k in {'M168','M189','F22'} and rec['local']
            for job in rec['device']:
                if 'match_path' in job:continue
                folder=f/'device'/job['job'];a=read(folder/'receipt.json')
                assert h(folder/'receipt.json')==job['receipt_sha256']
                assert a['tree']==b['tree']==a.get('runtime_tree',b['tree'])and a['base']==b['base']
                assert a['lib']==b['lib'] and read(folder/'tree.json')['patch'] in b['patches'].values()
                assert all(read(f/'stage.json')[n[7:]]==val for n,val in a['pins'].items())
                assert all(a[n]==val for n,val in read(folder/'request.json').items())
                assert all(q in ins.namelist()for q in a['inputs'].values())
                assert a['log']==digest(logs.read('device/'+k+'/'+a['job']+'.log'))
                assert a['before']['ok']and a['after']['ok'] and a['before']['sum']==a['after']['sum']==2080
                assert 'reserved 3 6'in job['events'].values() and int(a['card'])==6 and int(a['host'])==3
                if accepted:
                    assert a['program']==h(folder/'payload.txt')
                    if 'launcher'in a:assert h(folder/'launcher.txt')==a['launcher']
                    assert a['rc']==0 and a['tests']and all(t['outcome']=='passed'for t in a['tests'])
                    hardware+=1
    assert hardware==14
    check_closeout(passed,vr,g)
    print('OK',len(manifests),'files,',len(paths),'drafts,',len(scr),'IDs,',len(prs),'official trees,',hardware,'prior matched suites, ready',sorted(passed))
def check_closeout(passed,vr,g):
    import base64,zlib,collections
    a=E/'closeout'; m=read(a/'matches.json'); by=read(a/'by-pr.json');meta=read(E/'verification.json')
    def decode(x):return json.loads(zlib.decompress(base64.b64decode(x)))
    assert sorted(k for values in by.values() for k in values)==sorted(m)
    assert set(passed)==set(meta['ready']) and len(meta['resolved'])+len(meta['pending'])==36
    assert set(meta['resolved'])==set(passed)-set(read(a/'baseline/verification.json')['ready'])
    assert set(meta['pending'])==set(read(a/'baseline/verification.json')['pending'])-set(passed)
    assert len(table(P/'results.csv'))==len(table(E/'new-results.csv'))+262
    for row in table(P/'results.csv')[262:]:assert h(P/row['回执路径'])==row['原始 SHA-256']
    for v in vr:
        k=v['组']
        if k=='F28':continue
        t=read(P/v['回执'])
        assert t['closeout']==[m[name]['match_path']for name in by.get(k,[]) if k!='M128']
        assert v['状态']==t['status'] and t['base']==g['base']
        if k in meta['resolved']:
            if k=='M202':
                assert m['r2-gaps/M202-device']['passed']==2 and m['r2-extra/M202-fp64bytes']['passed']==2
                first=read(P/m['r2-gaps/M202-device']['result_path'])
                second=read(P/m['r2-extra/M202-fp64bytes']['result_path'])
                assert all(q['outcome']==('passed' if 'float32' in q['name'] else 'failed') for q in first['tests'])
                assert all('float64' in q['name']and q['outcome']=='passed' for q in second['tests'])
                assert sorted(x['name'].split('[')[1]for x in second['tests'])==sorted(x['name'].split('[')[1]for x in first['tests']if x['outcome']=='failed')
                assert first['inputs']['test_interpreter_bits.py']==second['inputs']['test_interpreter_bits.py']
            else:
                assert by[k]and all(m[n]['accepted'] for n in by[k] if n!='main/M175-device'),k
            assert all(n in passed for n in t['requires']),k
            assert t['closeout']
    with zipfile.ZipFile(E/'independent-inputs.zip') as inp,zipfile.ZipFile(E/'independent-logs.zip') as logs:
        for name,entry in m.items():
            p=a/name;k=entry['key']
            assert read(p/'match.json')==entry
            j=read(p/'request.json');s=read(p/'stage3.json')
            f=(E/'remaining' if k in ['dep198-M128','row-values'] else E/'pr-verification')/k
            b=read(f/'success.json')
            assert j['base']==b['base']==s['base']==g['base'] and s['tree']==b['tree']==j['tree']==entry['tree']
            assert entry['stage']==h(p/'stage3.json') and h(p/'request.json')==entry['request']
            assert entry['patches']==b['patches'] and all(g['patches'][q]==val for q,val in b['patches'].items())
            assert j['pins']['triton/_C/libtriton.so']==b['lib']==s['remote']['lib']
            assert j['pins']['triton/backends/xpu/xpu3/lib/libdevice-xpu3.bc']==b['bitcode']
            assert h(p/'payload.txt')==j['program']==entry['program'] and h(p/'launcher.txt')==j['launcher']==entry['launcher']
            payload=(p/'payload.txt').read_text()
            pins,data=decode(re.search(r"pins,data=.*?b64decode\('([^']+)'",payload)[1])
            assert pins==j['pins']and j['inputs']==entry['inputs']=={n:digest(v.encode())for n,v in data.items()}
            for n,val in j['inputs'].items():
                assert inp.read(val)==data[n].encode()
                src=entry['sources'][n]
                if src.startswith('repro/'):
                    with zipfile.ZipFile(P/src)as test:assert digest(test.read(n))==val
            assert j['card']==6 and j['host']==3 and read(p/'command.json')['argv'][-1]==s['remote']['pkg']
            if k=='U33':
                assert read(p/'tree.json')['patch']==g['patches']['U33.patch']and len(pins)==16
                assert 'reserved 3 6' in (p/'lease.txt').read_text() and entry['passed']==98
                assert all(read(f/'stage.json')[n[7:]]==v for n,v in pins.items())
                assert read(p/'command.json')['program']==j['program']==read(f/'device/launch/command.json')['current_assembly']
            else:
                assert j['stage']==entry['stage']and j['patches']==b['patches']==s['patches']and pins==s['files'] and len(pins)==155
                assert j['lease']['held']and 6 in j['lease']['recheck'] and 6 in j['lease']['eligible']
            result=P/entry['result_path'];assert h(result)==entry['result_sha256']
            r=read(result);raw=logs.read(entry['raw_log'])
            assert digest(raw)==entry['log']==r['log']
            if not entry['complete']:
                assert not entry['accepted'] and k not in passed
                continue
            assert all(r[n]==v for n,v in j.items())
            report=decode(raw.rsplit(b'REPORT ',1)[1].splitlines()[0])
            assert all(r[n]==v for n,v in report.items())
            assert r['lib']==b['lib'] and 'arch=3, warp_size=1' in r['platform']
            if k!='U33':
                assert r['loaded'].endswith('/'+s['remote']['pkg']+'/triton/_C/libtriton.so') and read(p/'release.json')['closed']
            for part in ('before','after'):assert read(p/('health-'+part+'.json'))==r[part] and r[part]['ok'] and r[part]['sum']==2080
            assert r['started']<=r['before']['time']<=r['after']['time']<=r['ended']
            assert entry['passed']==sum(t['outcome']=='passed'for t in r['tests']) and len(r['tests'])==entry['total']
            assert entry['accepted']==(r['rc']==0 and 0<entry['total']==entry['passed'])
    for k,n in [('198/M198-values',0),('198/row-values-values',12),('next/dep198-M128-values',12),('r2-controls/M128-minus198',3)]:
        assert m[k]['passed']==n and m[k]['total']==12 and m[k]['inputs']==m['198/M198-values']['inputs']
    for path,n in [('remaining/base/cse1',20),('remaining/M128-control/minus198',20),('pr-verification/M198/cse1',78),('remaining/dep198-M128/cse1',78),('remaining/row-values/cse1',78)]:
        values=read(E/path/'extra.json');assert len(values)==78 and sum(q['ok']for q in values)==n
    assert read(E/'remaining/dep198-M128/success.json')['tree']==g['checks']['dep198-M128']['tree']
    q=read(E/'minilm/route2/u12_tiles.json');assert q['summary']=={'pass':4}
    for row in q['rows']:
        sel=row['selected'];call,=[c for c in sel['calls']if 'expand_mul_sum_unsqueeze'in c['kernel']]
        assert not sel['errors']and not sel['native_sums']and call['num_sums']==2 and call['transports']==dict(wrapper=1,tuner=1)
        assert call['config']==dict(XBLOCK=64,R0_BLOCK=64)and row['first_sha']==row['watch_sha'] and row['metrics']['outside']==0
    with zipfile.ZipFile(E/'remaining/routes.zip') as z:
        for n,val in read(E/'remaining/route-files.json').items():assert digest(z.read(n))==val
    print('revision checked',len(m),'device requests, new passes',len(meta['resolved']),'held',meta['pending'])

if __name__=='__main__':main()

