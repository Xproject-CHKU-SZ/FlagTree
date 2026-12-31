"""Tensor-only bindings for the archived F06 masked-sequence API.

Only pooled inputs are eligible for padding. Adapter preprocessing, the eager
control and image dimensions are unchanged. The plan is frozen before scoring.
"""
from collections import Counter, defaultdict
from copy import copy
import time

import torch


def sequence_plan(shapes, limit):
    """Keep exact singleton tails, then allocate the remaining static guards.

    The historical grid covers the common range. Short sequences use a
    finer grid. The last boundary always includes the longest observed row.
    """
    widths = defaultdict(Counter)
    for shape in shapes:
        if len(shape) == 2:
            b, w = shape
            if type(b) is not int or type(w) is not int or min(b, w) <= 0:
                raise ValueError(shape)
            widths[b][w] += 1
    if not widths or len(widths) > limit:
        raise ValueError("Expected positive masked shapes within the guard budget")
    slots = {b: 1 for b in widths}
    while sum(slots.values()) < limit:
        options = [b for b in widths if len(widths[b]) > slots[b]]
        if not options:
            break
        b = max(options, key=lambda k: (sum(widths[k].values()) / slots[k], k))
        slots[b] += 1
    buckets = []
    for b, freq in sorted(widths.items()):
        high = max(freq)
        grid = (96, 120, 144, 160, 192) if high > 96 else (16, 24, 32, 40, 48, 64)
        edges = sorted({w for w in grid if min(freq) <= w < high} | {high})
        while len(edges) > slots[b]:
            def waste(i):
                lower = edges[i - 1] if i else 0
                return (edges[i+1] - edges[i]) * sum(
                    n for w, n in freq.items() if lower < w <= edges[i])
            edges.pop(min(range(len(edges)-1), key=waste))
        buckets.extend((b, w) for w in edges)
    return tuple(buckets)


class Pooled(torch.nn.Module):
    def __init__(self, model, sentence, with_types):
        super().__init__()
        self.model = model
        self.sentence = sentence
        self.with_types = with_types

    def forward(self, input_ids, attention_mask, token_type_ids):
        features = dict(input_ids=input_ids, attention_mask=attention_mask)
        if self.with_types:
            features['token_type_ids'] = token_type_ids
        if self.sentence:
            return self.model(features)['sentence_embedding']
        value = self.model.get_text_features(**features)
        return value if isinstance(value, torch.Tensor) else value.pooler_output


class Exact(torch.nn.Module):
    def __init__(self, model, method):
        super().__init__()
        self.model = model
        self.method = method

    def forward(self, *args, **kwargs):
        return getattr(self.model, self.method)(*args, **kwargs)


