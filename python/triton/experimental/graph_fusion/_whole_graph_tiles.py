"""Generate schedules over a complete, input-specialized tensor trace."""
from collections import defaultdict
from dataclasses import dataclass, field, replace
import hashlib
import heapq
import json
import math


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def tensor_args(x):
    if isinstance(x, dict):
        if 'from' in x:
            yield x
        else:
            for v in x.values():
                yield from tensor_args(v)
    elif isinstance(x, (tuple, list)):
        for v in x:
            yield from tensor_args(v)


def contiguous_strides(shape):
    stride = 1
    strides = []
    for size in reversed(shape):
        strides.append(stride)
        stride *= max(size, 1)
    return list(reversed(strides))


_POINTWISE = {'aten.' + name for name in (
    'add.Tensor', 'mul.Tensor', 'sub.Tensor', 'div.Tensor', 'relu.default', 'gelu.default',
    'neg.default', 'abs.default', 'cos.default', 'sin.default', 'log1p.default',
    'sigmoid.default', 'tanh.default', 'maximum.default')}


def rule(node):
    """Return the resource class and positional operands with a one-to-one row map."""
    if len(node['outputs']) != 1 or not node.get('dense_result') or not node.get('fresh'):
        return None
    shape, dtype, device = node['outputs'][0]
    if dtype != 'torch.float32' or len(shape) < 2 or min(shape) < 1 or shape[0] < 2:
        return None
    args, op = node['args'], node['op']
    tensors = list(tensor_args((args, node['kwargs'])))
    if any(t['device'] != device or t['stride'] is None for t in tensors):
        return None
    if list(tensor_args(node['kwargs'])):
        return None
    axis = []
    linear = op in {'aten.linear.default','functional.linear'}
    if linear or op in {'aten.mm.default','aten.matmul.default','aten.bmm.default'}:
        if len(args) < 2 or not all(isinstance(t,dict) and 'from' in t for t in args[:2]):
            return None
        a,b = (t['shape'] for t in args[:2])
        if linear:
            if len(a) < 2 or len(b) != 2 or len(shape) != len(a):
                return None
        elif not (len(a) == len(shape) and 2 <= len(b) <= len(a)):
            return None
        if a[0] == shape[0]:
            axis.append(0)
        if not linear and len(b) == len(shape) and len(b) > 2 and b[0] == shape[0]:
            axis.append(1)
        return ('matrix', tuple(axis)) if axis else None
    if op in {'aten.softmax.int', 'aten._softmax.default'}:
        if len(args) < 2 or type(args[1]) is not int or args[1] % len(shape) == 0:
            return None
        return 'vector', (0,)
    if op not in _POINTWISE:
        return None
    for i,t in enumerate(args):
        if not isinstance(t, dict):
            continue
        if 'from' not in t:
            return None
        s = t['shape']
        if len(s) > len(shape) or (len(s) == len(shape) and s[0] not in (1,shape[0])):
            return None
        if len(s) == len(shape) and s[0] == shape[0]:
            axis.append(i)
    return ('vector', tuple(axis)) if axis else None


@dataclass
class TilePlan:
    name: str
    tasks: list
    inputs: list
    order: list
    tiles: dict
    public: list
    signature: str
    base_graph_id: str = ''
    base_members: list = field(default_factory=list)

    def summary(self):
        cross = sum(self.tasks[d]['lane'] != self.tasks[t]['lane']
                    for t in self.order for d in self.tasks[t]['deps'])
        return dict(name=self.name, signature=self.signature, tasks=len(self.tasks),
                    tiled_ops=len(self.tiles), cross_lane_edges=cross,
                    streams=len({t['lane'] for t in self.tasks}) or 1)

    def stream_waits(self):
        """Each FIFO lane only needs the newest unmet dependency on the other lane."""
        rank = {task:i for i,task in enumerate(self.order)}
        seen = [-1,-1]
        waits = {}
        for i in self.order:
            lane = self.tasks[i]['lane']
            cross = (d for d in self.tasks[i]['deps'] if self.tasks[d]['lane'] != lane)
            latest = max(cross,key=rank.__getitem__,default=None)
            if latest is not None and rank[latest] > seen[lane]:
                waits[i] = latest
                seen[lane] = rank[latest]
        return waits


