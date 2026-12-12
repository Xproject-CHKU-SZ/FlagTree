"""Compare whole inference covers and lower cross-engine forks at physical buffer planning."""
from collections import Counter
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
from copy import deepcopy
from functools import wraps
from hashlib import sha256
import operator
import os
from threading import Lock, local
import time

import torch

from ._engine_cover import transform
from ._fork_search import label, search
from ._plan_identity import identity, executable_key
from . import _row_pipeline
from ._row_cost import cost_profile
from ._row_choices import row_choices

_active = ContextVar('flagtree_engine_codegen', default=None)
_parallel = ContextVar('flagtree_engine_parallel', default='single')
_rows = ContextVar('flagtree_rows', default=(0, False))
_state = local()


def row_state():
    return _rows.get()


def row_mode():
    # Cached wrappers from the graph-wide switch use a truth test and compare
    # the return value with "dual". Preserve that ABI for their lifetime.
    mask, dual = row_state()
    if mask:
        return 'dual' if dual else 'single'
    return None

_install = Lock()


def mode_at(site):
    modes = _parallel.get()
    return modes[site] if isinstance(modes, tuple) else modes


def parallel(site=0):
    return mode_at(site) != 'single'


def matrix_first(site=0):
    return mode_at(site) == 'matrix-first'


def _side_stream(device):
    streams = getattr(_state, 'streams', None)
    if streams is None:
        streams = _state.streams = {}
    if device not in streams:
        streams[device] = torch.cuda.Stream(device=device)
    return streams[device]


@contextmanager
def fork(device):
    main = torch.cuda.current_stream(device)
    side = _side_stream(device)
    # Hold both events until the consumer wait retires. Some runtime
    # versions recycle an unreferenced event immediately.
    pending = getattr(_state,'pending',None)
    if pending is None:
        pending = _state.pending = {}
    queue = pending.setdefault(device,[])
    while queue and queue[0][-1].query():
        queue.pop(0)
    if len(queue)>=32:
        queue[0][-1].synchronize()
        queue.pop(0)
    # Dependencies need only a fence. Timing events also issue a clock-read
    # kernel on P800, including on an otherwise idle compute engine.
    ready,done,retired=(torch.cuda.Event(enable_timing=False) for _ in range(3))
    ready.record(main)
    side.wait_event(ready)
    try:
        yield side
    finally:
        done.record(side)
        main.wait_event(done)
        retired.record(main)
        queue.append((ready,done,retired))


def projection_tail(device, pending, lhs, rhs, bias, out, matrix_first):
    """Earlier projections have finished their matrix work on the caller stream."""
    main = torch.cuda.current_stream(device)
    side = _side_stream(device)
    events = getattr(_state, 'projection_events', None)
    if events is None:
        events = _state.projection_events = {}
    ready = events.pop(device, None)
    if ready is None:
        ready = torch.cuda.Event(enable_timing=False)
    ready.record(main)
    side.wait_event(ready)
    try:
        if matrix_first:
            torch.mm(lhs, rhs, out=out)
        with torch.cuda.stream(side):
            for target, vector in pending:
                torch.add(target, vector, out=target)
        if not matrix_first:
            torch.mm(lhs, rhs, out=out)
    finally:
        # Both engines already have their independent work. Drain the vector
        # stream before recycling its event, releasing the operands, or issuing
        # a second Cluster epilogue on main. No reciprocal stream wait is needed.
        side.synchronize()
        events[device] = ready
    torch.add(out, bias, out=out)



def install_codegen():
    from torch._inductor.graph import GraphLowering
    with _install:
        original = GraphLowering.codegen
        if getattr(original,'_flagtree_engine_hook',False):
            return
        @wraps(original)
        def codegen(graph):
            code,rest = original(graph)
            context = _active.get()
            if context is not None and not graph.cpp_wrapper and isinstance(getattr(code,'value',None),str):
                records,pure_calls,placement,signatures,row_records,profile = context
                if placement=='rows':
                    from torch._inductor.runtime.hints import TRITON_MAX_BLOCK
                    offset=sum(len(r.get('sites', ())) for r in row_records)
                    source,region,lines = _row_pipeline.transform(code.value,profile,TRITON_MAX_BLOCK['X'],offset)
                    row_records.append(region)
                    pairs=[]
                elif placement == 'projection-siblings':
                    from ._projection_forks import transform as projection_forks
                    source, pairs, lines = projection_forks(code.value, len(records))
                else:
                    source,pairs,lines = transform(code.value,pure_calls,len(records),placement)
                signatures.append(identity(source))
                if lines:
                    code.value = source
                    code.line_map = [(lines.get(n,n),ctx) for n,ctx in code.line_map]
                    records.extend(pairs)
            return code,rest
        codegen._flagtree_engine_hook = True
        GraphLowering.codegen = codegen


