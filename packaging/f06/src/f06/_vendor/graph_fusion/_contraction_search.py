"""Closed FX regions and per-edge tile demands for contraction schedules."""
from dataclasses import dataclass
from heapq import heappop, heappush
import math


class RegionSearch:
    def __init__(self, graph, supported, movable):
        self.order = {}
        self.epochs = {}
        self.supported = set()
        epoch = 0
        for i, node in enumerate(graph.nodes):
            self.order[node] = i
            self.epochs[node] = epoch
            if supported(node):
                self.supported.add(node)
            elif not movable(node):
                epoch += 1

    def producers(self, sink, limit=10):
        """Close the sink over private dependencies, leaving other operands as inputs.

        Reverse topological order visits all users before including a shared
        producer. An opaque effect splits the interval in which reads may move.
        """
        members = {sink}
        pending = []
        queued = set()
        def enqueue(node):
            for parent in node.all_input_nodes:
                if parent in self.supported and self.epochs[parent] == self.epochs[sink] and parent not in queued:
                    heappush(pending, (-self.order[parent], parent))
                    queued.add(parent)
        enqueue(sink)
        while pending and len(members) <= limit:
            _, node = heappop(pending)
            if all(user in members for user in node.users):
                members.add(node)
                enqueue(node)
        return tuple(sorted(members, key=self.order.__getitem__))


@dataclass(frozen=True)
class Dot:
    left: int
    right: int
    reduction: int


def pull_tiles(dots, output, tile):
    """Propagate an output rectangle to the operands of each dot, in reverse order.

    Leaves use negative references. Distinct demands on a shared node are kept
    separate, so a cost or emitter can account for repeated work.
    """
    demands = {output: {tile}}
    for node in range(output, -1, -1):
        dot = dots[node]
        for rows, cols in demands.get(node, ()):
            demands.setdefault(dot.left, set()).add((rows, dot.reduction))
            demands.setdefault(dot.right, set()).add((dot.reduction, cols))
    return demands


def tile_volume(demands, refs):
    return sum(math.prod(tile) for ref in refs for tile in demands[ref])
