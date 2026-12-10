"""Row-access contracts for kernels emitted by the P800 Inductor wrapper."""
import ast
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from math import prod

from ._engine_cover import _UNARY, _NEW_STORAGE, name, call_of, matrix_out, pointwise_abi, static_view, wrapper_guard

# Inductor's P800 extern choice writes the full logical input shape to out,
# including a pitched column slice; neither input storage nor metadata mutate.
_UNARY_OUT = {'extern_kernels.p800_selected_fp32_exact_gelu'}


@dataclass(frozen=True)
class Tensor:
    shape: tuple
    strides: tuple

    @property
    def dense(self):
        return self.strides == tuple(prod(self.shape[i+1:]) for i in range(len(self.shape)))


@dataclass
class Tile:
    index: int
    engine: str
    op: str
    inputs: tuple
    axes: tuple  # aligned leading axis, or None for read-only invariant operands
    out: str
    layout: Tensor
    key: str
    work: int
    row_strides: tuple
    extent: int = 0
    element_bytes: int = 0
    # A materialized matrix writes the existing destination. A functional
    # unary reads a dense view of this destination and returns fresh storage.
    materialized: bool = False
    uses_out: bool = False


_BYTES = {'torch.float16': 2, 'torch.bfloat16': 2, 'torch.float32': 4, 'torch.float64': 8}


@dataclass(frozen=True)
class Buffer:
    owner: object
    offset: int
    layout: Tensor
    dtype: str

    def overlaps(self, other):
        if self.owner != other.owner:
            return False
        def end(buf):
            return buf.offset + 1 + sum((s-1)*d for s,d in zip(buf.layout.shape,buf.layout.strides))
        return self.offset < end(other) and other.offset < end(self)


