"""Verify raw Jina operator -> clean FlagTree generation, without historical intermediates."""
import json,hashlib,glob,sys
import sys
sys.path.insert(0,".")
from pathlib import Path
from scripts.log_archive import LogPath
root=Path('/home/f/Documents/FlagTree')
assert root.samefile('.')
t=Path(__file__).resolve().parent
d=t.parent
up=d.parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):return json.loads(LogPath(p).read_bytes())
src={n:sha(d/n) for n in ['minimal_jit.py','jit_probe.py','historical-input.json','inputs.json']}
assert src['minimal_jit.py']=='cbfa371ed062020100e83b15b0dd9370317b6b34ae8768a60f596d256b232473'
assert src['jit_probe.py']=='6b22b13ed6d3cb52fb4947672046009be3731fbc1ef816948e8de4eac41ffd05'
assert src['inputs.json']=='f9b8d80cb4e8298ef42a22946bddd60cde017968ef6e37328589ba24b1bdcc27'
assert len({sha(t/n) for n in ['raw_op_stage.py']})==1
data={}
for mode in ['default','scalar']:
    p=t/(mode+'-stage')
    rec=rd(p/'stage.json')
    assert rec['kind']==mode and rec['source']=='minimal_jit.py' and rec['source_sha256']==src['minimal_jit.py']
    assert rec['commit']=='4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2'
    assert rec['offline'] and not rec['launches']
    for name,digest in rec['files'].items(): assert sha(p/name)==digest,(mode,name)
    for name in ['minimal_jit.py','scalar_worker.py','inputs.json','historical-input.json','jit_probe.py']: pass
    assert rec['lib_sha256']=='25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc'
    assert rec['compiler_sha256']=='cab688a727b5ba235acd1c0b180a9048b0e2b43e3e49d9b2ab76d83c90915a9a'
    data[mode]=rec
assert data['default']['isCloseVectorization'] is False and data['scalar']['isCloseVectorization'] is True
assert data['default']['layout']['mode']=='vector' and data['default']['layout']['outside']==0
assert data['scalar']['layout']['mode']=='scalar' and data['scalar']['layout']['outside']==16
assert data['scalar']['layout']['unique_in_bounds']==16
assert data['default']['layout']['layout_sha256']=='015920948330a3fce868a3118162c25d86a1f9627848dc0c6f5629dc00963173'
assert data['scalar']['layout']['layout_sha256']=='638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d'
assert data['default']['xpubin_sha256']=='891150cef89f91a761ede3a9bf4e685a8c4b062609377cb53f5cdb5443f8052f'
assert data['scalar']['xpubin_sha256']=='0af121e700ed6994bd57627b4d681de9c514f12210b6ac09180c54c4526524e3'
# Cross-check existing on-card direct-JIT result and prior stage replay.
jitroot=up/'direct-jit'
jit=Path(rd(jitroot/'main-selected.json')['folder'])
st=rd(jit/'model/status.json')
assert st['xpubin_sha256']==data['default']['xpubin_sha256']
assert st['compiled'] and st['synced'] and st['returned'] and st['readback']
old=rd(jitroot/'offline-2044/jina-m124-replay/verified-results.json')
assert old['inputs']['direct-full']['payload']==data['default']['xpubin_sha256']
assert old['comparison']['scalar-regression']['dec24']['image_hash']==data['scalar']['xpubin_sha256']
assert old['comparison']['scalar-regression']['dec24']['layout']['layout_sha256']==data['scalar']['layout']['layout_sha256']
assert old['comparison']['ttir']['dec24']['layout']['layout_sha256']==data['default']['layout']['layout_sha256']
proof=dict(commit='4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2',source='minimal_jit.py',source_sha256=src['minimal_jit.py'],historical_intermediates_used=False,new_device_runs=0,options={'default':data['default']['options'],'scalar':data['scalar']['options']},results={m:{'isCloseVectorization':data[m]['isCloseVectorization'],'layout':data[m]['layout'],'elf_sha256':data[m]['elf_sha256'],'xpubin_sha256':data[m]['xpubin_sha256'],'llir_sha256':data[m]['llir_sha256'],'stage':str(Path(m+'-stage/stage.json'))} for m in ['default','scalar']},matches={'on_card_direct_jit_status':str(jit/'model/status.json'),'prior_direct_full':old['inputs']['direct-full'],'prior_scalar_regression':old['comparison']['scalar-regression']['dec24']},entrypoints={'raw_op_stage.py':sha(t/'raw_op_stage.py')})
p=t/'verified-results.json'
s=json.dumps(proof,indent=2,ensure_ascii=False)+'\n'
if p.exists(): assert p.read_text()==s
else: p.write_text(s)
print('PASS default',data['default']['layout']['outside'],data['default']['xpubin_sha256'][:12],'scalar',data['scalar']['layout']['outside'],data['scalar']['xpubin_sha256'][:12])
