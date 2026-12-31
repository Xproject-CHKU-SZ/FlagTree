"""Run with a built runner on sys.path. No accelerator needed."""
from collections import UserDict
import torch

from input_leaves import feature_leaves
from shape_binding import input_axes, guarded


def check():
    x = torch.arange(30).view(5, 6).T
    original = {0}
    x._dynamo_weak_dynamic_indices = original
    mask = x > 0
    features = UserDict({"nested": [UserDict(ids=x, mask=mask)], "alias": x})
    features["self"] = features
    leaves = list(feature_leaves(features))
    assert leaves[0] is x and leaves[1] is mask and leaves[2] is x
    try:
        with input_axes((features,), {}) as shapes:
            assert shapes == [[6, 5], [6, 5]]
            assert x._dynamo_weak_dynamic_indices == {0, 1}
            assert mask._dynamo_weak_dynamic_indices == {0, 1}
            raise ValueError("intentional exception")
    except ValueError as error:
        assert str(error) == "intentional exception"
    assert x._dynamo_weak_dynamic_indices is original and original == {0}
    assert not hasattr(mask, "_dynamo_weak_dynamic_indices")
    assert features["alias"] is x and x.stride() == (1, 6)

    class Encoder(torch.nn.Module):
        def forward(self, batch):
            return torch.where(batch["attention_mask"], batch["input_ids"] + 1, 0)

    model = Encoder()
    counters = dict(calls=0, warm=0, without_graph=0, builds=[], cold=[])
    limit = torch._dynamo.config.recompile_limit
    run = guarded(model.forward, lambda graph, examples: graph.forward, counters)
    for width in range(5, 22):
        value = torch.arange(width * 3).view(3, width)
        batch = UserDict(input_ids=value, attention_mask=value % 2 == 0)
        assert torch.equal(run(batch), model(batch))
        assert not hasattr(value, "_dynamo_weak_dynamic_indices")
    assert limit == torch._dynamo.config.recompile_limit
    assert len(counters["builds"]) == 1 and counters["warm"] == 16
    print(counters)


if __name__ == "__main__":
    check()
