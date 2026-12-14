"""Exact limb arithmetic reference for the XPU uint64 high-multiply lowering."""
import random


def limb_high(a, b):
    mask = (1 << 32) - 1
    low = (a & mask) * (b & mask)
    cross = (a >> 32) * (b & mask) + (low >> 32)
    middle = (a & mask) * (b >> 32) + (cross & mask)
    return (a >> 32) * (b >> 32) + (cross >> 32) + (middle >> 32)


def test_limb_high_matches_full_unsigned_product():
    values = [0, 1, (1 << 32) - 1, 1 << 32, (1 << 63) - 1,
              1 << 63, (1 << 64) - 1]
    rng = random.Random(42)
    pairs = [(a, b) for a in values for b in values]
    pairs += [(rng.getrandbits(64), rng.getrandbits(64)) for _ in range(10000)]
    for a, b in pairs:
        assert limb_high(a, b) == (a * b) >> 64
