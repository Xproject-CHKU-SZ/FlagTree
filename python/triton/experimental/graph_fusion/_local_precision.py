"""Cold, bounded precision refinement starting with the original dtype model.

Source tensors supply unrounded values, never a second graph or reference
forward. Precision regions keep their original Python operations. Every
compiled implementation still needs the external complete-output validator.
"""
import copy
import math
import operator
import time

import torch
from torch.utils._pytree import tree_flatten, tree_unflatten


def _state(model):
    return dict(list(model.named_parameters(remove_duplicate=False)) +
                list(model.named_buffers(remove_duplicate=False)))


def _inference_snapshot(x):
    from ._resource_benchmark import _tensor_bytes
    metadata = (x.dtype, x.device, x.shape, x.stride(), x.storage_offset(), x.data_ptr())
    return metadata, _tensor_bytes(x).clone()


def _input_changed(tensor, state):
    if isinstance(state, int):
        return tensor._version != state
    metadata, contents = _inference_snapshot(tensor)
    return metadata != state[0] or not torch.equal(contents, state[1])


def _observe_region_state(active, state, reads):
    # Inference tensors have no version counters. Comparing the final
    # bytes alone misses writes that restore the old value, including
    # through a view. Observe mutable dispatcher arguments during the
    # cold example forward only, before capture or candidate execution.
    from torch.utils._python_dispatch import TorchDispatchMode

    # Direct .weight reads have no module call boundary. Observe them
    # with the same dispatch mode as the input write guard so that the
    # dispatcher never needs to install a nested guard from a pre-hook.
    state_ids = {id(t) for t in state.values() if t.is_floating_point()}

    class ObserveState(TorchDispatchMode):
        def __torch_dispatch__(self, func, types, args=(), kwargs=None):
            kwargs = kwargs or {}
            reads.update(id(t) for t in tree_flatten((args, kwargs))[0] if id(t) in state_ids)
            if func._schema.is_mutable:
                for index, argument in enumerate(func._schema.arguments):
                    if argument.alias_info is None or not argument.alias_info.is_write:
                        continue
                    target = args[index] if index < len(args) else kwargs.get(argument.name)
                    for value in tree_flatten(target)[0]:
                        if not isinstance(value, torch.Tensor):
                            continue
                        for path, calls in active.items():
                            if any(torch._C._is_alias_of(value, t) for call in calls for t, _ in call):
                                raise ValueError('Precision-region mutates its input: '+path)
            return func(*args, **kwargs)

    return ObserveState()


def _selected_elements(space, selected):
    # A tied storage object is bound once, even across region boundaries.
    state = (space.original[n] for key in selected for n in space.groups[key]['tensors'])
    return sum({id(v): v.numel() for v in state}.values())


class _InputBoundary(torch.nn.Module):
    def __init__(self, module, contract, promoted):
        super().__init__()
        self.region = module
        self.contract = contract
        self.promoted = promoted

    def forward(self, *args, **kwargs):
        values, spec = tree_flatten((args, kwargs))
        expected, dtypes = self.contract
        if spec != expected or len(values) != len(dtypes):
            raise ValueError('Precision-region input structure changed; recalibrate')
        for i, dtype in enumerate(dtypes):
            if dtype is not None:
                value = values[i]
                if not isinstance(value, torch.Tensor) or not value.is_floating_point():
                    raise ValueError('Precision-region input kind changed')
                target = torch.float32 if self.promoted else dtype
                if value.dtype != target:
                    values[i] = value.to(dtype=target)
        prepared, keywords = tree_unflatten(values, spec)
        # No return cast: adjacent promoted regions share FP32 intermediates.
        # The next native region restores its own captured input contract.
        return self.region(*prepared, **keywords)


