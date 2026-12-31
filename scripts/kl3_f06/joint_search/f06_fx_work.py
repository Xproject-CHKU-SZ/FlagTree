"""Cost and storage facts for parallel Linear regions, before FX materialization."""
from math import log1p


def _stride_safe(node):
    """Avoid introducing new strided inputs to reshape or dense layout consumers."""
    import torch
    todo = [node]
    seen = set()
    while todo:
        n = todo.pop()
        if n in seen:
            continue
        seen.add(n)
        for user in n.users:
            if user.op == 'call_method':
                if user.target in ('view', 'reshape', 'flatten', 'unflatten', 'contiguous'):
                    return False
                todo.append(user)
            elif user.op == 'call_function':
                if user.target in (torch.reshape, torch.flatten):
                    return False
                if user.target in (torch.transpose, torch.permute, torch.unsqueeze, torch.squeeze):
                    todo.append(user)
    return True


def projection(nodes, cpu, reads_only):
    """Only inspect static weight dimensions. Never specialize symbolic token counts."""
    from vendor_projections import linear_args, value
    args = [linear_args(n, cpu) for n in nodes]
    if len(args) < 2 or any(a is None or a[0] is not args[0][0] for a in args):
        return None
    weights = [value(a[1]) for a in args]
    k = weights[0].size(1)
    width = weights[0].element_size()
    outputs = tuple(w.size(0) for w in weights)
    # A visible or writable sibling still needs a new, dense allocation.
    views = tuple(reads_only([node]) for node in nodes)
    if any(views) and not all(views):
        views = tuple(ok and _stride_safe(node) for ok, node in zip(views, nodes))
    shared = (len(nodes) - 1) * k * width
    dense = sum(outputs) * width
    kept = sum(n for n, view in zip(outputs, views) if not view) * width
    separate_flops = sum(2 * k * n for n in outputs)
    packed_flops = 2 * k * sum(outputs)
    return dict(k=k, outputs=outputs, item_bytes=width, views=views,
                matmul_flops_per_row=packed_flops, saved_flops_per_row=separate_flops-packed_flops,
                shared_read_bytes_per_row=shared, dense_clone_bytes_per_row=dense,
                retained_clone_bytes_per_row=kept, avoided_storage_per_row=dense-kept)


def cost(site, borrow):
    # Each materialized slice reads and writes its full payload. Packing
    # shares one input read but does not reduce the GEMM arithmetic.
    clones = len(site['outputs']) - (sum(site['views']) if borrow else 0)
    clone_bytes = site['retained_clone_bytes_per_row' if borrow else 'dense_clone_bytes_per_row']
    return dict(saved_flops_per_row=site['saved_flops_per_row'],
                saved_bytes_per_row=site['shared_read_bytes_per_row'] - 2 * clone_bytes,
                saved_calls=len(site['outputs']) - 1 - clones)


def weak_sites(sites):
    weak = 0
    for index, site in sites.items():
        if not site:
            continue
        delta = cost(site, False)
        if all(x <= 0 for x in delta.values()) and any(x < 0 for x in delta.values()):
            weak |= 1 << int(index)
    return weak


def reject(mask, space, weak, timings, scores):
    """Prune only marginal dense packing. Preserve alternative lowering and views."""
    if not mask & weak or mask & (space.direct | space.borrow | space.families.get('delegate', 0)):
        return None
    simpler = mask & ~weak
    # Zero is the original tensor program. Nonempty alternatives must have
    # already passed real validation on the same inputs.
    if simpler and simpler not in timings:
        return None
    # A wider GEMM can still be faster despite no arithmetic or traffic
    # savings. Protect a predicted gain beyond the existing 5% drift band.
    delta = scores[mask] - scores.get(simpler, 0.)
    if delta < -log1p(.05):
        return None
    return dict(reason='no_marginal_saving', reference=hex(simpler),
                removed_regions=hex(mask ^ simpler), predicted_log_delta=delta)
