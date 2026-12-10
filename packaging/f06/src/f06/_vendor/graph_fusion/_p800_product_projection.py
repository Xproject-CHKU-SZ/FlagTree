"""Back-propagate projection output tiles through a private layout change and a batched product."""
import math
import operator
from statistics import median
from typing import NamedTuple

import torch
import triton
import triton.language as tl
from torch import fx

from ._contraction_search import Dot, RegionSearch, pull_tiles, tile_volume
from torch._inductor.lowering import fallback_handler, register_lowering


@triton.jit
def _joint_projection(P, V, W, Bias, Out, H:tl.constexpr, M:tl.constexpr, K:tl.constexpr,
                      D:tl.constexpr, N:tl.constexpr, PS:tl.constexpr, VS:tl.constexpr,
                      WS:tl.constexpr, BS:tl.constexpr, REAL_D:tl.constexpr, HAS_BIAS:tl.constexpr,
                      BM:tl.constexpr, BN:tl.constexpr, BK:tl.constexpr, BD:tl.constexpr):
    pid = tl.program_id(0)
    batch = pid // (triton.cdiv(M, BM) * triton.cdiv(N, BN))
    row = (pid // triton.cdiv(N, BN) % triton.cdiv(M, BM)) * BM + tl.arange(0, BM)
    col = pid % triton.cdiv(N, BN) * BN + tl.arange(0, BN)
    k = tl.arange(0, BK)
    lane = tl.arange(0, BD)
    out = tl.full((BM, BN), 0, tl.float32)
    for head in range(H):
        p = tl.load(P + batch*PS[0] + head*PS[1] + row[:, None]*PS[2] + k[None, :]*PS[3])
        v = tl.load(V + batch*VS[0] + head*VS[1] + k[:, None]*VS[2] + lane[None, :]*VS[3])
        intermediate = tl.dot(p, v, input_precision="ieee", out_dtype=tl.float32)
        if REAL_D < BD:
            intermediate = tl.where(lane[None, :] < REAL_D, intermediate, 0.)
        w = tl.load(W + (head*D + lane[:, None])*WS[0] + col[None, :]*WS[1])
        out = tl.dot(intermediate, w, out, input_precision="ieee", out_dtype=tl.float32)
    if HAS_BIAS:
        out += tl.load(Bias + col*BS)[None, :]
    tl.store(Out + (batch*M + row[:, None])*N + col[None, :], out)


@torch.library.custom_op('flagtree_p800::tiled_product_projection', mutates_args=())
def _projection(p:torch.Tensor, v:torch.Tensor, weight:torch.Tensor, bias:torch.Tensor | None,
                bm:int, bn:int)->torch.Tensor:
    b,h,m,k = p.shape
    d,n = v.shape[-1],weight.shape[0]
    mp, np = triton.cdiv(m,bm)*bm, triton.cdiv(n,bn)*bn
    kp, dp = max(16,triton.next_power_of_2(k)), max(16,triton.next_power_of_2(d))
    def pad(t, padding):
        return torch.nn.functional.pad(t, padding) if any(padding) else t
    pp = pad(p,(0,kp-k,0,mp-m)).contiguous()
    vv = pad(v,(0,dp-d,0,kp-k)).contiguous()
    ww = pad(weight.view(n,h,d),(0,dp-d,0,0,0,np-n)).view(np,h*dp).t().contiguous()
    bb = pad(bias,(0,np-n)) if bias is not None else None
    out = p.new_empty((b,mp,np))
    grid = (b*(mp//bm)*(np//bn),)
    _joint_projection[grid](pp,vv,ww,bb if bb is not None else pp,out,h,mp,kp,dp,np,pp.stride(),vv.stride(),
                           ww.stride(),bb.stride(0) if bb is not None else 0,d,bb is not None,
                           bm,bn,kp,dp,num_warps=4,num_stages=1)
    return out[:,:m,:n].contiguous()


@_projection.register_fake
def _fake(p,v,weight,bias,bm,bn):
    return p.new_empty((p.size(0),p.size(2),weight.size(0)))


project = _projection._opoverload
register_lowering(project,type_promotion_kind=None)(fallback_handler(project,add_to_fallback_set=False))


class Group(NamedTuple):
    nodes: tuple
    weight: str
    bias: str | None
    shape: tuple
    rank: int = 4
    transpose_weight: bool = False


def _linear_inputs(node):
    if node.op != 'call_function':
        return None
    if (node.target not in (torch.nn.functional.linear, torch.ops.aten.linear.default)
            and str(node.target) not in ('_dynamo_workaround.linear', '_dynamo_workaround.linear.default',
                                         'flagtree_p800.precision_linear.default')):
        return None
    if len(node.args) > 3 or node.kwargs.keys() - {'input','weight','bias'}:
        return None
    args = dict(zip(('input','weight','bias'), node.args), **node.kwargs)
    if not isinstance(args.get('weight'), fx.Node):
        return None
    return args.get('input'), args['weight'], args.get('bias')


def _matmul(node):
    return len(node.args) == 2 and not node.kwargs and (
        node.op == 'call_method' and node.target in ('matmul', 'bmm', 'mm') or
        node.op == 'call_function' and node.target in (operator.matmul, torch.matmul, torch.mm, torch.bmm,
            torch.ops.aten.matmul.default, torch.ops.aten.mm.default, torch.ops.aten.bmm.default))


def _reshape(node):
    return (node.op == 'call_method' and node.target in ('view','reshape','flatten','squeeze','unsqueeze') or
            node.op == 'call_function' and node.target in (torch.reshape, torch.flatten, torch.unsqueeze,
                torch.squeeze, torch.ops.aten.view.default, torch.ops.aten.reshape.default,
                torch.ops.aten.flatten.using_ints, torch.ops.aten.unsqueeze.default, torch.ops.aten.squeeze.dim))


def _sink_args(node):
    linear = _linear_inputs(node)
    if linear is not None:
        return (*linear, False)
    if _matmul(node):
        return (*node.args, None, True)


def _canonical_operands(p, v, w, transpose):
    if p.ndim == 2:
        p, v = p[None,None], v[None,None]
    elif p.ndim == 3:
        p, v = p[:,None], v[:,None]
    return p, v, w.t() if transpose else w


def discover(graph):
    from ._model_inductor import _value
    from ._p800_consumer_layout import _dense_copy, _permute_order, _reads_values
    from ._p800_strided_product import can_emit
    layouts, products, sinks = {}, set(), {}
    for node in graph.nodes:
        args = _sink_args(node)
        if args is not None:
            sinks[node] = args
            if _matmul(node):
                products.add(node)
        elif node.args and isinstance(_value(node.args[0]), torch.Tensor):
            order = _permute_order(node, _value(node.args[0]).ndim)
            if order is not None:
                if sorted(order) == list(range(len(order))):
                    layouts[node] = ('permute', order)
            elif _dense_copy(node):
                layouts[node] = ('identity', None)
            elif _reshape(node):
                result = _value(node)
                source = _value(node.args[0])
                if (isinstance(result, torch.Tensor) and result.dtype == source.dtype
                        and all(type(n) is int and n > 0 for n in result.shape)
                        and not any(isinstance(a, torch.dtype) for a in node.args[1:])):
                    layouts[node] = ('reshape', tuple(result.shape))
    search = RegionSearch(graph, lambda n: n in layouts or n in sinks,
                          lambda n: n.op in ('placeholder','get_attr') or _reads_values(n))
    groups = {}
    claimed = set()
    for sink, (activation, weight, bias, transpose) in sinks.items():
        w, out = _value(weight), _value(sink)
        if not isinstance(w,torch.Tensor) or w.ndim != 2 or not isinstance(out, torch.Tensor):
            continue
        private = set(search.producers(sink))
        chain = []
        source = activation
        while source in private and source in layouts:
            chain.append(source)
            source = source.args[0]
        if source not in private or source not in products or source.name in groups:
            continue
        p, v = map(_value, source.args)
        if not (isinstance(p,torch.Tensor) and isinstance(v,torch.Tensor)
                and 2 <= p.ndim == v.ndim <= 4):
            continue
        if not can_emit(p,v,(0,2,1,3),ranks=(2,3,4)):
            continue
        b = p.size(0) if p.ndim>2 else 1
        h = p.size(1) if p.ndim==4 else 1
        m,d = p.size(-2),v.size(-1)
        width,n = w.shape if transpose else (w.size(1),w.size(0))
        inp, bias_value = _value(activation), _value(bias)
        if not (width==h*d and isinstance(inp,torch.Tensor) and inp.shape[-1]==h*d
                and tuple(inp.shape[:-1]) in ((b,m),(b*m,)) and inp.is_contiguous()
                and (bias is None or isinstance(bias_value,torch.Tensor) and bias_value.shape==(n,))
                and all(t.device==p.device and t.dtype==p.dtype and t.layout==torch.strided
                        and not t.is_neg() and not t.is_conj()
                        and all(type(i) is int and i>=0 for i in t.stride())
                        and all(type(i) is int and i>0 for i in t.shape)
                        and sum((s-1)*a for s,a in zip(t.shape,t.stride())) < 2**31
                        for t in ((w,bias_value) if bias is not None else (w,)))
                and out.is_contiguous() and tuple(out.shape)==(*inp.shape[:-1],n)):
            continue
        # Pull the sink's linear element index through every view. A dense
        # copy changes storage, but preserves the logical coordinate. view()
        # rejects a reshape whose index mapping is not affine at this point.
        index = torch.empty(tuple(inp.shape),device='meta')
        try:
            for view in chain:
                op, param = layouts[view]
                if op == 'permute':
                    index = index.permute([param.index(axis) for axis in range(len(param))])
                elif op == 'reshape':
                    index = index.view(tuple(_value(view.args[0]).shape))
        except RuntimeError:
            continue
        expected = (m*h*d,d,h*d,1) if p.ndim==4 else (m*d,d,1)[3-p.ndim:]
        original = _value(source)
        if (not isinstance(original,torch.Tensor) or tuple(index.shape)!=tuple(original.shape)
                or any(size>1 and got!=need for size,got,need in zip(index.shape,index.stride(),expected))):
            continue
        members = (source,*reversed(chain),sink)
        # This emitter consumes the left-hand value once along a private path.
        # RegionSearch may also discover a valid fork for the general dot emitter.
        if (weight in members or bias in members or claimed.intersection(members)
                or any(set(node.users) != {child} for node,child in zip(members,members[1:]))):
            continue
        claimed.update(members)
        names = tuple(node.name for node in members)
        groups[source.name] = Group(names,weight.name,bias.name if bias is not None else None,tuple(out.shape),
                                    p.ndim,transpose)
    return groups


def tile_plans(p, v, w, clusters):
    """Map [rows,columns] at the sink through the head/channel reduction to both upstream operands."""
    b,h,m,k = p.shape
    d,n = v.size(-1),w.size(0)
    kp,dp = max(16,triton.next_power_of_2(k)),max(16,triton.next_power_of_2(d))
    plans = []
    def axis_tiles(extent, minimum):
        width = minimum
        while width <= max(minimum, triton.next_power_of_2(extent)):
            yield width
            width *= 2
    for bm in axis_tiles(m, 16):
        for bn in axis_tiles(n, 32):
            rm,cn = triton.cdiv(m,bm),triton.cdiv(n,bn)
            mp,np = rm*bm,cn*bn
            if max(b*h*mp*kp,b*h*kp*dp,np*h*dp,b*mp*np)>=2**31:
                continue
            # The linear reduction is streamed one head at a time by this emitter.
            demands = pull_tiles((Dot(-1,-2,kp), Dot(0,-3,dp)), 1, (bm,bn))
            inputs = {name: next(iter(demands[ref])) for name,ref in (('p',-1),('v',-2),('weight',-3))}
            live = 4*tile_volume(demands, demands)
            # KL3 unified SDNN SRAM capacity. The backend also checks bank-specific allocation.
            if live>1605632:
                continue
            traffic = 4*(h*sum(math.prod(s) for s in inputs.values())+bm*bn)
            grid = b*rm*cn
            waves = triton.cdiv(grid,max(1,clusters))
            plans.append(dict(tile=(bm,bn),input_tiles=inputs,intermediate=next(iter(demands[0])),head_steps=h,
                              live_bytes=live,bytes_per_block=traffic,grid=grid,waves=waves,score=(traffic+1)*waves))
    ranked = sorted(plans, key=lambda row:row['score'])
    original = [row for row in ranked if row['tile'][0]<=128 and row['tile'][1]<=256][:3]
    # Keep historically reachable shapes. Spend one additional device trial on
    # the best expanded output tile, with repeated producer work priced by waves.
    expanded = [row for row in ranked if row['tile'][0]>128 or row['tile'][1]>256]
    for row in plans:
        bm,bn = row['tile']
        row['producer_instances_per_row_tile'] = triton.cdiv(n,bn)
        row['dot_flops_per_wave_path'] = 2*row['waves']*h*bm*dp*(kp+bn)
    if expanded:
        traffic_floor = min(row['score'] for row in ranked)
        work_floor = min(row['dot_flops_per_wave_path'] for row in ranked)
        ordered = sorted(expanded,key=lambda row:
            row['score']/traffic_floor + row['dot_flops_per_wave_path']/work_floor)
        first = ordered[0]
        first['expanded'] = True
        original.append(first)
        # A costly or unsupported column width must not disqualify every
        # other expansion. Try one different width only if the first fails.
        reserve = next((p for p in ordered[1:] if p['tile'][1] != first['tile'][1]), None)
        if reserve is not None:
            reserve['reserve'] = True
            original.append(reserve)
    return original


def _region(p,v,w,bias,tile,compile_region):
    from ._model_inductor import refresh_graph_metadata
    from ._operator_precision import _linear
    from ._p800_model_schedule import _contiguous
    graph = fx.Graph()
    operands = (p,v,w) if bias is None else (p,v,w,bias)
    args = [graph.placeholder(name) for name in ('p','v','w','bias')[:len(operands)]]
    pa,va,wa = args[:3]
    ba = args[3] if bias is not None else None
    if tile is None:
        mm = graph.call_function(torch.matmul,(pa,va))
        perm = graph.call_method('transpose',(mm,1,2))
        dense = graph.call_function(_contiguous._opoverload,(perm,))
        view = graph.call_method('reshape',(dense,p.size(0),p.size(2),w.size(1)))
        result = graph.call_function(_linear._opoverload,(view,wa,ba))
    else:
        result = graph.call_function(project,(pa,va,wa,ba,*tile))
    graph.output((result,))
    gm = fx.GraphModule({},graph)
    refresh_graph_metadata(gm,list(operands))
    return compile_region(gm,list(operands))


def calibrate(p, v, w, bias, tolerance, compile_region, receipt=None):
    from ._resource_benchmark import paired_end_to_end, raise_if_device_fault
    args = (p, v, w) if bias is None else (p, v, w, bias)
    row = receipt if receipt is not None else {}
    row.update(stage='baseline_compile', current_tile='original')
    original = _region(p, v, w, bias, None, compile_region)
    row['stage'] = 'baseline_run'
    ref, = original(*args)
    reference = ref.cpu()  # Complete this launch before attributing any later failure.
    functions = {'original': original}
    clusters = torch.cuda.get_device_properties(p.device).multi_processor_count
    plans = tile_plans(p, v, w, clusters)
    row.update(clusters=clusters, plans=plans)
    expanded_valid = False
    for plan in plans:
        if plan.get('reserve') and expanded_valid:
            plan['skipped'] = 'first expanded tile validated'
            continue
        bm, bn = plan['tile']
        key = f'{bm}x{bn}'
        row.update(current_tile=key, stage='tile_compile')
        try:
            call = _region(p, v, w, bias, (bm, bn), compile_region)
            row['stage'] = 'tile_run'
            actual, = call(*args)
            cpu = actual.cpu()
            row['stage'] = 'tile_output_check'
            if actual.stride() != ref.stride():
                raise ValueError('joint projection changed the output stride')
            torch.testing.assert_close(cpu, reference, **tolerance, equal_nan=True)
            functions[key] = call
            plan['validated'] = True
            expanded_valid |= plan.get('expanded', False)
        except Exception as exc:
            plan.update(error=repr(exc), failed_stage=row['stage'])
            raise_if_device_fault(exc)

    # A broken asynchronous launch must not be charged to the next geometry's
    # warmup. Complete one geometry's warmup before advancing to the next.
    for key, call in functions.items():
        row.update(current_tile=key, stage='tile_warmup')
        for _ in range(3):
            call(*args)
        torch.cuda.synchronize(p.device)

    def before_measure(key):
        row.update(current_tile=key, stage='tile_timing')

    samples = paired_end_to_end(functions, args, count=12, warmup=0, before_call=before_measure)
    times = {key: median(x) for key, x in samples.items()}
    if not all(math.isfinite(t) and t > 0 for t in times.values()):
        raise ValueError('invalid projection region timing')
    valid = [plan['tile'] for plan in plans if plan.get('validated')]
    tile = min(valid, key=lambda t: times[f'{t[0]}x{t[1]}'], default=None)
    row.update(stage='complete', current_tile=None, median_us=times, samples_us=samples,
               best_joint=tile, winner=min(times, key=times.get))
    return row


def choose(gm, groups, real_args, tolerance, trials, compile_region):
    from ._resource_benchmark import raise_if_device_fault
    by_sink = {group.nodes[-1]:group for group in groups.values()}
    operands = {}
    decisions, selected, wins = {}, {}, {}
    class Measure(fx.Interpreter):
        def run_node(self, node):
            if node.name in groups:
                operands[node.name] = self.fetch_args_kwargs_from_env(node)[0]
            if node.name in by_sink:
                group = by_sink[node.name]
                p,v = operands.pop(group.nodes[0])
                _,w,bias,transpose = _sink_args(node)
                w = self.env[w]
                bias = self.env[bias] if bias is not None else None
                p,v,w = _canonical_operands(p,v,w,transpose)
                key = tuple((t.device,t.dtype,tuple(t.shape),t.stride(),t.storage_offset())
                            for t in (p,v,w,bias) if t is not None)
                if key not in decisions:
                    tensors = [t for t in (p,v,w,bias) if t is not None]
                    row = dict(operands=[list(t.shape) for t in tensors], strides=[list(t.stride()) for t in tensors],
                               offsets=[t.storage_offset() for t in tensors], sites=[list(group.nodes)])
                    trials.append(row)
                    decisions[key] = row
                    try:
                        calibrate(p, v, w, bias, tolerance, compile_region, row)
                    except Exception as exc:
                        row.update(best_joint=None, error=repr(exc))
                        raise_if_device_fault(exc)
                else:
                    row = decisions[key]
                    row['sites'].append(list(group.nodes))
                if row['best_joint'] is not None:
                    selected[group.nodes[0]]=(group,row['best_joint'])
                    if row['winner'] != 'original':
                        wins[group.nodes[0]] = selected[group.nodes[0]]
            return super().run_node(node)
    Measure(gm).run(*real_args)
    return selected,wins


def apply(gm,plan):
    legal = discover(gm.graph)
    nodes = {n.name:n for n in gm.graph.nodes}
    rows=[]
    for start,(group,tile) in plan.items():
        if legal.get(start)!=group:
            raise ValueError('joint tile group changed before lowering')
        first,last=nodes[start],nodes[group.nodes[-1]]
        bias=nodes[group.bias] if group.bias is not None else None
        with gm.graph.inserting_before(last):
            p,v = first.args
            for axis in ((0,0) if group.rank==2 else (1,) if group.rank==3 else ()):
                p = gm.graph.call_function(torch.ops.aten.unsqueeze.default,(p,axis))
                v = gm.graph.call_function(torch.ops.aten.unsqueeze.default,(v,axis))
            weight = nodes[group.weight]
            if group.transpose_weight:
                weight = gm.graph.call_function(torch.ops.aten.t.default,(weight,))
            value=gm.graph.call_function(project,(p,v,weight,bias,*tile))
            if len(group.shape)==2:
                value=gm.graph.call_function(torch.ops.aten.reshape.default,(value,list(group.shape)))
        value.meta=dict(last.meta)
        last.replace_all_uses_with(value)
        for name in reversed(group.nodes):
            gm.graph.erase_node(nodes[name])
        rows.append(dict(kind='joint_product_projection',nodes=list(group.nodes),tile=tile))
    gm.graph.lint()
    gm.recompile()
    return rows
