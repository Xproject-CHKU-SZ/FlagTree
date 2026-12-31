"""Candidate: describe the vendor inference output layout without changing math."""
import hashlib
from contextlib import contextmanager
from pathlib import Path


def reviewed_p800_attention_runtime():
    import torch
    import torch._meta_registrations as meta
    import torch._subclasses.fake_impls as impls
    import torch._subclasses.fake_tensor as fake
    from triton.runtime import driver

    if str(torch.__version__) != '2.9.0+cu129':
        return False
    target = driver.active.get_current_target()
    if (target.backend, target.arch) != ('cuda', 3):
        return False
    expected = {
        meta: 'f08ec0133a45d6b7a6b1daea338c4d16774ac3aa2771b4bac2562e12d139c535',
        impls: '2457fb35997fd9ba3da96a11e1f7afcbb1ce4a0e20fe7ad46417a07e4681575e',
        fake: 'cd63bf127db858651358bd20d9fc73ccea4aabd8d205a2118d4123150463af5a',
    }
    return all(hashlib.sha256(Path(mod.__file__).read_bytes()).hexdigest() == digest
               for mod, digest in expected.items())


def install_vendor_sdpa_fake_layout():
    import torch
    import torch._meta_registrations as meta
    import torch._subclasses.fake_impls as impls
    import torch._subclasses.fake_tensor as fake

    assert reviewed_p800_attention_runtime()
    op = torch.ops.aten._scaled_dot_product_efficient_attention.default
    assert op not in impls.op_implementations_dict, 'An existing fake implementation requires separate review'
    record = dict(scope='Candidate P800 all-contiguous-QKV inference FakeTensor layout only; actual operator unchanged',
                  calls=0, skipped=0, restored=False)

    def fake_layout(mode, func, query, key, value, attn_bias, compute_log_sumexp,
                    dropout_p=0.0, is_causal=False, *, scale=None):
        if (query.device.type != 'cuda' or query.dtype not in (torch.float16, torch.float32)
                or query.ndim != 4 or key.ndim != 4 or value.ndim != 4
                or not all(t.is_contiguous() for t in (query, key, value))
                or any(t.requires_grad for t in (query, key, value))
                or compute_log_sumexp or dropout_p != 0.0):
            record['skipped'] += 1
            return NotImplemented
        with mode:
            output = meta.meta__scaled_dot_product_efficient_attention(
                query, key, value, attn_bias, compute_log_sumexp, dropout_p,
                is_causal, scale=scale)
            # Only fake tensors are handled here; this never copies real data.
            contiguous_output = output[0].contiguous()
        record['calls'] += 1
        return (contiguous_output, *output[1:])

    impls.op_implementations_dict[op] = fake_layout
    fake.FakeTensorMode.cache_clear()

    def restore():
        assert impls.op_implementations_dict.get(op) is fake_layout
        del impls.op_implementations_dict[op]
        fake.FakeTensorMode.cache_clear()
        record['restored'] = True

    return record, restore


def install_p800_flash_fake_layout(record):
    """Describe the dense P800 inference contract for the reviewed flash layouts."""
    import torch
    from torch import _meta_registrations as meta
    from torch._subclasses import fake_impls, fake_tensor

    assert reviewed_p800_attention_runtime()
    op = torch.ops.aten._scaled_dot_product_flash_attention.default
    registry = fake_impls.op_implementations_dict
    assert op not in registry
    record.update(calls=0, signatures=[], restored=False)

    def describe(mode, func, query, key, value, dropout_p=0., is_causal=False,
                 return_debug_mask=False, *, scale=None):
        tensors = (query, key, value)
        if (dropout_p != 0. or is_causal or return_debug_mask or scale not in (None, 0.125, 1.)
                or query.device.type != 'cuda' or query.ndim != 4
                or query.dtype not in (torch.float16, torch.float32)
                or any(t.device != query.device or t.dtype != query.dtype or t.requires_grad
                       or t.ndim != 4 or type(t.storage_offset()) is not int or t.storage_offset() != 0
                       or any(type(n) is not int for n in (*t.shape, *t.stride())) for t in tensors)):
            return NotImplemented
        b, h, seq, width = query.shape
        if min(b, h, seq) < 1 or width not in (64, 80) or any(t.shape != query.shape for t in tensors):
            return NotImplemented
        head_major = (h * seq * width, seq * width, width, 1)
        sequence_major = (h * seq * width, width, h * width, 1)
        if any(tuple(t.stride()) not in (head_major, sequence_major) for t in tensors):
            return NotImplemented
        with mode:
            baseline = meta.meta__scaled_dot_product_flash_attention(
                query, key, value, dropout_p, is_causal, return_debug_mask, scale)
            out = torch.empty_strided(query.shape, sequence_major, device=query.device, dtype=query.dtype)
            cu_q = torch.empty((b+1,), device=query.device, dtype=torch.int32)
            cu_k = torch.empty_like(cu_q)
            seed = torch.empty((), device='cpu', dtype=torch.int64)
            offset = torch.empty_like(seed)
        record['calls'] += 1
        signature = dict(shape=list(query.shape), dtype=str(query.dtype), input_strides=[list(t.stride()) for t in tensors],
                         scale=scale, output_stride=list(sequence_major))
        if signature not in record['signatures']:
            record['signatures'].append(signature)
        return (out, baseline[1], cu_q, cu_k, *baseline[4:6], seed, offset, *baseline[8:])

    registry[op] = describe
    fake_tensor.FakeTensorMode.cache_clear()

    def restore():
        assert registry.get(op) is describe
        del registry[op]
        fake_tensor.FakeTensorMode.cache_clear()
        record['restored'] = True

    return restore


