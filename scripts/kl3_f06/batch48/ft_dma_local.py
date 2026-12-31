"""M264. A module owns its DMA schedule. Loaded only by a signed external worker."""
import hashlib, inspect, json, os, re, tempfile, textwrap, threading
from pathlib import Path

LIB = 'e3c7e0672e27efe401de901dbbef53632b6655a3e080babb01d042d74afb2a86'
BACKEND = 'caf7351a926a2156fafff589c49efe488ad5b9139455e59821b0da7d1d595927'
IN = re.compile(r'^[ \t]*sdnn\.dma in\b.*$', re.MULTILINE)
CORE = re.compile(r'\bcore_id = (\d+) : i32\b')
_gate = threading.RLock()

def canonical(text):
    ops = list(IN.finditer(text))
    if not ops:
        if 'sdnn.dma in' in text:
            raise ValueError('unsupported inbound DMA syntax')
        return text, [], []
    if text.count('"sdnn.init"(') != 1 or len(ops) != text.count('sdnn.dma in'):
        raise ValueError('ambiguous SDNN scheduling domain')
    src, dst = [], []
    def pin(match):
        line = match[0]
        if len(CORE.findall(line)) != 1:
            raise ValueError('ambiguous DMA assignment')
        core = int(CORE.search(line)[1])
        if core not in (1, 6) or (src and core == src[-1]):
            raise ValueError('unrecognized pipeline schedule')
        src.append(core)
        dst.append(1 if len(src)%2 else 6)
        return CORE.sub('core_id = %d : i32'%dst[-1], line)
    after = IN.sub(pin, text)
    if len(src)!=len(ops) or CORE.sub('',text)!=CORE.sub('',after):
        raise RuntimeError('unexpected non-placement change')
    return after,src,dst

def sha(data):
    return hashlib.sha256(data).hexdigest()

def file_sha(f):
    h=hashlib.sha256()
    with open(f,'rb') as stream:
        for b in iter(lambda:stream.read(1<<20), b''):
            h.update(b)
    return h.hexdigest()

def install(folder=None):
    from triton.backends.xpu import compiler as xp
    from triton._C import libtriton
    if file_sha(xp.__file__)!=BACKEND or file_sha(libtriton.__file__)!=LIB:
        raise RuntimeError('unsupported FlagTree SDNN version')
    identity = file_sha(__file__)
    cls=xp.XPUBackend
    if hasattr(cls,'_local_dma'):
        raise RuntimeError('compiler already bound')
    def local_dma(mod,meta,opt):
        if opt.arch!=3:
            raise ValueError('DMA policy only qualified on XPU3')
        with tempfile.TemporaryDirectory(prefix='module-dma-') as t:
            path=Path(t)/'in.mlir'
            mod.create_location_snapshot(str(path))
            raw=path.read_text()
            if not raw.strip():
                raise ValueError('empty pipeline result')
            new,src,dst=canonical(raw)
            if not dst:return mod
            ctx=mod.context
            path.write_text(new)
            result=xp.ir.parse_mlir_module(str(path),ctx)
            result.context=ctx
            if not result.verify():
                raise RuntimeError('invalid SDNN module')
            if folder is not None:
                record=dict(version=identity,source=src,local=dst,grid=list(opt.grid),
                            stages=opt.num_stages,before=sha(raw.encode()),after=sha(new.encode()),
                            cache=meta['hash'])
                key=sha(json.dumps(record,sort_keys=True).encode())
                (Path(folder)/('dma-plan-'+key+'.json')).write_text(json.dumps(record))
            return result
    # Keep the backend's signed pass list intact except for the one insertion.
    src=textwrap.dedent(inspect.getsource(cls.make_ttxir)).replace('@staticmethod\n','')
    prev='        xpu.passes.ttsdnnir.add_tritonsdnn_pipeline_pass(pm, opt.arch)\n'
    following='        xpu.passes.ttsdnnir.add_tritonsdnn_multi_buffer_pass(pm, opt.arch, opt.num_stages)'
    if src.count(prev+following)!=1:
        raise RuntimeError('unexpected compiler pass order')
    src=src.replace(following, '        pm.run(mod, "pipeline_before_module_dma")\n'
                    '        mod = local_dma(mod,metadata,opt)\n'
                    '        pm = ir.pass_manager(mod.context)\n'+following)
    ns=dict(vars(xp),local_dma=local_dma)
    exec(compile(src,'<module-local-dma>','exec'),ns)
    old_key=cls.hash
    def lower(mod,metadata,opt):
        with _gate:
            return ns['make_ttxir'](mod,metadata,opt)
    cls.make_ttxir=staticmethod(lower)
    cls.hash=lambda self: old_key(self)+':module-dma:'+identity
    cls._local_dma=identity
    return dict(version=identity,compiler=BACKEND,lib=LIB,policy='module-local-1-6')

