"""Tensor discovery for adapters whose preprocessors return Mapping objects."""

from collections.abc import Mapping

from torch.utils._pytree import tree_leaves


def feature_leaves(inputs):
    """Walk ordinary pytrees and mapping leaves without replacing the input.

    BatchFeature and some versions of BatchEncoding are opaque to the pytree
    registry. Treat mappings as containers just for dynamic-axis discovery.
    The original method still receives the same objects and all tensor aliases.
    """
    seen = set()

    def visit(obj):
        for leaf in tree_leaves(obj, is_leaf=lambda value: isinstance(value, Mapping)):
            if isinstance(leaf, Mapping):
                if id(leaf) in seen:
                    continue
                seen.add(id(leaf))
                for item in leaf.values():
                    yield from visit(item)
            else:
                yield leaf

    yield from visit(inputs)
