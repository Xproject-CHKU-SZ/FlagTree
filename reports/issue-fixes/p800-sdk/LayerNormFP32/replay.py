"""CPU replay of the measured KL3 FP32 cases only. Verify every bit against the SDK receipts."""
import numpy as np


def partial(x):
    # Two accumulators alternate every 32 columns, each with 16 FP32 lanes.
    sums = np.zeros((2, x.shape[0], 16), dtype=np.float32)
    squares = np.zeros_like(sums)
    for start in range(0, x.shape[1], 16):
        lane = (start // 32) % 2
        vec = x[:, start:start+16]
        sums[lane] += vec
        # Emulate one rounding of the square-accumulate on these inputs.
        squares[lane] = vec.astype(np.float64)**2 + squares[lane]
    stats = np.stack((sums[0]+sums[1], squares[0]+squares[1]))
    for half in (8, 4, 2, 1):
        stats = stats[:, :, :half] + stats[:, :, half:]
    return stats[:, :, 0]


def replay(x, w, b, eps, parts):
    cols = x.shape[1]
    if sum(parts) != cols or any(size % 64 for size in parts):
        raise ValueError('Unexpected reduction geometry')
    segments = np.split(x, np.cumsum(parts)[:-1], axis=1)
    stats = sum(partial(piece) for piece in segments)
    if cols == 768:
        mu, second = stats / np.float32(cols)
    else:
        mu, second = stats * np.float32(1.0 / cols)
    variance = second - mu * mu
    inv = np.float32(1) / np.sqrt(variance + np.float32(eps))
    z = (x - mu[:, None]) * inv[:, None]
    # Observed mixed fused/separate rounding of the affine stage.
    fused = (z.astype(np.float64)*w + b).astype(np.float32)
    y = np.where(np.arange(cols) % 64 < 32, fused, z*w+b)
    return {'y': y, 'mean': mu, 'variance': variance, 'rstd': inv}
