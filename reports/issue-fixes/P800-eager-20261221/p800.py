#!/usr/bin/env python3
"""Start the preloaded P800 image from the host. Use only a card assigned to your job."""
import os, re, sys, subprocess
from pathlib import Path

IMAGE='flagtree-p800:eager-20261208-replay2'
def stop(message):
    raise SystemExit(message)

def main(argv):
    if not argv or not re.fullmatch(r'[0-7]',argv[0]):
        stop('Usage: python3 p800.py CARD [run MODEL | eval MODEL | check | python /work/file.py | bash]')
    card=argv[0]
    cmd=argv[1:] or ['run','minilm']
    sudo=[] if os.geteuid()==0 else ['sudo']
    def read(args):
        return subprocess.run(args,check=True,text=True,stdout=subprocess.PIPE).stdout
    smi=read(['xpu_smi','-q','-i',card])
    blocks=re.findall(r'(?mi)^XPU\s+(?:[0-9a-f]+:)?([0-9a-f]{2}:[0-9a-f]{2}\.[0-7])\s*$',smi)
    if len(blocks)!=1:stop('Cannot determine PCI address from xpu_smi')
    bus=blocks[0].lower()
    nodes=[]
    for dev in Path('/dev').glob('xpu[0-9]*'):
        if not dev.is_char_device() or not re.fullmatch(r'xpu[0-9]+',dev.name):continue
        st=dev.stat().st_rdev
        real=(Path('/sys/dev/char')/(str(os.major(st))+':'+str(os.minor(st)))/'device').resolve()
        if real.name.lower().endswith(':'+bus):nodes.append(dev)
    if len(nodes)!=1:stop('Cannot match one device node to PCI '+bus)
    node=str(nodes[0])
    memory=re.search(r'(?ms)^    Memory Usage\s*\n(.*?)(?=^    \S|\Z)',smi)
    if not (memory and re.search(r'(?m)^\s+Used\s*:\s*0 MiB\s*$',memory[1]) and
            re.search(r'Utilization\s*\n\s*Xpu\s*:\s*0 %',smi) and re.search(r'Processes\s*:\s*None',smi)):
        stop('Card is busy or status unknown. Confirm your assignment before retrying.')
    print('P800 card',card,'PCI',bus,'device',node,flush=True)
    docker=sudo+['docker']
    opts=['run','--rm','--network','none','--shm-size=2g','--device=/dev/xpuctrl','--device='+node,'-e','BENCH_PCI='+bus]
    if cmd[0] in ('bash','sh','python','python3'):
        work=Path.cwd().resolve()
        if work in (Path('/'),Path.home().resolve()):stop('Run in a dedicated script directory.')
        opts+=['-i']
        if sys.stdin.isatty():opts.append('-t')
        opts+=['--mount','type=bind,source='+str(work)+',target=/work,readonly']
        if 'P800_PROFILE' in os.environ:opts+=['-e','P800_PROFILE='+os.environ['P800_PROFILE']]
    for key,dest in [('P800_MODEL_DIR','/model'),('P800_HUB','/hub'),('P800_OUT','/out')]:
        if os.getenv(key):
            path=Path(os.environ[key]).resolve(strict=True)
            if not path.is_dir() or path==Path('/') or path==Path.home().resolve():stop('Use a dedicated directory for '+key)
            opts+=['--mount','type=bind,source='+str(path)+',target='+dest+('' if dest=='/out' else ',readonly')]
    # A visible compute opener can precede memory allocation. Fail closed.
    r=subprocess.run(sudo+['fuser',node],capture_output=True,text=True)
    def cloud_monitor(pid):
        if not pid.isdecimal():return False
        proc='/proc/'+pid
        try:
            if read(sudo+['cat',proc+'/comm']).strip()!='barad_agent':return False
            return read(sudo+['readlink','-e',proc+'/exe']).strip()=='/usr/local/qcloud/monitor/python26/bin/python'
        except (OSError,subprocess.CalledProcessError):
            return False
    opened=r.stdout.split()
    clear=(r.returncode==1 and not opened and not r.stderr.strip())
    monitored=(r.returncode==0 and opened and r.stderr.strip()==node+':' and all(cloud_monitor(pid) for pid in opened))
    if not (clear or monitored):
        stop('Device open or state uncertain. Use xpu_smi and confirm the card is free.')
    os.execvp(docker[0],docker+opts+[IMAGE]+cmd)
if __name__=='__main__':main(sys.argv[1:])
