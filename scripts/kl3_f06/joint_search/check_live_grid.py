"""Host-only launch checks for packed products and masked matrix writeback."""
import ast
import inspect
from types import SimpleNamespace
from unittest.mock import patch
import torch
from triton.backends.compiler import GPUTarget
from triton.runtime import autotuner
import ft_tiles


def check():
    # Evaluate the guard from the generated function, including the return.
    source = inspect.getsource(ft_tiles.product.fn)
    kernel = ast.parse(source).body[0]
    guard = kernel.body[0]
    assert isinstance(guard, ast.If) and not guard.orelse and len(guard.body) == 1
    assert isinstance(guard.body[0], ast.Return) and guard.body[0].value is None
    predicate = compile(ast.Expression(guard.test), '<row-guard>', 'eval')
    seen = []
    class Probe:
        def __getitem__(self, grid):
            def call(*args, **kwargs):
                assert args[4:7] == (m, n, k)
                assert kwargs['ROUND_MM'] == rounded
                assert grid == ((ft_tiles.row_class(m) + bm - 1)//bm, n//bn, planes)
                live = []
                for i in range(grid[0]):
                    tl = SimpleNamespace(program_id=lambda axis: i if axis == 0 else None)
                    if not eval(predicate, dict(tl=tl, BLOCK_M=bm, M=m)):
                        live.append(i)
                assert live == list(range((m+bm-1)//bm))
                assert 0 < m-live[-1]*bm <= bm
                seen.append((grid[0], len(live)))
            return call
    fake = SimpleNamespace(active=SimpleNamespace(get_current_target=lambda:GPUTarget('cuda',3,1)))
    n, k = 768, 768
    a = torch.empty((4320,k),dtype=torch.float16)
    b = torch.empty((n,k),dtype=torch.float16).t()
    with patch.object(autotuner, 'driver', fake), patch.object(ft_tiles, 'product', Probe()):
        menu,total = ft_tiles.proposals(a,b,4320,n,k,True,'linear_bias')
        assert len(menu)==3
        configs = [x.kwargs for x in menu]
        examples = []
        for config in configs:
            bm, bn = config['BLOCK_M'], config['BLOCK_N']
            for planes,rounded in ((1,True),(1,False),(3,False)):
                for m in (1,bm-1,bm,bm+1,4095,4096,4097,4319,4320,4321,8191,8192,8193):
                    ft_tiles.launch(a,b,None,None,m,n,k,planes,True,config,family_grid=True,round_mm=rounded)
                    if m == 4320 and rounded:
                        examples.append(dict(config=config, grid_m=seen[-1][0], live_m=seen[-1][1],
                                             inactive=(seen[-1][0]-seen[-1][1])*(n//bn)))
    assert all(x['inactive']>0 for x in examples)
    return dict(launches=len(seen), first_shape=examples,generated=total,device=False)