def _masked_efficient_signature(query, key, value, attn_bias, compute_log_sumexp,
                                dropout_p=0., is_causal=False, *, scale=None):
    import torch
    if attn_bias is None or compute_log_sumexp or dropout_p or is_causal or scale is not None:
        return None
    tensors = (query, key, value, attn_bias)
    if any(t.device != query.device or t.device.type != 'cuda' or t.dtype != torch.float32
           or t.requires_grad or t.is_nested or t.ndim != 4 or t.layout != torch.strided
           or any(type(n) is not int for n in (*t.shape, *t.stride(), t.storage_offset())) for t in tensors):
        return None
    b, h, seq, width = query.shape
    sequence_batch = (h*width, width, b*h*width, 1)
    if (min(b, h, seq, width) <= 1 or any(t.shape != query.shape or t.stride() != sequence_batch
                                          for t in (query, key, value))
            or tuple(attn_bias.shape) != (b, h, seq, seq)):
        return None
    return (str(query.device), tuple(query.shape), tuple(t.storage_offset() for t in tensors),
            tuple(attn_bias.stride()), query is key, key is value, query is value,
            tuple(torch._C._is_alias_of(a,b) for a,b in ((query,key),(key,value),(query,value))))


def _record_masked_efficient_call(record, op, args, kwargs, outputs):
    import torch
    signature = _masked_efficient_signature(*args, **kwargs)
    if signature is None:
        return
    inputs = [t for t in (*args, *kwargs.values()) if isinstance(t, torch.Tensor)]
    def fresh_layout(result):
        if any(not isinstance(t, torch.Tensor) or t.layout != torch.strided or t.storage_offset()
               or t.requires_grad or any(torch._C._is_alias_of(t, x) for x in (*inputs, *result[:i]))
               for i,t in enumerate(result)):
            return None
        return tuple((tuple(t.shape), tuple(t.stride()), str(t.dtype).removeprefix('torch.'), str(t.device))
                     for t in result)
    layout = fresh_layout(outputs)
    if layout is None:
        return
    samples = record.setdefault('masked_efficient_layouts', [])
    def register(key, metadata, role):
        sample = next((s for s in samples if s['signature'] == key), None)
        if sample is not None:
            if sample['outputs'] != metadata:
                sample['ambiguous'] = True
            sample['native_calls'] += 1
            return False
        samples.append(dict(signature=key, outputs=metadata, native_calls=1, fake_calls=0, role=role))
        return True
    if not register(signature,layout,'model'):
        return
    # AOT can split the three slices of a packed projection into separate buffers.
    # Measure that second call with the same values and strides before admitting it.
    if len(args) < 3 or not any(signature[2][:3]):
        return
    repacked = {}
    for t in args[:3]:
        if id(t) not in repacked:
            repacked[id(t)] = torch.empty_strided(t.shape, t.stride(), dtype=t.dtype, device=t.device).copy_(t)
    alternate = (*(repacked[id(t)] for t in args[:3]), *args[3:])
    key = _masked_efficient_signature(*alternate, **kwargs)
    if key is None or any(s['signature'] == key for s in samples):
        return
    result = op(*alternate, **kwargs)
    inputs = [t for t in (*alternate, *kwargs.values()) if isinstance(t, torch.Tensor)]
    metadata = fresh_layout(result)
    if metadata is not None and torch.equal(result[0],outputs[0]):
        register(key,metadata,'separate_buffers')


