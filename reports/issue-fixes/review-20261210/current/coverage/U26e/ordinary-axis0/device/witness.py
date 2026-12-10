import triton
import triton.language as tl

@triton.jit
def ordinary_2d(a,b, MODE:tl.constexpr, R:tl.constexpr, C:tl.constexpr):
    pid=tl.program_id(0)
    r=tl.arange(0,R)
    c=tl.arange(0,C)
    values=tl.load(a+(pid*R+r[:,None])*C+c[None,:])
    if MODE==0:
        tl.store(b+(pid*R+r[:,None])*C+c[None,:],values*2.0+3.0)
    elif MODE==1:
        tl.store(b+pid*R+r,tl.sum(values,1))
    else:
        tl.store(b+pid*C+c,tl.sum(values,0))