class LocalPrecisionSpace:
    @classmethod
    def from_arithmetic_capture(cls, model, *, graphs, arithmetic, **kwargs):
        """Use the original operator contracts at every P800 search entry."""
        if arithmetic['domain'] == 'not_p800':
            return cls(model, **kwargs)
        from ._arithmetic_boundaries import ArithmeticBoundaryError
        try:
            return cls(model, **kwargs, _captured_graphs=graphs or None, granularity='operator',
                       arithmetic_reviewed_sdk=arithmetic.get('runtime', {}).get('matched', False))
        except ArithmeticBoundaryError as exc:
            # These source bindings are optional. The untouched model remains
            # a candidate with its own preprocessing, guards and output gate.
            kwargs['record'].update(state='no_equivalent_local_baseline', native_baseline_error=str(exc))
            return None

    def __init__(self, model, *, source_tensors, prepare, source_prepare,
                 validation_inputs, record, granularity='block', _captured_graphs=None,
                 arithmetic_reviewed_sdk=None):
        if model.training or torch.is_grad_enabled() or any(p.requires_grad for p in model.parameters()):
            raise ValueError('Local precision search requires frozen inference')
        if not validation_inputs or not callable(source_prepare):
            raise ValueError('Original unrounded preprocessing and examples are required')
        if granularity not in ('block', 'operator'):
            raise ValueError('Unknown precision-region granularity')
        self.model, self.prepare = model, source_prepare
        self.native_prepare = prepare
        self.validation_inputs = validation_inputs
        self.sources = dict(source_tensors)
        self.original = _state(model)
        self.record = record
        if arithmetic_reviewed_sdk is not None and type(arithmetic_reviewed_sdk) is not bool:
            raise ValueError('Arithmetic SDK review must be a bool or None')
        self.arithmetic_reviewed_sdk = arithmetic_reviewed_sdk
        self.arithmetic_contracts = None
        self.promotable_parents = None
        self.groups, self.contracts, self.boundaries = {}, {}, set()
        # Only coalesce exact aliases with a proven common FP32 source.
        # Merely equal rounded values do not prove that two masters agree.
        aliases = {}
        for name, value in self.original.items():
            if value.is_floating_point():
                aliases.setdefault(id(value), []).append(name)
        tied = [names for names in aliases.values() if len(names) > 1]
        for names in tied:
            source = self.sources.get(names[0])
            if source is None or any(self.sources.get(n) is not source for n in names):
                raise ValueError('Tied state requires a shared original FP32 source: ' + str(names))
        for name, value in self.original.items():
            if not value.is_floating_point():
                continue
            source = self.sources.get(name)
            if (not isinstance(source, torch.Tensor) or source.dtype != torch.float32 or
                    source.shape != value.shape or source.device != value.device or source.requires_grad):
                raise ValueError('Missing frozen original FP32 source: '+name)
            if not torch.equal(value, source.to(dtype=value.dtype)):
                raise ValueError('Source is not the original value of captured state: '+name)

        def visit(path, module):
            children = list(module.named_children())
            repeated = isinstance(module, (torch.nn.ModuleList, torch.nn.Sequential))
            has_repeated = any(isinstance(v, (torch.nn.ModuleList, torch.nn.Sequential))
                               for v in module.modules() if v is not module)
            names = [n for n, v in self.original.items() if v.is_floating_point() and
                     (n.startswith(path+'.') if path else True)]
            if path and names and not repeated and not has_repeated:
                own_state = list(module.named_parameters(recurse=False)) + list(module.named_buffers(recurse=False))
                state_children = any(any(v.is_floating_point() for v in
                    list(child.parameters()) + list(child.buffers())) for _, child in children)
                # Preserve modules mixing direct state and child operations:
                # their internal functional dtype joins need an explicit
                # boundary before they can safely be split further.
                refine = (granularity == 'operator' and state_children and
                          not any(v.is_floating_point() for _, v in own_state))
                if not refine:
                    self.groups[path] = dict(kind='module', path=path, tensors=names,
                                             coarse=path.split('.')[0])
                    return
                self.boundaries.add(path)
            for name, value in list(module.named_parameters(recurse=False)) + list(module.named_buffers(recurse=False)):
                if value.is_floating_point():
                    full = path+'.'+name if path else name
                    self.groups['state:'+full] = dict(kind='state', path=full,
                        tensors=[full], coarse='state:'+full)
            for name, child in children:
                visit(path+'.'+name if path else name, child)
        visit('', model)
        # named_children and direct state iterators deduplicate aliases.
        # Retain all qualified names for selection and provenance.
        owners = {name: key for key, group in self.groups.items() for name in group['tensors']}
        for names in tied:
            key = next(k for n in names if (k := owners.get(n)) is not None)
            for n in names:
                if n not in owners:
                    self.groups[key]['tensors'].append(n)
                    owners[n] = key
        assert set(owners) == {n for n, v in self.original.items() if v.is_floating_point()}
        reads = set()
        handles, active_inputs = [], {}
        def observe(path):
            def hook(module, args, kwargs):
                values, spec = tree_flatten((args, kwargs))
                contract = (spec, tuple(v.dtype if isinstance(v, torch.Tensor) and v.is_floating_point()
                                        else None for v in values))
                if path in self.contracts and self.contracts[path] != contract:
                    raise ValueError('Precision-region contract varies across calls: '+path)
                self.contracts[path] = contract
                tensors = [v for v in values if isinstance(v, torch.Tensor)]
                try:
                    versions = [(v, _inference_snapshot(v) if torch.is_inference(v) else v._version)
                                for v in tensors]
                except RuntimeError as exc:
                    raise ValueError('Cannot verify precision-region input mutation: '+path) from exc
                active_inputs.setdefault(path, []).append(versions)
            return hook
        def check_effects(path):
            def hook(module, args, kwargs, result):
                versions = active_inputs[path].pop()
                if any(_input_changed(v, state) for v, state in versions):
                    raise ValueError('Precision-region mutates its input: '+path)
                values, _ = tree_flatten(result)
                if any(isinstance(v, torch.Tensor) and v.is_floating_point() and
                       any(torch._C._is_alias_of(v, x) for x, _ in versions) for v in values):
                    raise ValueError('Precision-region returns a floating input alias: '+path)
            return hook
        try:
            paths = {k:g['path'] for k,g in self.groups.items() if g['kind']=='module'}
            paths.update({path:path for path in self.boundaries})
            for key, path in paths.items():
                handles.append(model.get_submodule(path).register_forward_pre_hook(observe(key), with_kwargs=True))
                handles.append(model.get_submodule(path).register_forward_hook(check_effects(key), with_kwargs=True))
            for args, kwargs in validation_inputs:
                prepared, keywords = prepare(*args, **kwargs)
                with _observe_region_state(active_inputs, self.original, reads):
                    result = model(*prepared, **keywords)
                    del result
        finally:
            for handle in handles:
                handle.remove()
        self.boundaries.intersection_update(self.contracts)
        direct, inactive = [], []
        self.inactive_names = set()
        for key, group in list(self.groups.items()):
            if group['kind'] != 'module' or key in self.contracts:
                continue
            if any(id(self.original[n]) in reads for n in group['tensors']):
                # Keep functional state access intact. A wrapper would hide
                # .weight, or invent an input contract that does not exist.
                group['kind'] = 'state'
                direct.append(key)
            else:
                # No call and no observed tensor use in any validation input.
                # Keep the original module and bindings outside this search.
                self.inactive_names.update(group['tensors'])
                inactive.append(key)
                del self.groups[key]
        record.update(direct_state_regions=direct, inactive_regions=inactive, tied_state_names=tied)
        # Infer same-dtype joins from the original captured graph, before any
        # precision changes. For example, two projection outputs may meet at
        # an unwrapped final matmul. Their precision must be chosen together.
        from ._model import enable_vendor_capture
        from ._source_precision import module_path
        enable_vendor_capture()
        self.joints, joins = [], []
        for names in tied:
            regions = {owners[n] for n in names if owners[n] in self.groups}
            if len(regions) > 1:
                self.joints.append(regions)
                joins.append(dict(operator='tied_state', tensors=names, regions=sorted(regions)))
        same_dtype = {torch.matmul, torch.mm, torch.bmm, operator.matmul, torch.cat, torch.stack,
                      torch.nn.functional.scaled_dot_product_attention,
                      torch.ops.aten.mm.default, torch.ops.aten.bmm.default,
                      torch.ops.aten.matmul.default, torch.ops.aten.cat.default, torch.ops.aten.stack.default}
        def inspect_graph(gm, inputs):
            origins = {}
            for node in gm.graph.nodes:
                path = module_path(node)
                owner = next((key for key, group in self.groups.items() if group['kind']=='module' and
                              (path == group['path'] or path.startswith(group['path']+'.'))), None)
                upstream = set().union(*(origins.get(n,set()) for n in node.all_input_nodes))
                origins[node] = {owner} if owner is not None else upstream
                if owner is None and node.op=='call_function' and node.target in same_dtype and len(upstream)>1:
                    self.joints.append(upstream)
                    joins.append(dict(node=node.name,operator=str(node.target),regions=sorted(upstream)))
            return gm.forward
        self.captured_graphs = []
        if _captured_graphs is not None:
            for graph in _captured_graphs:
                inspect_graph(graph, None)
            self.captured_graphs = list(_captured_graphs)
        else:
            def capture_graph(gm, inputs):
                self.captured_graphs.append(gm)
                return inspect_graph(gm, inputs)
            captured = torch.compile(model, backend=capture_graph, fullgraph=True)
            for args, kwargs in validation_inputs:
                prepared, keywords = prepare(*args, **kwargs)
                result = captured(*prepared, **keywords)
                del result
            del captured
        record.update(source='original_dtype_module_structure', source_forward_used=False,
            granularity=granularity,
            refined_input_boundaries=sorted(self.boundaries),
            unrounded_state_verified=True, input_mutation_and_output_alias_checked=True,
            groups=copy.deepcopy(self.groups),
            same_dtype_joins=joins,
            native_input_contracts={k:[str(d) for d in v[1]] for k, v in self.contracts.items()},
            selected_regions=[], trials=[])
        if arithmetic_reviewed_sdk is not None:
            from ._arithmetic_boundaries import arithmetic_contract
            self.arithmetic_contracts = [arithmetic_contract(gm, reviewed_sdk=arithmetic_reviewed_sdk)
                                         for gm in self.captured_graphs]
            # A split container can carry residuals or masks past a selected
            # child. Widen its ingress only with a proof for the whole scope.
            # Children still choose their own input and parameter precision.
            kinds = {path: set() for path in self.boundaries}
            for gm, contract in zip(self.captured_graphs, self.arithmetic_contracts):
                paths = {node.name: module_path(node) for node in gm.graph.nodes}
                for row in contract:
                    path = paths[row['node']]
                    while path:
                        if path in kinds:
                            kinds[path].add(row['arithmetic'])
                        path = path.rpartition('.')[0]
            self.promotable_parents = {path for path, arithmetic in kinds.items() if arithmetic == {'fp32'}}
            record['native_parent_inputs'] = sorted(self.boundaries-self.promotable_parents)
            record['arithmetic_boundary_checks'] = []
        # Zero changes must reproduce the captured application, including its
        # input narrowing. This prevents preprocessing from biasing screening.
        from ._arithmetic_boundaries import ArithmeticBoundaryError
        def verify_native():
            baseline = self.build(())
            for args, kwargs in validation_inputs:
                low_args, low_kw = prepare(*args, **kwargs)
                raw_args, raw_kw = self.prepare(*args, **kwargs)
                actual, original = baseline(*raw_args, **raw_kw), model(*low_args, **low_kw)
                try:
                    torch.testing.assert_close(actual, original, atol=0, rtol=0)
                except AssertionError as mismatch:
                    if self.arithmetic_contracts is None:
                        raise
                    raise ArithmeticBoundaryError('Zero-promotion output differs from native') from mismatch
        try:
            verify_native()
        except ArithmeticBoundaryError as exc:
            if self.arithmetic_contracts is None or self.prepare is self.native_prepare:
                raise
            # Source input can reach a functional FP16 operation before the
            # first module boundary. Keep that input native while searching
            # for independently promotable parameters farther downstream.
            record['source_input_rejected'] = str(exc)[:500]
            self.prepare = self.native_prepare
            verify_native()
        record['input_precision'] = 'original_preprocessing' if self.prepare is self.native_prepare else 'source_preprocessing'
        record['zero_promotion_bitwise_equal'] = True

    def refined(self, selected, record):
        """Refine structure from the original dtype model, never from an FP32 graph."""
        fine = LocalPrecisionSpace(self.model, source_tensors=self.sources,
            prepare=self.native_prepare, source_prepare=self.prepare,
            validation_inputs=self.validation_inputs, record=record, granularity='operator',
            _captured_graphs=self.captured_graphs, arithmetic_reviewed_sdk=self.arithmetic_reviewed_sdk)
        promoted = {name for key in self.close_selected(selected) for name in self.groups[key]['tensors']}
        seed = {key for key, group in fine.groups.items() if set(group['tensors']) <= promoted}
        covered = {name for key in seed for name in fine.groups[key]['tensors']}
        if covered != promoted - fine.inactive_names:
            raise ValueError('Refined precision groups must partition the original promoted state')
        return fine, fine.close_selected(seed)

    def close_selected(self, selected):
        selected = set(selected)
        while True:
            previous = set(selected)
            for joint in self.joints:
                if joint & selected:selected.update(joint)
            if selected == previous:return selected

    def remove_regions(self, selected, removed):
        return set(selected)-self.close_selected(removed)

    def build(self, selected):
        selected = self.close_selected(selected)
        if selected-set(self.groups):
            raise ValueError('Undiscovered precision region')
        # Copy structure, not full checkpoint storage. Only selected region
        # bindings change; the caller's original model remains untouched.
        memo = {id(v): v for v in self.original.values()}
        for key in selected:
            for name in self.groups[key]['tensors']:
                original = self.original[name]
                if memo[id(original)] is not original:
                    continue
                value = self.sources[name]
                if isinstance(original, torch.nn.Parameter) and not isinstance(value, torch.nn.Parameter):
                    value = torch.nn.Parameter(value, requires_grad=False)
                memo[id(original)] = value
        model = copy.deepcopy(self.model, memo)
        wrappers = {}
        for key, group in self.groups.items():
            if group['kind'] != 'module':
                continue
            path = group['path']; parent, _, field = path.rpartition('.')
            container = model.get_submodule(parent) if parent else model
            child = container._modules[field]
            if id(child) not in wrappers:
                wrappers[id(child)] = _InputBoundary(child, self.contracts[key], key in selected).eval()
        # Shared child modules must remain identical through every access.
        for parent in list(model.modules()):
            for name, child in parent._modules.items():
                if id(child) in wrappers:
                    parent._modules[name] = wrappers[id(child)]
        # Wrapping leaves alone leaves raw source inputs on residual bypasses.
        # Preserve each split parent's original boundary when all descendants
        # stay native; promote its residual stream only with a selected child.
        for path in sorted(self.boundaries, key=lambda p:p.count('.'), reverse=True):
            parent, _, field = path.rpartition('.')
            container = model.get_submodule(parent) if parent else model
            can_promote = self.promotable_parents is None or path in self.promotable_parents
            promoted = can_promote and any(self.groups[key]['path'].startswith(path+'.') for key in selected)
            container._modules[field] = _InputBoundary(container._modules[field],
                self.contracts[path], promoted).eval()
        model.eval().requires_grad_(False)
        if self.arithmetic_contracts is not None:
            from ._arithmetic_boundaries import verify_candidate_boundaries
            verify_candidate_boundaries(model, prepare=self.prepare,
                validation_inputs=self.validation_inputs, contracts=self.arithmetic_contracts,
                reviewed_sdk=self.arithmetic_reviewed_sdk, record=self.record['arithmetic_boundary_checks'])
        return model


