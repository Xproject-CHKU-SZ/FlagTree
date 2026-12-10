"""Find parallel regions in Inductor's scheduled inference tiles after memory planning."""
import ast
from bisect import bisect_left
from dataclasses import dataclass

from ._fork_anchors import branch_anchors

# These backend entries return fresh storage and use the matrix engine. A vendor
# implementation may also issue packing kernels before its matrix launch.
_MATRIX = {
    'torch.ops.flagtree_p800.precision_linear.default',
    'torch.ops.flagtree_p800.precision_matmul.default',
    'torch.ops.flagtree_p800.matrix_output_layout.default',
    'extern_kernels.mm', 'extern_kernels.bmm',
}
_META = {'assert_alignment', 'assert_size_stride', 'get_raw_stream', 'reinterpret_tensor'}
_ALLOC = {'empty_strided_cuda'}
_EXTERN_MATRIX = {'extern_kernels.mm': 2, 'extern_kernels.bmm': 2, 'extern_kernels.addmm': 3,
                  'extern_kernels.p800_native_row_bias_mm': 3}
# ATen functions with non-aliasing results, usable as the owner of a later out=.
_UNARY = {'torch.ops.aten.' + op + '.default' for op in ('gelu', 'relu', 'sigmoid', 'tanh', 'abs')}
_NEW_STORAGE = _ALLOC | _UNARY | {'torch.ops.aten.embedding.default', 'torch.ops.aten.layer_norm.default',
                'torch.ops.aten.clone.default','torch.ops.aten.cat.default','torch.ops._dynamo_workaround.linear.default'}
_NEW_STORAGE.update('torch.ops.flagtree_p800.table_'+op+'.default' for op in ('mul','add','neg','sin','cos'))


def static_view(expr):
    """Validate Inductor's relative storage offset and element strides."""
    if not isinstance(expr, ast.Call) or name(expr.func) != 'reinterpret_tensor' or expr.keywords or len(expr.args) != 4:
        return None
    try:
        sizes, strides, offset = [ast.literal_eval(a) for a in expr.args[1:]]
    except (SyntaxError, TypeError, ValueError):
        return None
    if not isinstance(sizes, (list, tuple)) or not isinstance(strides, (list, tuple)):
        return None
    if not sizes or len(sizes) != len(strides) or not all(type(i) is int and i > 0 for i in sizes):
        return None
    if not all(type(i) is int and i >= 0 for i in strides) or type(offset) is not int or offset < 0:
        return None
    return tuple(sizes), tuple(strides), offset


def tensor_base(expr):
    while static_view(expr) is not None:
        expr = expr.args[0]
    return expr.id if isinstance(expr, ast.Name) else None


def matrix_out(stmt):
    """Only the generated tensor ABI. Scalar keywords must not hide any reads."""
    c = call_of(stmt)
    if not isinstance(stmt, ast.Expr) or c is None:
        return None
    target = name(c.func)
    if target not in _EXTERN_MATRIX or len(c.args) != _EXTERN_MATRIX[target]:
        return None
    if any(tensor_base(a) is None for a in c.args):
        return None
    kwargs = {kw.arg: kw.value for kw in c.keywords}
    out = kwargs.pop('out', None)
    if out is None or tensor_base(out) is None:
        return None
    if kwargs and (target != 'extern_kernels.addmm' or set(kwargs) - {'alpha', 'beta'} or
                   any(not isinstance(v, ast.Constant) or type(v.value) not in (int, float) for v in kwargs.values())):
        return None
    return out


def name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return name(node.value) + '.' + node.attr
    return ''


def variables(node):
    return {v.id for v in ast.walk(node) if isinstance(v,ast.Name) and isinstance(v.ctx,ast.Load)}


def call_of(stmt):
    return stmt.value if isinstance(stmt,(ast.Assign,ast.Expr)) and isinstance(stmt.value,ast.Call) else None


def assigned(stmt):
    return {n.id for n in ast.walk(stmt) if isinstance(n,ast.Name) and isinstance(n.ctx,(ast.Store,ast.Del))}


