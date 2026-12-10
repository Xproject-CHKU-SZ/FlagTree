"""Compose a consumer's affine views with an executable producer tile."""
from dataclasses import dataclass

import torch

from ._model_inductor import _value

aten = torch.ops.aten


@dataclass(frozen=True)
class Access:
    root: object
    views: tuple
    # One (origin, output axis, scale) per *producer* dimension.
    indices: tuple


def _shape(node):
    value = _value(node)
    if (isinstance(value, torch.Tensor) and value.layout == torch.strided and
            all(type(s) is int and s > 0 for s in value.shape)):
        return tuple(value.shape)


def pullback(leaf, domain):
    """Return the logical coordinate read at consumer coordinate i, including broadcasting."""
    shape = _shape(leaf)
    if shape is None or len(shape) > len(domain):
        return None
    padding = len(domain) - len(shape)
    if any(s not in (1, domain[i + padding]) for i, s in enumerate(shape)):
        return None
    mapping = [(0, i + padding, int(s != 1)) for i, s in enumerate(shape)]
    views = []
    node = leaf
    while node.target in (aten.slice.Tensor, aten.permute.default, aten.transpose.int):
        if node.op != 'call_function' or node.kwargs:
            return None
        parent, *args = node.args
        original = _shape(parent)
        if original is None or len(original) != len(shape):
            return None
        rank = len(shape)
        if node.target == aten.slice.Tensor:
            if not 1 <= len(args) <= 4 or not all(a is None or type(a) is int for a in args):
                return None
            dim, start, stop, step = (*args, *(None for _ in range(4 - len(args))))
            if type(dim) is not int or not -rank <= dim < rank or (step is not None and step <= 0):
                return None
            dim %= rank
            start, stop, step = slice(start, stop, step).indices(original[dim])
            expected = list(original)
            expected[dim] = len(range(start, stop, step))
            if tuple(expected) != shape:
                return None
            origin, axis, scale = mapping[dim]
            mapping[dim] = (start + origin * step, axis, scale * step)
        else:
            if node.target == aten.transpose.int:
                if len(args) != 2 or not all(type(i) is int and -rank <= i < rank for i in args):
                    return None
                perm = list(range(rank))
                a, b = args
                perm[a], perm[b] = perm[b], perm[a]
            else:
                if len(args) != 1 or not isinstance(args[0], (list, tuple)):
                    return None
                if not all(type(i) is int and -rank <= i < rank for i in args[0]):
                    return None
                perm = [i % rank for i in args[0]]
            if sorted(perm) != list(range(rank)) or tuple(original[i] for i in perm) != shape:
                return None
            mapping = [mapping[perm.index(i)] for i in range(rank)]
        views.append(node)
        node, shape = parent, original
    return Access(node, tuple(reversed(views)), tuple(mapping))


def tile_body(source, pointwise, row):
    """Ask the existing scalar emitter for this producer's executable value program.

    An external call returning storage has no scalar loader in this emitter.
    Do not reinterpret its result as a replaceable arithmetic operation.
    """
    if not pointwise.point(source) or row._metadata(source) is None:
        return None
    steps, args = row._program(source, {source}, pointwise.opcode)
    if not args or any(_shape(arg) != _shape(source) or
                       not pointwise.point_operand(arg, _value(source).device) for arg in args):
        return None
    return steps, args


@dataclass
class IndexedRegion:
    source: object
    access: tuple
    source_steps: list
    source_args: list
    steps: list
    inputs: tuple

    @property
    def members(self):
        return {self.source, *(v for _, a in self.access for v in a.views)}

    def lower(self, graph, env):
        """Replay the exact views on source operands and emit one scalar SSA program."""
        import json
        bindings = dict(self.access)
        values, args, seen, projections = [], [], {}, {}

        def append(op):
            key = (op[0], float(op[1]).hex()) if op[0] == 'constant' else tuple(op)
            if key not in seen:
                seen[key] = len(values)
                values.append(op)
            return seen[key]

        def input_arg(n):
            if n not in args:
                args.append(n)
            return append(['input', args.index(n)])

        def remap(program, slots):
            refs = []
            for op, *parts in program:
                if op == 'input':
                    ref = slots[parts[0]]
                elif op == 'constant':
                    ref = append([op, *parts])
                else:
                    ref = append([op, *(refs[i] for i in parts)])
                refs.append(ref)
            return refs[-1]

        slots = []
        for leaf in self.inputs:
            access = bindings.get(leaf)
            if access is None:
                slots.append(input_arg(env[leaf]))
                continue
            key = (access.indices, _shape(leaf))
            if key not in projections:
                mapped = []
                for arg in self.source_args:
                    n = env[arg]
                    for view in access.views:
                        n = graph.call_function(view.target, (n, *view.args[1:]))
                        tensor = view.target(_value(n.args[0]), *view.args[1:])
                        n.meta['val'] = tensor
                    mapped.append(input_arg(n))
                projections[key] = remap(self.source_steps, mapped)
            slots.append(projections[key])
        result = remap(self.steps, slots)
        # The region evaluator returns its final instruction.
        if result != len(values) - 1:
            values.append(values[result])
        op = torch.ops.flagtree_p800.pointwise_region.default
        return graph.call_function(op, (args, json.dumps(values, separators=(',', ':'))))


def requests(leaves, shape, accepts_identity=None):
    by_source = {}
    for leaf in leaves:
        access = pullback(leaf, shape)
        if (access and access.root.op == 'call_function' and
                (access.views or (accepts_identity is not None and accepts_identity(access.root)))):
            by_source.setdefault(access.root, []).append((leaf, access))
    return by_source


def work(steps, elements):
    return elements * sum(16 if op in ('erf', 'exp', 'log1p', 'tanh', 'sigmoid') else 1
                          for op, *_ in steps if op not in ('input', 'constant'))