def _materialized_tiles(method, guard, dtypes, triton_launches, row_bias_io=None):
    """Pair a supported out= contraction with its contiguous row-wise reader.

    All moved calls operate on exactly the original tensor views. Only bare
    deletes may separate the two launches; any other reader/writer closes the
    window. Overlapping input/output storage is rejected, including aliases
    reached through nested views or a name reused after its previous lifetime.
    """
    buffers = {}
    # The first efficient-attention result is a fresh Tensor. Keep tuple
    # ownership until the wrapper extracts it and asserts its size/stride.
    tuple_outputs = {}
    public = object()
    captured_args = set()
    for stmt in method.body[:method.body.index(guard)]:
        if isinstance(stmt,ast.Assign) and isinstance(stmt.value, ast.Name) and stmt.value.id == 'args':
            captured_args.update(n.id for target in stmt.targets for n in ast.walk(target) if isinstance(n,ast.Name))

    def resolve(expr):
        if isinstance(expr,ast.Name):
            return buffers.get(expr.id)
        view = static_view(expr)
        if view:
            base = resolve(expr.args[0])
            if base:
                return Buffer(base.owner, base.offset + view[2], Tensor(*view[:2]), base.dtype)

    result = {}
    proven_matrices = set()
    pending = None
    def handle(i, stmt):
        nonlocal pending
        c = call_of(stmt)
        op = name(c.func) if c else ''
        dst = stmt.targets[0].id if isinstance(stmt, ast.Assign) and len(stmt.targets)==1 and isinstance(stmt.targets[0],ast.Name) else ''
        data = None
        unary_out = (op in _UNARY_OUT and isinstance(stmt,ast.Expr) and len(c.args)==1 and
                     len(c.keywords)==1 and c.keywords[0].arg=='out')
        # Only record an output contract for functions whose result is fresh.
        # Its layout is supplied by Inductor's subsequent assert_size_stride.
        if dst:
            if isinstance(stmt.value,ast.Name) or static_view(stmt.value):
                data = resolve(stmt.value)
            elif isinstance(stmt.value,ast.Subscript) and isinstance(stmt.value.value,ast.Name):
                idx = stmt.value.slice
                if isinstance(idx,ast.Constant) and type(idx.value) is int and idx.value==0:
                    data = tuple_outputs.get(stmt.value.value.id)
            elif op == 'empty_strided_cuda' and len(c.args)>=3:
                shape = layout(*c.args[:2])
                if shape:
                    data = Buffer((i,dst), 0, shape, name(c.args[2]))
            elif op in _NEW_STORAGE and c.args:
                inp = resolve(c.args[0])
                data = Buffer((i,dst), 0, inp.layout if inp and op in _UNARY else None,
                              inp.dtype if inp and op in _UNARY | {'torch.ops.aten.layer_norm.default'} else '')

        functional = (dst and op in _UNARY and len(c.args)==1 and (
                not c.keywords or op=='torch.ops.aten.gelu.default' and len(c.keywords)==1 and
                c.keywords[0].arg=='approximate' and isinstance(c.keywords[0].value,ast.Constant) and
                c.keywords[0].value.value in ('none','tanh')))
        if pending and (functional or unary_out):
            tile, written, matrix_inputs = pending
            read = resolve(c.args[0])
            intermediate = guard.body[tile.index+1:i]
            delayed_deletes = {a.id for st in intermediate if isinstance(st,ast.Delete) for a in st.targets}
            allocs = [st for st in intermediate if not isinstance(st,ast.Delete)]
            dest = resolve(c.keywords[0].value) if unary_out else None
            target = ast.unparse(c.keywords[0].value) if unary_out else dst
            legal = read and read.layout and len(read.layout.shape)>=2 and read.owner==written.owner
            if legal:
                shape = read.layout.shape
                m,n = written.layout.shape
                pitch = tuple(prod(shape[j+1:-1])*n for j in range(len(shape)-1))+(1,)
                legal = (prod(shape[:-1])==m and read.layout.strides==pitch and
                         0<=read.offset-written.offset<=n-shape[-1])
            if unary_out:
                legal = (legal and dest and dest.layout and dest.owner is not public and dest.layout.dense and
                         dest.layout.shape==read.layout.shape and dest.dtype==written.dtype=='torch.float32' and
                         all(not dest.overlaps(buf) for buf in (*matrix_inputs,written)))
            if allocs:
                legal = (legal and unary_out and len(allocs)==1 and isinstance(allocs[0],ast.Assign)
                         and isinstance(allocs[0].targets[0],ast.Name) and allocs[0].targets[0].id==target
                         and target not in {v.id for v in ast.walk(guard.body[tile.index]) if isinstance(v,ast.Name)})
            if legal and target not in delayed_deletes:
                # Tile along the shared outer partition, preserving all K and
                # all trailing dimensions. The consumer can reshape M into
                # (batch, tokens) without changing the storage interval.
                axis_rows = read.layout.shape[0]
                key = repr((op, [(kw.arg, ast.unparse(kw.value)) for kw in c.keywords if kw.arg!='out'],
                            read.layout, read.dtype, dest.layout if dest else None))
                tile.layout = read.layout
                tile.row_strides = (written.layout.strides[0]*(written.layout.shape[0]//axis_rows),)
                point = Tile(i, 'cluster', op, (tile.out,), (0,), target, read.layout,
                             sha256(key.encode()).hexdigest(), 2*prod(read.layout.shape),
                             (read.layout.strides[0], dest.layout.strides[0] if dest else read.layout.strides[0]),
                             element_bytes=tile.element_bytes, materialized=True, uses_out=unary_out)
                result[tile.index], result[i] = tile, point

        view_or_alloc = (dst and data and data.layout and (isinstance(stmt.value,ast.Name) or
                         static_view(stmt.value) is not None or
                         op=='empty_strided_cuda' and len(c.args)==3 and not c.keywords))
        if not view_or_alloc and (not isinstance(stmt,ast.Delete) or not all(isinstance(a,ast.Name) for a in stmt.targets)):
            pending = None
        out = matrix_out(stmt)
        if out is not None:
            operands = [resolve(expr) for expr in c.args]
            written = resolve(out)
            if (written and written.layout and written.owner is not public and written.layout.dense and
                    all(s and s.layout and not written.overlaps(s) for s in operands)):
                lhs, rhs = operands[-2:]
                a, b, target = lhs.layout.shape, rhs.layout.shape, written.layout.shape
                rank = 3 if op=='extern_kernels.bmm' else 2
                if (len(a)==len(b)==len(target)==rank and a[:-2]==b[:-2]==target[:-2] and
                        (a[-2],b[-1])==target[-2:] and a[-1]==b[-2]
                        and (len(operands)==2 or operands[0].layout.shape==(target[-1],))):
                    proven_matrices.add(i)
                    if row_bias_io is not None and op == 'extern_kernels.p800_native_row_bias_mm':
                        row_bias_io[i] = (operands, written)
                if i in proven_matrices and rank==2 and lhs.layout.dense and written.dtype in _BYTES:
                    m,n = target
                    inp = tuple(ast.unparse(a) for a in c.args)
                    key = repr((op, [(x.layout,x.dtype) for x in operands],written.layout,written.dtype,
                                [(k.arg,ast.unparse(k.value)) for k in c.keywords if k.arg!='out']))
                    tile = Tile(i,'matrix',op,inp,(None,)*(len(inp)-2)+(0,None),ast.unparse(out),written.layout,
                                sha256(key.encode()).hexdigest(),2*m*n*lhs.layout.shape[1],
                                (lhs.layout.strides[0],),element_bytes=_BYTES[written.dtype],materialized=True)
                    pending = tile, written, operands
        # Opaque host calls may resize, rebind, or leak a tensor. A later
        # assertion can confirm its shape but cannot recover storage identity.
        known = (op in _NEW_STORAGE or op in ('assert_size_stride','assert_alignment','get_raw_stream',
                 'reinterpret_tensor','torch.cuda.set_device','torch.ops.aten._scaled_dot_product_efficient_attention.default')
                 or out is not None or op in triton_launches or unary_out)
        if c and not known:
            touched = {buffers[v.id].owner for v in ast.walk(c) if isinstance(v,ast.Name) and buffers.get(v.id)}
            for v in (a.id for a in ast.walk(c) if isinstance(a,ast.Name)):
                if v in tuple_outputs:
                    touched.add(tuple_outputs.pop(v).owner)
            if touched:
                for v,buf in list(buffers.items()):
                    if buf and buf.owner in touched:
                        if buf.owner is public:
                            buffers[v] = Buffer(public,0,None,buf.dtype)
                        else:
                            buffers.pop(v)
                # Rechecking metadata does not make an escaped caller buffer fresh.
                captured_args.difference_update(v.id for v in ast.walk(c) if isinstance(v,ast.Name))
        if out is not None and i not in proven_matrices:
            # An out= call with unproved dimensions may resize its destination.
            buf = resolve(out)
            if buf:
                for v,active in list(buffers.items()):
                    if active and active.owner==buf.owner:
                        buffers.pop(v)
        if op=='assert_size_stride' and len(c.args)>=3 and isinstance(c.args[0],ast.Name):
            v = c.args[0].id
            actual = layout(*c.args[1:3])
            prev = buffers.get(v)
            if actual and (prev or v in captured_args):
                buffers[v] = Buffer(prev.owner if prev else public,prev.offset if prev else 0,
                                    actual,prev.dtype if prev else dtypes.get(v,''))
        if dst:
            captured_args.discard(dst)
            buffers[dst] = data
            tuple_outputs.pop(dst,None)
            if op=='torch.ops.aten._scaled_dot_product_efficient_attention.default' and c.args:
                query=resolve(c.args[0])
                tuple_outputs[dst] = Buffer((i,dst,0),0,None, query.dtype if query else '')
        if isinstance(stmt,ast.Delete):
            for value in stmt.targets:
                if isinstance(value,ast.Name):
                    captured_args.discard(value.id)
                    buffers.pop(value.id,None)
                    tuple_outputs.pop(value.id,None)

    for i,stmt in enumerate(method.body[:method.body.index(guard)],-len(method.body)):
        handle(i,stmt)
    for i,stmt in enumerate(guard.body):
        handle(i,stmt)
    return result, proven_matrices


def layout(sizes, strides):
    try:
        shape, stride = tuple(ast.literal_eval(sizes)), tuple(ast.literal_eval(strides))
    except (TypeError, ValueError, SyntaxError):
        return None
    if len(shape) == len(stride) and shape and all(type(x) is int and x > 0 for x in shape+stride):
        return Tensor(shape, stride)


def _in_row(expr, names):
    """Affine row coefficient and closed bounds on the intra-row offset."""
    if isinstance(expr, ast.Name):
        return names.get(expr.id)
    if isinstance(expr, ast.Constant) and type(expr.value) is int:
        return 0, expr.value, expr.value
    if not isinstance(expr, ast.BinOp):
        return None
    a, b = _in_row(expr.left, names), _in_row(expr.right, names)
    if a is None or b is None:
        return None
    ra, la, ha = a
    rb, lb, hb = b
    if isinstance(expr.op, ast.Add):
        return ra+rb, la+lb, ha+hb
    if isinstance(expr.op, ast.Sub):
        return ra-rb, la-hb, ha-lb
    if isinstance(expr.op, ast.Mult):
        if ra == 0 and la == ha:
            ra, la, ha, rb, lb, hb = rb, lb, hb, ra, la, ha
        if rb == 0 and lb == hb:
            return ra*lb, min(la*lb, ha*lb), max(la*lb, ha*lb)
    if rb == 0 and 0 < lb == hb and ra % lb == 0:
        if isinstance(expr.op, ast.FloorDiv):
            return ra//lb, la//lb, ha//lb
        if isinstance(expr.op, ast.Mod):
            return 0, 0, lb-1
    return None


@lru_cache(maxsize=256)
def point_contract(source, widths, extent):
    abi = pointwise_abi(source)
    if not abi or len(abi[1]) != 1:
        return False
    fn = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef))
    decorator = next(d for d in fn.decorator_list if isinstance(d, ast.Call) and name(d.func).endswith('.pointwise'))
    metadata = next((kw.value for kw in decorator.keywords if kw.arg == 'inductor_meta'), None)
    if not isinstance(metadata, ast.Dict):
        return False
    grid = {k.value: v for k, v in zip(metadata.keys, metadata.values) if isinstance(k, ast.Constant)}
    if not isinstance(grid.get('grid_type'), ast.Constant) or grid['grid_type'].value != 'Grid1D':
        return False
    args = [p.arg for p in fn.args.args]
    reads, (out,) = abi
    if not reads or out != len(widths)-1 or set(reads) != set(range(out)):
        return False
    if args[len(widths):] != ['xnumel', 'XBLOCK']:
        return False
    # Reuse the exact existing kernel and its original tile config. Only local
    # lane addresses may vary with the row. Absolute indices in values, masks
    # or a second grid dimension would change their meaning on a sliced input.
    exprs = {}
    safe_values = set()
    lane_names = set()
    offset = False
    stores = 0
    for stmt in fn.body:
        target = name(stmt.targets[0]) if isinstance(stmt, ast.Assign) and len(stmt.targets)==1 else ''
        node = getattr(stmt, 'value', None)
        if node is None:
            return False
        src = ast.unparse(node).replace(' ', '')
        if target == 'xnumel' and isinstance(node, ast.Constant) and node.value == extent:
            continue
        if target == 'xoffset' and src == 'tl.program_id(0)*XBLOCK':
            offset = True
            continue
        if offset and src in ('xoffset+tl.arange(0,XBLOCK)[:]', 'xoffset+tl.arange(0,XBLOCK)'):
            lane_names.add(target)
            exprs[target] = widths[out], 0, widths[out]-1
            continue
        if target and src == 'tl.full([XBLOCK],True,tl.int1)':
            safe_values.add(target)
            continue
        if isinstance(node, ast.Call) and name(node.func) in ('tl.load','tl.store'):
            write = name(node.func) == 'tl.store'
            addr = node.args[0]
            if not isinstance(addr,ast.BinOp) or not isinstance(addr.op,ast.Add) or not isinstance(addr.left,ast.Name):
                return False
            if node.keywords or addr.left.id not in args[:len(widths)]:
                return False
            param = args.index(addr.left.id)
            proof = _in_row(addr.right, exprs)
            if not proof or proof[0]!=widths[param] or not (0<=proof[1]<=proof[2]<widths[param]):
                return False
            masks = node.args[2:] if write else node.args[1:]
            if any(not isinstance(m,ast.Constant) or m.value is not None for m in masks):
                return False
            if write:
                if param != out or name(addr.right) not in lane_names or name(node.args[1]) not in safe_values:
                    return False
                stores+=1
            else:
                safe_values.add(target)
            continue
        if not target:
            return False
        proof = _in_row(node, exprs)
        if proof:
            exprs[target]=proof
            if name(node) in lane_names:
                lane_names.add(target)
            if proof[0]==0:
                safe_values.add(target)
            continue
        used={n.id for n in ast.walk(node) if isinstance(n,ast.Name)}
        if used - safe_values - {'tl','tl_math','libdevice','triton_helpers'}:
            return False
        safe_values.add(target)
    return stores == 1


