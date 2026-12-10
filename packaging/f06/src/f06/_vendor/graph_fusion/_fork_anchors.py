"""Recover independent producer branches by walking back from physical tile joins."""
from itertools import combinations


def indices(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def branch_anchors(parents, matrix, cluster):
    """Map (cluster, matrix) to their first reconvergence in topological order.

    Each bit set represents a producer and its ancestors. Removing the shared
    ancestors of two incoming edges leaves two provably incomparable branches.
    """
    matrix_bits = sum(1 << i for i in matrix)
    cluster_bits = sum(1 << i for i in cluster)
    cones = []
    for i, deps in enumerate(parents):
        upstream = 1 << i
        for dep in deps:
            upstream |= cones[dep]
        cones.append(upstream)

    anchors = {}
    for join in range(len(parents)-1, -1, -1):
        for a, b in combinations(parents[join], 2):
            left, right = cones[a] & ~cones[b], cones[b] & ~cones[a]
            for x, y in ((left,right),(right,left)):
                matrices = y & matrix_bits
                if matrices:
                    for p in indices(x & cluster_bits):
                        choices = anchors.setdefault(p, {})
                        for m in indices(matrices):
                            choices[m] = join
    return anchors
