"""Learned ranking of caller-supplied legal stream plans at the Inductor ATen/FX boundary."""
from dataclasses import dataclass, replace
from math import isfinite, log2, prod

import torch
from torch import nn


OPS = {"aten.mm.default": 0, "aten.mm.out": 0, "aten.add.Tensor": 1, "aten.add.out": 1}
VIEWS = {"aten.view.default", "aten.slice.Tensor", "aten.transpose.int", "aten.t.default",
         "aten.permute.default", "aten.as_strided.default", "aten.alias.default",
         "aten.expand.default", "aten.detach.default"}
FEATURES = (
    "log_m", "log_n", "log_k", "log_read_bytes", "log_write_bytes", "log_flops",
    "lhs_inner_stride", "rhs_inner_stride", "out_inner_stride", "unit_stride_fraction",
    "unique_read_buffers", "node_predecessors", "node_users", "overwrite",
    "group_length", "position_in_group", "submission_position", "primary", "lane",
    "stream_count", "previous_on_same_lane", "previous_same_engine",
    "cross_stream_inputs", "cross_stream_outputs", "event_calls", "last_dependency_distance",
    "unary_work_share", "matrix_probe", "small_vector_probe", "vector_slope",
)
QUEUE_FEATURES = tuple(f"{load}_{term}" for load in ("short", "long") for term in
                       ("serial_reverse", "matrix_main_forward", "matrix_main_reverse",
                        "vector_main_forward", "vector_main_reverse"))


@dataclass(frozen=True)
class DeviceCalibration:
    """Median microseconds for 1024-square MM and two square adds, measured separately."""
    matrix_us: float
    small_add_us: float
    large_add_us: float
    large_side: int
    queue_costs: tuple = ()

    def __post_init__(self):
        if self.large_side <= 1024 or not all(isfinite(v) and v > 0 for v in
                                              (self.matrix_us, self.small_add_us, self.large_add_us)):
            raise ValueError("invalid unary device calibration")
        if len(self.queue_costs) not in (0, len(QUEUE_FEATURES)) or not all(map(isfinite, self.queue_costs)):
            raise ValueError("invalid queue calibration")

    def unary(self, op):
        if op.route == 0:
            return self.matrix_us * op.flops / (2 * 1024**3)
        fraction = (op.elements - 1024**2) / (self.large_side**2 - 1024**2)
        return max(0.001, self.small_add_us + fraction * (self.large_add_us - self.small_add_us))

    def with_queue_measurements(self, short_times, long_times):
        """Encode six pair-plan medians at each load; group 0 is the matrix operation."""
        terms = []
        for times in (short_times, long_times):
            forward, reverse = (0, 1), (1, 0)
            serial = (0, 0)
            for lanes in (serial, forward, reverse):
                for order in (forward, reverse):
                    value = times[lanes, order]
                    if not isfinite(value) or value <= 0:
                        raise ValueError("invalid measured pair time")
            terms.append(times[serial, reverse] / times[serial, forward] - 1)
            for lanes in (forward, reverse):
                for order in (forward, reverse):
                    terms.append(times[lanes, order] / times[serial, order] - 1)
        return replace(self, queue_costs=tuple(terms))


def _tensor(node):
    if not isinstance(node, torch.fx.Node):
        raise ValueError("stream cost model requires tensor operands")
    value = node.meta.get("val")
    if value is None:
        value = node.meta.get("tensor_meta")
    if value is None or value.dtype != torch.float32 or len(value.shape) != 2:
        raise ValueError("stream cost model requires rank-two FP32 FX tensor metadata")
    stride = value.stride() if callable(value.stride) else value.stride
    if any(type(s) is not int for s in (*value.shape, *stride)):
        raise ValueError("stream cost model requires concrete sizes and strides")
    return tuple(value.shape), tuple(stride)


def _storage(node):
    # Follow explicit ATen views and out= aliases. Physical allocator reuse and
    # backend-specific side effects must already be handled by the legal planner.
    while str(node.target) in VIEWS or "out" in node.kwargs:
        node = node.kwargs["out"] if "out" in node.kwargs else node.args[0]
    return node


def _size(value):
    return log2(1 + abs(value)) / 32


@dataclass(frozen=True)
class _Operation:
    route: int
    elements: int
    flops: int
    static: tuple
    predecessors: tuple
    overwrite: bool