@contextmanager
def use_measured_efficient_layouts(record):
    import torch
    from torch._subclasses import fake_impls, fake_tensor
    samples = record.get('masked_efficient_layouts', [])
    if not samples:
        yield
        return
    op = torch.ops.aten._scaled_dot_product_efficient_attention.default
    registry = fake_impls.op_implementations_dict
    previous = registry.get(op)
    def fake(mode, func, *args, **kwargs):
        signature = _masked_efficient_signature(*args, **kwargs)
        for sample in samples:
            if signature == sample['signature'] and not sample.get('ambiguous'):
                with mode:
                    outputs = tuple(torch.empty_strided(shape, stride, dtype=getattr(torch, dtype),
                                    device=device) for shape, stride, dtype, device in sample['outputs'])
                if not sample['fake_calls']:
                    print('F06 capture: masked efficient attention matched native output layouts', flush=True)
                sample['fake_calls'] += 1
                return outputs
        return NotImplemented if previous is None else previous(mode, func, *args, **kwargs)
    registry[op] = fake
    fake_tensor.FakeTensorMode.cache_clear()
    try:
        yield
    finally:
        if previous is None:
            del registry[op]
        else:
            registry[op] = previous
        fake_tensor.FakeTensorMode.cache_clear()


def calibrate_native_mha_layout(run_native, *, optional=False, capture=None):
    """Describe only the native inference calls observed on the current fixture and device."""
    import torch
    from torch._subclasses import fake_impls, fake_tensor
    from torch.utils._python_dispatch import TorchDispatchMode

    op = torch.ops.aten._native_multi_head_attention.default
    if str(torch.__version__) != '2.9.0+cu129' or op in fake_impls.op_implementations_dict:
        if optional:
            return run_native(), None, None
        raise RuntimeError('Unreviewed native attention dispatcher')
    if torch._C._dispatch_has_kernel_for_dispatch_key(op.name(), 'Meta'):
        if optional:
            return run_native(), None, None
        raise RuntimeError('Native attention has a Meta kernel; revalidate before applying M77')
    def tensor_metadata(t):
        return (tuple(t.shape), tuple(t.stride()), str(t.dtype), str(t.device), t.storage_offset())
    def signature(query, key, value, embed_dim, num_head, qkv_weight, qkv_bias,
                  proj_weight, proj_bias, mask=None, need_weights=True, average_attn_weights=True, mask_type=None):
        tensors = (query, key, value, qkv_weight, qkv_bias, proj_weight, proj_bias)
        return (tuple(tensor_metadata(x) for x in tensors), embed_dim, num_head,
                None if mask is None else tensor_metadata(mask), need_weights, average_attn_weights, mask_type,
                query is key, key is value, query is value)
    layouts = {}
    samples = []
    class Observe(TorchDispatchMode):
        def __torch_dispatch__(self, func, types, args=(), kwargs=None):
            kwargs = kwargs or {}
            result = func(*args, **kwargs)
            if capture is not None and func is torch.ops.aten._scaled_dot_product_efficient_attention.default:
                _record_masked_efficient_call(capture, func, args, kwargs, result)
            if func is op:
                if optional and (args[0].is_nested or args[0].device.type != 'cuda' or
                                 args[0].dtype not in (torch.float16, torch.float32) or args[0].ndim != 3):
                    return result
                key = signature(*args, **kwargs)
                if optional and (key[4] or not all(key[-3:])):
                    return result
                if key[4] or any(t is not None and (
                        t.dtype != args[0].dtype or t.device != args[0].device or t.storage_offset()
                        or any(isinstance(x,torch.Tensor) and torch._C._is_alias_of(t,x) for x in args))
                        for t in result):
                    if optional:
                        return result
                    raise RuntimeError('Unexpected output contract for native OpenCLIP attention')
                layout = tuple(None if t is None else tensor_metadata(t) for t in result)
                if layouts.setdefault(key,layout) != layout:
                    raise RuntimeError('Native attention output layout changed for the same input')
                samples.append(key)
            return result
    with torch.no_grad(), Observe():
        output = run_native()
    if not samples:
        if optional:
            return output, None, None
        raise RuntimeError('The public model did not dispatch native multi-head attention')
    record = dict(native_calls=len(samples), layouts=[dict(inputs=k,outputs=v) for k,v in layouts.items()],
                  fake_calls=0, missed_layouts=0, restored=False)
    def describe(mode, func, *args, **kwargs):
        if optional and (args[0].is_nested or any(type(n) is not int
                for tensor in (*args, *kwargs.values()) if isinstance(tensor, torch.Tensor)
                for n in (*tensor.shape, *tensor.stride(), tensor.storage_offset()))):
            return NotImplemented
        key = signature(*args, **kwargs)
        layout = layouts.get(key)
        if layout is None:
            record['missed_layouts'] += 1
            if optional and 'first_unmatched_signature' not in record:
                record['first_unmatched_signature'] = key
            return NotImplemented
        with mode:
            result = tuple(None if v is None else args[0].new_empty_strided(v[0],v[1]) for v in layout)
        if optional and not record['fake_calls']:
            print("F06 capture: native MHA fake layout matched the measured signature", flush=True)
        record['fake_calls'] += 1
        return result
    fake_impls.op_implementations_dict[op] = describe
    fake_tensor.FakeTensorMode.cache_clear()
    def restore():
        if fake_impls.op_implementations_dict.get(op) is describe:
            del fake_impls.op_implementations_dict[op]
            fake_tensor.FakeTensorMode.cache_clear()
        record['restored'] = True
    return output, record, restore