def _partitions(nodes, rules, budget):
    # Choose common row boundaries on connected producer/consumer edges. Opaque
    # operations delimit independent search regions and prevent stale tile reuse.
    parent = list(range(len(nodes)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    start = 0
    for i,r in enumerate(rules):
        if r is None:
            start = i + 1
            continue
        for pos in r[1]:
            j, slot = nodes[i]['args'][pos]['from']
            if type(j) is int and j >= start and slot == 0 and rules[j] is not None:
                parent[root(i)] = root(j)
    groups = defaultdict(list)
    for i,r in enumerate(rules):
        if r is not None:
            groups[root(i)].append(i)
    tiles = {}
    footprints = {}
    for group in groups.values():
        shapes = [nodes[i]['outputs'][0][0] for i in group]
        extent = shapes[0][0]
        assert all(s[0] == extent for s in shapes)
        footprint = max(math.prod(s)*4 for s in shapes)
        parts = min(4, extent, (footprint+budget-1)//budget)
        if parts < 2:
            continue
        width = (extent+parts-1)//parts
        cuts = tuple((i,min(i+width,extent)) for i in range(0,extent,width))
        tiles.update((i,cuts) for i in group)
        footprints.update((i,footprint) for i in group)
    return tiles, footprints


def _ordered(tasks, priority):
    # Longest downstream path breaks ties among ready tiles, optionally giving
    # matrix- or vector-ready work first submission on independent branches.
    users = [[] for _ in tasks]
    degree = []
    for i,t in enumerate(tasks):
        degree.append(len(t['deps']))
        for d in t['deps']:
            if not 0 <= d < i:
                raise ValueError('invalid tile dependency')
            users[d].append(i)
    depth = [1]*len(tasks)
    for i in reversed(range(len(tasks))):
        if users[i]:
            depth[i] = 1+max(depth[j] for j in users[i])
    def key(i):
        t=tasks[i]
        row = t['span'][0] if t['span'] else -1
        if priority is None:
            return (0,row,-depth[i],i)
        return (int(priority != t['resource']),-depth[i],row,i)
    ready = [key(i) for i,n in enumerate(degree) if not n]
    heapq.heapify(ready)
    order=[]
    while ready:
        i=heapq.heappop(ready)[-1]
        order.append(i)
        for j in users[i]:
            degree[j]-=1
            if not degree[j]:
                heapq.heappush(ready,key(j))
    assert len(order)==len(tasks)
    return order


def build_plan(nodes, outputs, rules, tiles, name, side=None, priority=None):
    operands = [[t['from'] for t in tensor_args((n['args'], n['kwargs']))] for n in nodes]
    flat_rules = [_flat_rule(n, r) for n, r in zip(nodes, rules)]
    public = [t['from'] for t in tensor_args(outputs)]
    return _build_from_refs(operands, public, flat_rules, tiles, name, side, priority)


def _flat_rule(node, rule_spec):
    if rule_spec is None:
        return None
    resource, axes = rule_spec
    refs = [pos for pos, arg in enumerate(node['args']) for _ in tensor_args(arg)]
    return resource, tuple(i for i,pos in enumerate(refs) if pos in axes)


def _build_from_refs(operands, public_refs, rules, tiles, name, side=None, priority=None):
    tasks, inputs, whole, shards = [], [], {}, {}
    previous_fence = None
    frontier = set()
    epoch = 0
    owners = {}
    def add(kind,op,span,resource,data,control=()):
        i = len(tasks)
        deps = {ref[0] for ref in data if type(ref[0]) is int}
        deps.update(control)
        tasks.append(dict(kind=kind,op=op,span=span,resource=resource,lane=int(side == resource),
                          deps=sorted(deps)))
        inputs.append(data)
        frontier.difference_update(deps)
        frontier.add(i)
        return i
    def full(j):
        if j not in whole:
            deps = [(task,0) for task in shards[j]]
            whole[j] = add('join',j,None,'copy',deps,() if previous_fence is None else (previous_fence,))
        return whole[j]
    def reference(ref,span=None):
        j,slot = ref
        if type(j) is not int:
            return (j,slot)
        if span is not None and j in tiles and owners[j] == epoch and span in tiles[j]:
            return shards[j][tiles[j].index(span)],slot
        return full(j),slot
    for i,args in enumerate(operands):
        if any(type(j) is int and not 0 <= j < i for j,_ in args):
            raise ValueError('trace is not topological')
        owners[i] = epoch
        if i in tiles:
            shards[i] = []
            for span in tiles[i]:
                refs = [reference(ref,span if k in rules[i][1] else None)
                        for k,ref in enumerate(args)]
                deps=() if previous_fence is None else (previous_fence,)
                shards[i].append(add('tile',i,span,rules[i][0],refs,deps))
        else:
            refs = [reference(ref) for ref in args]
            # Every untiled operation is a fence. Serialize all outstanding
            # work before unknown effects, views, mutations or host crossings.
            whole[i] = add('native',i,None,'native',refs,tuple(frontier))
            previous_fence = whole[i]
            epoch += 1
    public = [reference(ref) for ref in public_refs]
    order = list(range(len(tasks))) if not tiles else _ordered(tasks, priority)
    graph_id = fingerprint([tasks, inputs, order, public])
    return TilePlan(name,tasks,inputs,order,tiles,public,graph_id)


@dataclass
class WholeTileGraph:
    finest: TilePlan
    footprints: dict
    original: TilePlan
    source_hash: str
    graph_id: str
    local_features: dict | None = None

    @classmethod
    def _make(cls, base, footprints, original, source_hash):
        graph_id = fingerprint([source_hash,base.signature,original.signature,sorted(footprints.items())])
        return cls(base,footprints,original,source_hash,graph_id)

    @classmethod
    def from_trace(cls, nodes, outputs, *, tile_bytes=4<<20):
        if type(tile_bytes) is not int or tile_bytes <= 0:
            raise ValueError('expected a positive base tile budget')
        rules = [rule(n) for n in nodes]
        tiles,footprints = _partitions(nodes,rules,tile_bytes)
        base = build_plan(nodes,outputs,rules,tiles,'base',None)
        original = build_plan(nodes, outputs, rules, {}, 'original-order')
        graph = cls._make(base,footprints,original,fingerprint([nodes,outputs]))
        graph.local_features = graph._neighborhood(nodes,rules)
        return graph

    def manifest(self):
        data = dict(schema='whole-tile-dag-v1', graph_id=self.graph_id, source_hash=self.source_hash,
                    footprints=self.footprints, original=vars(self.original), **vars(self.finest))
        if self.local_features is not None:
            data['local_features'] = self.local_features
            data['local_features_hash'] = fingerprint([self.graph_id,self.local_features])
        return data

    @classmethod
    def from_manifest(cls, data):
        """Generate new schedules from a serialized tile DAG with no ATen trace."""
        if data['schema'] != 'whole-tile-dag-v1':
            raise ValueError('unknown whole tile DAG schema')
        def read_plan(fields):
            values = {k:fields[k] for k in TilePlan.__dataclass_fields__}
            values['tiles'] = {int(i):tuple(map(tuple, cuts)) for i,cuts in values['tiles'].items()}
            plan = TilePlan(**values)
            if fingerprint([plan.tasks,plan.inputs,plan.order,plan.public]) != plan.signature:
                raise ValueError('tile plan signature mismatch')
            return plan
        graph = cls._make(read_plan(data),{int(i):v for i,v in data['footprints'].items()},
                          read_plan(data['original']), data['source_hash'])
        if graph.graph_id != data['graph_id']:
            raise ValueError('tile graph signature mismatch')
        if 'local_features' in data:
            features = data['local_features']
            if fingerprint([graph.graph_id,features]) != data.get('local_features_hash'):
                raise ValueError('local candidate metadata does not match tile graph')
            graph.local_features = features
        return graph

    def _contract(self, tiles, name, side):
        """Contract sibling base tiles. Every inter-group data/control edge is inherited."""
        base = self.finest
        groups = defaultdict(list)
        keys = []
        for i, task in enumerate(base.tasks):
            span = task['span']
            if span is not None:
                span = next((s for s in tiles.get(task['op'], ())
                             if s[0] <= span[0] and span[1] <= s[1]), None)
            key = (task['kind'], task['op'], span)
            keys.append(key)
            groups[key].append(i)

        owner = {key: i for i, key in enumerate(groups)}
        target = [owner[key] for key in keys]
        tasks, inputs = [], []
        def remap(ref):
            j, slot = ref
            return (target[j], slot) if type(j) is int else (j, slot)
        for (kind, op, span), group in groups.items():
            source = base.tasks[group[0]]
            if kind == 'join':
                refs = list(dict.fromkeys(remap(ref) for ref in base.inputs[group[0]]))
            else:
                refs = [remap(ref) for ref in base.inputs[group[0]]]
                if any([remap(ref) for ref in base.inputs[other]] != refs for other in group[1:]):
                    raise ValueError('producer and consumer tile contractions disagree')
            deps = sorted({target[d] for old in group for d in base.tasks[old]['deps']})
            tasks.append(dict(kind='native' if kind == 'tile' and span is None else kind,
                              op=op, span=span, resource=source['resource'],
                              lane=int(source['resource']==side), deps=deps))
            inputs.append(refs)
        public = [remap(ref) for ref in base.public]
        order = _ordered(tasks, side)
        return TilePlan(name,tasks,inputs,order,tiles,public,fingerprint([tasks,inputs,order,public]))

    def _pipeline_ops(self):
        """Identify connected row-tile chains with fanout or a resource transition."""
        tasks = self.finest.tasks
        neighbours = defaultdict(set)
        users = defaultdict(set)
        resources = {}
        for task, refs in zip(tasks, self.finest.inputs):
            if task['kind'] != 'tile':
                continue
            op = task['op']
            resources[op] = task['resource']
            for j, _ in refs:
                if type(j) is not int or tasks[j]['kind'] != 'tile':
                    continue
                other = tasks[j]['op']
                neighbours[op].add(other)
                neighbours[other].add(op)
                users[other].add(op)
        pending = set(resources)
        selected = set()
        while pending:
            stack = [pending.pop()]
            component = set(stack)
            while stack:
                next_ops = neighbours[stack.pop()] & pending
                component.update(next_ops)
                pending.difference_update(next_ops)
                stack.extend(next_ops)
            if len({resources[i] for i in component}) > 1 or any(len(users[i]) > 1 for i in component):
                selected.update(component)
        return selected

    def _bind(self, plan):
        atoms = defaultdict(list)
        for i,task in enumerate(self.finest.tasks):
            if task['kind']!='join':
                atoms[task['op']].append((i,task['span']))

        members = []
        for task in plan.tasks:
            if task['kind']=='join':
                members.append([])
                continue
            span=task['span']
            members.append([j for j,s in atoms[task['op']]
                            if span is None or (s is not None and span[0]<=s[0] and s[1]<=span[1])])
        flat=[j for group in members for j in group]
        if sorted(flat)!=sorted(j for group in atoms.values() for j,_ in group):
            raise ValueError('plan does not cover every base compute tile once')
        plan.base_members=members
        plan.base_graph_id=self.graph_id
        plan.signature=fingerprint([self.graph_id,plan.signature])
        return plan

    def _neighborhood(self, nodes, rules):
        consumers = defaultdict(set)
        for i, refs in enumerate(self.original.inputs):
            for producer, slot in refs:
                consumers[producer, slot].add(i)
        for ref in self.original.public:
            consumers[tuple(ref)].add(len(nodes))

        # A shard-to-shard edge in the finest DAG already proves aligned row
        # boundaries inside one fence epoch. Only vary this edge's two endpoints.
        edges = []
        for child in self.finest.tiles:
            for axis in rules[child][1]:
                parent, slot = nodes[child]['args'][axis]['from']
                if (slot != 0 or parent not in self.finest.tiles or
                        consumers[parent, slot] != {child} or child != parent + 1 or
                        self.finest.tiles[parent] != self.finest.tiles[child]):
                    continue
                size = math.prod(nodes[parent]['outputs'][0][0]) * 4
                edges.append((size, parent, child))
        edges = sorted(set(edges),key=lambda e: (-e[0],e[1],e[2]))
        touched = {i for _,parent,child in edges for i in (parent,child)}
        return dict(edges=edges, rules={str(i):_flat_rule(nodes[i],rules[i]) for i in sorted(touched)},
                    reductions=_private_maxima(nodes,consumers))

    def inductor_candidates(self, nodes=None, outputs=None, *, limit=4):
        """Rank local alternatives on the base tile DAG, including after serialization."""
        if type(limit) is not int or limit < 1:
            raise ValueError('expected a positive candidate limit')
        features = self.local_features
        if nodes is not None:
            if fingerprint([nodes,outputs]) != self.source_hash:
                raise ValueError('trace does not match the base tile graph')
            if features is None:
                features = self._neighborhood(nodes,[rule(n) for n in nodes])
                self.local_features = features
        if features is None:
            raise ValueError('supply the source trace once for a legacy tile graph without local metadata')
        original = self._bind(replace(self.original))
        yield InductorTileCandidate(original)

        variants = []
        for mode in ('postmax', 'tiled-postmax'):
            sites = [r for r in features['reductions'] if mode == 'postmax' or r[2]]
            if sites:
                variants.append((sum(r[1] for r in sites),mode,sites))
        variants.extend((size,'edge',(parent,child)) for size,parent,child in features['edges'])
        variants.sort(key=lambda v:-v[0])
        emitted = {original.signature}
        for size,mode,choice in variants[:limit-1]:
            if mode != 'edge':
                widths = tuple((r[0],r[2]) for r in choice) if mode == 'tiled-postmax' else ()
                candidate = InductorTileCandidate(original,mode,tuple(r[0] for r in choice),size,widths)
                emitted.add(candidate.summary()['signature'])
                yield candidate
                continue
            parent,child = choice
            leaves = self.finest.tiles[parent]
            mid = leaves[len(leaves)//2][0]
            cuts = ((leaves[0][0],mid),(mid,leaves[-1][1]))
            rules = {i: features['rules'][str(i)] for i in choice}
            plan = _build_from_refs(self.original.inputs,self.original.public,rules,
                                    {parent:cuts,child:cuts},f'local-edge-{parent}-{child}')
            plan = self._bind(plan)
            emitted.add(plan.signature)
            yield InductorTileCandidate(plan,estimated_bytes=size)
        if len(emitted) < limit and self.finest.tiles:
            for plan in self.candidates():
                if plan.signature not in emitted:
                    emitted.add(plan.signature)
                    yield InductorTileCandidate(plan)
                    if len(emitted) == limit:
                        return

    def candidates(self, budgets=(16<<20,4<<20), dual=True):
        """Coarsen adjacent tiles of this DAG and schedule each resulting graph."""
        original=self._bind(replace(self.original))
        yield original
        seen = {original.signature}
        budgets = tuple(budgets)
        def coarsen(budget):
            if type(budget) is not int or budget<=0:
                raise ValueError('expected positive tile budgets')
            tiles={}
            for i,leaves in self.finest.tiles.items():
                count=min(len(leaves),(self.footprints[i]+budget-1)//budget)
                if count<2:
                    continue
                bounds=[len(leaves)*k//count for k in range(count+1)]
                tiles[i]=tuple((leaves[a][0],leaves[b-1][1]) for a,b in zip(bounds,bounds[1:]))
            return tiles

        cuts = [(str(budget),coarsen(budget)) for budget in budgets]
        if len(set(budgets)) > 1:
            coarse = coarsen(max(budgets))
            for op in self._pipeline_ops():
                coarse[op] = self.finest.tiles[op]
            if coarse and not any(coarse == uniform for _,uniform in cuts):
                cuts.append(('dataflow',coarse))
        for label,tiles in cuts:
            if not tiles:
                continue
            mixed = {t['resource'] for t in self.finest.tasks if t['op'] in tiles} >= {'matrix','vector'}
            variants = [None]
            if dual and mixed:
                variants.extend(['matrix','vector'])
            for side in variants:
                name=f'{label}-' + (f'{side}-side' if side else 'serial')
                plan=self._bind(self._contract(tiles,name,side))
                if plan.signature not in seen:
                    seen.add(plan.signature)
                    yield plan


@dataclass(frozen=True)
class InductorTileCandidate:
    plan: TilePlan
    reduction: str = ''
    sites: tuple = ()
    estimated_bytes: int = 0
    row_tiles: tuple = ()

    def summary(self):
        data = self.plan.summary()
        if self.reduction:
            data.update(name=self.reduction, reduction_sites=list(self.sites),
                        signature=fingerprint([self.plan.signature, self.reduction, self.sites]))
        if self.row_tiles:
            data['reduction_row_tiles'] = list(self.row_tiles)
        return dict(data, estimated_edge_bytes=self.estimated_bytes)


def _private_maxima(nodes, consumers):
    """Find private monotone chains from full-graph uses, including public outputs."""
    uses = defaultdict(set)
    for i, n in enumerate(nodes):
        for storage in n.get('read_storage', ()):
            uses[storage].add(i)
    sites = []
    for i, n in enumerate(nodes):
        if n['op'] != 'aten.max.dim' or consumers[i, 1] or not consumers[i, 0]:
            continue
        args = n['args']
        if len(args) < 2 or not isinstance(args[0], dict) or type(args[1]) is not int:
            continue
        shape = args[0]['shape']
        if (args[0]['dtype'] != 'torch.float32' or not shape or min(shape) <= 0
                or not -len(shape) <= args[1] < len(shape)):
            continue
        axis = args[1] % len(shape)
        if shape[axis] < 2:
            continue
        current = args[0]['from'][0]
        chain = [i]
        while (type(current) is int and nodes[current]['op'] in ('aten.log1p.default','aten.log1p_.default')
               and consumers[current, 0] == {chain[-1]}):
            chain.append(current)
            current = nodes[current]['args'][0]['from'][0]
        if (len(chain) < 2 or type(current) is not int or
                nodes[current]['op'] not in ('aten.relu.default','aten.relu_.default') or
                consumers[current, 0] != {chain[-1]}):
            continue
        chain.append(current)
        mutating = [j for j in chain if nodes[j]['op'] in ('aten.relu_.default','aten.log1p_.default')]
        if mutating and any(not nodes[j].get('written_storage') for j in mutating):
            continue
        producer = nodes[current]['args'][0]['from'][0]
        # Every mutated storage must originate in a fresh private producer,
        # with no observable access outside the proposed chain. AOT validates
        # functional uses again before changing the order of floating-point ops.
        private_ops = set(chain) | {producer}
        writers = {s for j in chain for s in nodes[j].get('written_storage', ())}
        origins = {s for j in private_ops if type(j) is int and nodes[j].get('fresh')
                   for s in nodes[j].get('output_storage', ())}
        public_alias = any(len(nodes) in consumers[j,k] for j in private_ops if type(j) is int
                           for k,s in enumerate(nodes[j].get('output_storage', ())) if s in writers)
        if public_alias or not writers <= origins or any(uses[s] - private_ops for s in writers):
            continue
        width = 0
        if type(producer) is int and nodes[producer]['op'] == 'aten.mul.Tensor' and axis != 0:
            operands = nodes[producer]['args']
            if (consumers[producer, 0] == {current} and len(operands) == 2 and
                     all(isinstance(t, dict) and len(t['shape']) == len(shape)
                         and t['shape'][0] in (1, shape[0]) for t in operands)
                     and shape[0] > 1 and math.prod(shape)*4 > (128 << 20)):
                width = max(1,(128 << 20)//(math.prod(shape[1:])*4))
        sites.append((i, (math.prod(shape)-math.prod(shape)//shape[axis])*4*(len(chain)-2), width))
    return sites


def whole_graph_tile_candidates(nodes, outputs, *, budgets=(16<<20,4<<20), dual=True):
    budgets=tuple(budgets)
    graph=WholeTileGraph.from_trace(nodes,outputs,tile_bytes=min(budgets,default=4<<20))
    return graph.candidates(budgets,dual)
