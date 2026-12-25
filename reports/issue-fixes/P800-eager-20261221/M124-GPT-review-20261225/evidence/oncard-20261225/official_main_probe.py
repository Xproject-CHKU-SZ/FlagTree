"""One original x-benchmark adapter, paired eager/F06, with full-output validation."""
import argparse
import collections
import ctypes
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import statistics
import sys
import time
import traceback

from loader_compat import start_python_stack_monitor

def install_tomoro_token_types(processor, model, revision):
    import hashlib
    import inspect
    from pathlib import Path
    from transformers import __version__

    revisions = {
        'TomoroAI/tomoro-colqwen3-embed-4b': '13517a29e8c5e408f7f2684337ed407df3acb212',
        'TomoroAI/tomoro-colqwen3-embed-8b': '7901e21544bf360868ead6b384b37b3abdf119cf',
    }
    if model not in revisions or revisions[model] != revision or __version__ != '5.0.0':
        return False
    if hasattr(processor, 'create_mm_token_type_ids'):
        return False
    cls = type(processor)
    if cls.__name__ != 'ColQwen3Processor':
        raise ValueError('Unexpected processor for the pinned Tomoro revision')
    source = Path(inspect.getfile(cls)).read_bytes()
    if hashlib.sha256(source).hexdigest() != '8baa88543da868564ab3c4e26d468285221c54ff047fdd5b0d8e6b7bf2d4ea30':
        raise ValueError('Tomoro processor source differs from the reviewed revision')
    image, video = processor.image_token_id, processor.video_token_id
    if (image, video) != (151655, 151656):
        raise ValueError('Unexpected Tomoro tokenizer modality IDs')

    def create_mm_token_type_ids(input_ids):
        return [[1 if token == image else 2 if token == video else 0 for token in row] for row in input_ids]

    processor.create_mm_token_type_ids = create_mm_token_type_ids
    return True