def inspect(source):
    tree=ast.parse(source)
    entry=wrapper_guard(tree)
    if entry is None:
        return None
    method,guard,device=entry
    kernels={}
    for st in tree.body:
        c=call_of(st)
        if isinstance(st,ast.Assign) and c and name(c.func).endswith('.triton') and len(c.args)>1 and isinstance(c.args[1],ast.Constant):
            kernels[name(st.targets[0])]=c.args[1].value
    shapes,alias,allocs,defs={},{},{},{}
    stmts=guard.body
    for st in [*method.body,*stmts]:
        c=call_of(st)
        dst=name(st.targets[0]) if isinstance(st,ast.Assign) and len(st.targets)==1 else ''
        if dst:
            defs[dst]=defs.get(dst,0)+1
            if isinstance(st.value,ast.Name):
                alias[dst]=alias.get(st.value.id,st.value.id)
        if c and name(c.func)=='assert_size_stride' and len(c.args)>=3:
            shapes[name(c.args[0])]=layout(*c.args[1:3])
        if c and name(c.func)=='empty_strided_cuda' and dst:
            shapes[dst]=layout(*c.args[:2])
            allocs[dst]=st
    for dst,root in alias.items():
        if shapes.get(dst):
            shapes.setdefault(root,shapes[dst])
    for dst,root in alias.items():
        shapes.setdefault(dst,shapes.get(root))
    guard.external_reads = {alias.get(n.id,n.id) for st in method.body[method.body.index(guard)+1:]
                            for n in ast.walk(st) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    dtypes = {}
    for st in ast.walk(tree):
        if not isinstance(st,ast.Assign) or len(st.targets)!=1:
            continue
        c=call_of(st)
        if c and name(c.func)=='rand_strided':
            dtype=next((name(k.value) for k in c.keywords if k.arg=='dtype'), '')
            dtypes[name(st.targets[0])]=dtype
    for dst,allocation in allocs.items():
        if len(allocation.value.args)>2:
            dtypes[dst]=name(allocation.value.args[2])
    tiles={}
    # The capability of a contraction specifies which operand can be sliced.
    # All of its reduction and invariant weight dimensions stay intact.
    matrix={'torch.ops.flagtree_p800.precision_linear.default',
            'torch.ops.aten.linear.default','torch.ops.aten.mm.default'}
    first_read={}
    for index,statement in enumerate(stmts):
        for v in ast.walk(statement):
            if isinstance(v,ast.Name) and isinstance(v.ctx,ast.Load):
                first_read.setdefault(v.id,index)
    for i,st in enumerate(stmts):
        c=call_of(st)
        if c is None or not all(isinstance(a,(ast.Name,ast.Constant)) for a in c.args):
            continue
        op=name(c.func)
        args=tuple(ast.unparse(a) for a in c.args)
        if op in matrix and isinstance(st,ast.Assign) and len(st.targets)==1 and not c.keywords:
            out=name(st.targets[0])
            s=shapes.get(out);x=shapes.get(args[0]);w=shapes.get(args[1])
            if not s or not x or not w or len(w.shape)!=2 or len(x.shape)<2 or not s.dense or not x.dense:
                continue
            if x.shape[:-1]!=s.shape[:-1] or (x.shape[-1],s.shape[-1])!=(w.shape if op.endswith('.mm.default') else w.shape[::-1]):
                continue
            if len(args) not in (2,3) or (len(args)==3 and args[2]!='None'
                    and (not shapes.get(args[2]) or shapes[args[2]].shape!=(s.shape[-1],))):
                continue
            dtypes[out]=dtypes.get(args[0], '')
            row_strides=(x.strides[0],)
            work=2*prod(s.shape)*x.shape[-1]
            inputs=args; axes=(0,)+(None,)*(len(args)-1)
            engine='matrix'
            family=op
            extent=0
        elif op.endswith('.run') and op[:-4] in kernels and len(args)>=3 and len(c.keywords)==1 and c.keywords[0].arg=='stream' and name(c.keywords[0].value)=='stream0':
            if not isinstance(c.args[-1],ast.Constant) or type(c.args[-1].value) is not int:
                continue
            inputs=args[:-2];out=args[-2]
            s=shapes.get(out)
            if out not in allocs or not s or len(s.shape)<2 or not s.dense:
                continue
            layouts=[shapes.get(v) for v in inputs]
            extent=c.args[-1].value
            if extent!=prod(s.shape) or any(not x or not x.dense or x.shape[:-1]!=s.shape[:-1] for x in layouts):
                continue
            widths=tuple(x.shape[-1] for x in [*layouts,s])
            src=kernels[op[:-4]]
            if not point_contract(src,widths,extent):
                continue
            # A storage view exposed before the launch can outlive the candidate region.
            if first_read.get(out) != i:
                continue
            row_strides=tuple(t.strides[0] for t in [*layouts,s])
            work=extent+sum(prod(x.shape) for x in layouts)
            axes=(0,)*len(inputs);engine='cluster'
            family=sha256(src.encode()).hexdigest()
        else:
            continue
        if defs.get(out)!=1 or any(defs.get(n,0)>1 or defs.get(alias.get(n,n),0)>1 for n in inputs):
            continue
        # Shape + operand layouts + emitted definition, shared by repeated stages.
        key=repr((family,[(shapes[v].shape,shapes[v].strides,dtypes.get(alias.get(v,v),'')) if shapes.get(v) else v for v in inputs],s.shape))
        tiles[i]=Tile(i,engine,op,inputs,axes,out,s,sha256(key.encode()).hexdigest(),work,row_strides,extent,
                      element_bytes=_BYTES.get(dtypes.get(out),0))
    materialized, _ = _materialized_tiles(method,guard,dtypes,{k+'.run' for k in kernels})
    tiles.update(materialized)
    tiles = dict(sorted(tiles.items()))
    return guard,device,tiles,alias,allocs
