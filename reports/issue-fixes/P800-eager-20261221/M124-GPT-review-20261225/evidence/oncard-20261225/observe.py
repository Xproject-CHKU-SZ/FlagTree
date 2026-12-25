# Loaded by the test harness after target remapping and before torch.compile.
# Keep the normal ATen/Inductor/Triton paths including autotuning.
def install_observer(state):
    import hashlib
    from triton.compiler.compiler import CompiledKernel
    from triton.backends.xpu.compiler import XPUBackend
    from triton.backends.xpu.driver import XPULauncher
    from torch._inductor.runtime.triton_heuristics import CachingAutotuner
    t=state['store_review']=dict(ttxir={},loaded={},launches=[],production=[],errors=[])
    orig_ttxir=XPUBackend.make_ttxir
    orig_handles=CompiledKernel._init_handles
    orig_run=CachingAutotuner.run
    orig_launch=XPULauncher.__call__
    def record_error(what,e):
        if len(t['errors'])<12: t['errors'].append([what,type(e).__name__,str(e)[:180]])
    def make_ttxir(mod, metadata, opt):
        result=orig_ttxir(mod,metadata,opt)
        try:
            stores=[]
            def visit(op):
                if op.get_name()=='triton_xpu.store':
                    stores.append([str(op.get_operand(i).get_type()) for i in range(op.get_num_operands())])
            result.walk(visit)
            t['ttxir'][metadata['hash']]=dict(warps=opt.num_warps,arch=opt.arch,stores=stores)
        except Exception as e: record_error('ttxir',e)
        return result
    def handles(self):
        r=orig_handles(self)
        if self.name=='triton_per__0':
            try:
                md=self.metadata
                self._run._m124_hash=self.hash
                t['loaded'][self.hash]=dict(sha256=hashlib.sha256(self.kernel).hexdigest(),
                    size=len(self.kernel),warps=md.num_warps,stages=md.num_stages,
                    xpu_arch=md.xpu_arch,constants=str(self.src.constants),
                    signature=str(self.src.signature),cache=str(self.metadata_group.get(self.name+'.xpubin')))
            except Exception as e: record_error('handles',e)
        return r
    def launch(self,*args):
        r=orig_launch(self,*args)
        key=getattr(self,'_m124_hash',None)
        if key:
            a=t['launches']
            if a and a[-1][0]==key: a[-1][2]+=1
            else: a.append([key,list(args[:3]),1])
        return r
    def run(self,*args,**kwargs):
        r=orig_run(self,*args,**kwargs)
        if len(args)>=5 and type(args[3])==int and type(args[4])==int and args[3:5]==(144,12):
            try:
                selected,=self.launchers
                b=selected.bin
                t['production'].append(dict(name=b.name,key=b.hash,warps=b.metadata.num_warps,
                    config=str(selected.config),sha256=hashlib.sha256(b.kernel).hexdigest(),
                    input_shapes=[list(a.shape) for a in args[:3]],strides=[list(a.stride()) for a in args[:3]],
                    last_submission=t['launches'][-1][0] if t['launches'] else None))
            except Exception as e: record_error('run',e)
        return r
    XPUBackend.make_ttxir=staticmethod(make_ttxir)
    CompiledKernel._init_handles=handles
    XPULauncher.__call__=launch
    CachingAutotuner.run=run
install_observer(state)
