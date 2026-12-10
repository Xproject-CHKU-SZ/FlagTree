"""Timestamp the original U26e tests without changing their source or launch arguments."""
import faulthandler
import json
import os
import sys
import time
from pathlib import Path

trace_dir=Path(os.environ['U26E_STAGE_DIR'])
event_file=(trace_dir/'events.jsonl').open('a',buffering=1)
stack_file=(trace_dir/'stacks.log').open('a',buffering=1)
start=time.monotonic()
recording=False
first_found=False
def log(kind,**fields):
    event_file.write(json.dumps(dict(seconds=round(time.monotonic()-start,6),event=kind,**fields))+'\n')
def profile(frame,event,arg):
    if event not in ('call','return','c_call','c_return','c_exception'):
        return
    name=frame.f_code.co_name
    file=frame.f_code.co_filename
    if event.startswith('c_'):
        func=getattr(arg,'__name__','')
        if (name=='check_column_reduce' and func in ('cuda','cpu','full')) or (func in ('_cuda_init','_cuda_getDeviceCount') and '/torch/cuda/' in file):
            log(event,function=func,caller=name)
    elif name in ('_lazy_init','is_available','get_current_target','_init_handles','load_binary','warmup','run','compile','_compile_kernel','__call__'):
        for suffix in ('/torch/cuda/__init__.py','/triton/backends/xpu/driver.py','/triton/runtime/jit.py','/triton/compiler/compiler.py'):
            if file.endswith(suffix):
                log(event,function=name,file=suffix)
                break
    elif name in ('_inputs','check_column_reduce','test_plain_kl3_column_reduction') and file.endswith('/test_plain_kl3_column_reduction.py'):
        log(event,function=name)
def traced(frame,event,arg):
    if event=='call':
        if frame.f_code.co_filename.endswith('/test_plain_kl3_column_reduction.py') and frame.f_code.co_name in ('test_plain_kl3_column_reduction','check_column_reduce','_inputs'):
            return traced
        return None
    if event=='line':
        log('source_line',function=frame.f_code.co_name,line=frame.f_lineno)
    return traced
def pytest_sessionstart(session):
    log('session_start')
def pytest_runtest_logstart(nodeid,location):
    global recording,first_found
    log('test_start',item=nodeid.split('/')[-1])
    if 'test_plain_kl3_column_reduction.py::' in nodeid and not first_found:
        first_found=True; recording=True
        faulthandler.dump_traceback_later(30,repeat=True,file=stack_file)
        sys.setprofile(profile); sys.settrace(traced)
def pytest_runtest_logreport(report):
    if report.when=='call' or report.failed:log('result',item=report.nodeid.split('/')[-1],when=report.when,status=report.outcome)
def pytest_runtest_logfinish(nodeid,location):
    global recording
    if recording:
        sys.settrace(None);sys.setprofile(None)
        faulthandler.cancel_dump_traceback_later();recording=False
def pytest_sessionfinish(session,exitstatus):
    log('session_finish',exitstatus=int(exitstatus))
