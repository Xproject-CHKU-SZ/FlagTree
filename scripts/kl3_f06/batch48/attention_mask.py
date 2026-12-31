"""Realize shared, pure attention masks once per graph, never across requests."""
from contextlib import contextmanager

def realize(graph, report):
    import torch
    from torch.fx import Node
    for mask in graph.nodes:
        if mask.op != "call_function" or mask.target is not torch.ops.aten.where.self or len(mask.users) < 2:
            continue
        val = mask.meta.get("val")
        if not isinstance(val, torch.Tensor) or val.ndim != 4 or not val.is_floating_point():
            continue
        if not all(isinstance(u, Node) and u.op == "call_function"
                   and str(u.target) in ("kl3_f06.vendor_sdpa.default", "kl3_f06.attention.default")
                   and len(u.args) > 3 and u.args[3] is mask for u in mask.users):
            continue
        mask.meta["inductor_realize_to_strides"] = True
        report.append(dict(mask=mask.name, consumers=len(mask.users), dtype=str(val.dtype)))


@contextmanager
def shared_masks(report):
    from torch._inductor import config
    previous = config.post_grad_custom_post_pass

    def mark(graph):
        if previous is not None:
            previous(graph)
        realize(graph, report)

    with config.patch(post_grad_custom_post_pass=mark):
        yield
