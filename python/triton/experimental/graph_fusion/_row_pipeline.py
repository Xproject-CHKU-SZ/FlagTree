"""Generate and rank row pipelines on the physically scheduled tile graph."""
import ast
from bisect import bisect_left
from dataclasses import dataclass
from math import prod
from hashlib import sha256

from ._engine_cover import assigned, call_of, name, variables, matrix_out
from ._row_tiles import inspect
from ._row_cost import resolve_costs


@dataclass
class Region:
    nodes: tuple
    blocks: int
    serial: float
    dual: float
    base: float

    @property
    def gain(self):
        return self.base-self.dual


def windows(stmts, tiles, alias, allocs, escaping=()):
    root=lambda v:alias.get(v,v)
    uses={}
    for i,s in enumerate(stmts):
        for v in variables(s):
            uses.setdefault(root(v),set()).add(i)
    # Build candidate edges from producer/consumer access, independently of the
    # textual distance between their launches. Physical legality is checked below.
    producer = {}
    consumers = {}
    # External out= pairs have already been proven in program order against
    # versioned physical views, with no intervening memory operation.
    pending = None
    for tile in tiles.values():
        if tile.materialized:
            if tile.engine == 'matrix':
                pending = tile
            elif pending is not None:
                yield (pending,tile)
                pending = None
            continue
        for v, axis in zip(tile.inputs, tile.axes):
            src = producer.get(root(v))
            if axis == 0 and src is not None:
                consumers.setdefault(src, set()).add(tile.index)
        producer[root(tile.out)] = tile.index

    def can_extend(prev, node):
        if prev.out in escaping or node.layout.shape[:-1] != prev.layout.shape[:-1]:
            return False
        if any(j > node.index for j in uses.get(prev.out, ())):
            return False
        for st in stmts[prev.index+1:node.index]:
            c = call_of(st)
            if isinstance(st, ast.Delete) and all(isinstance(a, ast.Name) for a in st.targets):
                continue
            if isinstance(st, ast.Assign) and len(st.targets)==1 and isinstance(st.value,ast.Name) and root(st.value.id)==prev.out:
                continue
            if c and name(c.func) in ('assert_size_stride','assert_alignment') and root(name(c.args[0]))==prev.out:
                continue
            if c and name(c.func)=='get_raw_stream' and assigned(st)=={'stream0'}:
                continue
            if c and name(c.func)=='empty_strided_cuda' and st is allocs.get(node.out):
                continue
            return False
        return True

    for start in tiles.values():
        if start.materialized:
            continue
        pending = [(start,)]
        while pending:
            chain = pending.pop()
            for index in sorted(consumers.get(chain[-1].index, ())):
                node = tiles[index]
                if can_extend(chain[-1], node):
                    extended = (*chain, node)
                    if any(n.engine != start.engine for n in extended):
                        yield extended
                    pending.append(extended)


def waves(nodes, blocks):
    for step in range(len(nodes)+blocks-1):
        yield [(s,step-s) for s in range(len(nodes)) if 0<=step-s<blocks]


def estimate(nodes, blocks, costs):
    full=[costs['stages'][x.key] for x in nodes]
    launch=costs['launch_us']
    chunk=[max(t-launch,0)/blocks+launch for t in full]
    serial=dual=0.0
    for wave in waves(nodes,blocks):
        loads={e:sum(chunk[s] for s,b in wave if nodes[s].engine==e) for e in ('matrix','cluster')}
        serial+=sum(loads.values())
        dual+=max(loads.values())+(costs['fork_us'] if min(loads.values()) else 0)
    if nodes[-1].engine=='matrix' or (nodes[-1].materialized and not nodes[-1].uses_out):
        # Concatenating fresh functional results needs a read and a write.
        itemsize = nodes[-1].element_bytes or costs['element_bytes']
        merge=launch+2*prod(nodes[-1].layout.shape)*itemsize/costs['copy_bytes_per_us']
        serial+=merge
        dual+=merge
    return Region(nodes,blocks,serial,dual,sum(full))