class BucketComparison:
    route = winner = 'f06_bucket14'

    def __init__(self, shapes):
        self.shapes = shapes
        self.entries = {}
        self.graphs = []
        self.stats = Counter()
        self.observations = []
        self.audit = {}

    def snapshot(self):
        return dict(self.stats)

    counts = snapshot

    def delta(self, old):
        return {k: v - old.get(k, 0) for k, v in self.stats.items()}

    def _record(self, entry, shape, target, mode):
        self.stats[mode] += 1
        self.observations.append(dict(entry=entry, shape=shape, bucket=target, mode=mode))

    def _bind(self, adapter, entry, public=False):
        from triton.experimental.graph_fusion._model import compile_model
        source = adapter.model
        outer = copy(adapter)
        outer.model = copy(source)
        label = 'public' if public else entry
        audit = self.audit[label] = []
        method = dict(forward='forward', encode_texts='get_text_features',
                      encode_images='get_image_features')[entry]
        sentence = entry == 'forward' and callable(getattr(source, 'encode', None))
        pooled = sentence or entry == 'encode_texts'
        original = getattr(source, method)
        meta = self.entries[label] = dict(method=method, pooled=pooled)
        if not pooled:
            optimized = compile_model(Exact(source, method).eval(), audit=audit)

            def invoke(*args, **kwargs):
                x = kwargs.get('pixel_values', args[0] if args else None)
                if not public:
                    self._record(entry, tuple(x.shape), tuple(x.shape), 'exact')
                return optimized(*args, **kwargs)
        else:
            grid = () if public else sequence_plan(
                self.shapes[entry], torch._dynamo.config.recompile_limit)
            meta['buckets'] = grid
            cache = {}
            tokenizer = getattr(source, 'tokenizer', None) if sentence else getattr(
                getattr(adapter, 'processor', None), 'tokenizer', None)
            side = getattr(tokenizer, 'padding_side', 'right')
            pad = getattr(tokenizer, 'pad_token_id', 0) or 0

            def invoke(*args, **kwargs):
                features = args[0] if sentence and len(args) == 1 and not kwargs else kwargs
                unsupported = ((not sentence and bool(args)) or
                               (sentence and (len(args) != 1 or bool(kwargs))) or
                               not {'input_ids', 'attention_mask'} <= set(features) or
                               set(features) - {'input_ids', 'attention_mask', 'token_type_ids'})
                if unsupported:
                    if not public:
                        self._record(entry, None, None, 'bypass')
                    return original(*args, **kwargs)
                ids, mask = features['input_ids'], features['attention_mask']
                has_types = 'token_type_ids' in features
                types = features['token_type_ids'] if has_types else mask
                shape = tuple(ids.shape)
                valid = len(shape) == 2 and min(shape) > 0 and all(
                    isinstance(t, torch.Tensor) and t.dtype == torch.int64 and
                    t.layout == torch.strided and t.shape == ids.shape and
                    t.device == ids.device for t in (ids, mask, types))
                target = (shape if public else next((k for k in grid
                          if valid and k[0] == shape[0] and k[1] >= shape[1]), None))
                if not valid or not target or (target != shape and side != 'right'):
                    if not public:
                        self._record(entry, shape, None, 'bypass')
                    return original(*args, **kwargs)
                if has_types not in cache:
                    options = dict(dynamic=True, masked_sequence_buckets=grid) if grid else {}
                    cache[has_types] = compile_model(
                        Pooled(source, sentence, has_types).eval(), audit=audit, **options)
                if not public:
                    self._record(entry, shape, target, 'masked')
                if pad and target != shape:
                    # Some position-id generators inspect the token itself.
                    amount = (0, target[1] - shape[1])
                    ids = torch.nn.functional.pad(ids, amount, value=pad)
                    mask = torch.nn.functional.pad(mask, amount)
                    types = torch.nn.functional.pad(types, amount) if has_types else mask
                value = cache[has_types](ids, mask, types)
                return dict(sentence_embedding=value) if sentence else value
        setattr(outer.model, method, invoke)
        return getattr(outer, entry)

    def select(self, adapter, entries, inputs, validate, tolerance, state, sync, **kwargs):
        start = time.perf_counter()
        fn = self._bind(adapter, 'forward', public=True)
        fn(inputs)
        sync()
        elapsed = time.perf_counter() - start
        self.graphs = self.audit['public']
        if not self.graphs:
            raise RuntimeError('No captured graph on the public input')
        state['audit'].append(dict(route=self.route, state='selected',
                                   graphs=[g.get('route') for g in self.graphs]))
        state['segmented_execution'] = dict(
            public_selection=dict(route=self.route, preparation='archived compile_model'),
            segment_routes=[g.get('route') for g in self.graphs],
            compile_and_first_forward_seconds=elapsed, cold_seconds=elapsed)
        return fn, self.route

    def task(self, adapter):
        # Public correctness/timing calls are a separate capture domain.
        # Keep the same Dynamo limit throughout the entire streamed task.
        torch._dynamo.reset()
        if 'forward' in self.shapes:
            return self._bind(adapter, 'forward')
        def unexpected(*args, **kwargs):
            raise ValueError('Unexpected unprofiled forward entry')
        return unexpected

    def tower(self, adapter, entry, audit):
        fn = self._bind(adapter, entry)
        audit.append(dict(route=self.route, method=self.entries[entry]["method"]))
        return fn
