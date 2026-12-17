from loc17 import *
import variants as gen
P=A/'source/patches'
gen.P=P;gen.T=A
def generate():
    old=rd(T/'plan.json')
    b=(T/'source/patches/M124.patch').read_text()
    assert sha(b.encode())==old['patches']['M124.patch']
    loc=b[:b.index('index ')]+b[b.index('--- a/'):b.index('@@ -1801')]
    c=loc+b[b.index('@@ -2946'):b.index('diff --git a/third_party/xpu/python/test/')]
    assert c.count('\n- ')==1
    fn='M158-row-address.patch'
    write(P/fn,c)
    for n in ('U12.patch','M124.patch','M197.patch'):
        q=D/'source/patches'/n
        assert rd(D/'plan.json')['patches'][n]==digest(q)
        write(P/n,q.read_bytes())
    obj=dict(base=rev,checks=dict(base=old['checks']['base']),validation={})
    for tag,names in [('poolAddress',[fn]),('u12Address',['U12.patch',fn])]:
        obj['checks'][tag]=gen.plan(None,names)
        obj['validation'][tag]=gen.plan(None,names[::-1])
        assert obj['checks'][tag]['tree']==obj['validation'][tag]['tree']
        print(tag,obj['checks'][tag]['tree'])
    obj['patches']={p.name:digest(p) for p in P.glob('*.patch')}
    save(A/'plan.json',obj)
if __name__=='__main__':generate()