_PURE_P800 = {'model_short_softmax','precision_linear','precision_matmul','vendor_layernorm','vendor_gelu',
                     'retain_storage_round',
                     'pointwise_region','shared_pointwise_region','tile_row','signed_half_mix',
                     'matrix_output_layout','compact_trig_bank','weighted_rectified_log_max',
                     'indexed_contraction'}
# The linear epilogue writes a fresh output, but its vendor plan can issue
# multiple calls. Allow serial replay without assuming a movable single launch.
_REPLAY_ONLY = {'linear_epilogue', 'model_contiguous', 'model_attention_probs', 'model_layernorm',
                'scaled_add_row_softmax', 'tiled_product_projection', 'projection_residual'}


def _inference_attention(node, op):
    """Replay only zero-dropout attention whose RNG/debug outputs are unobserved."""
    if op not in {'scaled_dot_product_attention', '_scaled_dot_product_efficient_attention',
                  '_scaled_dot_product_flash_attention'}:
        return False
    arguments = {arg.name: arg.default_value for arg in node.target._schema.arguments
                 if arg.has_default_value()}
    arguments.update((arg.name, value) for arg, value in zip(node.target._schema.arguments, node.args))
    arguments.update(node.kwargs)
    dropout = arguments.get('dropout_p')
    if type(dropout) not in (float, int) or dropout != 0 or arguments.get('return_debug_mask', False) is not False:
        return False
    return (op == 'scaled_dot_product_attention' or
            all(user.op == 'call_function' and user.target is operator.getitem and
                len(user.args) == 2 and type(user.args[1]) is int and user.args[1] == 0 for user in node.users))


def replay_barriers(gm):
    from . import _p800_broadcast_trig as trig
    from . import _p800_strided_max as maximum
    from ._operator_precision import _LIBRARIES, _REGISTRATION_LOCK
    # These immutable wrappers dispatch exactly to their registered ATen op.
    # Apply the same effects check to that op; a wrapper name is not evidence.
    with _REGISTRATION_LOCK:
        native_targets = {wrapper: op for op, (_, wrapper) in _LIBRARIES.items()}
    pure_wrappers={*trig._trig.values(),trig._mul,trig._add,trig._neg,
                   *maximum._reductions.values(),*maximum._pointwise.values()}
    barriers = {}
    for n in gm.graph.nodes:
        if n.op in ('placeholder','get_attr','output') or n.op=='call_function' and n.target is operator.getitem:
            continue
        target = native_targets.get(n.target, n.target)
        schema=getattr(target,'_schema',None)
        if n.op!='call_function' or schema is None or schema.is_mutable:
            barriers[str(n.target)] = None
            continue
        ns,op=schema.name.split('::',1)
        # Deterministic FX operations may lower to several launches or views.
        # Replay permission alone gives no movable physical-buffer contract.
        if n.target in pure_wrappers or ns=='flagtree_p800' and (op in _PURE_P800 or op in _REPLAY_ONLY):
            continue
        if ns not in ('aten','prims') or not hasattr(target,'tags'):
            barriers[str(n.target)] = None
            continue
        if ns == 'aten' and _inference_attention(n, op):
            continue
        if any('nondeterministic' in str(tag) or 'data_dependent_output' in str(tag) for tag in target.tags):
            barriers[str(n.target)] = None
            continue
        # Replay only deterministic tensor arithmetic, views and factories used by
        # the tile compiler. Other ATen operators can have unmodelled host effects.
        if op not in {'abs','add','sub','mul','div','neg','exp','erf','sigmoid','log','log1p','tanh','rsqrt','sqrt',
                      'embedding','reshape','view','permute','transpose','t','unbind','slice','unsqueeze','squeeze',
                      'expand','clone','alias','contiguous','convert_element_type','iota','arange','full','where',
                      'maximum','minimum','le','lt','eq','ne','logical_not','device_put','broadcast_in_dim',
                      'amax','sum','mean','var','var_mean','cumsum','constant_pad_nd','pow','cos','sin','cat','to','_to_copy','ge','gt',
                      'masked_fill','rsub','max','numpy_T','_unsafe_view','collapse_view','squeeze','split_dim','mm','bmm','matmul','linear','native_layer_norm','_softmax','split','split_with_sizes',
                      'bitwise_not','bitwise_and','bitwise_or','relu','gelu','layer_norm','clamp','clamp_min','addmm','scalar_tensor','view_of'}:
            barriers[str(n.target)] = None
    return list(barriers)


