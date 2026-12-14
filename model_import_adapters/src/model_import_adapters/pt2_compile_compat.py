"""Execute unchanged PT2 bytecode through an ordinary nn.Module on PyTorch 2.7.

The 2.7 Dynamo GraphModule path repeatedly scans original FX provenance. The
adapter retains parameters, buffers, input hooks and forward bytecode, while
using the normal nn.Module tracing path. It changes no operators or guards.
"""
from __future__ import annotations

import hashlib
import inspect
import types
from typing import Any

import torch
from torch import nn


class _Pt2ExecutionModule(nn.Module):
    pass


def pt2_execution_module(module: torch.fx.GraphModule) -> tuple[nn.Module, dict[str, Any]]:
    """Return a zero-copy execution view for affected PyTorch 2.7 builds.

    The original ExportedProgram/GraphModule remains authoritative. The view
    shares state tensors, so it is intended for the frozen inference model,
    not independent training or mutation. Input-validation hooks are retained.
    """
    if not isinstance(module, torch.fx.GraphModule):
        raise TypeError("Expected ExportedProgram.module() GraphModule")
    from torch._dynamo.output_graph import SubgraphTracer

    source = inspect.getsource(SubgraphTracer.create_proxy)
    affected = (torch.__version__.startswith("2.7.")
                and "self._orig_gm_meta = [" in source
                and "self._cur_code = tx.f_code" not in source)
    evidence = {"active": affected, "torch_version": torch.__version__,
                "graph_operations_modified": False, "input_hooks_modified": False}
    if not affected:
        return module, evidence
    view = _Pt2ExecutionModule()
    for name, value in vars(module).items():
        view.__dict__[name] = value.copy() if isinstance(value, dict) else value
    # Export input hooks read this GraphModule property for placeholder constraints.
    view.graph = module.graph
    original = module.forward.__func__
    code = original.__code__.replace(co_filename=original.__code__.co_filename + ".pt2_execution")
    forward = types.FunctionType(code, original.__globals__, original.__name__,
                                 original.__defaults__, original.__closure__)
    forward.__kwdefaults__ = original.__kwdefaults__
    forward.__annotations__ = dict(original.__annotations__)
    view.forward = types.MethodType(forward, view)
    if module.forward.__code__.co_code != view.forward.__code__.co_code:
        raise RuntimeError("PT2 forward bytecode changed")
    expected_state = module.state_dict(keep_vars=True)
    actual_state = view.state_dict(keep_vars=True)
    if expected_state.keys() != actual_state.keys():
        raise RuntimeError("PT2 model state keys changed")
    for name, value in expected_state.items():
        actual = actual_state[name]
        if actual is not value:
            raise RuntimeError("PT2 model state was not shared: " + name)
    evidence.update(forward_bytecode_sha256=hashlib.sha256(code.co_code).hexdigest(),
                    original_graphmodule_modified=False, state_tensors_shared=True,
                    input_pre_hook_count=len(view._forward_pre_hooks))
    return view, evidence
