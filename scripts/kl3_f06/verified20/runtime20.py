"""Supplementary task entry points. No scorer, checkpoint or vendor changes."""
from functools import wraps

import torch
from torch.utils._pytree import tree_flatten, tree_map

from clip_precision import MODEL, REV, pack_clip

QWEN = 'Qwen/Qwen3-Embedding-0.6B'
QREV = '97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3'
CLIP = 'inductor_clip_preserve'
ROPE = 'inductor_qwen_private_rope'


def route(model, revision):
    return {(MODEL, REV): CLIP, (QWEN, QREV): ROPE}.get((model, revision))


def budget(model, entry):
    idx = model['index']
    task, = model['config']['tasks']
    if idx == 3 and task == 'Flickr30kT2IRetrieval':
        return {'encode_texts': 157, 'encode_images': 32, 'forward': 32}[entry]
    if idx == 11 and task == 'MIRACLReranking':
        return 2460
    if idx in (7, 8, 9) and task == 'NanoMSMARCORetrieval':
        return 320
    raise ValueError('Not a pinned supplement task')


def checkpoint_copy(source, snapshot):
    # Reload instead of widening a narrowed candidate. No reference tensors
    # enter either graph or its arguments.
    impl = source.config._attn_implementation
    if impl != 'sdpa' or type(source).__name__ != 'CLIPModel':
        raise ValueError('Unreviewed CLIP attention or architecture')
    copy = type(source).from_pretrained(str(snapshot), local_files_only=True,
                                        attn_implementation=impl).eval().requires_grad_(False).float()
    tensors = dict(source.named_parameters())
    dense = dict(copy.named_parameters())
    assert tensors.keys() == dense.keys()
    for name, orig in tensors.items():
        assert orig.dtype == torch.float32
        if not torch.equal(orig.detach().cpu().view(torch.int32), dense[name].view(torch.int32)):
            raise ValueError('CLIP local snapshot mismatch: ' + name)
    return copy.to(next(source.parameters()).device)


def start_mixed(adapter, roots, source, state):
    if len(roots) != 1 or roots[0] is not adapter.model:
        raise ValueError('Unexpected CLIP adapter roots')
    info = pack_clip(source, (state['model'], state['checkpoint']['revision']), half_projections=True)
    if set(info['fp16_compute']) != {'text_projection', 'visual_projection'}:
        raise ValueError('Expected both terminal projections to use FP16')
    state['clip_storage'] = info
    adapter.model = source
    return [source]


def public_write(value, template, reference):
    """Check raw FP32 and bit-exact terminal FP16 writes before the normal scorer."""
    vals, spec = tree_flatten(value)
    refs, gold = tree_flatten(reference)
    dst, expected = tree_flatten(template)
    assert spec == gold == expected and len(vals) == 8
    result = tree_map(lambda t: t.half(), value)
    writes, actual = tree_flatten(result)
    assert actual == spec
    rows = []
    for i, (x, r, out, y) in enumerate(zip(vals, refs, dst, writes)):
        assert (x.shape, x.layout, x.device) == (out.shape, out.layout, out.device)
        assert x.shape == r.shape and x.dtype == r.dtype == torch.float32
        assert y.dtype == out.dtype == torch.float16
        before = x.detach().cpu()
        after = y.detach().cpu()
        ref = r.detach().cpu()
        assert torch.equal(after.view(torch.int16), before.half().view(torch.int16))
        assert all(torch.isfinite(z).all() for z in (before, after, ref))
        tol = .003 + .003 * ref.abs()
        pre = (before - ref).abs()
        post = (after.float() - ref).abs()
        rows.append(dict(index=i, shape=list(x.shape), elements=x.numel(),
                         pre_outside=int((pre > tol).sum()), post_outside=int((post > tol).sum()),
                         rounding_only=int(((pre <= tol) & (post > tol)).sum()),
                         pre_max=float(pre.max()), post_max=float(post.max()), bitwise=True))
    return result, dict(outputs=rows, pre_passed=not any(x['pre_outside'] for x in rows),
                        reference='independent P800 eager FP32', atol=.003, rtol=.003)


def task_write(fn):
    @wraps(fn)
    def call(*args, **kwargs):
        value = fn(*args, **kwargs)
        return tree_map(lambda x: x.half() if torch.is_tensor(x) and x.dtype == torch.float32 else x, value)
    return call


def lower(policy, state, audit, key, tol):
    import segmented_execution as seg
    capture = state.get('p800_graph_capture')
    if policy == ROPE:
        from rope_alias import protect_rope
        native = seg._native_backend(audit, key, capture)

        def backend(graph, examples):
            count = protect_rope(graph)
            hooks = state.setdefault('rope_rewrites', {})
            hooks[key] = hooks.get(key, 0) + count
            return native(graph, examples)
        return backend
    if policy != CLIP:
        raise ValueError(policy)
    from triton.experimental.graph_fusion import _model_inductor as ind
    compile_graph = ind.inductor_backend(
        tolerance=tol, environment_key=key, audit=audit, precision_policy='preserve_operator',
        precision_options=dict(linear_schedule='native', pointwise_policy='native', require_compiled=True))

    def checked(graph, examples):
        start = len(audit)
        if capture and capture.get('masked_efficient_layouts'):
            from sdpa_layout_compat import use_measured_efficient_layouts
            with use_measured_efficient_layouts(capture):
                result = compile_graph(graph, examples)
        else:
            result = compile_graph(graph, examples)
        if any(item.get('route') == 'original' for item in audit[start:]):
            raise RuntimeError('Uncompiled CLIP graph')
        return result
    return checked


def select(policy, adapter, inputs, validate, tolerance, state, template, reference):
    import segmented_execution as seg
    backend = lower(policy, state, state['audit'], policy + '-public', tolerance)
    fn = seg._compile_forward(adapter.forward, backend=backend, fullgraph=False, dynamic=False)
    out = fn(inputs)
    torch.cuda.synchronize()
    if state.get('clip_storage'):
        out, state['clip_preselection'] = public_write(out, template, reference)
    validate(policy, out, (), {})
    if not state['audit']:
        raise RuntimeError('Missing graph evidence')
    if policy == ROPE and not sum(state.get('rope_rewrites', {}).values()):
        raise RuntimeError('No private RoPE double write captured')
    state['segmented_execution'] = dict(
        public_selection=dict(route=policy),
        segment_routes=[item.get('route') for item in state['audit']])
    return fn, policy