def install_bioclip_efficient_layout(stride, record):
    return _install_masked_efficient_layout((10, 8, 77, 64), (512, 64, 5120, 1),
                                            (0, 0, 80, 1), stride, record)


def _install_masked_efficient_layout(shape, qkv_stride, mask_stride, stride, record, auxiliary=None):
    """Describe the exact masked text-tower native call after its device layout has been measured."""
    import torch
    import torch._meta_registrations as meta
    from torch._subclasses import fake_impls, fake_tensor

    if tuple(stride) != qkv_stride:
        raise ValueError('Unexpected measured sequence-major output layout')
    expected = {meta: 'f08ec0133a45d6b7a6b1daea338c4d16774ac3aa2771b4bac2562e12d139c535',
                fake_impls: '2457fb35997fd9ba3da96a11e1f7afcbb1ce4a0e20fe7ad46417a07e4681575e',
                fake_tensor: 'cd63bf127db858651358bd20d9fc73ccea4aabd8d205a2118d4123150463af5a'}
    if str(torch.__version__) != '2.9.0+cu129' or any(
            hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest() != digest for module, digest in expected.items()):
        raise ValueError('Unreviewed Torch version or SDPA Meta source')
    op = torch.ops.aten._scaled_dot_product_efficient_attention.default
    registry = fake_impls.op_implementations_dict
    if op in registry:
        raise ValueError('An existing efficient-attention FakeTensor override requires review')

    def fake_layout(mode, func, query, key, value, attn_bias, compute_log_sumexp,
                    dropout_p=0.0, is_causal=False, *, scale=None):
        if (compute_log_sumexp or dropout_p != 0.0 or is_causal or scale is not None or attn_bias is None
                or not all(t.device == query.device and t.device.type == 'cuda' and t.dtype == torch.float32
                           and not t.requires_grad and t.storage_offset() == 0 for t in (query, key, value, attn_bias))
                or any(tuple(t.shape) != shape or tuple(t.stride()) != qkv_stride for t in (query, key, value))
                or tuple(attn_bias.shape) != (*shape[:3], shape[2]) or tuple(attn_bias.stride()) != mask_stride):
            return NotImplemented
        with mode:
            original = meta.meta__scaled_dot_product_efficient_attention(
                query, key, value, attn_bias, compute_log_sumexp, dropout_p, is_causal, scale=scale)
            out = torch.empty_strided(shape, stride, dtype=query.dtype, device=query.device)
            if auxiliary is None:
                seed, offset = (torch.empty_like(t, device=query.device) for t in original[2:])
                rest = (original[1], seed, offset)
            else:
                rest = tuple(torch.empty_strided(sizes, strides, dtype=dtype, device=device)
                             for sizes, strides, dtype, device in auxiliary)
        record['calls'] += 1
        return (out, *rest)

    registry[op] = fake_layout
    fake_tensor.FakeTensorMode.cache_clear()

    def restore():
        assert registry.get(op) is fake_layout
        del registry[op]
        fake_tensor.FakeTensorMode.cache_clear()
        record['restored'] = True
    return restore


