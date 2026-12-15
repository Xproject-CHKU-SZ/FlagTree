"""Reference adaptation for out-of-place binary operations on two boolean tensors."""
import torch


@torch.library.custom_op("flagtree_check::boolean_bytes", mutates_args=())
def boolean_bytes(value: torch.Tensor) -> torch.Tensor:
    return value.view(torch.uint8).ne(0).contiguous()


@boolean_bytes.register_fake
def _fake(value):
    return torch.empty_like(value, memory_format=torch.contiguous_format)


def bool_values(left, right, op):
    if op not in (torch.bitwise_and, torch.bitwise_or, torch.bitwise_xor,
                  torch.logical_and, torch.logical_or, torch.logical_xor):
        raise ValueError('Unsupported boolean operation')
    if not isinstance(left, torch.Tensor) or not isinstance(right, torch.Tensor):
        raise TypeError('Expected two tensors')
    if left.dtype != torch.bool or right.dtype != torch.bool or left.layout != torch.strided or right.layout != torch.strided:
        raise TypeError('Expected two strided boolean tensors')
    # Read the byte before converting it to a predicate. Casting a bool
    # tensor to bool again can leave the original noncanonical bytes intact.
    a, b = torch.broadcast_tensors(boolean_bytes(left), boolean_bytes(right))
    # Both inputs to the binary op have the result shape. This also avoids
    # relying on support for a left scalar broadcast in the XMLIR kernel.
    a = a.contiguous()
    b = b.contiguous()
    if op in (torch.bitwise_xor, torch.logical_xor):
        return torch.ne(a, b)
    if op in (torch.bitwise_and, torch.logical_and):
        return torch.bitwise_and(a, b)
    return torch.bitwise_or(a, b)