def discover_local_precision_profiles(space, *, output_template, validation_inputs,
                                      validate, score, record, max_trials=64, progress=None):
    """Expand precision from zero, then refine only the newly selected regions.

    Coarse proposals are disjoint discovered branches. Once a complete-output
    pass is found, divide-and-test can restore native subregions. Failed native
    screens are not proofs about compiled accuracy. No source-model graph or
    hardcoded layer whitelist is used, and no probe is an admitted route.
    """
    from ._whole_model_selection import output_cast_like
    if type(max_trials) is not int or max_trials < 1 or not callable(score):
        raise ValueError('A finite trial budget and external precision score are required')
    started = time.perf_counter(); cache = {}; names = list(space.groups)
    def evaluate(selected, phase):
        key = tuple(sorted(space.close_selected(selected)))
        if key in cache:
            return cache[key]
        if len(record['trials']) >= max_trials:
            return None
        name = 'local_precision_probe_'+str(len(record['trials']))
        from ._arithmetic_boundaries import ArithmeticBoundaryError
        try:
            candidate = space.build(key)
        except ArithmeticBoundaryError as exc:
            row = dict(name=name, phase=phase, selected=list(key), passed=False,
                       arithmetic_boundary_passed=False, errors=[str(exc)], rank=None)
            record['trials'].append(row); cache[key] = row
            if progress: progress()
            return row
        passed = True; errors = []; ranks = []
        for args, kwargs in validation_inputs:
            prepared, keywords = space.prepare(*args, **kwargs)
            output = output_cast_like(candidate(*prepared, **keywords), output_template)
            try:
                validate(name, output, args, kwargs)
            except (AssertionError, ValueError) as exc:
                passed = False; errors.append(str(exc)[:1000])
            rank = tuple(float(x) for x in score(name))
            if not rank or not all(math.isfinite(x) and x >= 0 for x in rank):
                raise ValueError('Precision ranking must contain finite nonnegative metrics')
            ranks.append(rank)
            del output
        row = dict(name=name, phase=phase, selected=list(key), passed=passed,
                   rank=list(max(ranks)), errors=errors,
                   promoted_state_elements=_selected_elements(space, key))
        record['trials'].append(row);cache[key]=row
        del candidate
        if progress: progress()
        return row
    accepted = set(); initial = evaluate(accepted, 'original_dtype')
    record['original_passed'] = initial['passed']
    if initial['passed']:
        record.update(state='original_dtype_already_passed', seconds=time.perf_counter()-started)
        return []
    coarse = {}
    for key, group in space.groups.items():
        coarse.setdefault(group['coarse'], set()).add(key)
    passing = None
    while coarse and len(record['trials']) < max_trials:
        proposals = []
        split = False
        for coarse_key, group in list(coarse.items()):
            if group <= accepted:continue
            row = evaluate(accepted | group, 'expand_from_original_dtype')
            if row is not None and row.get('arithmetic_boundary_passed', True):
                proposals.append((coarse_key, group, row))
            elif row is not None:
                # A coarse region may mix proven FP32 and protected native
                # operations. Retry its discovered leaves, keeping captured
                # same-dtype joins intact through close_selected().
                coarse.pop(coarse_key)
                if len(group) > 1:
                    for key in sorted(group):
                        coarse[coarse_key + '::' + key] = {key}
                    split = True
                    record.setdefault('arithmetic_splits', []).append(
                        dict(group=coarse_key, regions=sorted(group)))
        if not proposals and split:
            continue
        if not proposals: break
        chosen, group, row = min(proposals, key=lambda x:(not x[2]['passed'], x[2]['rank'], x[2]['promoted_state_elements']))
        accepted = set(row['selected']); coarse.pop(chosen)
        record.setdefault('expansions', []).append(dict(group=chosen, selected=sorted(accepted), passed=row['passed']))
        if row['passed']:
            passing = row;break
    if passing is None:
        record.update(state='no_passing_local_profile', selected_regions=sorted(accepted),
                      seconds=time.perf_counter()-started, budget_exhausted=len(record['trials']) >= max_trials)
        return []
    pending = [tuple(k for k in names if k in accepted)]
    while pending and len(record['trials']) < max_trials:
        group = pending.pop(0)
        row = evaluate(space.remove_regions(accepted,group), 'restore_native_subregions')
        if row is None: break
        if row['passed']:
            accepted = set(row['selected']);passing=row
        elif len(group)>1:
            middle = len(group)//2;pending[:0]=[group[:middle],group[middle:]]
    record.update(state='local_profiles_ready', selected_regions=sorted(accepted),
                  seconds=time.perf_counter()-started, budget_exhausted=bool(pending),
                  screening_failure_is_not_compiled_rejection=True)
    return [dict(selected=sorted(accepted), origin=passing['name'],
                 source='original_dtype_with_local_source_bindings')]