def calibrate_bioclip_efficient_layout(device, record):
    import torch
    from triton.runtime import driver
    target = driver.active.get_current_target()
    if device.type != 'cuda' or (target.backend, target.arch) != ('cuda', 3):
        raise ValueError('Expected BioCLIP P800 target')
    rng = torch.Generator(device='cpu').manual_seed(261126)
    shape = (10, 8, 77, 64)
    inputs = [torch.randn((77, 10, 8, 64), generator=rng).permute(1, 2, 0, 3) * scale
              for scale in (0.25, 0.25, 1.0)]
    record.update(calls=0, restored=False, checks=[])
    with torch.no_grad():
        q, k, v = inputs
        qkv = [a.to(device) for a in inputs]
        assert all(tuple(t.stride()) == (512, 64, 5120, 1) for t in qkv)
        scores = (q @ k.transpose(-1, -2)) / 8
        for name, bias in [('causal', torch.full((77, 77), float('-inf')).triu(1)),
                           ('finite', torch.randn((77, 77), generator=rng) * 0.15)]:
            backing = torch.nn.functional.pad(bias, (0, 3)).to(device)
            mask = backing[:, :77].expand(10, 8, -1, -1)
            assert tuple(mask.stride()) == (0, 0, 80, 1)
            result = torch.ops.aten._scaled_dot_product_efficient_attention.default(*qkv, mask, False)[0]
            actual = result.detach().cpu()
            reference = (scores + bias).softmax(dim=-1) @ v
            assert result.shape == shape and result.device == device and result.dtype == torch.float32
            stride = tuple(result.stride())
            assert stride == (512, 64, 5120, 1)
            torch.testing.assert_close(actual, reference, atol=3e-4, rtol=3e-4)
            record['checks'].append(dict(mask=name, output_stride=list(stride), max_abs=(actual-reference).abs().max().item()))
    return install_bioclip_efficient_layout(stride, record)

def calibrate_tips_efficient_layout(device, record):
    """Measure all four native outputs for the exact text-tower signature in the run wrapper."""
    import torch
    from triton.runtime import driver

    shape = (32, 12, 64, 64)
    strides = (768, 64, 24576, 1)
    mask_strides = (49152, 4096, 64, 1)
    target = driver.active.get_current_target()
    if device.type != 'cuda' or (target.backend, target.arch) != ('cuda', 3):
        raise ValueError('Expected Tipsv2 P800 target')
    rng = torch.Generator(device='cpu').manual_seed(261128)
    inputs = [torch.randn((64, 32, 12, 64), generator=rng).permute(1, 2, 0, 3) * scale
              for scale in (0.25, 0.25, 1.0)]
    record.update(calls=0, restored=False, checks=[])
    q, k, v = inputs
    with torch.no_grad():
        scores = (q @ k.transpose(-1, -2)) / 8
        gpu_inputs = [t.to(device) for t in inputs]
        assert all(tuple(t.stride()) == strides for t in gpu_inputs)
        masked = torch.full((64, 64), float('-inf')).triu(1).expand(shape).contiguous()
        finite = torch.randn(shape, generator=rng) * 0.15
        metadata = None
        for name, bias in [('causal_dense', masked), ('finite_dense', finite)]:
            mask = bias.to(device)
            assert tuple(mask.stride()) == mask_strides
            results = torch.ops.aten._scaled_dot_product_efficient_attention.default(*gpu_inputs, mask, False)
            out = results[0]
            assert len(results) == 4 and out.dtype == torch.float32 and out.device == device
            assert tuple(out.shape) == shape and tuple(out.stride()) == strides
            assert all(not torch._C._is_alias_of(out, t) for t in (*gpu_inputs, mask))
            reference = (scores + bias).softmax(dim=-1) @ v
            data = out.detach().cpu()
            torch.testing.assert_close(data, reference, atol=3e-4, rtol=3e-4)
            details = tuple((tuple(t.shape), tuple(t.stride()), t.dtype, t.device) for t in results[1:])
            assert all(t.storage_offset() == 0 for t in results)
            if metadata is not None and details != metadata:
                raise RuntimeError('Different auxiliary layouts for the same efficient-attention signature')
            metadata = details
            record['checks'].append(dict(mask=name, output_stride=list(out.stride()),
                auxiliary=[dict(shape=a,stride=b,dtype=str(c),device=str(d)) for a,b,c,d in details],
                max_abs=(data-reference).abs().max().item()))
    return _install_masked_efficient_layout(shape, strides, mask_strides, strides, record, metadata)