def choose(regions, maximize_count=False):
    items=sorted(regions,key=lambda r:(r.nodes[-1].index,r.nodes[0].index,r.blocks))
    ends=[r.nodes[-1].index for r in items]
    best=[(0, 0.)]; links=[]
    for i,r in enumerate(items):
        prev=bisect_left(ends,r.nodes[0].index,0,i)
        value=(best[prev][0]+int(maximize_count), best[prev][1]+r.gain)
        links.append(prev if value>best[-1] else None)
        best.append(max(value,best[-1]))
    selected=[]
    i=len(items)
    while i:
        if links[i-1] is None:
            i-=1
        else:
            selected.append(items[i-1]); i=links[i-1]
    return selected[::-1]


def graph_key(tiles, guard):
    # Opaque launches, waits and allocation lifetimes also affect the whole
    # graph baseline. Exclude file paths and source locations from the key.
    # ast.dump changes its treatment of empty fields between CPython versions.
    # Use only populated semantic fields for offline/target interoperability.
    def structural(value):
        if isinstance(value, ast.AST):
            return (type(value).__name__, tuple((k,structural(v)) for k,v in ast.iter_fields(value)
                                                if v is not None and v != []))
        if isinstance(value,list):
            return tuple(structural(v) for v in value)
        return value
    signature = repr(structural(guard)) + ' '.join(x.key for x in tiles.values())
    return sha256(signature.encode()).hexdigest()


def _materialized_pair(emit, stmts, nodes, site, blocks, device):
    matrix, point = nodes
    operation = call_of(stmts[matrix.index])
    unary = call_of(stmts[point.index])
    out = ast.unparse(matrix_out(stmts[matrix.index]))
    source = ast.unparse(unary.args[0])
    rows = point.layout.shape[0] // blocks
    # A reshape from [M, N] to [batch, seq, N] slices M by seq rows per batch.
    matrix_rows = rows * prod(point.layout.shape[1:-1])
    scalar_kwargs = [f'{kw.arg}={ast.unparse(kw.value)}' for kw in operation.keywords if kw.arg!='out']
    unary_kwargs = [f'{kw.arg}={ast.unparse(kw.value)}' for kw in unary.keywords if kw.arg!='out']
    chunks = [f'_ft_y_{site}_{b}' for b in range(blocks)]

    def project(b,depth):
        args = list(matrix.inputs)
        args[-2] = f'{args[-2]}.narrow(0, {b*matrix_rows}, {matrix_rows})'
        dst = f'{out}.narrow(0, {b*matrix_rows}, {matrix_rows})'
        emit(depth,f'{matrix.op}({", ".join(args+scalar_kwargs+["out="+dst])})  # ft_row {site} 0 {b} matrix')

    def activate(b,depth):
        view = f'{source}.narrow(0, {b*rows}, {rows})'
        tag=f'  # ft_row {site} 1 {b} cluster'
        if point.uses_out:
            emit(depth,f'{point.op}({view}, out={point.out}.narrow(0, {b*rows}, {rows}))'+tag)
        else:
            emit(depth,f'{chunks[b]} = {point.op}({", ".join([view,*unary_kwargs])})'+tag)

    for st in stmts[matrix.index+1:point.index]:
        if isinstance(st,ast.Assign):
            emit(1,ast.unparse(st))
    project(0,1)
    for b in range(1,blocks):
        emit(1,'if _ft_dual:')
        emit(2,f'with _ft_row_fork({device}) as _ft_side:  # ft_wave {site} {b}')
        emit(3,'with torch.cuda.stream(_ft_side):')
        project(b,4)
        activate(b-1,3)
        emit(1,'else:')
        project(b,2)
        activate(b-1,2)
    activate(blocks-1,1)
    if not point.uses_out:
        emit(1,f'{point.out} = torch.cat(({", ".join(chunks)}), dim=0)')
        emit(1,'del '+', '.join(chunks))
    for stmt in stmts[matrix.index+1:point.index]:
        if isinstance(stmt,ast.Delete):
            emit(1,ast.unparse(stmt))