def replay_barrier(gm):
    return next(iter(replay_barriers(gm)), None)


def snapshot(value,inputs):
    from torch.utils._pytree import tree_flatten
    tensors,spec=tree_flatten(value)
    storage={}
    for i,t in enumerate(inputs):
        if isinstance(t,torch.Tensor):
            storage.setdefault(t.untyped_storage()._cdata,('input',i))
    signature=[]
    values=[]
    for i,t in enumerate(tensors):
        if not isinstance(t,torch.Tensor) or t.layout!=torch.strided:
            raise ValueError('Unsupported output contract for engine autotuning')
        key=storage.setdefault(t.untyped_storage()._cdata,('output',i))
        signature.append((t.dtype,t.device,tuple(t.shape),t.stride(),t.storage_offset(),key))
        values.append(t.detach().contiguous().reshape(-1).view(torch.uint8).cpu())
    return (spec,signature),values


def bind(compiled, functions, receipt, force_matrix, identities):
    lock = Lock()
    chosen = []
    fallback = compiled.current_callable
    counts = {cover: len(receipt['covers'][cover]['pairs']) for cover in functions}

    def invoke(key, inputs):
        cover, modes = key
        token = _parallel.set(modes)
        try:
            return functions[cover](inputs)
        finally:
            _parallel.reset(token)

    def calibrate(inputs, stream):
        first = next(iter(functions))
        base = first, ('single',)*counts[first]
        # Warm each distinct binary on the caller stream before timing or
        # comparing a dual-stream plan. Native autotuning has its own events.
        try:
            output_contract, gold = snapshot(invoke(base,list(inputs)),inputs)
        except ValueError:
            receipt['selection_reason'] = 'unsupported_output_contract'
            return base
        valid = {base: True}

        def admit(key):
            if key not in valid:
                value = invoke(key,list(inputs))
                try:
                    shape, values = snapshot(value, inputs)
                    valid[key] = shape == output_contract and all(torch.equal(a,b) for a,b in zip(values,gold))
                except ValueError:
                    valid[key] = False
            return valid[key]



        def measure(key):
            stream.synchronize()
            start = time.perf_counter_ns()
            output = invoke(key,list(inputs))
            stream.synchronize()
            elapsed = (time.perf_counter_ns()-start)/1e6
            del output
            return elapsed

        def signature(key):
            cover,modes=key
            prefix,steps=identities[cover]
            if not steps:
                # An opaque/cached compiler result has no comparable wrapper.
                return ('unobserved', key)
            return prefix,executable_key(steps,modes)

        # Existing fork plans participate alongside row pipelines. Price-ordered
        # row candidates share the same admission, code dedup and final race.
        priced = receipt.get('estimated_graph_us', {})
        ordered = dict(sorted(counts.items(), key=lambda item: (
            0 if item[0] == first else 1, priced.get(item[0], float('inf')))))
        winner = search(ordered,admit,measure,receipt,signature)
        receipt['ineligible_output'] = [label(*k) for k,ok in valid.items() if not ok]
        receipt['options'] = list(dict.fromkeys(label(*k) for k in valid))
        return winner

    def select(inputs):
        if chosen and not torch.cuda.is_current_stream_capturing():
            return invoke(chosen[0],inputs)
        devices = {t.device for t in inputs if isinstance(t,torch.Tensor) and t.is_cuda}
        if len(devices)!=1:
            return fallback(inputs)
        device, = devices
        with torch.cuda.device(device):
            if torch.cuda.is_current_stream_capturing():
                return fallback(inputs)
            with lock:
                if not chosen:
                    if force_matrix:
                        cover = next(iter(functions))
                        winner = cover, ('matrix-first',)*counts[cover]
                    else:
                        winner = calibrate(inputs,torch.cuda.current_stream(device))
                    chosen.append(winner)
                    receipt['selected'] = label(*winner)
                    receipt['site_modes'] = list(winner[1])
            return invoke(chosen[0],inputs)

    compiled.current_callable = select
    return compiled