def compile_source_local_candidate(model, prepare, source_model, source_prepare, inputs, *,
                                   output_template, reference, tolerance, record, audit):
    """Recover accuracy on a replay-safe original-dtype graph using frozen checkpoint values."""
    from ._model_pipeline import compile_pipeline
    from ._model_precision import compare_model_outputs
    from ._arithmetic_search import inspect_model_arithmetic
    if type(model) is not type(source_model) or model is source_model:
        raise ValueError('Local precision requires matching independent model structures')
    examples = [((inputs,), {})]
    arithmetic = record['arithmetic_search'] = {}
    graphs = inspect_model_arithmetic(model, prepare=prepare, validation_inputs=examples, record=arithmetic)
    # This is the recovery sibling of the native candidate. Even if the
    # latter failed validation, that does not authorize changing its math.
    if not graphs or not arithmetic.get('fp32_nodes'):
        record.update(state='no_verified_fp32_compute', selected_regions=[], trials=[])
        return None
    source = _state(source_model)
    space = LocalPrecisionSpace.from_arithmetic_capture(model, graphs=graphs, arithmetic=arithmetic,
        source_tensors=source, prepare=prepare, source_prepare=source_prepare, validation_inputs=examples, record=record)
    if space is None:
        return None
    scores = {}
    def validate(name, output, args, kwargs):
        rows = []
        try:
            compare_model_outputs(output, reference, tolerance, output_template=output_template,
                                  records=rows, uncast_reference=True)
        finally:
            scores[name] = (sum(not r['passed'] for r in rows),
                            sum(r.get('elements_outside_uncast_tolerance', 0) for r in rows),
                            sum(r.get('max_finite_absolute_error', 0.) for r in rows))
    profiles = discover_local_precision_profiles(space, output_template=output_template,
        validation_inputs=examples, validate=validate, score=scores.__getitem__, record=record, max_trials=96)
    if not profiles:
        return None
    candidate = space.build(profiles[0]['selected'])
    return compile_pipeline(candidate, prepare=space.prepare, output_template=output_template,
                            tolerance=tolerance, environment_key='p800-source-local-precision',
                            precision_policy='preserve_operator', resource_policy='cluster',
                            precision_options=dict(linear_schedule='native', weight_layout='auto', pointwise_policy='generated',
                                                   arithmetic_boundaries=dict(contracts=space.arithmetic_contracts,
                                                                              reviewed_sdk=space.arithmetic_reviewed_sdk),
                                                   require_compiled=True), audit=audit)


