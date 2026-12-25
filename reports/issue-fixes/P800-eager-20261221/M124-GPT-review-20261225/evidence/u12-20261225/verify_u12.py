"""Evaluate only known FP32 address expressions, never launch generated code."""
import re
from collections import defaultdict
from u12_replay import *
ab=base/"u12-cpp"
assert not override
def scalar(file):
    text=file.read_text()
    cap=dict(re.findall(r'(%\d+) = alloca \[(\d+) x float\]',text))
    phis=list(re.finditer(r'(%\d+) = phi i32 \[ 0, %\d+ \], \[ (%\d+), %\d+ \]',text))
    phi=phis[-1]
    loop=text[phi.start():].split("br i1")[0]
    iv,inc=phi.groups()
    assert re.search(re.escape(inc)+r' = add .*i32 '+iv+r', 1\b',loop)
    assert re.search(r'icmp eq i32 '+inc+r', 8\b',loop)
    slots=defaultdict(list)
    for k in range(8):
        value={iv:k}
        ptr={a:(a,0) for a in cap}
        def val(t):
            return int(t) if t.isnumeric() else value[t]
        for line in loop.splitlines():
            if m:=re.search(r'(%[\w.]+) = shl .*i32 (%\d+), (\d+)',line):
                a,b,c=m.groups()
                value[a]=val(b)<<val(c)
            if m:=re.search(r'(%\d+) = getelementptr (?:inbounds )?(float|i8), ptr (%\d+), i32 ([%\w.]+)',line):
                a,ty,b,c=m.groups()
                if b in ptr:
                    root,offset=ptr[b]
                    ptr[a]=(root,offset+val(c)*(4 if ty=="float" else 1))
            if m:=re.search(r'(load float,|store float %\d+,) ptr (%\d+),',line):
                action,p=m.groups()
                root,offset=ptr[p]
                assert offset%4==0
                if cap[root]=='32':
                    slots[(action.split()[0],root)].append(offset//4)
    assert sorted(a for a,b in slots)==["load","load","store"]
    result={}
    for (a,b),nums in slots.items():
        assert len(nums)==32
        result[a+" "+b]=dict(k0=nums[:4],k7=nums[-4:],n=len(nums),out=sum(not 0<=n<32 for n in nums),
                              missing=len(set(range(32))-set(nums)))
    return result

def bias(file):
    text=file.read_text()
    rows=re.findall(r'icmp slt i32 (%\d+), 144,',text)
    assert len(rows)==2
    gptr=dict(re.findall(r'(%\d+) = getelementptr float, ptr addrspace\(1\) %2, i64 (%\d+)',text))
    src=re.findall(r'call void @llvm.xpu.gm2lm_v3\(ptr nonnull %\d+, ptr addrspace\(1\) (%\d+), i32 0, i32 48\)',text)
    src=[gptr[s] for s in src if s in gptr]
    assert len(src)==2
    steps=re.findall(r'(%\d+) = (srem|sdiv|shl|or|add|sext) (?:[a-z]+ )*i32 (%\d+)(?:, ([%\d]+)| to i64)',text)
    observed=[]
    for x in range(0,144,2):
        env=dict(zip(rows,[x,x+1]))
        for a,op,b,c in steps:
            if b not in env or c.startswith("%") and c not in env: continue
            l,r=env[b],env[c] if c.startswith("%") else int(c or 0)
            env[a]={"srem":lambda:l%r,"sdiv":lambda:l//r,"shl":lambda:l<<r,
                    "or":lambda:l|r,"add":lambda:l+r,"sext":lambda:l}[op]()
        observed.extend(env[s] for s in src)
    truth=[(x//12)*(1<<26)+(x%12)*(1<<13) for x in range(144)]
    return dict(n=144,first_pair=observed[:2],incorrect_row_starts=sum(a!=b for a,b in zip(observed,truth)))
evidence={"hardware_launches":0,"static_final_loop":{},"bias_fp32_elements":{},"pairs":{}}
for mode in ("recorded","u12"):
    rec=read(out/("archived-"+mode+".json"))
    assert rec["ttxir_equal"] and rec["elf_equal"] and rec["xpubin_equal"]
    assert (out/("archived-"+mode+".ll")).read_bytes()==(old/"triton_unk__1.llir").read_bytes()
    assert (out/("archived-"+mode+".xpubin")).read_bytes()==(old/"triton_unk__1.xpubin").read_bytes()
assert (old/"triton_unk__1.text.bin").stat().st_size==5092
evidence["static_final_loop"]["archived-u12"]=scalar(out/"archived-u12.ll")
assert all(o["out"]==16 for o in evidence["static_final_loop"]["archived-u12"].values())
for dir in (out,ab):
    for case in ("from-ttxir","history128-forced","model128-forced"):
        name=dir.name+"/"+case
        d=scalar(dir/(case+".ll"))
        evidence["static_final_loop"][name]=d
        assert all(o["out"]==(16 if dir==out and a.startswith("store") else 0) for a,o in d.items())
    for case in ("history128","model128","from-ttir","model128-forced","history128-forced"):
        res=bias(dir/(case+".ll"))
        evidence["bias_fp32_elements"][dir.name+"/"+case]=res
        assert res["incorrect_row_starts"]==(72 if dir==out else 0)
for x,y in zip(read(out/"rebuild.json"),read(ab/"rebuild.json"),strict=True):
    name=x["key"]
    assert name==y["key"] and x["stores"]==y["stores"]
    a=(out/(name+".xpubin")).read_bytes()
    b=(ab/(name+".xpubin")).read_bytes()
    assert sha(a)==x["sha"] and sha(b)==y["sha"]
    assert (a==b)==(x["xb"]!=128)
    if name.startswith("model") and not x["forced"]:
        assert all(a==(c/"triton_cache_dir"/x["cached"]/"triton_per__0.xpubin").read_bytes()
                   for c in (cache,base/"model-cache"))
    evidence["pairs"][name]=dict(u12=x["sha"],cpp=y["sha"],equal=a==b,cache=x["cached"],layout=x["stores"][-1])
assert digest(build/"site/triton/backends/xpu/compiler.py")==official["compiler_sha256"]
assert digest(build/"build/libtriton.so")==official["native_sha256"]
(base/"u12-results.json").write_text(json.dumps(evidence,indent=2)+"\n")
print("Verified",len(evidence["pairs"]),"pairs and all four candidates against both archived caches")
for name,val in evidence["static_final_loop"].items():print(name,{a:o["out"] for a,o in val.items()})
for name,val in evidence["bias_fp32_elements"].items():print(name,val)
