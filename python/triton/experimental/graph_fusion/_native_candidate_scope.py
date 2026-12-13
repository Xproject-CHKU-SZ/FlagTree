"""Select stock Inductor candidates during one P800 compilation."""
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
from functools import cached_property


_active = ContextVar('f06_native_inductor_candidates', default=False)
native_candidates_active = _active.get
_packet_search = ContextVar('f06_fp16_packet_search', default=False)
_packet_sizes = (4096, 8192)


def packet_pointwise(size_hints, triton_meta, *, inductor_meta, filename, **kwargs):
    """Keep Inductor's pointwise menu and cache a choice across all legal tiles."""
    import copy
    from torch._inductor.runtime import triton_heuristics as h

    def decorate(fn):
        # Ask the installed Torch for its original configs before its cache
        # narrows them to the winner of a different menu. cached_autotune
        # consumes both metadata dictionaries, so give this probe private ones.
        stock = h.pointwise(size_hints, copy.deepcopy(triton_meta), filename=filename,
                            inductor_meta=dict(inductor_meta, force_disable_caches=True),
                            **kwargs)(fn)
        configs = list(stock.configs)
        existing = {c.kwargs.get('XBLOCK') for c in configs}
        for block in _packet_sizes:
            if block <= size_hints['x'] and block not in existing:
                config = copy.deepcopy(configs[0])
                config.kwargs['XBLOCK'] = block
                configs.append(config)
        return h.cached_autotune(size_hints, configs, triton_meta=triton_meta,
                                 inductor_meta=inductor_meta, filename=filename,
                                 heuristic_type=h.HeuristicType.POINTWISE)(fn)

    return decorate


@contextmanager
def _packet_scope():
    from unittest.mock import patch
    import sympy
    import torch
    from torch._dynamo.convert_frame import compile_lock
    from torch._inductor.codegen.triton import TritonScheduling
    from torch._inductor.virtualized import V

    with compile_lock:
        class PacketKernel(TritonScheduling.kernel_type):
            @cached_property
            def packet_search(self):
                if (not _packet_search.get() or self.fixed_config or self.inside_reduction
                        or self.no_x_dim or 'y' in self.numels or 'z' in self.numels):
                    return False
                n = self.features.numel
                if not isinstance(n, (int, sympy.Integer)) or n < min(_packet_sizes):
                    return False
                # Smaller FP16/BF16 inputs to a larger iteration domain include
                # broadcast vectors and repeated table reads. Eligibility only
                # adds schedules; it is never a proof of address continuity.
                for node in self.features.scheduler_nodes():
                    for read in node.read_writes.reads:
                        if read.name not in V.graph.graph_inputs and read.name not in V.graph.name_to_buffer and read.name not in V.graph.constants:
                            continue
                        if V.graph.get_dtype(read.name) in (torch.float16, torch.bfloat16):
                            size = V.graph.get_numel(read.name)
                            if isinstance(size, (int, sympy.Integer)) and 1 < size < n:
                                return True
                return False

            def max_block(self, prefix):
                limit = super().max_block(prefix)
                if prefix == 'x' and self.packet_search:
                    # The same limit must control Inductor's mask elision and
                    # index simplification before we offer any larger block.
                    return max(limit, max(_packet_sizes))
                return limit

            def codegen_kernel(self, *args, **kwargs):
                source = super().codegen_kernel(*args, **kwargs)
                marker = '@triton_heuristics.pointwise('
                if self.packet_search and marker in source and self.triton_meta:
                    pointers = [v for v in self.triton_meta['signature'].values()
                                if isinstance(v, str) and v.startswith('*')]
                    if set(pointers) in ({'*fp16'}, {'*bf16'}):
                        import_line = 'from triton.experimental.graph_fusion._native_candidate_scope import packet_pointwise\n'
                        return import_line + source.replace(marker, '@packet_pointwise(', 1)
                return source

        token = _packet_search.set(True)
        try:
            with patch.object(TritonScheduling, 'kernel_type', PacketKernel):
                yield
        finally:
            _packet_search.reset(token)


@contextmanager
def native_candidate_scope(captured, *, checked_embedding=False, packet_search=False):
    if checked_embedding:
        # AOT reconstructs the GraphModule and normalizes placeholder names
        # before hashing. A local name on an existing computation survives.
        # This separates M04's checked inner compiler from an old cached
        # wrapper without changing any operation, input binding or global tag.
        node = next((n for n in captured.graph.nodes if n.op in ('call_function', 'call_module', 'call_method')), None)
        if node is not None:
            node._rename('f06_checked_indexing_v2_' + node.name)
            captured.recompile()
    token = _active.set(True)
    try:
        with _packet_scope() if packet_search else nullcontext():
            yield
    finally:
        _active.reset(token)