def refine_local_precision_profiles(space, seed, *, output_template, validation_inputs,
                                    validate, score, record, max_trials=64, progress=None):
    """Restore smaller native regions, retaining one failed screen for compilation.

    A native screen is a search heuristic, not the compiled numerical contract.
    The caller retains its original coarse route and validates every resulting
    compiled route. Q/K/V and other captured same-dtype joins remain indivisible.
    """
    from ._whole_model_selection import output_cast_like
    if type(max_trials) is not int or max_trials < 1:
        raise ValueError('A finite refinement budget is required')
    record['trials'] = []
    cache = {}
    started = time.perf_counter()

    def evaluate(selected):
        selected = space.close_selected(selected)
        key = tuple(sorted(selected))
        if key in cache:
            return cache[key]
        if len(record['trials']) >= max_trials:
            return None
        name = 'operator_precision_probe_' + str(len(record['trials']))
        from ._arithmetic_boundaries import ArithmeticBoundaryError
        try:
            candidate = space.build(selected)
        except ArithmeticBoundaryError as exc:
            row = dict(name=name, selected=list(key), passed=False,
                       arithmetic_boundary_passed=False, errors=[str(exc)], rank=None)
            record['trials'].append(row); cache[key] = row
            if progress: progress()
            return row
        passed, ranks, errors = True, [], []
        for args, kwargs in validation_inputs:
            values, keywords = space.prepare(*args, **kwargs)
            output = output_cast_like(candidate(*values, **keywords), output_template)
            try:
                validate(name, output, args, kwargs)
            except (AssertionError, ValueError) as exc:
                passed = False
                errors.append(str(exc)[:1000])
            rank = tuple(float(x) for x in score(name))
            if not rank or not all(math.isfinite(x) and x >= 0 for x in rank):
                raise ValueError('Precision ranking must be finite and nonnegative')
            ranks.append(rank)
            del output
        row = dict(name=name, selected=list(key), passed=passed, rank=list(max(ranks)), errors=errors,
                   promoted_state_elements=_selected_elements(space, key))
        record['trials'].append(row)
        cache[key] = row
        del candidate
        if progress:
            progress()
        return row

    accepted = space.close_selected(seed)
    passing = evaluate(accepted)
    if not passing['passed']:
        record.update(state='refined_seed_failed', seconds=time.perf_counter()-started)
        return []
    pending = [tuple(sorted(accepted))]
    while pending and len(record['trials']) < max_trials:
        group = pending.pop(0)
        row = evaluate(space.remove_regions(accepted, group))
        if row is None:
            break
        if row['passed']:
            accepted, passing = set(row['selected']), row
        elif len(group) > 1:
            middle = len(group) // 2
            pending[:0] = [group[:middle], group[middle:]]
    # Always keep the best passing refined profile. Also compile the nearest
    # failed native screen: fusion may remove the rounding that made it fail.
    # It receives exactly the same complete-output gate as all other routes.
    proposals = _refinement_proposals(record['trials'], passing)
    record.update(state='refined_profiles_ready', selected_regions=sorted(accepted),
                  seconds=time.perf_counter()-started, budget_exhausted=bool(pending),
                  compiled_validation_required=True)
    return [dict(selected=row['selected'], origin=row['name'], native_screen_passed=row['passed'],
                 source='original_dtype_operator_regions', compiled_validation_required=True)
            for row in proposals]


def _refinement_proposals(trials, passing):
    proposals = [passing]
    failed = [r for r in trials if not r['passed'] and r.get('arithmetic_boundary_passed', True)]
    if failed:
        proposals.append(min(failed, key=lambda r:(r['rank'], r['promoted_state_elements'])))
    # A last-rounding allowance can make a native screen pass right on its
    # boundary. Preserve one earlier passing precision assignment with a
    # better violation rank, rather than only compiling that fragile endpoint.
    # This does not change any tolerance or replace compiled validation.
    guarded = min((r for r in trials if r['passed']),
                  key=lambda r:(r['rank'][:2], r['promoted_state_elements']))
    if guarded['selected'] != passing['selected']:
        proposals.append(guarded)
    return proposals