def verify_qwenvl_checkpoint(backbone, directory, shard_names, expected_count):
    """Check each loaded value against the published safetensors before measuring."""
    import math
    import torch
    from safetensors import safe_open

    loaded = backbone.state_dict()
    if len(loaded) != expected_count:
        raise ValueError('Unexpected number of Qwen3-VL backbone tensors')
    seen = set()
    elements = 0
    with torch.no_grad():
        for filename in shard_names:
            with safe_open(str(directory / filename), framework='pt', device='cpu') as shard:
                for fullname in shard.keys():
                    name = fullname.removeprefix('model.')
                    if name == fullname or name not in loaded or name in seen:
                        raise ValueError(f'Unexpected or repeated Qwen3-VL checkpoint key {fullname}')
                    seen.add(name)
                    target = loaded[name].detach()
                    source = shard.get_slice(fullname)
                    shape = tuple(source.get_shape())
                    if tuple(target.shape) != shape or not shape:
                        raise ValueError(f'Unexpected shape for Qwen3-VL parameter {name}')
                    rows = max(1, (2 << 20) // (target.element_size() * max(1, math.prod(shape[1:]))))
                    for start in range(0, shape[0], rows):
                        stop = min(start + rows, shape[0])
                        expected = source[start:stop]
                        if target.dtype != expected.dtype and target.dtype != torch.float32:
                            raise ValueError(f'Unverified precision change for {name}')
                        actual = target[start:stop].cpu()
                        if not torch.equal(actual, expected.to(actual.dtype)):
                            raise ValueError(f'Trained Qwen3-VL checkpoint differs at {name}[{start}:{stop}]')
                    elements += target.numel()
    if seen != set(loaded):
        raise ValueError('Missing trained Qwen3-VL checkpoint keys')
    return dict(tensors=len(seen), elements=elements, verified_all_values=True)

def load_rinna_published_adapter(adapter, root, work, bundle_sha, manifest):
    """Attach the pinned publisher's tokenizer, image transform and trained towers to ImageTextModel."""
    import base64
    import hashlib
    import importlib.util
    import json
    import sys
    import tempfile
    import zlib
    from pathlib import Path
    import torch
    import torchvision.transforms as T
    from safetensors import safe_open
    from transformers import T5Tokenizer
    from x_benchmark.models.image_text import ImageTextModel

    if (type(adapter) is not ImageTextModel or manifest['model'] != 'rinna/japanese-clip-vit-b-16'
            or manifest['revision'] != 'ce22bc39e6f5dcb449e082954211acfb00c2227b'):
        raise ValueError('Unreviewed Rinna model or adapter')
    root = Path(root)
    packed = (root/'validation'/('sources-'+bundle_sha+'.b64')).read_bytes()
    if hashlib.sha256(packed).hexdigest() != bundle_sha:
        raise ValueError('Pinned Japanese CLIP material differs')
    content = json.loads(zlib.decompress(base64.b64decode(packed)))
    verified_weight = next(item for item in manifest['files'] if item['path']=='model.safetensors')
    if content['revision'] != manifest['revision'] or content['weight_sha256'] != verified_weight['sha256']:
        raise ValueError('Japanese CLIP checkpoint identity differs')
    local = Path(tempfile.mkdtemp(prefix='rinna-published-',dir=work))
    for name,encoded in content['payload'].items():
        dest = local/name
        if not dest.resolve().is_relative_to(local) or dest.exists():
            raise ValueError('Invalid pinned Japanese CLIP source path')
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(base64.b64decode(encoded))

    # The model uses a relative import for its published configuration module.
    def import_file(name, file, **kwargs):
        spec = importlib.util.spec_from_file_location(name,file,**kwargs)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module

    package = '_rinna_clip_' + bundle_sha[:16]
    import_file(package, local/'rinna_reference/__init__.py',submodule_search_locations=[str(local/'rinna_reference')])
    model_type = import_file(package+'.modeling_clip',local/'rinna_reference/modeling_clip.py').CLIPModel
    tokenizer_api = import_file(package+'.tokenization',local/'rinna_tokenize.py')
    directory = root/'models/rinna__japanese-clip-vit-b-16'
    model,info = model_type.from_pretrained(str(directory),local_files_only=True,output_loading_info=True)
    if any(info[key] for key in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')):
        raise ValueError(f'Japanese CLIP did not load all weights: {info}')
    model.eval().requires_grad_(False).float()
    state = model.state_dict()
    with safe_open(str(directory/'model.safetensors'),framework='pt',device='cpu') as shard:
        keys = set(shard.keys())
        extra = keys-set(state)
        buffers = dict(model.named_buffers())
        if set(state)-keys or extra != {'text_model.embeddings.position_ids'} or not extra <= buffers.keys():
            raise ValueError('Japanese CLIP checkpoint keys differ')
        state.update({name:buffers[name] for name in extra})
        if len(state) != 399:
            raise ValueError('Japanese CLIP checkpoint is incomplete')
        for name,actual in state.items():
            expected = shard.get_tensor(name)
            if actual.shape != expected.shape or not torch.equal(actual,expected.to(actual.dtype)):
                raise ValueError(f'Japanese CLIP trained value differs at {name}')

    tokenizer = T5Tokenizer.from_pretrained(str(local/'tokenizer'),local_files_only=True)
    tokenizer.do_lower_case = True
    namespace = {'T':T}
    exec(content['transforms'],namespace)
    transform = namespace['_transform'](model.config.vision_config.image_size)
    class Processor:
        def __call__(self, text=None, images=None, return_tensors=None, padding=None, truncation=None, max_length=None):
            if return_tensors!='pt' or (max_length is not None and max_length!=77):
                raise ValueError('Unreviewed Rinna processor request')
            result = tokenizer_api.tokenize(text,tokenizer=tokenizer,device='cpu') if text is not None else {}
            if images is not None:
                result['pixel_values'] = torch.stack([transform(image) for image in images])
            return result
    adapter.processor = Processor()
    adapter.model = model.to(adapter.device)
    adapter._text_max_length = 77
    return dict(kind='rinna_published_image_text_model',handbook='M38',bundle_sha256=bundle_sha,
                checkpoint_sha256=verified_weight['sha256'],trained_tensors_checked=len(state),
                tokenizer_revision='f93982a6f5a8bb9fd483b9deedae693091114b33',text_tokens=77)


ROOT=Path(os.environ.get('BENCH_ROOT',str(Path(__file__).resolve().parent)))
p=argparse.ArgumentParser();p.add_argument('--key',required=True);p.add_argument('--dtype',choices=['float32','float16','checkpoint'],required=True);p.add_argument('--out',required=True);a=p.parse_args()
OUT=Path(a.out);OUT.mkdir(parents=True,exist_ok=True)
spec=next(x for x in json.loads((ROOT/'inventory.json').read_text())['models'] if x['key']==a.key)
state=dict(model=spec['model_name'],dtype=a.dtype,state='running',phase='import',audit=[],
           protocol='official run_benchmark: 3 warmups, 10 measured calls, arithmetic mean; full adapter plus synchronization; loading/compile excluded',
           supplementary_protocol='not collected routinely; official 3-warmup/10-call mean is the reported metric')
state['stack_diagnostics']=[]
_stack_stop=None
_stack_record=None
if (OUT/'hf-cache-resolution.json').exists():state['cache_resolution']=json.loads((OUT/'hf-cache-resolution.json').read_text())
def materialize_zerank_small(adapter, manifest):
    import hashlib
    import importlib.metadata
    import inspect
    from pathlib import Path
    import torch
    from sentence_transformers import CrossEncoder
    from transformers import Qwen3ForCausalLM
    from x_benchmark.models.text_reranker import RerankerModel

    model, revision = 'zeroentropy/zerank-1-small-reranker', 'a65fd51c450e9b47fdddab98e31166ecad21af8d'
    if ((manifest['model'], manifest['revision']) != (model, revision)
            or (adapter.info.model_name, adapter.info.revision) != (model, revision)
            or type(adapter) is not RerankerModel or type(adapter.model) is not CrossEncoder
            or importlib.metadata.version('transformers') != '4.51.3'
            or importlib.metadata.version('sentence-transformers') != '5.7.0'):
        raise ValueError('Unreviewed ZeRank model or runtime')
    source = Path(inspect.getfile(adapter.model.predict)).read_bytes()
    fingerprint = hashlib.sha256(source).hexdigest()
    if fingerprint != '600a32684a0cd7a249274dc60f8d4989fb7534efa3e7c767350583153576dafa' or hasattr(adapter.model, 'inner_model'):
        raise ValueError('Unexpected ZeRank publisher source or initialization state')
    # The pinned predictor constructs its tokenizer and scoring model before iterating over pairs.
    if adapter.forward([]) != []:
        raise RuntimeError('ZeRank returned scores for an empty input')
    inner = adapter.model.inner_model
    if type(inner) is not Qwen3ForCausalLM or {p.dtype for p in inner.parameters()} != {torch.bfloat16}:
        raise ValueError('Unexpected ZeRank lazy scoring model')
    return dict(model=model, revision=revision, source_sha256=fingerprint, lazy_model=type(inner).__name__,
                parameters=sum(p.numel() for p in inner.parameters()), initial_dtype='bfloat16')


def load_stella_pl(adapter, root, manifest):
    import hashlib
    import importlib.metadata
    import inspect
    import json
    from pathlib import Path
    from transformers import AutoModel, Qwen2Config
    from unittest.mock import patch
    from x_benchmark.models.text_embedding import EmbeddingModel

    name = 'sdadas/stella-pl-retrieval'
    rev = '5f7ff9b7e9d413457ee88f9d9affa982f54b2fc0'
    if (type(adapter) is not EmbeddingModel or (adapter.info.model_name, adapter.info.revision) != (name, rev)
            or (manifest['model'], manifest['revision']) != (name, rev)
            or importlib.metadata.version('transformers') != '4.44.2'
            or importlib.metadata.version('sentence-transformers') != '3.0.1'):
        raise ValueError('Unreviewed Stella checkpoint or loading environment')
    folder = Path(root)/'models'/name.replace('/', '__')
    hashes = {'config.json':'70e2c37c490a065ddcdea27d43c38b49a094bdcca0f3a69494c35c89c03d83aa',
              'configuration_qwen.py':'e910d8d53676a3e6804ce2441cd730c6e70c7eaf3b6a45883dadbc0340c4c25a',
              'modeling_qwen.py':'f445ab1d5f02aad89c036f05d6a9a6fa46b56fd920e85a8a4f25b80187debe0c'}
    for file, digest in hashes.items():
        if hashlib.sha256((folder/file).read_bytes()).hexdigest() != digest:
            raise ValueError('Stella checkpoint source mismatch: '+file)
    names=json.loads((folder/'config.json').read_bytes())['auto_map']
    original = AutoModel.register
    observed = []

    def register(cls, config, model, exist_ok=False):
        if (config.__name__ != names['AutoConfig'].split('.')[-1]
                or model.__name__ != names['AutoModel'].split('.')[-1]
                or not config.__module__.endswith('.'+rev+'.configuration_qwen')
                or not model.__module__.endswith('.'+rev+'.modeling_qwen')):
            return original(config, model, exist_ok=exist_ok)
        for typ, file in ((config,'configuration_qwen.py'),(model,'modeling_qwen.py')):
            if hashlib.sha256(Path(inspect.getfile(typ)).read_bytes()).hexdigest() != hashes[file]:
                raise ValueError('Unexpected resolved Stella implementation: '+file)
        if model.config_class is not Qwen2Config or config is Qwen2Config or 'config_class' in model.__dict__:
            raise ValueError('Unexpected Stella configuration-class declaration')
        model.config_class = config
        try:
            result = original(config, model, exist_ok=exist_ok)
        finally:
            del model.config_class
        observed.append((config,model))
        return result

    # Transformers can re-execute the revision-specific module during from_pretrained.
    # Correct that exact class at registration and restore its declaration immediately.
    with patch.object(AutoModel, 'register', classmethod(register)):
        adapter.load()
    loaded = adapter.model[0].auto_model
    if (type(loaded.config),type(loaded)) not in observed or type(loaded).config_class is not Qwen2Config:
        raise RuntimeError('Stella did not load its published model and configuration')
    return dict(model=name,revision=rev,backbone=type(loaded).__name__,config=type(loaded.config).__name__,
                official_loader=type(adapter).__name__,registration_metadata_restored=True)


def load_published_fgclip(adapter, root, manifest):
    import hashlib
    import inspect
    import json
    from pathlib import Path
    from unittest.mock import patch

    import transformers
    from transformers import AutoModel, AutoModelForCausalLM, CLIPImageProcessor, CLIPProcessor, CLIPTokenizer, CLIPTokenizerFast
    from x_benchmark.models.image_text import ImageTextModel, _resolve_text_max_length

    name = 'qihoo360/fg-clip-large'
    revision = '5a8f0f23b5a06dc92310e907599b2a0c2d58fe6f'
    if (type(adapter) is not ImageTextModel or transformers.__version__ != '4.44.2'
            or (adapter.info.model_name, adapter.info.revision) != (name, revision)
            or (manifest['model'], manifest['revision']) != (name, revision)):
        raise ValueError('Unreviewed FG-CLIP loader')
    folder = Path(root) / 'models' / name.replace('/', '__')
    fingerprints = {
        'config.json': 'a350b9591d78146fe0bee98165d1146e43ddd1976a6819d172a7b68d498f378a',
        'modeling_clip.py': '9be3580b200858591c61f660674aebc54df77a784cd9bcb00854b87f487c00ac',
        'modeling_fgclip.py': '97039bb9eb32693cb49a26891a262fe5f7dffd93a052c729ae769cf5ccf594dd',
        'preprocessor_config.json': 'd253881f65322dc546df59cf925a408e5538b8ecb5a1b496cdd36af9992686d4',
        'tokenizer_config.json': '83cef1a5979147985887a84eda9cb13bae5f3f5413c74c92360f310a35361755',
    }
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    if any(sha(folder / file) != digest for file, digest in fingerprints.items()):
        raise ValueError('FG-CLIP publisher configuration or source differs from the tested revision')
    original = adapter.load_transformers_model
    expected_adapter = '63f76011f75df2fcf61f560996d7d2389509c0b05fe35bf9761f2f14882d21a8'
    expected_base = 'baa8d5b94bfec3c9346ac036cf89d7ed4b1b91b6fdba094d9d4ba0aeb524e368'
    if sha(Path(inspect.getfile(ImageTextModel))) != expected_adapter or sha(Path(inspect.getfile(original))) != expected_base:
        raise ValueError('Unreviewed benchmark image-text loading path')
    config = json.loads((folder / 'config.json').read_bytes())
    declared = config['auto_map']['AutoModelForCausalLM']

    def published_factory(model_class, **kwargs):
        if model_class is not AutoModel:
            raise ValueError('Unexpected FG-CLIP factory request')
        result = original(AutoModelForCausalLM, **kwargs)
        if type(result).__name__ != declared.split('.')[-1] or sha(Path(inspect.getfile(type(result)))) != fingerprints['modeling_fgclip.py']:
            raise ValueError('Loaded FG-CLIP class differs from publisher declaration')
        return result

    with patch.object(adapter, 'load_transformers_model', published_factory):
        adapter.load()
    tokenizer = adapter.processor
    if not isinstance(tokenizer, (CLIPTokenizer, CLIPTokenizerFast)):
        raise ValueError('Unexpected processor returned by the pinned FG-CLIP loader: '+type(tokenizer).__name__)
    processor = CLIPImageProcessor.from_pretrained(name, revision=revision, local_files_only=True)
    adapter.processor = CLIPProcessor(image_processor=processor, tokenizer=tokenizer)
    adapter._text_max_length = _resolve_text_max_length(adapter.model, adapter.processor)
    if adapter._text_max_length != 77:
        raise ValueError('Unexpected FG-CLIP short-caption length')
    adapter._text_padding = lambda: 'max_length'

    def select_caption_positions(module, args, kwargs):
        # The inherited joint forward omits the switch used by the publisher's short-caption API.
        if 'walk_short_pos' not in kwargs:
            kwargs = dict(kwargs, walk_short_pos=True)
        return args, kwargs

    adapter.model.text_model.register_forward_pre_hook(select_caption_positions, with_kwargs=True)
    return dict(handbook='M38', factory='AutoModelForCausalLM', published_class=declared,
                caption_positions='published short captions, 77 tokens',
                image_processor=type(processor).__name__, text_processor=type(tokenizer).__name__,
                revision=revision, publisher_sha256=fingerprints)


CHINESE_CLIP_REVISION = ('OFA-Sys/chinese-clip-vit-base-patch16', '36e679e65c2a2fead755ae21162091293ad37834')
ALTCLIP_FLASH_SHAPE = (1, 160, 257, 64)
M102_FLASH_SHAPES = {
    ('BAAI/AltCLIP', '17788d7d45af0e41d0f10682fe91d655ac96435c'): ALTCLIP_FLASH_SHAPE,
    CHINESE_CLIP_REVISION: (1, 384, 197, 64),
}


def install_clip_flash_fake_layout(shape, stride, record):
    """Use the P800 layout measured for this pinned CLIP inference signature."""
    import hashlib
    from pathlib import Path
    import torch
    import torch._meta_registrations as meta
    import torch._subclasses.fake_impls as impls
    import torch._subclasses.fake_tensor as fake

    expected = {
        meta: 'f08ec0133a45d6b7a6b1daea338c4d16774ac3aa2771b4bac2562e12d139c535',
        impls: '2457fb35997fd9ba3da96a11e1f7afcbb1ce4a0e20fe7ad46417a07e4681575e',
        fake: 'cd63bf127db858651358bd20d9fc73ccea4aabd8d205a2118d4123150463af5a',
    }
    op = torch.ops.aten._scaled_dot_product_flash_attention.default
    if str(torch.__version__) != '2.9.0+cu129' or any(
            hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest() != sha for module, sha in expected.items()):
        raise ValueError('Unreviewed Torch flash attention Meta implementation')
    if op in impls.op_implementations_dict:
        raise ValueError('An existing FlashAttention FakeTensor override requires review')
    _, heads, length, width = shape
    input_stride = (heads * length * width, length * width, width, 1)
    if len(stride) != 4 or tuple(stride[1:]) != (width, heads * width, 1) or stride[0] < 0:
        raise ValueError('Measured FlashAttention output differs from the verified P800 layout')

    def fake_layout(mode, func, query, key, value, dropout_p=0., is_causal=False, return_debug_mask=False, *, scale=None):
        if (scale != 1.0 or dropout_p != 0.0 or is_causal or return_debug_mask
                or not all(t.device == query.device and t.device.type == 'cuda' and t.dtype == torch.float32
                           and not t.requires_grad and tuple(t.shape) == shape and tuple(t.stride()) == input_stride
                           for t in (query,key,value))):
            return NotImplemented
        with mode:
            original = meta.meta__scaled_dot_product_flash_attention(query,key,value,dropout_p,is_causal,return_debug_mask,scale)
            output = torch.empty_strided(shape,stride,device=query.device,dtype=query.dtype)
            # The normal FakeTensor dispatcher places the Meta seed/offset placeholders on the query device.
            seed, offset = (torch.empty_like(t, device=query.device) for t in original[6:8])
        record['calls'] += 1
        return (output,*original[1:6],seed,offset,*original[8:])

    impls.op_implementations_dict[op] = fake_layout
    fake.FakeTensorMode.cache_clear()

    def restore():
        assert impls.op_implementations_dict.get(op) is fake_layout
        del impls.op_implementations_dict[op]
        fake.FakeTensorMode.cache_clear()
        record['restored'] = True

    return restore


def calibrate_clip_flash_layout(device, shape, record):
    import torch
    from triton.runtime import driver
    target = driver.active.get_current_target()
    if device.type != 'cuda' or target.backend != 'cuda' or target.arch != 3:
        raise ValueError('Expected the P800 inference target for M102')
    rng = torch.Generator(device='cpu').manual_seed(120261126)
    with torch.no_grad():
        cpu_args = [torch.randn(shape, generator=rng) * scale for scale in (0.35, 0.35, 1.0)]
        q, k, v = cpu_args
        args = [t.to(device) for t in cpu_args]
        result = torch.ops.aten._scaled_dot_product_flash_attention.default(*args,scale=1.0)[0]
        out = result.detach().cpu()
        record.update(device=str(device), shape=list(result.shape), dtype=str(result.dtype), stride=list(result.stride()),
                      input_strides=[list(t.stride()) for t in args], calls=0, restored=False, outside=0, max_abs=0.)
        if result.shape != q.shape or result.dtype != torch.float32:
            raise ValueError('Unexpected real CLIP FlashAttention return')
        for start in range(0,shape[1],8):
            selection = slice(start,start + 8)
            weights = (q[:,selection] @ k[:,selection].transpose(-2,-1)).softmax(-1)
            expected = weights @ v[:,selection]
            error = (out[:,selection] - expected).abs()
            if not torch.isfinite(error).all():
                raise ValueError('Nonfinite FlashAttention calibration output')
            record['outside'] += int((error > 0.0003 + 0.0003 * expected.abs()).sum())
            record['max_abs'] = max(record['max_abs'],error.max().item())
        # Chinese-CLIP has a separately measured native FP32 deviation. Install its
        # verified layout so the original selector can check the full public outputs.
        record['calibration_within_tolerance'] = record['outside'] == 0
        if shape == ALTCLIP_FLASH_SHAPE and record['outside']:
            raise ValueError('Real FlashAttention output exceeded the independent FP32 reference tolerance')
        return install_clip_flash_fake_layout(shape, tuple(result.stride()), record)


def observe_reference_attention(forward, record):
    from unittest.mock import patch

    import torch
    from torch.nn import functional as functional
    from torch.nn.attention import SDPBackend, sdpa_kernel

    original = functional.scaled_dot_product_attention

    def signature(value):
        if isinstance(value, torch.Tensor):
            return dict(shape=list(value.shape), stride=list(value.stride()),
                        dtype=str(value.dtype), device=str(value.device))
        return value

    def observed(*args, **kwargs):
        record['calls'] += 1
        layout = dict(args=[signature(arg) for arg in args],
                      kwargs={key: signature(value) for key, value in kwargs.items()})
        if layout not in record['layouts']:
            record['layouts'].append(layout)
        try:
            return original(*args, **kwargs)
        except RuntimeError as error:
            record.update(failed_call=record['calls'], failed_layout=layout, original_error=str(error))
            # An untimed diagnostic on the actual failed operands. Keep the original
            # exception as the formal outcome even if another implementation works.
            q, k = args[:2]
            elements = sum(v.numel() for v in (*args, *kwargs.values()) if isinstance(v, torch.Tensor))
            scores = q.shape[0] * q.shape[1] * q.shape[-2] * k.shape[-2] if q.ndim == k.ndim == 4 else 0
            if q.ndim == k.ndim == 4 and q.dtype == torch.float32 and elements <= 8000000 and scores <= 8000000:
                def on_cpu(value):
                    return value.detach().cpu() if isinstance(value, torch.Tensor) else value
                try:
                    with sdpa_kernel(SDPBackend.MATH):
                        cpu = original(*(on_cpu(v) for v in args), **{n:on_cpu(v) for n,v in kwargs.items()})
                        output = original(*args, **kwargs).detach().cpu()
                    difference = (output - cpu).abs()
                    bound = .0003 + .0003 * cpu.abs()
                    record['math_control'] = dict(shape=list(cpu.shape), dtype=str(output.dtype),
                        finite=bool(torch.isfinite(output).all() and torch.isfinite(cpu).all()),
                        max_absolute_error=difference.max().item() if cpu.numel() else 0.,
                        outside_tolerance=int((difference > bound).sum()))
                except Exception as control_error:
                    record['math_control_error'] = repr(control_error)
            raise

    record.update(calls=0, layouts=[])
    with patch.object(functional, 'scaled_dot_product_attention', observed):
        return forward()


def install_host_region_guard(pruning):
    digest = hashlib.sha256(Path(pruning.__file__).read_bytes()).hexdigest()
    if digest != 'ddb4c921ff105fa3b302a7cc748d1970d25db5bfd0eff391599be85a109a9ff5':
        raise ValueError('Unreviewed F06 region calibration implementation')
    extract = pruning.extract_regions
    record = dict(issue='M101', source_sha256=digest, host_region_signatures=[])

    def checked_regions(graph):
        regions, domain = extract(graph)
        for region in regions:
            inputs = region['identity']['inputs']
            if inputs and all(spec['device'] == 'cpu' for spec in inputs):
                signatures = record['host_region_signatures']
                if region['signature'] not in signatures:
                    signatures.append(region['signature'])
                # The pinned shortlist retains every policy for unsupported domains.
                raise ValueError('CPU-only region cannot be calibrated for P800 SDNN')
        return regions, domain

    pruning.extract_regions = checked_regions
    return record


def install_static_pruning_guard(pruning, torch):
    source_digest = hashlib.sha256(Path(pruning.__file__).read_bytes()).hexdigest()
    if source_digest != 'ddb4c921ff105fa3b302a7cc748d1970d25db5bfd0eff391599be85a109a9ff5':
        raise ValueError('Unreviewed F06 region calibration implementation')
    original_spec = pruning._spec
    record = dict(issue='M92', source_sha256=source_digest, symbolic_boundaries=0)

    def static_spec(value):
        spec = original_spec(value)
        if any(isinstance(dim, torch.SymInt) for dim in (*spec['shape'], *spec['stride'])):
            record['symbolic_boundaries'] += 1
            raise ValueError('Symbolic shapes or strides cannot define a static calibration domain')
        return spec

    pruning._spec = static_spec
    return record


def failed_selector_route(error, selection):
    """Read the selected route from the failing call's live Python frame."""
    if not selection or selection.get('state') != 'validating':
        return None
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if (frame.f_code.co_name == 'select_whole_model'
                and frame.f_globals.get('__name__', '').endswith('._whole_model_selection')
                and frame.f_locals.get('record') is selection):
            values = frame.f_locals
            name = values.get('name')
            routes = values.get('all_routes', {})
            if type(name) is str and name in routes and routes[name] is values.get('route'):
                source = Path(frame.f_code.co_filename)
                return dict(route=name, variant=selection.get('resource_variants', {}).get(name),
                            selector_file=source.name, selector_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                            selector_line=tb.tb_lineno, stage=selection['state'])
        tb = tb.tb_next
    return None


def save():
    tmp = OUT / 'status.tmp'
    # Candidate search can emit hundreds of MB. Keep a line per top-level
    # field while encoding each value once using the compact JSON encoder.
    with tmp.open('w', encoding='utf-8') as stream:
        stream.write('{')
        for index, (key, value) in enumerate(state.items()):
            stream.write(',\n  ' if index else '\n  ')
            stream.write(json.dumps(key) + ': ')
            stream.write(json.dumps(value, separators=(',', ':'), default=str))
        stream.write('\n}\n')
    tmp.replace(OUT / 'status.json')
    brief={key:state[key] for key in ('model','dtype','state','phase','speedup') if key in state}
    if state.get('error'):
        brief['error']=str(state['error'])[:2000]
    tmp=OUT/'live-progress.tmp';tmp.write_text(json.dumps(brief));tmp.replace(OUT/'live-progress.json')
def inspect_reference_repeatability(original, copied, inputs, features, gold, copied_first, *, fresh_copy=False):
    """Compare repeated native outputs and sampled intermediate tensors after a failed reference check."""
    import torch

    def compare_features(left, right):
        result = {}
        for key in sorted(left.keys() | right.keys()):
            x, y = left.get(key), right.get(key)
            if x is None or y is None or x.shape != y.shape or x.dtype != y.dtype:
                result[key] = dict(matching_structure=False)
                continue
            close = torch.isclose(x, y, atol=0.0003, rtol=0.0003)
            result[key] = dict(shape=list(y.shape), dtype=str(y.dtype), bitwise_equal=torch.equal(x, y),
                               outside_by_sample=(~close).reshape(y.shape[0], -1).sum(dim=1).tolist(),
                               elements=y.numel(), max_abs_difference=float((x - y).abs().max().item()))
        return result

    def sampled(value):
        if not isinstance(value, torch.Tensor) or not value.numel():
            return None
        # Basic strided indexing avoids flattening a non-contiguous activation on the device.
        steps = [max(1, (n + 3) // 4) for n in value.shape]
        view = value.detach()[tuple(slice(None, None, step) for step in steps)]
        sample = view.to('cpu').contiguous().reshape(-1)[:256]
        digest = hashlib.sha256(sample.view(torch.uint8).numpy().tobytes()).hexdigest()
        detail = dict(shape=list(value.shape), dtype=str(value.dtype), sampled_elements=sample.numel(),
                      sha256=digest)
        if fresh_copy and value.ndim:
            # The recorded EVIE mismatch was confined to the final image. Include the
            # last coordinate on each axis, even when the regular grid misses it.
            trailing = tuple(slice((n - 1) % step, None, step) for n, step in zip(value.shape, steps))
            tail = value.detach()[trailing].to('cpu').contiguous().reshape(-1)[-256:]
            detail['tail_sha256'] = hashlib.sha256(tail.view(torch.uint8).numpy().tobytes()).hexdigest()
            detail['tail_elements'] = tail.numel()
        return detail

    def snapshot(value):
        if isinstance(value, dict):
            keys = ('input_ids', 'attention_mask', 'pixel_values', 'image_grid_thw', 'position_ids',
                    'last_hidden_state', 'pooler_output', 'token_embeddings', 'multi_vector_embeddings')
            return {k: sampled(value[k]) for k in keys if k in value and isinstance(value[k], torch.Tensor)}
        if isinstance(value, (list, tuple)):
            return {str(i): sampled(v) for i, v in enumerate(value[:3]) if isinstance(v, torch.Tensor)}
        return {'tensor': sampled(value)} if isinstance(value, torch.Tensor) else {}

    def traced_forward(adapter):
        events = []
        model = adapter.model
        selected = set(name for name, _ in model.named_children())
        for name, mod in model.named_modules():
            if name.endswith(('.patch_embed', '.merger')):
                selected.add(name)
            if name.endswith(('.layers', '.blocks')) and isinstance(mod, torch.nn.ModuleList) and len(mod):
                selected.update((name + '.0', name + '.' + str(len(mod) - 1)))

        def record_inputs(name):
            def observe(module, args, kwargs):
                first = snapshot(args[0]) if args and isinstance(args[0], dict) else snapshot(args)
                events.append(dict(module=name, stage='input', args=first, kwargs=snapshot(kwargs)))
            return observe

        def record_output(name):
            def observe(module, args, output):
                events.append(dict(module=name, stage='output', values=snapshot(output)))
            return observe

        handles = []
        try:
            for name, module in model.named_modules():
                if name in selected:
                    handles.append(module.register_forward_pre_hook(record_inputs(name), with_kwargs=True))
                    handles.append(module.register_forward_hook(record_output(name)))
            with torch.no_grad():
                result = features(adapter.forward(inputs))
        finally:
            for handle in handles:
                handle.remove()
        return result, events

    original_repeat, trace = traced_forward(original)
    copied_repeat, clone_trace = traced_forward(copied)
    first_difference = next((i for i, (a, b) in enumerate(zip(trace, clone_trace)) if a != b), None)
    if first_difference is None and len(trace) != len(clone_trace):
        first_difference = min(len(trace), len(clone_trace))
    if fresh_copy:
        return dict(original_repeat_vs_formal=compare_features(original_repeat, gold),
                    first_fresh_copy_vs_formal=compare_features(copied_repeat, gold),
                    first_fresh_copy_vs_first_failed_copy=compare_features(copied_repeat, copied_first),
                    first_different_sampled_event=first_difference, original_events=trace, first_copy_events=clone_trace,
                    scope='Diagnostic copy observed on its first forward after the uninstrumented reference failed.')
    return dict(original_vs_first_copy=compare_features(copied_first, gold),
                same_original_repeated=compare_features(original_repeat, gold),
                same_copy_repeated=compare_features(copied_repeat, copied_first),
                original_vs_copy_repeated=compare_features(copied_repeat, original_repeat),
                first_different_sampled_event=first_difference, original_events=trace, copy_events=clone_trace,
                scope='Untimed native repeats after a failed formal reference. All returned features are compared. Intermediate digests are limited samples in observed execution order.')


def check_local_flag_gems(stage):
    module = sys.modules.get('flag_gems')
    if module is not None and getattr(module, 'current_work_registrar', None) is not None:
        raise RuntimeError('Local eager and F06 measurements require FlagGems to be disabled')
    state.setdefault('local_flag_gems', {})[stage] = {
        'enabled': False, 'module_loaded': module is not None,
    }


def phase(name):
    global _stack_stop, _stack_record
    if name in ('native_baseline', 'a100_public_protocol', 'machine_code', 'resource_diagnostics'):
        if _stack_stop is not None:
            _stack_stop()
            if not _stack_record['stopped']:
                raise RuntimeError('Stack observer did not stop before the measurement phase')
            _stack_stop=None
    elif _stack_stop is None:
        _stack_record=dict(handbook_record='M34', start_phase=name,
                           validation='safe-periodic-stack-cpu-validation.json')
        state['stack_diagnostics'].append(_stack_record)
        _stack_stop=start_python_stack_monitor(_stack_record)
    state['phase']=name
    save()
    print(name,flush=True)

def snapshot_routes(stage):
    """Record selected graph variants at a phase boundary, not launch counts."""
    assert state['audit'] and all(x.get('state') in ('selected', 'compiled') for x in state['audit'])
    routes = [x['route'] for x in state['audit']]
    state.setdefault('route_observations', []).append(dict(
        stage=stage, time=time.time(), audit_entries=len(state['audit']), selected_routes=routes))
    if stage == 'f06_timing_end':
        state['routes'] = list(routes)
        state['route_snapshot_scope'] = 'selected_graph_variants_by_end_of_f06_timing'
    return routes

def activate_publisher_runtime(root, spec, manifest):
    """Resolve the extra distributions for an exact, offline publisher revision."""
    import importlib.util

    model = spec['model_name']
    identity = (model, manifest['revision'])
    if identity == ('tencent/WeMM-Embedding-2B', 'bbd6cd4bf52cfc6716f752a2df80b2706720bd95'):
        prefix = 'wemm'
        site_key = 'e96e43ccd246faf818d944ed555026e80268cbfe2495b1603b839ac5f59e701c'
        expected = '23cd22bde1465a579fad254fdd8d0f7eb0d0f34be0f5f44af1066b345330aa56'
        packages = {'av': '17.1.0', 'qwen-vl-utils': '0.0.14', 'decord': '0.6.0'}
        modules = ('av', 'qwen_vl_utils', 'decord')
    elif identity == ('topk-io/topk-embed-v1-small', 'e54485ebab921f2c18c4d092b3f4c40dcca26781'):
        prefix = 'topk'
        site_key = '57d5dc97bd0bdca7008b1840213b4b6396a1abc220e24deff2d958fffa3cb845'
        expected = 'a364b67ccf3fb6ef759235773f7f4d4e4885a9dab3d7b37a060b48487ef6ef1c'
        packages = {'flash-linear-attention': '0.5.1', 'fla-core': '0.5.1'}
        modules = ('fla',)
    else:
        return None
    if manifest['model'] != model:
        raise ValueError('Publisher runtime and checkpoint manifest differ')
    site = root / 'validation' / (prefix + '-dependencies-' + site_key)
    receipt = (site / (prefix + '-runtime.json')).read_bytes()
    if hashlib.sha256(receipt).hexdigest() != expected:
        raise ValueError('Publisher runtime receipt differs from the validated installation')
    sys.path.insert(0, str(site))
    for module in modules:
        found = importlib.util.find_spec(module)
        if not found or not found.origin or not Path(found.origin).resolve().is_relative_to(site):
            raise ImportError(f'Publisher module {module} must load from {site}')
    for package, version in packages.items():
        dist = importlib.metadata.distribution(package)
        if dist.version != version or Path(dist.locate_file('')).resolve() != site:
            raise ImportError(f'Unexpected publisher dependency for {package}')
    return dict(issue='M93', site_identity=site_key, receipt_sha256=expected, versions=packages)


restore_sdpa_layout = None
try:
    if spec['model_name'] in ('tencent/WeMM-Embedding-2B', 'topk-io/topk-embed-v1-small'):
        checkpoint = ROOT / 'models' / spec['model_name'].replace('/', '__') / 'download-manifest.json'
        dependencies = activate_publisher_runtime(ROOT, spec, json.loads(checkpoint.read_bytes()))
        if dependencies is not None:
            state['publisher_runtime'] = dependencies
    import torch
    torch.set_num_threads(1);torch.set_grad_enabled(False);torch.manual_seed(17)
    visible=os.environ.get('CUDA_VISIBLE_DEVICES','')
    assert visible.isdigit() and os.environ.get('XPU_VISIBLE_DEVICES')==visible, 'Each model must see one selected physical card'
    state['single_card_execution']=dict(host=os.environ.get('BENCH_HOST'),physical_card=int(visible),cards_per_model=1,visible_count=None)
    save()
    count=torch.cuda.device_count()
    state['single_card_execution']['visible_count']=count
    assert count==1, 'Model benchmark must expose exactly one logical GPU; refusing automatic multi-card mapping'
    state['runtime_settings']=dict(cpu_threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
        cpu_affinity=sorted(os.sched_getaffinity(0)),grad_enabled=torch.is_grad_enabled(),seed=17,
        float32_matmul_precision=torch.get_float32_matmul_precision(),
        cuda_matmul_allow_tf32=torch.backends.cuda.matmul.allow_tf32,
        cudnn_allow_tf32=torch.backends.cudnn.allow_tf32,
        visible_device=os.environ.get('CUDA_VISIBLE_DEVICES'),physical_card=os.environ.get('BENCH_PHYSICAL_CARD'),
        pci=os.environ.get('BENCH_PCI'),xmlir_dynamo_workaround=os.environ.get('XMLIR_DYNAMO_WORKAROUND'))
    sys.path.insert(0,str(ROOT/'x-benchmark'))
    from x_benchmark.model_info import ModelInfo
    from x_benchmark.models import build_model_adapter
    from x_benchmark.pipeline.single_model_runner import build_inputs, run_benchmark
    manifest=json.loads((ROOT/'models'/spec['model_name'].replace('/','__')/'download-manifest.json').read_text())
    state['checkpoint']=manifest
    state['runtime_package_override']=spec.get('runtime_package_override')
    for package,version in spec['runtime_packages'].items():
        actual=importlib.metadata.version(package)
        if version and version[0].isdigit():
            from packaging.version import Version
            assert Version(actual)==Version(version), f'{package}: expected {version}, got {actual}'
    state['versions']={k:importlib.metadata.version(k) for k in ('torch','transformers','sentence-transformers')}
    # Both wheels use the same vendor lowerings and checkpoint-specific repairs.
    supports_v64_fixes = state['versions'].get('f06-p800') in (
        '0.3.81+v51e.inductor64', '0.3.81+v51e.inductor64.graphprune1', '0.3.81+v51e.inductor64.graphprune2', '0.3.81+v51e.inductor64.graphprune3', '0.3.81+v51e.inductor64.graphprune3.1', '0.3.81+v51e.inductor64.routecache1.1')
    info=ModelInfo(model_name=spec['model_name'],category=spec['category'],packages=spec['packages'],revision=manifest['revision'],fp16=spec['fp16'])
    if spec['model_name'] == 'Trendyol/trendyol-dino-v2-ecommerce-256d':
        import trendyol_adapter
        expected = '7e6e8a471448b90a82433f3f2b6aa3e1023061180a4d1c014d88c6e4fa8a66f5'
        assert hashlib.sha256(Path(trendyol_adapter.__file__).read_bytes()).hexdigest() == expected
        info, adapter, modality_record = trendyol_adapter.build_trendyol_adapter(info, 'cuda:0', ROOT, spec, manifest)
        state['publisher_modality_correction'] = modality_record
    else:
        adapter=build_model_adapter(info,'cuda:0');adapter.verify_and_repair_cache=lambda:None
    phase('load_checkpoint')
    from loader_compat import granite_offline_tokenizer, declared_base_tokenizer_config, validated_native_attention_policy, finalize_native_attention_policy, reviewed_float_logit_initializer
    from jina_v3_attention_compat import jina_v3_native_attention_configuration, verify_jina_v3_native_attention
    state['loader_compatibility']=[]
    state['runtime_compatibility']=[]
    if spec['model_name']=='clip-italian/clip-italian':
        import inspect
        from contextlib import contextmanager
        initializer = inspect.unwrap(reviewed_float_logit_initializer)
        expected='15493c2b0669b42f0fe428f6174b9bce0f14bcc91b3d75faf36328e3ccea1454'
        assert hashlib.sha256(inspect.getsource(initializer).encode()).hexdigest()==expected, 'Config initializer differs from CPU-validated source'
        expected_globals=dict(contextmanager=contextmanager, Path=Path, hashlib=hashlib, inspect=inspect, json=json)
        assert all(initializer.__globals__.get(name) is value for name,value in expected_globals.items()), 'Config initializer global bindings differ from CPU-validated source'
        state['loader_repair_validation']=dict(evidence='italian-config-scalar-1795145028721316559.json',
            source_sha256=hashlib.sha256(Path(__file__).with_name('loader_compat.py').read_bytes()).hexdigest(),
            guarded_function='reviewed_float_logit_initializer',guarded_function_sha256=expected,
            guard_evidence='italian-shared-source-guard-review.json',
            scope='403 checkpoint tensors and two CPU output suites verified; exact initializer source/global bindings guarded; device validation and timings still required')
    qwenvl_backbones = {
        ('Qwen/Qwen3-VL-Embedding-2B', '9f2f7e710d6d81056aa5c0a4f04764fec6bb7bda'): ('5.4.0', 625),
        ('Qwen/Qwen3-VL-Embedding-8B', '2c4565515e0f265c6511776e7193b22c0968ddc7'): ('5.4.0', 749),
        ('racineai/QwenAmann-4B-dse', '3c4c7bf4a1068cd1292a7d1fb344f6995a68a558'): ('5.7.0', 713),
    }
    with granite_offline_tokenizer(spec,manifest,state['loader_compatibility']), declared_base_tokenizer_config(ROOT,spec,manifest,state['loader_compatibility']), validated_native_attention_policy(spec,manifest,state['runtime_compatibility'],dtype=a.dtype) as native_policy, reviewed_float_logit_initializer(adapter,ROOT,spec,manifest,state['loader_compatibility']), jina_v3_native_attention_configuration(spec,manifest,state['runtime_compatibility']) as jina_v3_policy:
        publisher_proofs={
            'IDEA-CCNL/Taiyi-CLIP-Roberta-102M-Chinese':'taiyi-publisher-validation-1795130580991790519.json',
            'IDEA-CCNL/Taiyi-CLIP-RoBERTa-102M-ViT-L-Chinese':'taiyi-publisher-validation-1795130622153066151.json',
            'IDEA-CCNL/Taiyi-CLIP-Roberta-large-326M-Chinese':'taiyi-publisher-validation-1795132624524357926.json',
        }
        if spec['model_name'] in publisher_proofs:
            import taiyi_adapter
            expected='0ddecbcba07a2b9b13d8b55d43f1c5777afdb05ddbc152d1ab6d6314c54267ac'
            assert hashlib.sha256(Path(taiyi_adapter.__file__).read_bytes()).hexdigest()==expected, 'Publisher loader differs from CPU-validated source'
            assert taiyi_adapter.load_published_taiyi(adapter,ROOT,spec,manifest,state['loader_compatibility'])
            state['publisher_loader_validation']=dict(handbook='M38',scope='CPU publisher equivalence; device FP32 reference and timings still required',
                evidence=publisher_proofs[spec['model_name']],source_sha256=expected,
                companion_checkpoint=state['loader_compatibility'][-1]['companion'])
            if spec['model_name'] in taiyi_adapter.HF_COMPANIONS:
                companion_name,companion_revision=taiyi_adapter.HF_COMPANIONS[spec['model_name']]
                companion=ROOT/'models'/companion_name.replace('/','__')/'download-manifest.json'
                companion_manifest=json.loads(companion.read_text())
                assert companion_manifest['model']==companion_name and companion_manifest['revision']==companion_revision
                state['publisher_loader_validation'].update(companion_manifest_sha256=hashlib.sha256(companion.read_bytes()).hexdigest(),
                                                           companion_checkpoint=companion_manifest)
        elif (spec['model_name'], manifest['revision']) == ('LanguageBind/LanguageBind_Image', 'd8c2e37b439f4fc47c649dc8b90cdcd3a4e0c80e'):
            import languagebind_image_loader
            if hashlib.sha256(Path(languagebind_image_loader.__file__).read_bytes()).hexdigest() != '355d96822f743564683bc87dec9f6155fa1f09cad50fbdec9538b2c191bd6743':
                raise RuntimeError('LanguageBind loader differs from the reviewed source')
            state['loader_compatibility'].append(languagebind_image_loader.load_published_image(adapter, ROOT, manifest['revision']))
        elif spec['model_name'] == 'sonoisa/clip-vit-b-32-japanese-v1':
            import sonoisa_adapter
            expected='aeb48752c601766fa48640ef8e5e92ce727144bfc684dada55172aa92d2fb89c'
            assert hashlib.sha256(Path(sonoisa_adapter.__file__).read_bytes()).hexdigest()==expected, 'Publisher loader differs from CPU-validated source'
            assert sonoisa_adapter.load_published_sonoisa(adapter,ROOT,spec,manifest,state['loader_compatibility'])
            state['publisher_loader_validation']=dict(handbook='M38',scope='CPU checkpoint and publisher equivalence; device FP32 reference and timings still required',
                evidence='sonoisa-publisher-validation.json',source_sha256=expected,
                publisher_source_sha256=sonoisa_adapter.PUBLISHER_SHA)
        elif spec['model_name'] == 'unum-cloud/uform3-image-text-multilingual-base':
            import uform_adapter
            expected = 'c2f657a5d9e6f91d765149806d3aa7efc0245146685fcb0f34cbfd40d7f51e1a'
            assert hashlib.sha256(Path(uform_adapter.__file__).read_bytes()).hexdigest() == expected, 'UForm loader differs from CPU-validated source'
            assert uform_adapter.load_published_uform(adapter, ROOT, spec, manifest, state['loader_compatibility'])
            state['publisher_loader_validation'] = dict(handbook='M38',
                scope='Complete published CPU weights and dual-tower equivalence; device checks and timings pending',
                evidence='uform-deployment.json', source_sha256=expected,
                publisher_commit=uform_adapter.SOURCE_COMMIT)
        elif spec['model_name'] == 'naver/splade-code-8B':
            import splade_code8b_adapter, splade_bidirectional, splade_code8b_loader
            source_checks = {'splade_code8b_adapter.py': '5c6728df13039558d5907bcdfd9d40c675ab7361f95b85a50fa8cb462efd4693', 'splade_bidirectional.py': '0584335628def4f21252a9eaea190a40747a45c3e5f953953defa38c999cfc76', 'splade_code8b_loader.py': 'c516445985e06973fc24c09c81f7901863a925b66a142f0795feaff3b76bde70'}
            for module in (splade_code8b_adapter, splade_bidirectional, splade_code8b_loader):
                assert hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest() == source_checks[Path(module.__file__).name], '8B sparse loader differs from CPU-validated source'
            assert splade_code8b_loader.load_published_sparse_code(adapter, ROOT, spec, manifest, state['loader_compatibility'])
            state['publisher_loader_validation'] = dict(handbook='M40',
                scope='Complete fixed CPU weights and bidirectional full-forward reference; device validation and timings pending',
                evidence='splade-code8b-full-forward/9f6f4bebd5fe0db7795f-1795179267083119188.json', source_sha256=source_checks)
        elif spec['model_name'] == 'naver/v-splade-quality':
            import naver_adapter
            expected='9fb036b56d43102b0a0c8c1c8b1c985be65cfb40d69f66ab9f0495e3d263f42e'
            assert hashlib.sha256(Path(naver_adapter.__file__).read_bytes()).hexdigest()==expected, 'Sparse loader differs from CPU-validated source'
            record=naver_adapter.load_published_sparse_encoder(adapter,ROOT,spec,manifest)
            assert record is not None
            state['loader_compatibility'].append(record)
            state['publisher_loader_validation']=dict(handbook='M40',scope='CPU checkpoint and publisher API verification; device checks still required',
                evidence='naver-sparse-loader-1795134857630333923.json',source_sha256=expected)
        elif spec['model_name'] in ('ibm-granite/granite-embedding-30m-sparse', 'naver/splade-cocondenser-ensembledistil', 'Linkup-Platform/linkup-sparseup-embed-v1', 'opensearch-project/opensearch-neural-sparse-encoding-doc-v2-distill', 'prithivida/Splade_PP_en_v1', 'prithivida/Splade_PP_en_v2', 'opensearch-project/opensearch-neural-sparse-encoding-multilingual-v1', 'naver/efficient-splade-VI-BT-large-doc', 'opensearch-project/opensearch-neural-sparse-encoding-doc-v3-gte', 'yjoonjang/splade-ko-v1', 'opensearch-project/opensearch-neural-sparse-encoding-v1', 'naver/splade_v2_distil', 'telepix/PIXIE-Splade-Preview'):
            import sparse_adapter
            expected='e24ee77d2371f406982330c31d19448cbf50660bdbcf2071b4ea4dfe5cfac89e'
            assert hashlib.sha256(Path(sparse_adapter.__file__).read_bytes()).hexdigest()==expected, 'Sparse loader differs from CPU-validated source'
            record=sparse_adapter.load_published_sparse_text(adapter,ROOT,spec,manifest)
            assert record is not None
            state['loader_compatibility'].append(record)
            state['publisher_loader_validation']=dict(handbook='M40',scope='CPU publisher API equivalence; device checks still required',
                evidence='sparse-expanded-candidate-validation.json',source_sha256=expected)
        elif spec['model_name'] in ('jinaai/jina-colbert-v2', 'mixedbread-ai/mxbai-colbert-large-v1', 'ytu-ce-cosmos/turkish-colbert', 'bclavie/JaColBERT', 'bclavie/JaColBERTv2', 'answerdotai/JaColBERTv2.5'):
            import colbert_adapter
            expected='720434d88cd4a369fd1df2b5dbb380e0a06a95bf7683656f64b49e7be9083449'
            assert hashlib.sha256(Path(colbert_adapter.__file__).read_bytes()).hexdigest()==expected, 'ColBERT loader differs from CPU-validated source'
            record=colbert_adapter.load_published_colbert_documents(adapter,ROOT,spec,manifest)
            assert record is not None
            state['loader_compatibility'].append(record)
            state['publisher_loader_validation']=dict(handbook='M46',scope='All pinned checkpoint tensors and publisher multi-vector CPU comparison; actual device validation and timings required',
                evidence='jacolbert25-deployment.json',source_sha256=expected)
        elif spec['model_name']=='answerdotai/answerai-colbert-small-v1':
            import answerai_adapter
            expected='28ca81d29a262a57094bdad08cfa409f8b77858e51a5b8b69aa7cf62e92fd9b4'
            assert hashlib.sha256(Path(answerai_adapter.__file__).read_bytes()).hexdigest()==expected, 'AnswerAI loader differs from CPU-validated source'
            record=answerai_adapter.load_answerai_documents(adapter,ROOT,spec,manifest)
            assert record is not None
            state['loader_compatibility'].append(record)
            state['publisher_loader_validation']=dict(handbook='M46',scope='All200checkpoint tensors and complete publisher multi-vector CPU equivalence; device verification and timings pending',
                evidence='answerai-document-validation-1795148372438551350.json',source_sha256=expected)
        elif (spec['model_name'],manifest['revision'])==('sdadas/stella-pl-retrieval','5f7ff9b7e9d413457ee88f9d9affa982f54b2fc0'):
            state['loader_compatibility'].append(load_stella_pl(adapter,ROOT,manifest))
            state['publisher_loader_validation']=dict(handbook='M45',evidence='continuation-20261125/stella-pl-loader-full-cpu.json')
        elif spec['model_name']=='Cainiao-AI/G2PTL':
            import g2ptl_adapter
            expected='ffd56ad79a0f77927b49900ee06ae453552861d0b9918d04cdb20fb1a04a032b'
            assert hashlib.sha256(Path(g2ptl_adapter.__file__).read_bytes()).hexdigest()==expected, 'G2PTL loader differs from CPU-validated source'
            record=g2ptl_adapter.load_g2ptl_publisher(adapter,ROOT,spec,manifest)
            assert record is not None
            state['loader_compatibility'].append(record)
            state['publisher_loader_validation']=dict(handbook='M45',scope='Full publisher CPU computation and explicit dtype compatibility; device checks still required',
                evidence='g2ptl-document-validation-1795147131797072236.json',source_sha256=expected)
        elif ((spec['model_name'],manifest['revision']) ==
              ('jinaai/jina-embeddings-v4','853c867b65b749f3c3c72a06868140d842e04f06')
              and state['versions']['torch']=='2.9.0+cu129' and importlib.metadata.version('peft')=='0.20.0'):
            from jina_v4_lora_compat import publisher_linear_mapping
            compatibility = dict(handbook='M80', evidence='continuation-20261125/jina-v4-peft-cpu-control.json')
            state['loader_compatibility'].append(compatibility)
            with publisher_linear_mapping(compatibility):
                adapter.load()
            assert compatibility.get('adapter_tensors_shape_checked',0) >= 6
        elif (spec['model_name'], manifest['revision']) in qwenvl_backbones:
            sentence_version, expected_count = qwenvl_backbones[(spec['model_name'], manifest['revision'])]
            from transformers.models.qwen3_vl.modeling_qwen3_vl import Qwen3VLModel
            from x_benchmark.models.multimodal_embedding import MultimodalEmbeddingModel
            if (type(adapter) is not MultimodalEmbeddingModel or state['versions']['transformers'] != '4.57.1'
                    or state['versions']['sentence-transformers'] != sentence_version):
                raise RuntimeError('Unreviewed Qwen3-VL embedding loader')
            adapter.verify_and_repair_cache()
            adapter.load_sentence_transformer(model_kwargs={'key_mapping': {r'^model\.': ''}})
            backbone = adapter.model[0].model
            if type(backbone) is not Qwen3VLModel:
                raise RuntimeError('Unexpected Qwen3-VL embedding backbone')
            directory = ROOT/'models'/spec['model_name'].replace('/', '__')
            # The publisher loads the model at the repository root. Optional adapters
            # in subdirectories have separate manifests and contain other parameters.
            published = [item['path'] for item in manifest['files']
                         if '/' not in item['path'] and item['path'].endswith('.safetensors')]
            proof = verify_qwenvl_checkpoint(backbone, directory, published, expected_count)
            state['loader_compatibility'].append(dict(kind='published_qwenvl_key_mapping', **proof))
            state['publisher_loader_validation'] = dict(handbook='M98', revision=manifest['revision'], **proof)
        elif (spec['model_name'], manifest['revision'], state['versions']['transformers']) == (
                'rinna/japanese-clip-vit-b-16','ce22bc39e6f5dcb449e082954211acfb00c2227b','4.44.2'):
            record = load_rinna_published_adapter(adapter, ROOT, OUT, 'cae75c85d09ed9f4bb01fb472423ea4a0f5da19ccfa34047bad052f018ba5c3b', manifest)
            state['loader_compatibility'].append(record)
            state['publisher_loader_validation'] = dict(handbook='M38', trained_tensors_checked=record['trained_tensors_checked'],
                scope='CPU matched all published outputs. The device rechecks weights before benchmarking.')
        elif spec['model_name']=='pinecone/ConstBERT':
            import constbert_adapter
            expected='ff7b3d08e7bf1a1b5e213c95abdd809edaa8d6bebd6ae1eb0b32ab7fd50f3b2a'
            assert hashlib.sha256(Path(constbert_adapter.__file__).read_bytes()).hexdigest()==expected, 'ConstBERT loader differs from CPU-validated source'
            record=constbert_adapter.load_constbert_documents(adapter,ROOT,spec,manifest)
            assert record is not None
            state['loader_compatibility'].append(record)
            state['publisher_loader_validation']=dict(handbook='M44',scope='Full multi-vector CPU equivalence and dtype policy; device validation and timings still required',
                evidence='constbert-documents-1795145891477879119.json',source_sha256=expected)
        elif spec['model_name'] == 'EximiusLabs/fusion-embedding-1-2b-preview' and a.dtype in ('float32','float16'):
            from tensor_pipeline import load_eximius_text
            proof = load_eximius_text(adapter, ROOT, verify_qwenvl_checkpoint)
            state['publisher_loader_validation'] = dict(handbook='M118', related='M98', **proof)
        elif spec['model_name'] == 'qihoo360/fg-clip-large':
            state['loader_compatibility'].append(load_published_fgclip(adapter, ROOT, manifest))
        else:
            adapter.load()
        declared_path=ROOT/'models'/spec['model_name'].replace('/','__')/'config_sentence_transformers.json'
        if declared_path.is_file():
            declared_type=json.loads(declared_path.read_text()).get('model_type')
            state['declared_encoder_type']=declared_type
            if declared_type=='SparseEncoder':
                from sentence_transformers import SparseEncoder
                if not isinstance(getattr(adapter,'model',None),SparseEncoder):
                    state['failure_kind']='model_loading_semantics'
                    raise RuntimeError('Checkpoint declares SparseEncoder but official adapter loaded '+type(getattr(adapter,'model',None)).__name__)
    if ((spec['model_name'],manifest['revision']) in (
            ('answerdotai/answerai-colbert-small-v1', '934fa8bb4ce2284f4c2baa232d81aca4d076fa5e'),
            ('mixedbread-ai/mxbai-colbert-large-v1', 'd092c678f449647d1945569dc17b4d8917a687e0'),
            ('ytu-ce-cosmos/turkish-colbert', 'd6cd4638259216e769feac1cacf6a3bc29c272ac'),
            ('bclavie/JaColBERT', '5c33aac06ba633afe65b571654fc30046b1eb22a'),
            ('bclavie/JaColBERTv2', '4252d70ff5a7976c510a9aac4c851720cb47b7d3'),
            ('answerdotai/JaColBERTv2.5', '9a6a17ee36709801e642e3f877fd91ebffd0b27f'),
            ('jinaai/jina-colbert-v2', 'a9dc5cd7293d4c71dbbba04829923ba4d0e4f6ea'),
            ) and type(getattr(adapter,'model',None)).__name__=='SentenceTransformer'):
        state['failure_kind']='model_loading_semantics'
        raise RuntimeError('Pinned HF_ColBERT checkpoint loaded through generic SentenceTransformer; trained projection and multi-vector output are missing')
    state['adapter']=type(adapter).__name__
    if (state['adapter']=='MultiVectorMultimodalModel'
            and spec['model_name'] in ('TomoroAI/tomoro-colqwen3-embed-4b','TomoroAI/tomoro-colqwen3-embed-8b')):
        if install_tomoro_token_types(adapter.model[0].processor,spec['model_name'],manifest['revision']):
            state['runtime_compatibility'].append(dict(kind='tomoro_modality_token_ids',handbook='M99',
                model=spec['model_name'],revision=manifest['revision']))
    if (spec['model_name'], manifest['revision'], a.dtype) == (
            'zeroentropy/zerank-1-small-reranker', 'a65fd51c450e9b47fdddab98e31166ecad21af8d', 'float32'):
        state['loader_compatibility'].append(materialize_zerank_small(adapter, manifest))
    # Find all owned torch roots, including CrossEncoder's inner model.
    roots=[];seen=set()
    for value in vars(adapter).values():
        module=value if isinstance(value,torch.nn.Module) else getattr(value,'model',None)
        if isinstance(module,torch.nn.Module) and id(module) not in seen:
            seen.add(id(module));roots.append(module)
    finalize_native_attention_policy(roots,native_policy)
    if jina_v3_policy is not None:
        assert len(roots)==1
        verify_jina_v3_native_attention(roots[0],jina_v3_policy)
        jina_v3_policy.update(handbook_record='M11',evidence='jina-v3-attention-device-validation.json')
    state['loaded_parameter_dtypes']=dict(collections.Counter(str(p.dtype) for root in roots for p in root.parameters()))
    state['loaded_parameter_devices']=dict(collections.Counter(str(p.device) for root in roots for p in root.parameters()))
    def model_configuration(source_roots=None):
        result=[];seen_configs=set()
        for root_index,root in enumerate(roots if source_roots is None else source_roots):
            for path,module in root.named_modules():
                config=getattr(module,'config',None)
                if config is None or id(config) in seen_configs:continue
                seen_configs.add(id(config))
                result.append(dict(root=root_index,module=path,config_type=type(config).__name__,
                    model_type=getattr(config,'model_type',None),
                    attention_implementation=getattr(config,'_attn_implementation',None),
                    reference_compile=getattr(config,'reference_compile',None)))
        return result
    state['loaded_model_configuration']=model_configuration()
    state['keep_checkpoint_dtype']=bool(getattr(adapter,'keep_checkpoint_dtype',False))
    if a.dtype!='checkpoint' and (not roots or state['keep_checkpoint_dtype']):
        state['failure_kind']='explicit_dtype_unsupported'
        state['additional_cases']=['checkpoint']
        raise RuntimeError('Official adapter needs its original dtype/runtime; schedule a separate checkpoint-dtype case')
    for module in roots:
        module.eval().requires_grad_(False)
        if a.dtype!='checkpoint':module.float()
    from official_workload import build_versioned_inputs, catalog as workload_catalog
    workload_data=workload_catalog()
    if spec['model_name'] in workload_data['models']:
        inputs,workload_proof=build_versioned_inputs(workload_data,spec['model_name'],spec['category'],
            adapter,os.environ.get('BENCH_OFFICIAL_IMAGES'),OUT)
        state['official_workload']=workload_proof
    else:
        inputs=build_inputs(info,adapter)
    def input_record(value):
        if isinstance(value,dict):return {str(k):input_record(v) for k,v in value.items()}
        if isinstance(value,(tuple,list)):return [input_record(v) for v in value]
        if isinstance(value,str):return dict(type='text',characters=len(value),sha256=hashlib.sha256(value.encode()).hexdigest())
        if isinstance(value,torch.Tensor):
            cpu=value.detach().cpu().contiguous()
            return dict(type='tensor',shape=list(cpu.shape),dtype=str(cpu.dtype),sha256=hashlib.sha256(cpu.reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest())
        if hasattr(value,'tobytes'):
            return dict(type=type(value).__name__,shape=list(value.shape) if hasattr(value,'shape') else list(value.size),
                        mode=getattr(value,'mode',None),sha256=hashlib.sha256(value.tobytes()).hexdigest())
        if value is None or isinstance(value,(bool,int,float)):return value
        return dict(type=type(value).__name__,content_hash_unavailable=True)
    state['input_manifest']=input_record(inputs);save()
    def features(output):
        raw=adapter.get_features(output)
        def convert(v):
            if isinstance(v,dict):return {k:convert(x) for k,x in v.items()}
            if isinstance(v,(tuple,list)):return [convert(x) for x in v]
            assert v is not None,'No numerical model features'
            return torch.as_tensor(v).detach().cpu().clone()
        return convert(raw)
    def compare(actual,expected,path='output',dtype_check=False):
        if isinstance(expected,dict):
            assert isinstance(actual,dict) and actual.keys()==expected.keys()
            for k in expected:compare(actual[k],expected[k],path+'.'+k,dtype_check)
        elif isinstance(expected,list):
            assert isinstance(actual,list) and len(actual)==len(expected)
            for i,(x,y) in enumerate(zip(actual,expected)):compare(x,y,path+str(i),dtype_check)
        else:
            assert actual.shape==expected.shape,path+' shape'
            if dtype_check:assert actual.dtype==expected.dtype,path+' dtype'
            actual_layout,reference_layout=str(actual.layout),str(expected.layout)
            assert actual.layout==expected.layout,path+' layout'
            # Numerical analysis uses all values on CPU, including implicit zeros.
            # Saved artifacts and timed model outputs retain their original layout.
            if actual.layout!=torch.strided:
                assert actual.device.type==expected.device.type=='cpu'
                actual=actual.to_dense();expected=expected.to_dense()
            assert bool(torch.isfinite(actual).all()) and bool(torch.isfinite(expected).all()),path+' nonfinite'
            tol=.0003 if a.dtype=='float32' else .003
            error=(actual.float()-expected.float()).abs()
            bound=tol+tol*expected.float().abs()
            def tensor_hash(t):
                return hashlib.sha256(t.contiguous().reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()
            state['numerical_validation']['tensors'].append(dict(
                path=path,shape=list(actual.shape),actual_dtype=str(actual.dtype),reference_dtype=str(expected.dtype),
                actual_layout=actual_layout,reference_layout=reference_layout,numerical_analysis_device='cpu',
                elements=actual.numel(),all_finite=True,
                max_absolute_error=error.max().item() if error.numel() else 0.0,
                max_error_over_allowed_bound=(error/bound).max().item() if error.numel() else 0.0,
                elements_outside_tolerance=int((error>bound).sum().item()),
                actual_sha256=tensor_hash(actual),reference_sha256=tensor_hash(expected)))
            torch.testing.assert_close(actual.float(),expected.float(),atol=tol,rtol=tol,msg=path)
    eximius_reference = (supports_v64_fixes and (spec['model_name'], manifest['revision']) == (
        'EximiusLabs/fusion-embedding-1-2b-preview','120d15b03a9a54406c3ebfe12566df0ad5acb3ad')) and a.dtype in ('float32','float16')
    if eximius_reference:
        from tensor_pipeline import EXIMIUS_FP32, eximius_fp32_output
        published_cpu_fp32 = eximius_fp32_output(ROOT/'validation'/('eximius-official64-public-fp32-'+EXIMIUS_FP32+'.safetensors'),inputs)
        state['eximius_independent_reference'] = dict(tensor_file_sha256=EXIMIUS_FP32, original_input_rows=64,
            output_elements=published_cpu_fp32.numel(), dtype='torch.float32', source='Publisher CPU text API with FP32 backbone')
    gme_reference=(supports_v64_fixes and (spec['model_name'],manifest['revision'],a.dtype,torch.__version__)==(
        'Alibaba-NLP/gme-Qwen2-VL-7B-Instruct','e54cb53a76dba4895a7a2f88fc8021f3679ed4f1','checkpoint','2.9.0+cu129'))
    if gme_reference:
        from tensor_pipeline import load_gme_public_fp32
        state['gme_original_fp32_reference']={}
        phase('load_gme_original_fp32')
        native_fp32_adapter,independent_cpu_output=load_gme_public_fp32(adapter,state,ROOT)
        save()
    if a.dtype=='checkpoint' and not gme_reference:
        from x_benchmark.models.image_text import Tipsv2Model
        native_types={t.dtype for root in roots for t in (*root.parameters(),*root.buffers()) if t.is_floating_point()}
        if (type(adapter) is not Tipsv2Model or not spec['model_name'].startswith('google/tipsv2-')
                or not adapter.keep_checkpoint_dtype or native_types!={torch.float32}):
            state['failure_kind']='fp32_reference_unsupported'
            raise RuntimeError(f'Unverified native FP32 checkpoint reference for {type(adapter).__name__} with {native_types}')
    phase('fp32_reference')
    if (spec['model_name'], manifest['revision'], a.dtype) == (
            'nvidia/NV-Embed-v2', '3fa59658547db50a1e8e3346cf057fd0c77ed6ef', 'float32'):
        from precision_diagnostics import native_matrix_call_trace
        # Separate untimed reproduction. The reference and timed calls below use the original path.
        with native_matrix_call_trace():
            adapter.forward(inputs)
        torch.cuda.synchronize()
    if (spec['model_name'], manifest['revision'], a.dtype) == (
            'BAAI/EVA-CLIP-8B-448', '4e6ec9f84e910909369f5ebabb56416e0c638096', 'float32'):
        from precision_diagnostics import native_matrix_call_trace
        with native_matrix_call_trace():
            gold = features(adapter.forward(inputs))
    elif (spec['model_name'], manifest['revision'], state['versions']['transformers']) == (
            'google/embeddinggemma-2', 'f9972ac22e696a105c482202646979e33e4b5a1e', '5.20.2'):
        state['native_reference_attention'] = {}
        gold = features(observe_reference_attention(lambda: adapter.forward(inputs),
                                                   state['native_reference_attention']))
    elif eximius_reference:
        from precision_diagnostics import native_matrix_call_trace
        with native_matrix_call_trace():
            observed=features(adapter.forward(inputs))
        delta=(observed-published_cpu_fp32).abs()
        state['eximius_independent_reference'].update(max_absolute_error=delta.max().item(),
            device_elements_outside_tolerance=int((~torch.isclose(observed,published_cpu_fp32,atol=.0003,rtol=.0003)).sum()))
        save()
        if a.dtype == 'float32' and state['eximius_independent_reference']['device_elements_outside_tolerance']:
            from precision_diagnostics import capture_eximius_text_rows
            from safetensors.torch import save_file
            layer_proof = state['eximius_reference_trace'] = dict(
                cpu_file_sha256='8f557c89bf3a9f7389312e8b3386d77d528e25910020dc2c315d4c421e10659e', baseline_max_absolute_error=delta.max().item())
            try:
                selection, checkpoints = capture_eximius_text_rows(adapter.model, inputs,
                    lambda: features(adapter.forward(inputs)))
                repeated = checkpoints['published_output']
                destination = OUT/'eximius-reference-trace.safetensors'
                save_file(checkpoints, str(destination))
                layer_proof.update(selection=selection, tensors=len(checkpoints),
                    output=str(destination.name), bytes=destination.stat().st_size,
                    sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                    repeated_bitwise_equal=torch.equal(repeated,observed),
                    repeated_max_delta=(repeated-observed).abs().max().item())
            except Exception as error:
                layer_proof['diagnostic_error'] = repr(error)
            save()
        torch.testing.assert_close(observed,published_cpu_fp32,atol=.0003,rtol=.0003)
        gold=published_cpu_fp32
    elif gme_reference:
        from precision_diagnostics import native_matrix_call_trace
        with native_matrix_call_trace():
            observed=features(native_fp32_adapter.forward(inputs))
        torch.testing.assert_close(observed,independent_cpu_output,atol=.0003,rtol=.0003)
        state['gme_original_fp32_reference'].update(complete_device_fp32_matches_cpu=True,
            max_absolute_error=float((observed-independent_cpu_output).abs().max()))
        gold=independent_cpu_output
        save()
    else:
        gold = features(adapter.forward(inputs))
    torch.cuda.synchronize()
    state['reference_model_configuration']=model_configuration([native_fp32_adapter.model] if gme_reference else None)
    import copy
    from _whole_model_selection import ModelRoute, output_cast_like
    assert a.dtype in ('float16', 'float32', 'checkpoint')
    # Preserve original checkpoint precision before any FP16 conversion.
    if not gme_reference:
        native_fp32_adapter = copy.deepcopy(adapter)
    native_fp32_roots=[]
    for value in vars(native_fp32_adapter).values():
        module=value if isinstance(value,torch.nn.Module) else getattr(value,'model',None)
        if isinstance(module,torch.nn.Module) and all(module is not old for old in native_fp32_roots):
            native_fp32_roots.append(module)
    original_storage={p.data_ptr() for root in roots for p in root.parameters()}
    assert native_fp32_roots and all(p.dtype==torch.float32 for root in native_fp32_roots for p in root.parameters() if p.is_floating_point())
    assert original_storage.isdisjoint(p.data_ptr() for root in native_fp32_roots for p in root.parameters())
    if (spec['model_name'], manifest['revision']) in {
            ('tencent/EVIE-Preview-4.5B', '15a12c13a321a891d238d0ad441e680ed015546a'),
            ('athrael-soju/colqwen3.5-4.5B-v3', 'c4ea4b92ff3322d68bfd6c65e492c69d0176f910')} and a.dtype == 'float32':
        copied_output = features(native_fp32_adapter.forward(inputs))
        try:
            torch.testing.assert_close(copied_output, gold, atol=.0003, rtol=.0003)
        except AssertionError as original_error:
            state['original_reference_error'] = str(original_error)
            save()
            try:
                state['reference_repeatability'] = inspect_reference_repeatability(
                    adapter, native_fp32_adapter, inputs, features, gold, copied_output)
            except Exception as diagnostic_error:
                state['reference_repeatability'] = dict(diagnostic_error=repr(diagnostic_error))
            save()
            repeated = state['reference_repeatability']
            if (supports_v64_fixes and torch.__version__ == '2.9.0+cu129'
                    and repeated.get('original_vs_first_copy', {}).get('image_features', {}).get('bitwise_equal') is False
                    and repeated.get('same_original_repeated', {}).get('image_features', {}).get('bitwise_equal')
                    and repeated.get('original_vs_copy_repeated', {}).get('image_features', {}).get('bitwise_equal')):
                import gc
                import weakref
                previous_model = weakref.ref(native_fp32_adapter.model)
                del native_fp32_adapter, native_fp32_roots, module, value
                gc.collect()
                if previous_model() is None:
                    try:
                        replay_adapter = copy.deepcopy(adapter)
                        state['reference_first_copy_replay'] = inspect_reference_repeatability(
                            adapter, replay_adapter, inputs, features, gold, copied_output, fresh_copy=True)
                    except Exception as diagnostic_error:
                        state['reference_first_copy_replay'] = dict(diagnostic_error=repr(diagnostic_error))
                else:
                    state['reference_first_copy_replay'] = dict(deferred='Previous device model is still referenced')
                save()
            raise
        del copied_output
    else:
        torch.testing.assert_close(features(native_fp32_adapter.forward(inputs)), gold, atol=.0003, rtol=.0003)
    # Audit actual tensor dtypes, not just the parameter dtype. A model may
    # explicitly narrow intermediates even when all parameters are FP32.
    from torch.utils._python_dispatch import TorchDispatchMode
    from torch.utils._pytree import tree_leaves
    observed_dtypes=collections.Counter();native_narrowing=[]
    class NativeDtypeAudit(TorchDispatchMode):
        def __torch_dispatch__(self,func,types,args=(),kwargs=None):
            output=func(*args,**(kwargs or {}))
            for value in tree_leaves((args,kwargs,output)):
                if isinstance(value,torch.Tensor) and value.is_floating_point():
                    observed_dtypes[str(value.dtype)]+=1
                    if value.dtype in (torch.float16,torch.bfloat16) and len(native_narrowing)<20:
                        native_narrowing.append(dict(operator=str(func),dtype=str(value.dtype)))
            return output
    with NativeDtypeAudit():
        audited_native=native_fp32_adapter.forward(inputs)
    torch.cuda.synchronize()
    torch.testing.assert_close(features(audited_native),gold,atol=.0003,rtol=.0003)
    from torch.utils._pytree import tree_map
    # Preserve all original FP32 model outputs before any parameter narrowing.
    # Detached CPU copies cannot be overwritten by later model buffer reuse.
    import numpy as np
    def freeze_reference(value):
        if isinstance(value, torch.Tensor):
            return value.detach().cpu().clone()
        return value.copy() if isinstance(value, np.ndarray) else value
    reference_public_output=tree_map(freeze_reference, independent_cpu_output if gme_reference else audited_native)
    if eximius_reference:
        reference_public_output=published_cpu_fp32.clone()
    state['native_fp32_candidate']=dict(independent_weights=True, captured_before_half=True,
        scope='Original adapter and model FP32 forward, including pooling/normalization, then public output cast',
        observed_floating_dtypes=dict(observed_dtypes),internal_narrowing=native_narrowing,
        dtype_audit_scope='Separate untimed Torch dispatcher observation; vendor-internal instructions require machine-code review')
    if a.dtype=='checkpoint':
        state['fp16_conversion']=adapter.apply_fp16(spec['fp16'] is not False)
    elif a.dtype=='float16':
        assert spec['fp16'] is not False,'Official FP16 exclusion'
        state['fp16_conversion']=adapter.apply_fp16(True)
        if state['fp16_conversion']!='OK':
            state['failure_kind']='explicit_dtype_unsupported';state['additional_cases']=['checkpoint']
            raise RuntimeError('Adapter cannot apply explicit FP16: '+state['fp16_conversion'])
    else:state['fp16_conversion']='Skipped; explicit FP32 experiment'
    state['actual_parameter_dtypes']=dict(collections.Counter(str(p.dtype) for root in roots for p in root.parameters()))
    state['actual_parameter_devices']=dict(collections.Counter(str(p.device) for root in roots for p in root.parameters()))
    assert all(p.device.type=='cpu' or (p.device.type in ('cuda','xpu') and p.device.index==0) for root in roots for p in root.parameters()), 'Model parameters span unselected devices'
    state['native_model_configuration']=model_configuration()
    class LoadedAdapter:
        def load(self):pass
        def apply_fp16(self, enabled):return state['fp16_conversion']
        def forward(self, batch):return adapter.forward(batch)
        def get_features(self, output):return adapter.get_features(output)
    def official_measure():
        check_local_flag_gems('before_eager')
        use_fp16=a.dtype=='float16' or (a.dtype=='checkpoint' and spec['fp16'] is not False)
        measured=run_benchmark(LoadedAdapter(),inputs,'cuda:0',warmup_runs=3,
                               measured_runs=10,use_fp16=use_fp16,track_memory=True)
        check_local_flag_gems('after_eager')
        assert measured.status=='Success',measured.error
        assert len(measured.raw_latencies)==10 and all(0<x<float('inf') for x in measured.raw_latencies),'Invalid native timing'
        return dict(raw_latencies_s=measured.raw_latencies,mean_s=statistics.mean(measured.raw_latencies),
            published_precision_mean_s=measured.forward_time_s,warmup_runs=3,measured_runs=10,
            statistic='mean',timer='official run_benchmark',dtype=a.dtype,adapter=type(adapter).__name__)
    # Preserve a native measurement even if graph capture or compilation later
    # fails. Successful pairs are remeasured together after compilation below.
    phase('native_baseline');state['a100_protocol']={'eager':official_measure()}
    state['eager_measurement_valid']=True;save()
    p800_replay = (a.dtype == 'float16' and state['fp16_conversion'] == 'OK'
                   and bool(state.get('official_workload', {}).get('p800_fp16_timing')))
    if p800_replay:
        from official_workload import replay_p800_profiles
        state['p800_timing_replays'] = replay_p800_profiles(state['official_workload'], {'eager': adapter.forward}, inputs)
        save()

    if a.dtype=='checkpoint' and not gme_reference:
        # Preserve the official native baseline before asking whether F06 can
        # safely obtain the user's FP32 reference for this adapter.
        if not roots:
            state['failure_kind']='f06_unsupported'
            raise RuntimeError('Original adapter exposes no torch module for F06 graph capture')
        tensors={id(t):t for root in roots for t in list(root.parameters())+list(root.buffers())}
        floating=[t for t in tensors.values() if torch.is_floating_point(t)]
        if any(type(t) not in (torch.Tensor,torch.nn.Parameter) or t.dtype not in (torch.float16,torch.bfloat16,torch.float32) for t in floating):
            state['failure_kind']='fp32_reference_unsupported'
            raise RuntimeError('Quantized/custom checkpoint cannot be safely promoted to the required FP32 reference')
        original_dtypes={id(t):t.dtype for t in floating}
        phase('fp32_reference')
        try:
            for tensor in floating:tensor.data=tensor.data.float()
            gold=features(adapter.forward(inputs));torch.cuda.synchronize()
            state['reference_model_configuration']=model_configuration()
        finally:
            for tensor in floating:tensor.data=tensor.data.to(original_dtypes[id(tensor)])
    phase('discover_tensor_boundary')
    state.update(execution_mode='torch_inductor',official_control=True,probe_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    phase('stock_inductor_setup')
    import triton, triton._C.libtriton, triton.backends.xpu.compiler
    import torch._inductor.config as inductor_config
    inductor_config.triton.descriptive_names=False
    state['compile_settings']=dict(triton_descriptive_names=False,unique_kernel_names=inductor_config.triton.unique_kernel_names)
    state['forward_entries']=[getattr(adapter.forward,'__qualname__','adapter.forward')]
    import torch._inductor.metrics as metrics
    from torch._dynamo.utils import counters
    def check_backend():
        import sys as _sys
        torch_root=os.environ['BENCH_TORCH_ROOT']
        observed={n:str(m.__file__) for n,m in list(_sys.modules.items()) if n in ('torch','torch._dynamo.eval_frame','torch._inductor.codecache','torch._inductor.fx_passes.pre_grad','torch._inductor.select_algorithm','torch._inductor.autotune_process','torch._inductor.runtime.benchmarking') and getattr(m,'__file__',None)}
        state['pytorch_origins']=observed
        assert observed['torch']==torch_root+'/torch/__init__.py' and all(n.startswith(torch_root+'/torch/') for n in observed.values())
        state['compiler']=dict(path=triton.__file__,version=triton.__version__,
            origin='flagos-ai/FlagTree',commit=os.environ['BENCH_STOCK_COMMIT'],
            lib=triton._C.libtriton.__file__,backend_source=triton.backends.xpu.compiler.__file__,
            backend_sha256=hashlib.sha256(Path(triton.backends.xpu.compiler.__file__).read_bytes()).hexdigest(),
            overlay_modules={k:str(v.__file__) for k,v in sys.modules.copy().items() if (k=='triton' or k.startswith('triton.')) and getattr(v,'__file__',None) and not str(v.__file__).startswith(os.environ['BENCH_STOCK_SITE']+'/triton/') and not str(v.__file__).startswith(str(OUT)+'/')},
            f06_modules=[p for p in sys.modules if p=='f06' or p.startswith(('f06.','triton.experimental.graph_fusion'))],
            backend='inductor',dynamic=False,fullgraph=False)
        assert triton.__file__==os.environ['BENCH_STOCK_SITE']+'/triton/__init__.py' and state['compiler']['version']=='3.6.0'
        assert state['compiler']['lib']==os.environ['BENCH_STOCK_SITE']+'/triton/_C/libtriton.so'
        assert state['compiler']['backend_sha256']==os.environ['BENCH_XPU_COMPILER']
        assert not state['compiler']['overlay_modules'] and not os.environ.get('LD_PRELOAD')
        assert not state['compiler']['f06_modules']
        assert not any(k.startswith('F06_') for k in os.environ)
    check_backend()
    assert a.dtype=='float32' and spec['model_name']=='jinaai/jina-reranker-v1-tiny-en'
    assert hashlib.sha256(json.dumps(state['input_manifest'],sort_keys=True).encode()).hexdigest()==os.environ['BENCH_INPUT_HASH']
    assert not torch._dynamo.config.suppress_errors
    state['compiled_measurement']={'kernels_initial':metrics.generated_kernel_count}
    def observe():
        ext={}
        for key in ['TRITON_CACHE_DIR','TORCHINDUCTOR_CACHE_DIR']:
            if key in os.environ:
                for p in Path(os.environ[key]).rglob('*'):
                    if p.is_file():
                        ext[p.suffix]=ext.get(p.suffix,0)+1
        state['compiled_measurement'].update(kernels_final=metrics.generated_kernel_count,
            stats=dict(counters['stats']),inductor=dict(counters['inductor']),cache_extensions=ext)
    phase('stock_inductor_forward')
    # Official FlagTree files are unmodified; map Torch CUDA-compat SM86 backend target to actual XPU arch 3.
    import triton.backends.xpu.compiler as _xpu_compiler
    _orig_xpu_backend_init = _xpu_compiler.XPUBackend.__init__
    def _compat_xpu_backend_init(self, target):
        try:
            if getattr(target, 'backend', None) == 'cuda' and getattr(target, 'arch', None) == 86:
                from triton.runtime import driver as _triton_driver
                actual = _triton_driver.active.get_current_target()
                if getattr(actual, 'arch', None) == 3 and getattr(actual, 'warp_size', None) == 1:
                    target = actual
        except Exception:
            pass
        return _orig_xpu_backend_init(self, target)
    _xpu_compiler.XPUBackend.__init__ = _compat_xpu_backend_init
    state['harness_compat'] = dict(cc_override=None, backend_target_remap_86_to_3=True, official_flagtree_unmodified=True)
    try:
        import hydrax.xaccelerator.stateful as _hydra_stateful
        import torch._subclasses.fake_tensor as _fake_tensor
        _orig_del_state = _hydra_stateful._del_state
        def _safe_del_state(t):
            return None
        _hydra_stateful._del_state = _safe_del_state
        state['harness_compat']['hydrax_del_state_safe'] = True
    except Exception as _e:
        state['harness_compat']['hydrax_del_state_error'] = repr(_e)
    # Loaded by the test harness after target remapping and before torch.compile.
    # Keep the normal ATen/Inductor/Triton paths including autotuning.
    def install_observer(state):
        import hashlib
        from triton.compiler.compiler import CompiledKernel
        from triton.backends.xpu.compiler import XPUBackend
        from triton.backends.xpu.driver import XPULauncher
        from torch._inductor.runtime.triton_heuristics import CachingAutotuner
        t=state['store_review']=dict(ttxir={},loaded={},launches=[],production=[],errors=[])
        orig_ttxir=XPUBackend.make_ttxir
        orig_handles=CompiledKernel._init_handles
        orig_run=CachingAutotuner.run
        orig_launch=XPULauncher.__call__
        def record_error(what,e):
            if len(t['errors'])<12: t['errors'].append([what,type(e).__name__,str(e)[:180]])
        def make_ttxir(mod, metadata, opt):
            result=orig_ttxir(mod,metadata,opt)
            try:
                stores=[]
                def visit(op):
                    if op.get_name()=='triton_xpu.store':
                        stores.append([str(op.get_operand(i).get_type()) for i in range(op.get_num_operands())])
                result.walk(visit)
                t['ttxir'][metadata['hash']]=dict(warps=opt.num_warps,arch=opt.arch,stores=stores)
            except Exception as e: record_error('ttxir',e)
            return result
        def handles(self):
            r=orig_handles(self)
            if self.name=='triton_per__0':
                try:
                    md=self.metadata
                    self._run._m124_hash=self.hash
                    t['loaded'][self.hash]=dict(sha256=hashlib.sha256(self.kernel).hexdigest(),
                        size=len(self.kernel),warps=md.num_warps,stages=md.num_stages,
                        xpu_arch=md.xpu_arch,constants=str(self.src.constants),
                        signature=str(self.src.signature),cache=str(self.metadata_group.get(self.name+'.xpubin')))
                except Exception as e: record_error('handles',e)
            return r
        def launch(self,*args):
            r=orig_launch(self,*args)
            key=getattr(self,'_m124_hash',None)
            if key:
                a=t['launches']
                if a and a[-1][0]==key: a[-1][2]+=1
                else: a.append([key,list(args[:3]),1])
            return r
        def run(self,*args,**kwargs):
            r=orig_run(self,*args,**kwargs)
            if len(args)>=5 and type(args[3])==int and type(args[4])==int and args[3:5]==(144,12):
                try:
                    selected,=self.launchers
                    b=selected.bin
                    t['production'].append(dict(name=b.name,key=b.hash,warps=b.metadata.num_warps,
                        config=str(selected.config),sha256=hashlib.sha256(b.kernel).hexdigest(),
                        input_shapes=[list(a.shape) for a in args[:3]],strides=[list(a.stride()) for a in args[:3]],
                        last_submission=t['launches'][-1][0] if t['launches'] else None))
                except Exception as e: record_error('run',e)
            return r
        XPUBackend.make_ttxir=staticmethod(make_ttxir)
        CompiledKernel._init_handles=handles
        XPULauncher.__call__=launch
        CachingAutotuner.run=run
    install_observer(state)

    try:
        call=torch.compile(adapter.forward,backend='inductor',dynamic=False,fullgraph=False)
        raw=call(inputs)
        torch.cuda.synchronize()
        state['compiled_measurement']['returned_and_synchronized']=True
        phase('stock_inductor_features')
        actual=features(raw)
        torch.cuda.synchronize()
    finally:
        observe()
        save()
    check_backend()
    state['numerical_validation']=dict(tensors=[],reference='P800 eager FP32 features, same input',atol=0.0003,rtol=0.0003,passed=False)
    phase('stock_inductor_compare')
    compare(actual,gold,dtype_check=True)
    state['numerical_validation']['passed']=True
    state['state']='passed' if metrics.generated_kernel_count>state['compiled_measurement']['kernels_initial'] else 'returned_without_proven_codegen'
    state['phase']='done'
    save()

except BaseException as exc:
    from case_outcome import device_failure_kind
    if 'Native precision boundary has no reviewed lowering: ' in repr(exc):
        from precision_diagnostics import rejected_native_nodes
        try:
            state['native_lowering_rejection'] = rejected_native_nodes(exc)
        except Exception as capture_error:
            state['native_lowering_rejection'] = dict(state='capture_failed', error=repr(capture_error))
    state['failure_kind']=device_failure_kind(repr(exc)) or state.get('failure_kind',state.get('phase'))
    if state.get('whole_model_selection') and state['failure_kind'] in ('device_launch_timeout', 'device_health', 'device_runtime_error'):
        try:
            failed_route = failed_selector_route(exc, state['whole_model_selection'])
            if failed_route is not None:
                state['failed_selector_route'] = failed_route
        except Exception as capture_error:
            state['failed_selector_route'] = dict(state='capture_failed', error=repr(capture_error))
    state.update(state='failed',error=repr(exc),traceback=traceback.format_exc());save();raise
finally:
    if restore_sdpa_layout is not None:
        restore_sdpa_layout()
        save()
print(json.dumps({k:state.get(k) for k in ('model','dtype','state','speedup','routes')},ensure_ascii=False),flush=True)
