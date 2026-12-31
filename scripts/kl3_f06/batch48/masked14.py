import torch
class _MaskedSequence(torch.nn.Module):
    """Normalize variable lengths before Dynamo checks its static guards."""

    def __init__(self, model, compiled, buckets):
        super().__init__()
        self.compiled = compiled
        # The compiled module already owns the parameters. Keep the original
        # call (including module hooks) for inputs outside the declared shapes.
        self._eager = model.__call__
        self.buckets = buckets

    def forward(self, input_ids, attention_mask, token_type_ids):
        args = (input_ids, attention_mask, token_type_ids)
        if (isinstance(input_ids, torch.Tensor) and input_ids.ndim == 2 and input_ids.size(1) > 0
                and all(isinstance(t, torch.Tensor) and t.shape == input_ids.shape
                        and t.device == input_ids.device and t.dtype == torch.int64
                        and t.layout == torch.strided for t in args)):
            batch, width = input_ids.shape
            for size, length in self.buckets:
                if batch == size and width <= length:
                    if width < length:
                        args = tuple(torch.nn.functional.pad(t, (0, length - width)) for t in args)
                    return self.compiled(*args)
        return self._eager(*args)


def _sequence_shapes(buckets):
    shapes = tuple(tuple(shape) for shape in buckets)
    if not shapes or any(len(shape) != 2 or any(type(n) is not int or n <= 0 for n in shape)
                         for shape in shapes):
        raise ValueError('Expected positive (batch, length) pairs for masked_sequence_buckets')
    return tuple(sorted(set(shapes)))