def _private_edge(producer, consumer):
    # SchedulerBuffer.users includes graph outputs. A single use is private
    # only if it is the consumer reading this buffer, not an alias or mutation.
    from torch._inductor.dependencies import MemoryDep
    if producer.is_template() or consumer.is_template():
        return False
    reads = {dep.name for dep in consumer.read_writes.reads if isinstance(dep, MemoryDep)}
    for buf in producer.get_outputs():
        if (buf.get_name() in reads and len(buf.users) == 1 and not buf.users[0].is_weak and
                not buf.get_aliases() and not buf.get_mutations() and
                buf.users[0].node.get_name() in consumer.get_operation_names()):
            return True
    return False


@contextmanager
def _scheduler_candidates(stats):
    """Rank legal pairs in the active Inductor schedule, preserving its primary score."""
    from torch._inductor.virtualized import V
    original = V.choices

    class Choices:
        def __getattr__(self, name):
            return getattr(original, name)

        def score_fusion(self, scheduler, node1, node2):
            score = original.score_fusion(scheduler, node1, node2)
            private = _private_edge(node1, node2)
            stats['scored_pairs'] += 1
            stats['private_edges'] += int(private)
            return score, private

    with V.set_choices_handler(Choices()):
        yield


def compile_plans(gm,args,kwargs,compiler,audit,*,fuse_graph=True):
    from torch._inductor import config
    if fuse_graph:
        from . import _p800_global_fusion as fusion
    mode=os.environ.get('FLAGTREE_P800_ENGINE_SCHEDULE','auto')
    if mode not in ('auto','dual','single','separate','row-single','row-dual'):
        raise ValueError('Unknown P800 engine schedule '+mode)
    alternatives={'auto':['fused','fused-from-join','materialized','rows'], 'dual':['fused-from-join'],
                  'single':['fused'], 'separate':['materialized'], 'row-single':['rows'], 'row-dual':['rows']}[mode]
    if not fuse_graph and mode == 'auto':
        # Compare placements on the same native FX graph. Materializing a
        # second copy is useful only when the FX tile compiler is in use.
        alternatives = ['fused', 'fused-from-join', 'rows']
    barriers=replay_barriers(gm)
    barrier=next(iter(barriers), None)
    safe_replay=barrier is None
    if not safe_replay and mode=='auto':
        alternatives=['fused']
    shared = False
    if mode == 'auto' and safe_replay and not config.cpp_wrapper and any(
            n.target == torch.ops.aten.constant_pad_nd.default for n in gm.graph.nodes):
        from ._p800_encoder_io import repeated_padding, share_attention_inputs
        shared = next(repeated_padding(gm.graph), None) is not None
        if shared:
            alternatives.append('shared-mask')
    if mode == 'auto' and safe_replay and not config.cpp_wrapper and any(
            n.target == torch.ops.aten.addmm.default for n in gm.graph.nodes):
        from ._p800_linear_epilogue import fp16_row_bias_pass, fp16_row_bias_sites
        if next(fp16_row_bias_sites(gm.graph), None) is not None:
            alternatives.append('vector-bias')
            alternatives.append('shared-projections' if shared else 'projection-siblings')
    install_codegen()
    result=None
    functions={}
    identities={}
    profile=cost_profile() if 'rows' in alternatives else {}
    record=dict(kind='engine_cover',mode=mode,physical_only=not fuse_graph,
                fx_code_sha256=sha256(gm.code.encode()).hexdigest(),
                fx_targets=dict(Counter(str(n.target) for n in gm.graph.nodes if n.op.startswith('call_'))),
                replayable=safe_replay,replay_barrier=barrier,replay_barriers=barriers,covers={})
    original = torch.fx.GraphModule(gm,deepcopy(gm.graph)) if len(alternatives)>1 else None
    for cover in alternatives:
        if (cover == 'materialized' and 'fused' in record['covers'] and
                record['covers']['fused'].get('tile_families') == 0):
            # Same FX graph and local placement. Keep the other physical placements.
            record['covers'][cover] = dict(duplicate_of='fused')
            continue
        module=gm if cover==alternatives[0] else torch.fx.GraphModule(original,deepcopy(original.graph))
        shared_nodes = 0
        if cover in ('shared-mask', 'shared-projections'):
            shared_nodes = share_attention_inputs(module.graph, pack=True)
            module.graph.lint()
            module.recompile()
        rows=fusion.fuse_graph(module,materialize=cover=='materialized') if fuse_graph else []
        pairs=[]
        pure_calls = set()
        for node in module.graph.nodes:
            schema = getattr(node.target,'_schema',None)
            if schema is not None and schema.name.removeprefix('flagtree_p800::') in _PURE_P800:
                if not schema.is_mutable and all(a.alias_info is None for a in schema.returns):
                    pure_calls.add('torch.ops.'+str(node.target))
        placement='from-join' if cover=='fused-from-join' else 'local'
        sig=[];row_records=[]
        if cover=='rows':
            placement='rows'
        if cover in ('projection-siblings', 'shared-projections'):
            placement='projection-siblings'
        token=_active.set((pairs,pure_calls,placement,sig,row_records,profile)
                          if mode in ('dual','auto','row-single','row-dual') else None)
        ctx=torch._guards.TracingContext.try_get() if result is not None else None
        if ctx is not None:
            # AOT consumes one set of output strides. The alternative retains
            # its own layout on CompiledFxGraph and is checked against it below.
            original_strides=ctx.output_strides
            ctx.output_strides=None
        try:
            patches = dict(fx_graph_cache=False, fx_graph_remote_cache=False)
            bias_nodes = []
            has_bias = cover in ('vector-bias', 'projection-siblings', 'shared-projections')
            if has_bias:
                patches['post_grad_custom_post_pass'] = fp16_row_bias_pass(config.post_grad_custom_post_pass, bias_nodes)
            stats = dict(scored_pairs=0, private_edges=0)
            with config.patch(patches), (_scheduler_candidates(stats) if fuse_graph else nullcontext()):
                binary=compiler(module,*args,**kwargs)
        except Exception as exc:
            if result is None:
                raise
            record['covers'][cover]=dict(rejected='compile_failed',error=type(exc).__name__)
            continue
        finally:
            if ctx is not None:
                ctx.output_strides=original_strides
            _active.reset(token)
        if result is None:
            result=binary
            if audit is not None:
                audit.setdefault('graph_fusion',[]).extend(rows)
        record['covers'][cover]=dict(pairs=pairs)
        if shared_nodes:
            record['covers'][cover]['eliminated_attention_pads'] = shared_nodes
        if has_bias:
            record['covers'][cover]['fp16_row_bias_nodes'] = bias_nodes
            if not bias_nodes:
                continue
        if fuse_graph:
            plan = next(r for r in rows if r['kind'] == 'global_plan')
            record['covers'][cover].update(global_plan_score=plan['score'], tile_families=plan['tile_families'],
                                           scheduler=stats)
        if not callable(getattr(binary,'current_callable',None)):
            return result
        if binary is not result and (binary.mutated_input_idxs or binary.output_strides!=result.output_strides):
            record['covers'][cover]['rejected']='output_stride_or_mutation'
            continue
        # Bound tensors or custom objects can differ even with identical source.
        bindings=tuple((attr,tuple(sorted((str(k),id(v)) for k,v in (getattr(binary,attr,None) or {}).items())))
                       for attr in ('constants','torchbind_constants'))
        abi=(bindings,repr(binary.output_strides),tuple(binary.mutated_input_idxs))
        if cover=='rows':
            record['row_graphs']=row_records
            active=[r for r in row_records if r.get('sites')]
            if not active:
                if mode.startswith('row-'):
                    record['selected']='fused/single'
                continue
            choices = row_choices(active)
            record['row_choices'] = choices
            record['estimated_graph_us'] = {'fused': sum(r['estimated_graph_us']['off'] for r in active)}
            record['estimated_graph_us'].update({k: v['estimated_us'] for k,v in choices.items()})
            def variant(fn, choice):
                state = (choice['mask'], choice['mode']=='dual')
                def run(inputs):
                    token = _rows.set(state)
                    try:
                        return fn(inputs)
                    finally:
                        _rows.reset(token)
                return run
            if mode.startswith('row-'):
                binary.current_callable = variant(binary.current_callable,choices['rows-'+mode[4:]])
                record['selected'] = mode
            else:
                for key,choice in choices.items():
                    record['covers'][key] = dict(pairs=[])
                    functions[key] = variant(binary.current_callable,choice)
                    identities[key] = ((abi,choice['mode'],choice['mask']),sig)
        else:
            functions[cover] = binary.current_callable
            identities[cover]=(abi,sig)
    if audit is not None:
        audit.setdefault('graph_fusion',[]).append(record)
    if mode.startswith('row-'):
        return result
    if (mode in ('single','separate') or not safe_replay and mode=='auto'
            or result.mutated_input_idxs or
            len(functions)==1 and not record['covers'][next(iter(functions))]['pairs']):
        record['selected']=next(iter(functions))+'/single'
        record['site_modes']=['single']*len(record['covers'][next(iter(functions))]['pairs'])
        record['options']=[record['selected']]
        return result
    return bind(result, functions, record, mode=='dual', identities)