def observe_xformers_flash_layout(stack, record):
    """Learn the vendor custom operator's inference returns during the untimed native call."""
    from contextlib import contextmanager, nullcontext
    from hashlib import sha256
    from pathlib import Path
    import sys
    import torch
    from torch._subclasses.fake_tensor import FakeTensorMode
    from torch.utils._python_dispatch import TorchDispatchMode

    module = sys.modules.get('xformers.ops.fmha.flash')
    if (module is None or not reviewed_p800_attention_runtime()
            or sha256(Path(module.__file__).read_bytes()).hexdigest()
            != '41f1be02fc0791c4d421cf57b71e6a3672af67f2560f7900d804aa2060eea8c0'
            or module._USE_PT_FLASH_ATTN):
        return nullcontext()

    definition = module._flash_fwd
    original = definition._abstract_fn
    if original is not module._flash_fwd_abstract:
        return nullcontext()
    op = torch.ops.xformers_flash.flash_fwd.default
    contracts = {}
    record.update(native_calls=0, fake_calls=0, promoted_fake_calls=0, signatures=[])

    def signature(q, k, v, cu_q, cu_k, used_k, len_q, len_k, p, scale, causal,
                  left, right, debug, block_tables):
        if (any(x is not None for x in (cu_q, cu_k, used_k, block_tables))
                or (p, causal, left, right, debug) != (0., False, -1, -1, False)
                or any(t.ndim != 4 or t.device.type != 'cuda' or t.requires_grad
                       or t.device != q.device or t.dtype != q.dtype for t in (q,k,v))
                or any(type(n) is not int for t in (q,k,v) for n in t.shape)
                or type(len_q) is not int or type(len_k) is not int):
            return None
        return (q.dtype,tuple(q.shape),tuple(k.shape),tuple(v.shape),q.device,len_q,len_k,scale)

    def metadata(t):
        if t is None:
            return None
        return (tuple(t.shape), tuple(t.stride()), t.dtype, t.device, t.storage_offset())

    class Observe(TorchDispatchMode):
        def __torch_dispatch__(self, func, types, args=(), kwargs=None):
            output = func(*args, **(kwargs or {}))
            if func is op and not kwargs:
                key = signature(*args)
                if key is not None:
                    values = tuple(metadata(t) for t in output)
                    if len(values) == 3 and all(t is None or t[-1] == 0 for t in values):
                        if key not in contracts:
                            record['signatures'].append(dict(
                                qkv=[dict(shape=list(t.shape),stride=list(t.stride()),dtype=str(t.dtype))
                                     for t in args[:3]],
                                returns=[dict(shape=z[0],stride=z[1],dtype=str(z[2]),device=str(z[3]))
                                         if z is not None else None for z in values]))
                        assert contracts.setdefault(key,values) == values
                        record['native_calls'] += 1
            return output

    def describe(*args, **kwargs):
        if not kwargs:
            key = signature(*args)
            values = contracts.get(key)
            if values is None and key is not None and key[0] == torch.float32:
                # The reviewed dense vendor path allocates attention with query.dtype.
                # Its LSE allocation uses the accumulation dtype independently of query.
                half = contracts.get((torch.float16, *key[1:]))
                if half is not None and half[0] is not None and half[0][2] == torch.float16:
                    shape, stride, _, device, offset = half[0]
                    values = ((shape, stride, torch.float32, device, offset), *half[1:])
                    record['promoted_fake_calls'] += 1
            if values is not None:
                record['fake_calls'] += 1
                return tuple(None if z is None else torch.empty_strided(z[0],z[1],dtype=z[2],device=z[3])
                             for z in values)
        return original(*args, **kwargs)

    @contextmanager
    def capture():
        with Observe():
            yield
        if contracts:
            definition.register_fake(describe)
            FakeTensorMode.cache_clear()

            def restore():
                definition.register_fake(original)
                FakeTensorMode.cache_clear()

            stack.callback(restore)
    return capture()