def transform(source, profile, max_block, site_offset=0):
    scan=inspect(source)
    if scan is None:
        return source,{},{}
    guard,device,tiles,alias,allocs=scan
    profile=resolve_costs(tiles,profile)
    baseline=profile.get('graphs',{}).get(graph_key(tiles,guard))
    measured_baseline=baseline is not None
    if baseline is None:
        # Opaque work is common to every alternative and cancels in ranking.
        baseline=sum(profile['stages'][n.key] for n in tiles.values())
    stmts=guard.body
    regions=[]
    for chain in windows(stmts,tiles,alias,allocs,guard.external_reads):
        if any(x.key not in profile['stages'] for x in chain):
            continue
        for blocks in (2,4):
            if chain[0].layout.shape[0]%blocks:
                continue
            batch=chain[0].layout.shape[0]//blocks
            if any((stride*batch)%16 for node in chain for stride in node.row_strides):
                continue
            # A mask-free Grid1D kernel is safe on an aligned subgrid only.
            # Every legal XBLOCK is a power of two bounded by backend metadata.
            if any(x.extent and (x.extent//blocks)%max_block for x in chain):
                continue
            regions.append(estimate(chain,blocks,profile))
    selected=choose(regions)
    if not selected and regions:
        # Retain one counterfactual for calibration even when the incumbent ranks first.
        selected=[max(regions,key=lambda r:r.gain)]
    if not selected:
        return source,dict(reason='no_legal_window',candidates=0),{}
    # Keep every old decision representable, including its counterfactual on
    # an all-negative graph. Fill uncovered independent intervals so additional
    # sites can be switched on even when their predicted gain is negative.
    legacy = {r.nodes[0].index for r in selected}
    ends = [r.nodes[-1].index for r in selected]
    def disjoint(r):
        i = bisect_left(ends, r.nodes[0].index)
        return i == len(selected) or r.nodes[-1].index < selected[i].nodes[0].index
    extras = choose([r for r in regions if disjoint(r)], maximize_count=True)
    selected = sorted(selected + extras, key=lambda r: r.nodes[0].index)
    lines=source.splitlines(keepends=True); edits={};records=[]
    for site,r in enumerate(selected, site_offset):
        nodes=r.nodes; first=stmts[nodes[0].index];last=stmts[nodes[-1].index]
        begin,end=first.lineno,last.end_lineno
        # Never replace only one statement of a semicolon-separated source line.
        if any(s.lineno<=end and s.end_lineno>=begin for s in [*stmts[:nodes[0].index],*stmts[nodes[-1].index+1:]]):
            return source,{'reason':'shared_source_line'},{}
        nest=' '*first.col_offset
        code=[]
        def emit(depth,txt):
            code.append(nest+'    '*depth+txt+'\n')
        emit(0,f'if _ft_enabled & {1 << site}:')
        if nodes[0].materialized:
            _materialized_pair(emit,stmts,nodes,site,r.blocks,device)
            emit(0,'else:')
            code.extend('    '+line for line in lines[begin-1:end])
            edits[begin]=(end,code)
            records.append(dict(site=site,legacy=nodes[0].index in legacy,blocks=r.blocks,
                                batch_rows=nodes[0].layout.shape[0]//r.blocks,shape=nodes[0].layout.shape,
                                stages=[dict(engine=n.engine,op=n.op,key=n.key,line=stmts[n.index].lineno)
                                        for n in nodes],base_us=r.base,single_us=r.serial,dual_us=r.dual))
            continue
        emit(1,f'stream0 = get_raw_stream({device})')
        for n in nodes:
            if n.engine=='cluster' and allocs[n.out].lineno>=begin:
                emit(1,ast.unparse(allocs[n.out]))
        batch=nodes[0].layout.shape[0]//r.blocks
        results={}
        def stage(s,b,depth,side=False):
            n=nodes[s]; args=[]
            for v,axis in zip(n.inputs,n.axes):
                root=alias.get(v,v)
                args.append(results.get((root,b),f'{v}.narrow(0, {b*batch}, {batch})' if axis==0 else v))
            tag=f'  # ft_row {site} {s} {b} {n.engine}'
            if n.engine=='matrix':
                var=f'_ft_r_{site}_{s}_{b}'
                emit(depth,f'{var} = {n.op}({", ".join(args)})'+tag)
                results[n.out,b]=var
            else:
                out=f'{n.out}.narrow(0, {b*batch}, {batch})'
                emit(depth,f'{n.op}({", ".join([*args,out,str(n.extent//r.blocks)])}, stream=stream0)'+tag)
                results[n.out,b]=out
        for w,wave in enumerate(waves(nodes,r.blocks)):
            matrices=[sb for sb in wave if nodes[sb[0]].engine=='matrix']
            points=[sb for sb in wave if nodes[sb[0]].engine=='cluster']
            if matrices and points:
                emit(1,'if _ft_dual:')
                emit(2,f'with _ft_row_fork({device}) as _ft_side:  # ft_wave {site} {w}')
                emit(3,'with torch.cuda.stream(_ft_side):')
                for s,b in matrices: stage(s,b,4)
                for s,b in matrices: emit(3,f'{results[nodes[s].out,b]}.record_stream(torch.cuda.current_stream({device}))')
                for s,b in points: stage(s,b,3)
                emit(1,'else:')
                for s,b in matrices+points: stage(s,b,2)
            else:
                for s,b in wave: stage(s,b,1)
        terminal=nodes[-1]
        if terminal.engine=='matrix':
            emit(1,f'{terminal.out} = torch.cat(({", ".join(results[terminal.out,b] for b in range(r.blocks))}), dim=0)')
        tmp=[results[n.out,b] for n in nodes if n.engine=='matrix' for b in range(r.blocks)]
        internal={n.out for n in nodes[:-1]}
        external_del=[t.id for st in stmts[nodes[0].index:nodes[-1].index]
                      if isinstance(st,ast.Delete) for t in st.targets
                      if alias.get(t.id,t.id) not in internal]
        point_tmp=[n.out for n in nodes[:-1] if n.engine=='cluster']
        cleanup=list(dict.fromkeys(tmp+external_del+point_tmp))
        if cleanup:emit(1,'del '+', '.join(cleanup))
        # The baseline may delete its last alias just outside the region.
        # Only dead Python names are restored; no device storage is retained.
        dead=sorted({t.id for st in stmts[nodes[-1].index+1:] if isinstance(st,ast.Delete)
                     for t in st.targets if isinstance(t,ast.Name) and alias.get(t.id,t.id) in internal})
        if dead:emit(1,' = '.join(dead+['None']))
        emit(0,'else:')
        code.extend('    '+line for line in lines[begin-1:end])
        edits[begin]=(end,code)
        records.append(dict(site=site,legacy=nodes[0].index in legacy,blocks=r.blocks,batch_rows=batch,shape=nodes[0].layout.shape,
                            stages=[dict(engine=n.engine,op=n.op,key=n.key,line=stmts[n.index].lineno) for n in nodes],
                            base_us=r.base,single_us=r.serial,dual_us=r.dual))
    head=guard.lineno
    output=[];remap={};skip=0
    for i,line in enumerate(lines,1):
        remap[i]=len(output)+1
        if i==head:
            output.append(' '*guard.col_offset+'from triton.experimental.graph_fusion._engine_runtime import row_state as _ft_rows, fork as _ft_row_fork\n')
            output.append(' '*guard.col_offset+'_ft_enabled, _ft_dual = _ft_rows()\n')
        if i in edits:
            skip,added=edits[i];output.extend(added)
        elif i>skip:output.append(line)
    result=''.join(output);compile(result,'<row-tiles>','exec')
    selected=[r for r in selected if r.nodes[0].index in legacy]
    estimates={'off':baseline,'single':baseline+sum(r.serial-r.base for r in selected),
               'dual':baseline-sum(r.gain for r in selected)}
    return result,dict(sites=records,candidates=len(regions),estimated_graph_us=estimates,
                       baseline_source='measured' if measured_baseline else 'modeled_plus_common_opaque_offset',
                       ranked=sorted(estimates,key=estimates.get)),remap
