"""F06 host scheduling. Both routes use the same unmodified device operator provider."""
from contextlib import ExitStack
import time

import torch
from torch.fx.experimental import _config as shape_config

from shape_binding import guarded
from vendor_projections import VendorPacked, combine, linear_args, sibling_groups

EAGER = 'vendor_eager'
GROUPED = 'vendor_grouped_linear'


def forbid_generated_kernels():
    """Install once in the isolated worker, before importing the model or any candidate."""
    from triton.compiler.compiler import CompiledKernel
    from triton.runtime.jit import JITFunction

    def disabled(*args, **kwargs):
        raise RuntimeError('Generated kernels are disabled in the vendor-only worker')

    JITFunction.run = disabled
    CompiledKernel._init_handles = disabled
    CompiledKernel.run = disabled
    # No fallback through Inductor, including its externally cached FX graphs.
    import torch._inductor
    from torch._inductor import compile_fx
    torch._inductor.compile = disabled
    compile_fx.compile_fx = disabled


def vendor_graph(graph, examples, *, audit, cpu=False):
    """Dynamo supplies an FX graph. Return ordinary eager FX, with no kernel lowering."""
    groups = list(sibling_groups(list(graph.graph.nodes), cpu))
    for number, (nodes, _) in enumerate(groups):
        args = [linear_args(n, cpu) for n in nodes]
        name = '_vendor_parallel_' + str(number)
        while hasattr(graph, name):
            name += '_'
        combine(graph, nodes, args, name, VendorPacked())
    if groups:
        graph.graph.lint()
        graph.recompile()
    audit.append(dict(widths=[len(nodes) for nodes, _ in groups],
                      saved_linear_calls=sum(len(nodes)-1 for nodes, _ in groups)))
    return graph.forward


class VendorSelection:
    def __init__(self, *, cpu=False):
        self.cpu = cpu
        self.methods = {}
        self.graphs = []
        self.entries = {}
        self.route = None

    def bind(self, modules):
        def backend(graph, examples):
            return vendor_graph(graph, examples, audit=self.graphs, cpu=self.cpu)
        for i, module in enumerate(modules):
            if module.training:
                raise ValueError('Expected frozen inference modules')
            metrics = dict(calls=0, warm=0, without_graph=0, builds=[], cold=[],
                           module=type(module).__qualname__)
            self.entries[str(i)] = metrics
            self.methods[module] = guarded(module.forward, backend, metrics)

    def wrap(self, fn):
        def call(*args, **kwargs):
            with ExitStack() as stack:
                stack.enter_context(shape_config.patch(use_duck_shape=False))
                stack.enter_context(torch._dynamo.config.patch(
                    assume_static_by_default=True, automatic_dynamic_shapes=False,
                    specialize_float=True, specialize_int=True, fail_on_recompile_limit_hit=True))
                for module, optimized in self.methods.items():
                    if 'forward' in vars(module):
                        stack.callback(setattr, module, 'forward', vars(module)['forward'])
                    else:
                        stack.callback(delattr, module, 'forward')
                    module.forward = optimized
                return fn(*args, **kwargs)
        return call

    def tower(self, adapter, entry, audit):
        if self.route not in (EAGER, GROUPED):
            raise ValueError('Unverified vendor policy')
        fn = getattr(adapter, entry)
        audit.append(dict(route=self.route, entry=entry, state='selected'))
        # Both towers use the same tensor entries observed in the public call.
        # Any other operation is left on the untouched vendor model.
        return self.wrap(fn) if self.route == GROUPED else fn

    def counts(self):
        return dict(graphs=len(self.graphs),
                    calls=sum(m['calls'] for m in self.entries.values()),
                    warm=sum(m['warm'] for m in self.entries.values()),
                    without_graph=sum(m['without_graph'] for m in self.entries.values()))

    def select(self, adapter, entries, inputs, validate, tolerance, state, sync, **kwargs):
        from triton.experimental.graph_fusion._whole_model_selection import ModelRoute, select_whole_model
        start = time.perf_counter()
        self.bind((entries or {}).values())
        routes = {EAGER: ModelRoute(adapter.forward)}
        if self.methods:
            routes[GROUPED] = ModelRoute(self.wrap(adapter.forward))
        record = {}

        def measure(call):
            samples = []
            sync()
            for _ in range(3):
                then = time.perf_counter()
                call(inputs)
                sync()
                samples.append(time.perf_counter() - then)
            return samples

        selected = select_whole_model(routes, validation_inputs=[((inputs,), {})],
                                      validate=validate, measure=measure, record=record,
                                      preferred=EAGER, measure_on_validation_inputs=True)
        self.route = record['route']
        if self.route not in routes or routes[self.route].call is not selected:
            raise RuntimeError('Unexpected candidate from F06')
        elapsed = time.perf_counter() - start
        state['audit'].append(dict(route=self.route, state='selected', provider='vendor',
                                   graphs=self.graphs))
        state['segmented_execution'] = dict(segment_routes=[self.route], cold_seconds=elapsed,
            compile_and_first_forward_seconds=elapsed, public_selection=record)
        return selected, self.route
