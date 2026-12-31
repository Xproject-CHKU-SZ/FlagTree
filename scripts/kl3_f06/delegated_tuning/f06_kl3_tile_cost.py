"""Pre-JIT arithmetic for F06 product tiles. No device calls or model identifiers."""
import os

# XPU autotuner.block_size_candidates(arch=3) and check_out_of_mem.
# The two cache limits there are in elements. Only uniSRAM is in bytes.
LIMITS = dict(sram_bytes=1_605_632, dcache_elements=786_432, wcache_elements=1_310_720)
GRID = 12
WIDTH = {'torch.float16': 2, 'torch.float32': 4, 'torch.bfloat16': 2}

# Microseconds per launch, wave GFLOP, requested MB, GELU launch and GELU
# million elements. Reproduce from verified timings with calibrate_ft_cost.py.
COEFFICIENTS = {
    'torch.float32': (40.979444, 3.398621, 0.574680, 15.020392, 55.535166),
    'torch.float16': (40.915407, 2.225569, 0.419786, 23.098088, 59.986354),
}
# Only unbiased transposed linear has enough training support in the slow
# tail. Each entry is (third/second threshold, distinct shapes, min/max MNK).
STOP = {
    'torch.float32': (1.14, 7, (1776, 512, 512), (7248, 2048, 2048)),
    'torch.float16': (1.21, 7, (1776, 512, 512), (7248, 12288, 2048)),
}


def features(row, gelu_elements):
    return (1., row['wave_flops'] / 1e9, row['tile_bytes'] / 1e6,
            float(bool(gelu_elements)), gelu_elements / 1e6)


def tile_cost(arch, dtype, m, n, k, planes, kind, transposed, gelu, rounded, audit):
    if arch != 3 or dtype not in WIDTH or kind not in ('linear', 'linear_bias', 'mm', 'bmm', 'addmm'):
        if audit is not None:
            audit.update(fallback='unsupported target, dtype or operation')
        return None
    return TileCost(dtype, m, n, k, planes, kind, transposed, gelu, rounded, audit)


class TileCost:
    def __init__(self, dtype, m, n, k, planes, kind, transposed, gelu, rounded, audit):
        self.m, self.n, self.k, self.planes = m, n, k, planes
        self.width = WIDTH[dtype]
        bf16 = dtype == 'torch.bfloat16'
        self.local = self.width * (2 if bf16 and int(os.getenv('XMLIR_MATMUL_FAST_MODE', '0')) == 0 else 1)
        self.hp = bf16 and int(os.getenv('TRITONXPU_HP_MODE', '0')) == 1
        self.bias = kind in ('linear_bias', 'addmm')
        outputs = planes * m * n
        self.gelu = outputs if gelu else 0
        # Restrict fitted ordering to measured layouts. Rounded FP16 writeback
        # has different arithmetic and no timings in this calibration set.
        self.weights = (COEFFICIENTS.get(dtype) if transposed and planes == 1 and
                        kind in ('linear', 'linear_bias') and not rounded else None)
        self.stop = STOP.get(dtype) if self.weights and kind == 'linear' and not gelu else None
        self.rows = {}
        self.audit = audit if audit is not None else {}
        self.audit.update(arch=3, limits=LIMITS.copy(), grid_alignment=GRID, storage_bytes=self.width,
                          local_element_bytes=self.local, accumulator_bytes=4 * (1 + self.hp),
                          matmul_flops=2 * outputs * k, bias_adds=outputs if self.bias else 0,
                          gelu_elements=self.gelu, logical_bytes=self.width * (
                              planes * (m * k + k * n + m * n) + self.bias * n + 2 * self.gelu),
                          candidates=[], rejected=0)

    def exceeds(self, bm, bn, bk, stages):
        row = dict(tile=[bm, bn, bk], stages=stages)
        self.audit['candidates'].append(row)
        if not isinstance(stages, int) or stages < 1:
            row.update(fallback='unknown buffer count')
            return False
        # Match the full-tile budget for the FINAL Config, including any
        # load-balancing changes made after the generator's initial check.
        a, b, c = bm * bk, bn * bk, bm * bn
        required = dict(sram_bytes=(a + b) * self.local * stages + c * (4 * (1 + self.hp) + self.local),
                        dcache_elements=a, wcache_elements=b)
        over = [name for name in LIMITS if required[name] > LIMITS[name]]
        row.update(required, over=over)
        if over:
            self.audit['rejected'] += 1
            return True

        # M uses the actual tail mask. B and bias repeat across row tiles,
        # A across column tiles. This is requested traffic before cache reuse.
        m, n, k, p = self.m, self.n, self.k, self.planes
        x, y = (m + bm - 1) // bm, n // bn
        waves = (p * x * y + GRID - 1) // GRID
        row.update(tile_bytes=self.width * (p * (m * k * y + k * n * x + m * n + self.bias * n * x)
                                            + 2 * self.gelu),
                   wave_flops=waves * GRID * 2 * c * k)
        self.rows[bm, bn, bk] = row
        if self.weights and stages == 2:
            row['estimated_us'] = sum(w * x for w, x in zip(self.weights, features(row, self.gelu)))
        return False

    def rank(self, menu):
        def tile(cfg):
            return tuple(cfg.kwargs['BLOCK_' + axis] for axis in 'MNK')

        def score(cfg):
            return self.rows.get(tile(cfg), {}).get('estimated_us')

        calibrated = bool(menu) and all(score(cfg) is not None for cfg in menu)
        if calibrated:
            menu.sort(key=score)
        # Separate empirical stopping from the hard resource gate. Only skip
        # the third JIT on a supported, fully scored, three-distinct-tile menu.
        if calibrated and self.stop and len(menu) == 3 and len(set(map(tile, menu))) == 3:
            threshold, support, low, high = self.stop
            inside = all(a <= x <= b for a, x, b in zip(low, (self.m, self.n, self.k), high))
            ratio = score(menu[2]) / score(menu[1])
            if inside and support >= 5 and ratio > threshold:
                self.audit['early_stop'] = dict(tile=list(tile(menu.pop())), ratio=ratio,
                                                threshold=threshold, support=support)
        self.audit.update(order='estimated_us' if calibrated else 'generator',
                          offered=[list(tile(cfg)) for cfg in menu])