class StreamRegion:
    """Groups are consecutive submissions on one lane; a plan can permute whole groups."""

    def __init__(self, groups):
        groups = tuple(tuple(group) for group in groups)
        if not groups or not all(groups):
            raise ValueError("empty stream region or submission group")
        owner = {node: i for i, group in enumerate(groups) for node in group}
        if len(owner) != sum(map(len, groups)) or len({node.graph for node in owner}) != 1:
            raise ValueError("expected distinct nodes from one FX graph")
        nodes = [n for n in next(iter(owner)).graph.nodes if n in owner]
        index = {n: i for i, n in enumerate(nodes)}
        self.groups = tuple(tuple(index[n] for n in group) for group in groups)
        if any(tuple(sorted(group)) != group for group in self.groups):
            raise ValueError("within-group order must follow the FX graph")
        self.owner = [owner[n] for n in nodes]
        self.operations = []
        writers, readers = {}, {}
        for node in nodes:
            route = OPS.get(str(node.target))
            if route is None:
                raise ValueError(f"unsupported FX operation {node.target}")
            left, right = node.args[:2]
            lhs, ls = _tensor(left)
            rhs, rs = _tensor(right)
            out, os = _tensor(node)
            m, n = out
            k = lhs[1] if route == 0 else 0
            elements = m * n
            flops = 2 * elements * k if route == 0 else elements
            inputs = {_storage(left), _storage(right)}
            output = _storage(node)
            deps = {writers[b] for b in inputs | {output} if b in writers}
            deps.update(readers.get(output, ()))
            static = (*map(_size, (m, n, k, 4*(prod(lhs)+prod(rhs)), 4*elements, flops)),
                      *map(_size, (ls[-1], rs[-1], os[-1])),
                      sum(st[-1] == 1 for st in (ls, rs, os))/3, len(inputs)/2)
            self.operations.append(_Operation(route, elements, flops, static, tuple(sorted(deps)), output in writers))
            idx = index[node]
            for b in inputs:
                readers.setdefault(b, set()).add(idx)
            writers[output] = idx
            readers[output] = set()
        self._index_dependencies()

    def _index_dependencies(self):
        self.users = [0] * len(self.operations)
        self.group_edges = set()
        for i, op in enumerate(self.operations):
            for dep in op.predecessors:
                self.users[dep] += 1
                if self.owner[i] != self.owner[dep]:
                    self.group_edges.add((self.owner[dep], self.owner[i]))

    @classmethod
    def from_scheduler(cls, groups):
        """Adapt post-fusion Inductor nodes when each timed operation is still one kernel."""
        groups = [list(group) for group in groups]
        requested = {sn for group in groups for sn in group}
        if not requested or len({sn.scheduler for sn in requested}) != 1:
            raise ValueError("expected nodes from one Inductor scheduler")
        origins_by_buffer, own = {}, {}
        for sn in next(iter(requested)).scheduler.nodes:
            if sn not in requested:
                continue
            members = sn.get_nodes()
            if len(members) != 1 or members[0] is not sn:
                raise ValueError("no timing coverage for fused scheduler kernels")
            origins = {n for n in sn.node.origins if n.op == "call_function" and str(n.target) not in VIEWS}
            # Inductor can propagate a materialized producer's FX origins to its
            # consumer. Subtract only origins reached through actual input buffers.
            inherited = set().union(*(origins_by_buffer.get(r.name, ()) for r in sn.read_writes.reads))
            current = origins - inherited
            if len(current) != 1 or str(next(iter(current)).target) not in OPS:
                raise ValueError("scheduler kernel is outside stream cost training coverage")
            own[sn] = next(iter(current))
            for write in sn.read_writes.writes:
                origins_by_buffer[write.name] = origins
        if set(own) != requested:
            raise ValueError("stale Inductor scheduler nodes")
        kernels = {origin: sn for sn, origin in own.items()}
        region = cls([[own[sn] for sn in group] for group in groups])
        nodes = [n for n in next(iter(kernels)).graph.nodes if n in kernels]
        writers = {}
        for i, n in enumerate(nodes):
            for write in kernels[n].read_writes.writes:
                if write.name in writers and writers[write.name] != i:
                    raise ValueError("ambiguous scheduler buffer writer")
                writers[write.name] = i
        # Include scheduler-only edges (including weak dependencies) in event and
        # topology features, using buffer names local to this scheduler instance.
        for i, n in enumerate(nodes):
            sn = kernels[n]
            extra = {writers[d.name] for d in (*sn.read_writes.reads, *sn.unmet_dependencies)
                     if d.name in writers and writers[d.name] != i}
            op = region.operations[i]
            region.operations[i] = replace(op, predecessors=tuple(sorted(extra.union(op.predecessors))))
        region._index_dependencies()
        return region

    def encode(self, plan, profile):
        lanes, order = plan
        ng = len(self.groups)
        if (len(lanes) != ng or sorted(order) != list(range(ng))
                or any(type(l) is not int or l < 0 for l in lanes)
                or set(lanes) != set(range(max(lanes) + 1))):
            raise ValueError("invalid stream assignment or submission order")
        positions = {g: i for i, g in enumerate(order)}
        if any(positions[a] >= positions[b] for a, b in self.group_edges):
            raise ValueError("plan violates an FX data or storage dependence")
        crosses = [(a, b) for a, b in self.group_edges if lanes[a] != lanes[b]]
        sides = max(lanes)
        events = 1 + 3*sides + len({a for a, _ in crosses}) + len(crosses) if sides else 0
        unary = [profile.unary(op) for op in self.operations]
        total = sum(unary)
        rows, routes, emitted = [], [], {}
        previous_lane = previous_route = None
        for g in order:
            group = self.groups[g]
            for j, i in enumerate(group):
                op = self.operations[i]
                pos = len(rows)
                if not all(d in emitted for d in op.predecessors):
                    raise ValueError("plan violates a within-group scheduler dependence")
                distance = min((pos - emitted[d] for d in op.predecessors), default=0)
                rows.append((*op.static, len(op.predecessors)/4, self.users[i]/4, float(op.overwrite),
                             len(group)/4, j/max(1, len(group)-1), pos/max(1, len(unary)-1),
                             float(lanes[g] == 0), lanes[g]/2, (sides+1)/3,
                             float(previous_lane == lanes[g]), float(previous_route == op.route),
                             sum(b == g for _, b in crosses)/2, sum(a == g for a, _ in crosses)/2,
                             events/8, distance/len(unary), unary[i]/total,
                             _size(profile.matrix_us), _size(profile.small_add_us),
                             (profile.large_add_us/profile.small_add_us - 1) /
                             ((profile.large_side/1024)**2 - 1), *profile.queue_costs))
                routes.append(op.route)
                emitted[i] = pos
                previous_lane, previous_route = lanes[g], op.route
        return rows, routes

    def batch(self, plans, profile):
        features, routes = zip(*(self.encode(plan, profile) for plan in plans))
        return torch.tensor(features, dtype=torch.float32), torch.tensor(routes, dtype=torch.long)