def wrapper_guard(tree):
    """Locate one static device body in either of Inductor's Python call ABIs."""
    entries = []
    for item in tree.body:
        if isinstance(item,(ast.FunctionDef,ast.AsyncFunctionDef)) and item.name=='call':
            entries.append((item,('args',)))
        elif isinstance(item,ast.ClassDef) and item.name=='Runner':
            entries.extend((m,('self','args')) for m in item.body
                           if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)) and m.name=='call')
    if len(entries)!=1:
        return None
    method, expected = entries[0]
    sig = method.args
    if (not isinstance(method,ast.FunctionDef) or method.decorator_list or
            tuple(a.arg for a in (*sig.posonlyargs,*sig.args)) != expected or
            sig.vararg or sig.kwarg or sig.kwonlyargs or sig.defaults):
        return None
    guards = [st for st in method.body if isinstance(st,ast.With)]
    if len(guards)!=1:
        return None
    guard, = guards
    if len(guard.items)!=1 or guard.items[0].optional_vars is not None:
        return None
    ctx = guard.items[0].context_expr
    if (not isinstance(ctx,ast.Call) or name(ctx.func)!='torch.cuda._DeviceGuard' or ctx.keywords or
            len(ctx.args)!=1 or not isinstance(ctx.args[0],ast.Constant) or type(ctx.args[0].value) is not int
            or ctx.args[0].value < 0):
        return None
    straight = (ast.Assign,ast.Expr,ast.Delete,ast.Pass)
    if (any(not isinstance(st,straight) for st in guard.body) or
        any(not isinstance(st,(*straight,ast.Return)) for st in method.body if st is not guard)):
        return None
    if any(isinstance(st,ast.Return) for st in method.body[:-1]):
        return None
    return method, guard, ctx.args[0].value


def pointwise_abi(source):
    """Derive read/write parameters from a pure, directly addressed Triton body."""
    tree = ast.parse(source)
    fn = next((n for n in tree.body if isinstance(n,ast.FunctionDef)),None)
    if not fn or not any(isinstance(d,ast.Call) and name(d.func).endswith('.pointwise') for d in fn.decorator_list):
        return None
    args = [a.arg for a in fn.args.args]
    pointers = {s for s in args if 'ptr' in s}
    reads, writes = set(), set()
    for stmt in fn.body:
        for c in (p for p in ast.walk(stmt) if isinstance(p,ast.Call)):
            target = name(c.func)
            if target in ('tl.load','tl.store'):
                ptr = variables(c.args[0]) & pointers
                if len(ptr) != 1:
                    return None
                (reads if target == 'tl.load' else writes).update(ptr)
            elif not (target in {'tl.program_id','tl.arange','tl.full','tl.where','tl.broadcast_to','tl.abs',
                                  'tl_math.abs','tl.exp','tl.minimum','tl.maximum','tl.sigmoid','tl.log','tl.sqrt','tl.rsqrt'}
                      or target.startswith('libdevice.') or target == 'triton_helpers.maximum'
                      or target.endswith('.to')):
                return None
    if not writes or reads & writes or (reads | writes) != pointers:
        return None
    return tuple(args.index(s) for s in sorted(reads)), tuple(args.index(s) for s in sorted(writes))


@dataclass(frozen=True)
class Pair:
    lo: int
    hi: int
    matrix: int
    point: int
    allocations: tuple
    score: int


def cover(pairs):
    """Maximum-weight nonoverlapping fork/join regions over the whole wrapper."""
    ordered = sorted(pairs,key=lambda p:(p.hi,p.lo))
    ends = [p.hi for p in ordered]
    scores, links = [0], []
    for i,p in enumerate(ordered):
        before = bisect_left(ends,p.lo,0,i)
        score = scores[before] + p.score
        keep = score > scores[-1]
        scores.append(score if keep else scores[-1])
        links.append(before if keep else None)
    result = []
    i = len(ordered)
    while i:
        link = links[i-1]
        if link is None:
            i -= 1
        else:
            result.append(ordered[i-1])
            i = link
    return result[::-1]


