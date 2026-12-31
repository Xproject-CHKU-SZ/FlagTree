"""Additional legal schedules of Inductor-generated kernels, within one session."""
from contextlib import contextmanager
from threading import get_ident
from unittest.mock import patch
import os


def enabled():
    return os.getenv("F06_INDUCTOR_IR") == "1" and os.getenv("F06_IR_LOWERING") == "1"


def extend(hints, configs, signature, metadata, kind):
    if (not configs or not isinstance(hints, dict) or metadata.get("no_x_dim")
            or metadata.get("coordinate_descent_tuning") or metadata.get("are_deterministic_algorithms_enabled")
            or metadata.get("reset_to_zero_arg_names") or metadata.get("tma_descriptor_metadata")
            or not all(set(c.kwargs) == {"XBLOCK"} for c in configs)):
        return configs
    if kind == "PERSISTENT_REDUCTION":
        from triton.experimental.graph_fusion._p800_model_schedule import _row_reduction_configs
        return _row_reduction_configs(hints, configs, metadata.get("reduction_hint"), signature, metadata)
    if (kind != "POINTWISE" or set(hints) != {"x"} or type(hints["x"]) is not int
            or "xnumel" not in signature or any(k.startswith("ks") for k in signature)):
        return configs
    pointers = [t for t in signature.values() if isinstance(t, str) and t.startswith("*")]
    if not pointers or any(t not in ("*fp16", "*fp32", "*bf16") for t in pointers):
        return configs
    from triton import Config
    menu = list(configs)
    seen = {c.kwargs["XBLOCK"] for c in configs}
    # Bound a plane to 64 KiB, and all pointer lanes to 256 KiB. Keep every
    # original config, so a large block is never mandatory on a short row.
    size = max(4 if t == "*fp32" else 2 for t in pointers)
    for rows in (8192, 16384, 32768):
        if rows <= hints["x"] and rows*size <= 65536 and rows*size*len(pointers) <= 262144 and rows not in seen:
            menu.append(Config(dict(XBLOCK=rows), num_warps=4, num_stages=1))
    return menu


def family(source, args):
    # Only specialize launchers. No tensor, symbolic expression, binary or
    # generated kernel is materialized for an individual sequence length.
    pos = getattr(source, "_f06_pos", None)
    if pos is None:
        names = getattr(source.fn, "arg_names", ())
        pos = tuple(i for i, k in enumerate(names) if k in ("xnumel", "r0_numel"))
        source._f06_pos = pos
    if not pos or max(pos) >= len(args):
        return ()
    result = []
    for i in pos:
        n = args[i]
        if type(n) is not int or n <= 0:
            return ()
        result.append(((n-1).bit_length(), n % 64 == 0))
    return tuple(result)


def select_by_size(source, args, kwargs, session, choose):
    key = family(source, args)
    if not key:
        return choose(source, args, kwargs, session.report)
    if not hasattr(source, "_f06_menu"):
        source._f06_menu = tuple(source.launchers)
        source._f06_winners = {}
    old = source.save_cache_hook
    # One Inductor cache record cannot distinguish several live extents.
    source.save_cache_hook = None
    try:
        choose(source, args, kwargs, session.report)
        source._f06_winners[key] = source.launchers[0]
        session.report["generated"][-1]["extent"] = key
    except BaseException:
        source.launchers = list(source._f06_menu)
        raise
    finally:
        source.save_cache_hook = old


def restore(source, args, frozen):
    winners = getattr(source, "_f06_winners", None)
    if not winners:
        return
    key = family(source, args)
    if key in winners:
        if len(source.launchers) != 1 or source.launchers[0] is not winners[key]:
            source.launchers = [winners[key]]
    elif key and not frozen and len(winners) < 16:
        source.launchers = list(source._f06_menu)
    else:
        # Unknown extents after preflight cannot trigger new tuning.
        source.launchers = [next(iter(winners.values()))]


@contextmanager
def schedules():
    if not enabled():
        yield
        return
    from torch._inductor.runtime import triton_heuristics as h
    from torch._inductor.codegen import triton as codegen
    from ft_runtime import _current
    owner = get_ident()
    cached, run = h.cached_autotune, h.CachingAutotuner.run
    assert codegen.TRITON_MAX_BLOCK is h.TRITON_MAX_BLOCK
    old = h.TRITON_MAX_BLOCK["X"]

    def propose(size_hints, configs, triton_meta, heuristic_type, filename=None,
                inductor_meta=None, custom_kernel=False):
        if (owner == get_ident() and not custom_kernel and filename and _current.get() is not None
                and not getattr(_current.get(), "_f06_frozen", False)):
            configs = extend(size_hints, configs, triton_meta.get("signature", {}),
                             inductor_meta or {}, heuristic_type.name)
        return cached(size_hints, configs, triton_meta, heuristic_type, filename, inductor_meta, custom_kernel)

    def launch(self, *args, **kwargs):
        if owner == get_ident() and hasattr(self, "_f06_winners"):
            session = _current.get()
            if session is not None and not kwargs.get("benchmark_run"):
                restore(self, args, getattr(session, "_f06_frozen", False))
        return run(self, *args, **kwargs)

    # Raise the codegen bound *before* any mask is elided. All new XBLOCKs
    # divide this bound. Do not reuse an older graph compiled at a smaller X.
    with patch.object(h, "cached_autotune", propose), patch.object(h.CachingAutotuner, "run", launch):
        h.TRITON_MAX_BLOCK["X"] = max(old, 32768)
        try:
            yield
        finally:
            h.TRITON_MAX_BLOCK["X"] = old
