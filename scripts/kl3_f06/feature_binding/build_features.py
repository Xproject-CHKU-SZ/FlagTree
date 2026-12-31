"""Build paired F06 releases with identical dynamic-axis handling."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "delegated_tuning"))
import build_cooperative as cooperative


def build(parent, *, delegate):
    files = cooperative.build(parent)
    if not delegate:
        # Keep the same weak marks for embeddings. Only the tuner hooks,
        # accounting and delegated kernels differ.
        plain = cooperative.build_dynamic.build(parent)
        plain["shape_binding.py"] = files["shape_binding.py"]
        files = plain
    files["input_leaves.py"] = (HERE / "input_leaves.py").read_text()
    files["shape_binding.py"] = cooperative.replace(
        files["shape_binding.py"], "from torch.utils._pytree import tree_leaves",
        "from input_leaves import feature_leaves as tree_leaves")
    for key, src in files.items():
        compile(src, key, "exec")
    return files