class InductorStreamCostModel(nn.Module):
    """UniCoX-style routed token encoders, residual attention and summed token scores."""

    def __init__(self, with_queue_probes=False):
        super().__init__()
        self.feature_names = FEATURES + (QUEUE_FEATURES if with_queue_probes else ())
        self.encoders = nn.ModuleList(nn.Linear(len(self.feature_names), 32) for _ in range(2))
        self.blocks = nn.ModuleList(nn.MultiheadAttention(32, 4, batch_first=True) for _ in range(2))
        self.readout = nn.Sequential(nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 1))

    def forward(self, features, routes):
        h = torch.where(routes.unsqueeze(-1) == 0, self.encoders[0](features),
                        self.encoders[1](features)).relu()
        for attention in self.blocks:
            delta, _ = attention(h, h, h, need_weights=False)
            h = h + delta
        return self.readout(h).sum(dim=1).squeeze(-1)

    @torch.inference_mode()
    def rank(self, region, legal_plans, calibration):
        """Rank groups of Inductor scheduler nodes or a pre-extracted StreamRegion."""
        if not isinstance(region, StreamRegion):
            region = StreamRegion.from_scheduler(region)
        plans = list(legal_plans)
        if not plans:
            raise ValueError("no legal stream plans")
        if len(self.feature_names) != len(FEATURES) + len(calibration.queue_costs):
            raise ValueError("calibration and checkpoint use different feature schemas")
        scores = self(*region.batch(plans, calibration)).tolist()
        if not all(isfinite(s) for s in scores):
            raise ValueError("nonfinite stream plan score")
        return sorted(zip(plans, scores), key=lambda pair: -pair[1])

    @classmethod
    def load(cls, path):
        payload = torch.load(path, map_location="cpu", weights_only=True)
        schema = tuple(payload["features"])
        if payload["version"] != 1 or schema not in (FEATURES, FEATURES + QUEUE_FEATURES):
            raise ValueError("incompatible stream cost checkpoint")
        model = cls(with_queue_probes=schema != FEATURES)
        model.load_state_dict(payload["state_dict"])
        return model.eval()
