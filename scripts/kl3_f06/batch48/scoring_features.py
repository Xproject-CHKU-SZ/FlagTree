"""Represent publisher COO features in the NumPy input format expected by x-benchmark."""
from contextlib import ExitStack, contextmanager
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch


@contextmanager
def verified_sparse_features():
    from published_replay import use_sparse_features
    from x_benchmark.eval import encoders

    staged_source=Path(__file__).with_name('published_replay.py')
    loaded_source=Path(use_sparse_features.__code__.co_filename).resolve()
    if staged_source.resolve()!=loaded_source:
        raise RuntimeError('The staged publisher feature adapter must be loaded for scoring')
    record=dict(fixes=[],checked_batches=0,checked_rows=0,checked_nonzero_coordinates=0,
                source_sha256=sha256(staged_source.read_bytes()).hexdigest())
    with ExitStack() as stack:
        use_sparse_features(stack,record)
        convert=encoders.tensor_to_numpy

        def checked(features):
            array=convert(features)
            if isinstance(features,torch.Tensor) and features.layout==torch.sparse_coo:
                cpu=features.detach().cpu().float().coalesce()
                coordinates=tuple(cpu.indices().numpy())
                values=cpu.values().numpy()
                if array.shape!=tuple(cpu.shape) or array.dtype!=np.float32:
                    raise ValueError('Sparse evaluator conversion changed shape or dtype')
                if not np.array_equal(array[coordinates],values,equal_nan=True):
                    raise ValueError('Sparse evaluator conversion changed stored values')
                nonzero=np.count_nonzero(values)
                if np.count_nonzero(array)!=nonzero:
                    raise ValueError('Sparse evaluator conversion changed implicit zeros')
                record['checked_batches']+=1
                record['checked_rows']+=array.shape[0]
                record['checked_nonzero_coordinates']+=int(nonzero)
            return array

        stack.enter_context(patch.object(encoders,'tensor_to_numpy',checked))
        yield record