def transform(source, pure_calls=frozenset(), site_offset=0, placement="local"):
    """Use only straight-line, statically allocated Python wrappers for one device.

    Side writes must own a fresh allocation. Existing aliases, in-place outputs,
    unknown calls and unmodelled control flow form barriers. Delayed frees and a
    join protect allocator reuse, including on exceptions.
    """
    tree = ast.parse(source)
    entry = wrapper_guard(tree)
    if entry is None:
        return source,[],{}
    method,guard,device = entry
    bodies = {}
    triton_launches = set()
    row_io = {}
    for stmt in tree.body:
        c = call_of(stmt)
        if c and name(c.func).endswith('.triton') and len(c.args)>1 and isinstance(c.args[1],ast.Constant):
            if isinstance(stmt,ast.Assign):
                triton_launches.add(name(stmt.targets[0])+'.run')
            abi = pointwise_abi(c.args[1].value)
            if abi and isinstance(stmt,ast.Assign):
                bodies[name(stmt.targets[0])] = abi
            elif isinstance(stmt,ast.Assign):
                # Only use the row compiler's own ABI. The extra residual and
                # the normal output can both alias previous, now dead values.
                kt=ast.parse(c.args[1].value)
                fn=next((n for n in kt.body if isinstance(n,ast.FunctionDef)),None)
                owned=any(isinstance(n,ast.ImportFrom) and n.module=='triton.experimental.graph_fusion._p800_tile_codegen'
                          and any(a.name=='raw_handle' for a in n.names) for n in kt.body)
                if owned and fn:
                    params=[a.arg for a in fn.args.args]
                    row_io[name(stmt.targets[0])]=([i for i,a in enumerate(params) if a.startswith('arg_') and a!='arg_R'],
                                                    [i for i,a in enumerate(params) if a in ('arg_R','out_ptr0')])
    stmts = guard.body
    proven_matrices = set()
    if any(matrix_out(s) is not None for s in stmts):
        from ._row_tiles import _materialized_tiles
        _, proven_matrices = _materialized_tiles(method, guard, {}, triton_launches)
    caller_inputs = set()
    for stmt in method.body[:method.body.index(guard)]:
        if isinstance(stmt,ast.Assign) and isinstance(stmt.value,ast.Name) and stmt.value.id=='args':
            caller_inputs.update(assigned(stmt))
        else:
            caller_inputs.difference_update(assigned(stmt))
    kinds, latest, definitions, uses = [],{},[],{}
    out_args = {}
    for i,s in enumerate(stmts):
        c = call_of(s)
        target = name(c.func) if c else ''
        out = matrix_out(s)
        if out is not None and i in proven_matrices:
            kind = 'matrix'
            out_args[i] = out
        elif target in _MATRIX and isinstance(s,ast.Assign) and not c.keywords:
            kind = 'matrix'
        elif target in pure_calls and isinstance(s,ast.Assign) and len(s.targets)==1 and isinstance(s.targets[0],ast.Name):
            kind = 'pure'
        elif target.endswith('.run') and target[:-4] in bodies:
            kind = 'point'
        elif target in _ALLOC and isinstance(s,ast.Assign) and len(s.targets)==1 and isinstance(s.targets[0],ast.Name):
            kind = 'alloc'
        elif (isinstance(s,ast.Delete) or target in _META or
              isinstance(s,ast.Assign) and isinstance(s.value,(ast.Name,ast.Subscript))):
            kind = 'meta'
        else:
            kind = 'barrier'
        kinds.append(kind)
        # Versions, rather than names, distinguish physical reuse assignments.
        definitions.append({v:latest.get(v,-1) for v in variables(s)})
        for v in variables(s):
            uses.setdefault((v,latest.get(v,-1)),[]).append(i)
        for v in assigned(s):
            latest[v] = i
    # Aliases of caller inputs conservatively share one identity. An unknown
    # expression cannot prove disjointness. Track the last writes performed by
    # preceding generated launches, even when their SSA allocation is older.
    roots = {}
    def storage(v,k):
        return roots.get((v,k), 'caller-or-unknown')
    point_writes = {}
    parents=[]
    last_writer={}
    matrix_writes = {}
    for i,stmt in enumerate(stmts):
        c = call_of(stmt)
        defs = definitions[i]
        for v in assigned(stmt):
            if kinds[i] in ('matrix','alloc','pure') or (c and name(c.func) in _NEW_STORAGE):
                roots[v,i] = (v,i)
            elif isinstance(stmt,ast.Assign) and isinstance(stmt.value,ast.Name):
                roots[v,i] = storage(stmt.value.id,defs.get(stmt.value.id,-1))
            elif isinstance(stmt,ast.Assign) and isinstance(stmt.value,ast.Subscript) and isinstance(stmt.value.value,ast.Name):
                base=stmt.value.value.id
                roots[v,i] = storage(base,defs.get(base,-1))
            elif c and name(c.func)=='reinterpret_tensor' and c.args and isinstance(c.args[0],ast.Name):
                arg = c.args[0].id
                roots[v,i] = storage(arg,defs.get(arg,-1))
        if kinds[i]=='point':
            _,outs=bodies[name(c.func)[:-4]]
            point_writes[i]={storage(name(c.args[j]),defs.get(name(c.args[j]),-1))
                             for j in outs if j<len(c.args) and isinstance(c.args[j],ast.Name)}
            if len(point_writes[i])!=len(outs):
                kinds[i]='barrier'
        # Follow contents through view/tuple aliases, and through in-place
        # writes. Allocating or renaming storage does not produce its contents.
        target=name(c.func) if c else ''
        ins,outs=[],[]
        if i in out_args:
            dst=tensor_base(out_args[i])
            output=storage(dst,defs.get(dst,-1))
            if output=='caller-or-unknown':
                kinds[i]='barrier'
            else:
                matrix_writes[i]={output}
        if i in matrix_writes:
            ins=c.args
            outs=matrix_writes[i]
        elif kinds[i] in ('matrix','pure'):
            ins=c.args+[kw.value for kw in c.keywords]
            outs=[storage(v,i) for v in assigned(stmt)]
        elif target.endswith('.run') and target[:-4] in {**row_io,**bodies}:
            reads,written=(bodies.get(target[:-4]) or row_io[target[:-4]])
            ins=[c.args[j] for j in reads if j<len(c.args)]
            outs=[storage(name(c.args[j]),defs.get(name(c.args[j]),-1))
                  for j in written if j<len(c.args) and isinstance(c.args[j],ast.Name)]
        elif kinds[i]=='barrier':
            # Do not infer dataflow across opaque touches to tracked storage.
            for v,k in defs.items():
                last_writer.pop(storage(v,k),None)
        inputs={storage(v,defs.get(v,-1)) for a in ins for v in variables(a)}
        parents.append({last_writer[root] for root in inputs if root in last_writer})
        for root in outs:
            if root!='caller-or-unknown':
                last_writer[root]=i

    anchors={}
    backward=placement=='from-join'
    if backward:
        anchors=branch_anchors(parents, (i for i,k in enumerate(kinds) if k=='matrix'), point_writes)
    pairs=[]
    for point,s in enumerate(stmts):
        if kinds[point]!='point':
            continue
        c = call_of(s)
        inputs,outputs = bodies[name(c.func)[:-4]]
        if any(j >= len(c.args) or not isinstance(c.args[j],ast.Name) for j in (*inputs,*outputs)):
            continue
        if len(c.keywords)!=1 or c.keywords[0].arg!='stream':
            continue
        writes = [(name(c.args[j]),definitions[point][name(c.args[j])]) for j in outputs]
        def reusable_output(v,k):
            if k<0 or uses[v,k][0]!=point:
                return False
            if kinds[k]=='alloc':
                return True
            root=storage(v,k)
            return (kinds[k]=='meta' and isinstance(root,tuple) and kinds[root[1]]=='alloc'
                    and isinstance(stmts[k],ast.Assign) and
                    (isinstance(stmts[k].value,ast.Name) or
                     (call_of(stmts[k]) is not None and name(call_of(stmts[k]).func)=='reinterpret_tensor')))
        if not all(reusable_output(v,k) for v,k in writes):
            continue
        reused={storage(v,k) for v,k in writes if kinds[k]!='alloc'}
        if reused & {storage(name(c.args[j]),definitions[point][name(c.args[j])]) for j in inputs}:
            continue
        # Additional arguments (including symbolic lengths) must also be ready.
        ready = {v:k for v,k in definitions[point].items()
                 if v!=name(c.keywords[0].value) and v not in {v for v,_ in writes}}
        wanted={storage(name(c.args[j]),definitions[point][name(c.args[j])]) for j in inputs}
        if backward:
            # Candidate generation starts at the join. Distance in the wrapper
            # only determines which statements need a physical motion proof.
            targets=sorted(anchors.get(point,{}))
        else:
            targets=[]
            for direction in (-1,1):
                at=point+direction
                while 0<=at<len(stmts):
                    kind=kinds[at]
                    if kind=='matrix':
                        targets.append(at)
                        if direction>0:
                            break
                    elif kind not in ('alloc','meta') and not (direction<0 and kind=='point'):
                        break
                    at+=direction
        for at in targets:
            lo,hi=sorted((at,point))
            mid=range(lo+1,hi)
            allowed={'alloc','meta'}
            if at<point:
                allowed.update(('matrix','point'))
                if backward:
                    allowed.add('pure')
            if any(kinds[i] not in allowed for i in mid):
                continue
            if any(k>=lo for k in ready.values()):
                continue
            # out= updates storage even when its SSA name is much older.
            # The point launch can cross these writes only if none touches its
            # input or output (including a second name/view of the same owner).
            crossed_writes=set().union(*(matrix_writes.get(i,set()) for i in range(lo,hi+1)))
            point_outputs={storage(v,k) for v,k in writes}
            if crossed_writes & (wanted | point_outputs):
                continue
            if crossed_writes and any(storage(name(c.args[j]),definitions[point][name(c.args[j])])=='caller-or-unknown'
                    and (name(c.args[j]) not in caller_inputs or definitions[point][name(c.args[j])] != -1)
                    for j in inputs):
                continue
            if at in out_args and point_outputs & {storage(v,k) for v,k in definitions[at].items()}:
                continue
            if at>point and (any(v in variables(call_of(stmts[at])) for v,_ in writes)
                             or any(k>=lo for k in definitions[at].values())):
                continue
            # A prior point may have written an input through another view.
            if any('caller-or-unknown' in point_writes[i] or wanted & point_writes[i]
                   for i in mid if kinds[i]=='point'):
                continue
            alloc=tuple(k for _,k in writes if k>=lo)
            if any(any(j>=lo for j in definitions[k].values()) for k in alloc):
                continue
            if any(any(v in assigned(stmts[i]) and i!=k for i in mid) for v,k in writes):
                continue
            if at>point and any(any(lo<=j<at for j in uses[v,k] if j!=point) for v,k in writes):
                continue
            if reused and any(reused & {storage(v,k) for v,k in definitions[i].items()}
                              for i in range(lo,hi+1) if i!=point and kinds[i] in ('matrix','pure','point')):
                continue
            end=hi
            # A postponed launch can write an older allocation through a view.
            # SSA readiness alone cannot permit a later reader to run before it.
            postponed_writes=set().union(*(point_writes.get(i,set()) | matrix_writes.get(i,set()) for i in mid))
            # The consumer extension runs on the main stream before the join.
            postponed_writes.update(matrix_writes.get(at,set()))
            available=set(writes)
            occupied=set().union(*(set(definitions[i]) | assigned(stmts[i]) for i in range(lo,hi+1)))
            while end+1<len(stmts) and kinds[end+1]=='pure':
                nxt=end+1
                if any(k>=lo and (v,k) not in available for v,k in definitions[nxt].items()):
                    break
                read_roots={storage(v,k) for v,k in definitions[nxt].items()}
                if postponed_writes & read_roots or 'caller-or-unknown' in postponed_writes:
                    break
                if assigned(stmts[nxt]) & occupied:
                    break
                available.update((v,nxt) for v in assigned(stmts[nxt]))
                end=nxt
            size=sum(a.value for a in c.args if isinstance(a,ast.Constant) and type(a.value) is int)
            pairs.append(Pair(lo,end,at,point,alloc,max(1,size)))
    chosen=cover(pairs)
    if not chosen:
        return source,[],{}
    lines=source.splitlines(keepends=True)
    inserts={}
    skip=set()
    records=[]
    for p in chosen:
        s=stmts[p.point]
        m=stmts[p.matrix]
        start,end=stmts[p.lo].lineno,stmts[p.hi].end_lineno
        if start in skip:
            continue
        adjacent = (p.lo and stmts[p.lo-1].end_lineno==start) or (p.hi+1<len(stmts) and stmts[p.hi+1].lineno==end)
        if adjacent and any(st.lineno!=st.end_lineno for st in stmts[max(0,p.lo-1):p.hi+2]):
            continue
        site=site_offset+len(records)
        indent=' '*s.col_offset
        def line(depth,text):
            return indent+'    '*depth+text+'\n'
        def original(node,extra=0):
            if node.lineno==node.end_lineno:
                segment=lines[node.lineno-1].encode()[node.col_offset:node.end_col_offset].decode()
                return [line(extra,segment)]
            return ['    '*extra+x for x in lines[node.lineno-1:node.end_lineno]]
        raw=ast.unparse(call_of(s))
        stream_expr=ast.unparse(call_of(s).keywords[0].value)
        raw=raw.removesuffix('stream='+stream_expr+')')+'stream=get_raw_stream('+str(device)+'))'
        addition=[line(0,f'if _ft_parallel({site}):')]
        for a in p.allocations:
            addition+=original(stmts[a],1)
        # Keep Inductor kernels on the caller's raw stream. Native ATen/XBLAS
        # owns its side-stream handle, allocator, and thread-local device context.
        addition+=[line(1,f'with _ft_fork({device}) as _ft_side:'),
                   line(2,f'if not _ft_matrix_first({site}):'),line(3,raw),
                   line(2,'with torch.cuda.stream(_ft_side):')]
        addition+=original(m,3)
        addition+=[line(2,f'if _ft_matrix_first({site}):'),line(3,raw)]
        result=tensor_base(out_args[p.matrix]) if p.matrix in out_args else name(m.targets[0])
        if not result:
            return source,[],{}
        addition.append(line(2,f'{result}.record_stream(torch.cuda.current_stream({device}))'))
        pair_end=max(p.point,p.matrix)
        for i in range(pair_end+1,p.hi+1):
            addition+=original(stmts[i],2)
        for i in range(p.lo,pair_end+1):
            if i not in {*p.allocations,p.matrix,p.point}:
                addition+=original(stmts[i],1)
        # Inductor emits "view = ...; del old" on a single source line.
        # Splicing an AST interval must execute adjacent statements outside
        # that interval in *both* plans, exactly once.
        prefix=[]
        suffix=[]
        for st in reversed(stmts[:p.lo]):
            if st.end_lineno != start:
                break
            prefix[:0] = original(st)
        for st in stmts[p.hi+1:]:
            if st.lineno != end:
                break
            suffix.extend(original(st))
        addition.append(line(0,'else:'))
        if prefix or suffix:
            for st in stmts[p.lo:p.hi+1]:
                addition+=original(st,1)
        else:
            addition+=['    '+x for x in lines[start-1:end]]
        inserts[start]=prefix+addition+suffix
        skip.update(range(start,end+1))
        records.append(dict(site=site,join_line=end,placement=placement,
                            consumer_line=stmts[anchors[p.point][p.matrix]].lineno if backward else None,
                            legal_matrix_lines=[stmts[q.matrix].lineno for q in pairs if q.point==p.point],
                            join_extension=[name(call_of(stmts[i]).func) for i in range(pair_end+1,p.hi+1)],
                            reused_outputs=[name(carg) for j,carg in enumerate(call_of(s).args)
                                 if j in bodies[name(call_of(s).func)[:-4]][1] and
                                 kinds[definitions[p.point][name(carg)]]!='alloc'],
                            matrix=name(call_of(m).func),matrix_out=ast.unparse(out_args[p.matrix]) if p.matrix in out_args else None,
                            cluster=name(call_of(s).func)[:-4],
                            matrix_line=m.lineno,cluster_line=s.lineno,read_versions=definitions[p.point],
                            allocation_lines=[stmts[k].lineno for k in p.allocations],weight=p.score))
    output=[]
    remap={}
    for i,l in enumerate(lines,1):
        if i==guard.lineno:
            output.append(' '*guard.col_offset +
                          'from triton.experimental.graph_fusion._engine_runtime import parallel as _ft_parallel, fork as _ft_fork, matrix_first as _ft_matrix_first\n')
        remap[i]=len(output)+1
        if i in inserts:
            output+=inserts[i]
        elif i not in skip:
            output.append(l)
    rewritten=''.join(output)
    compile(rewritten,'<engine-cover>','exec')
    return rewritten,records,remap
