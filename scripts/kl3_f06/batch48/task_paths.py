"""Use the selected whole-adapter candidate policy for separate task towers.

Task batches can have different shapes and graph boundaries. Their actual
per-graph routes are recorded separately; the outer precision/layout policy
must not silently change between performance measurement and task scoring.
"""
import inspect


def selected_task_backend(seg, ind, state, receipt, tolerance, audit, key):
    policy=receipt.get('selection',{}).get('route')
    capture=state.get('p800_graph_capture')
    if policy=='inductor_checked_outputs':
        return seg.checked_backend(tolerance,audit,key,state['dtype'])
    if policy=='inductor_fp16_residual':
        assert state['dtype']=='float16'
        return seg.residual_backend(tolerance,audit,key)
    native_options={
        'inductor_native':{},
        'inductor_p800_vendor_fp16_linear':{'vendor_fp16_linear':True},
        'inductor_p800_vendor_fp16_gelu':{'vendor_fp16_gelu':True},
        'inductor_p800_vendor_fp16_layernorm':{'vendor_fp16_norm':True},
        'inductor_p800_vendor_fp16_softmax':{'vendor_fp16_softmax':True},
        'inductor_p800_fp16_engine_schedule':{'engine_schedule':True},
    }
    native_options.update(getattr(ind, 'FP16_SCHEDULE_ROUTES', {}))
    if policy in native_options:
        if policy != 'inductor_native' and state.get('dtype') != 'float16':
            raise ValueError('Selected FP16 task path requires a float16 candidate')
        return seg._native_backend(audit,key,capture,
            discover_fp16_islands=state.get('discover_fp16_islands',False),**native_options[policy])
    if policy=='inductor_p800_fp32_islands':
        options={}
        if 'public_fp32_validation' in inspect.signature(ind.guarded_fp16_backend).parameters:
            ref=state.get('candidate_search_reference',{})
            options['public_fp32_validation']=(ref.get('kind')=='p800_eager_fp32'
                and ref.get('uncast_reference') is True and ref.get('public_outputs')=='all')
        lower=ind.guarded_fp16_backend(tolerance=tolerance,audit=audit,environment_key=key,**options)
        if capture and capture.get('masked_efficient_layouts'):
            from sdpa_layout_compat import use_measured_efficient_layouts
            def backend(graph,examples):
                with use_measured_efficient_layouts(capture):return lower(graph,examples)
            return backend
        return lower
    fixed={'inductor_p800_tuned','inductor_p800_row_producers',
           'inductor_p800_subgraph_layout','inductor_p800_consumer_layout',
           'inductor_p800_joint_projection'}
    if state['dtype']=='float32' and policy in fixed:
        return seg.fixed_inductor_backend(tolerance,audit,key,capture,policy=policy)
    if policy is None:
        # Legacy checkpoint-precision configurations have no outer selector.
        return ind.inductor_backend(tolerance=tolerance,audit=audit,environment_key=key)
    raise RuntimeError('Task tower has no matching selected policy: '+str(policy))
