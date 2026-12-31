"""Closed, typed vector expressions for P800. No model or FX names enter generated source."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
import math

BINARY = {"add": "+", "sub": "-", "mul": "*"}
UNARY = {"sigmoid": "tl.sigmoid", "neg": "-", "abs": "tl.abs", "exp": "tl.exp"}
MAX_INPUTS, MAX_STEPS = 4, 12


@dataclass(frozen=True)
class Program:
    # A dot seeds v0, other leaves are dense full-shape tensors. Each instruction
    # appends one vector. Integer operands index vectors, floats are literals.
    root: str
    count: int
    dtype: str
    steps: tuple
    dual: bool = False

    def __post_init__(self):
        if (self.root not in ("dot", "row", "map") or type(self.count) is not int
                or not 1 <= self.count <= MAX_INPUTS or not 1 <= len(self.steps) <= MAX_STEPS
                or type(self.dual) is not bool or self.dual and self.root != "row"
                or self.dtype not in ("float16", "float32")
                or self.root == "dot" and self.dtype != "float16"):
            raise ValueError("Unsupported expression signature")
        used = set()
        for i, (op, *args) in enumerate(self.steps, self.count):
            if (op not in BINARY and op not in UNARY or len(args) != 1 + (op in BINARY)
                    or not any(type(a) is int for a in args)):
                raise ValueError("Unsupported scalar instruction")
            for x in args:
                if type(x) is int and 0 <= x < i:
                    used.add(x)
                elif type(x) is not float or not math.isfinite(x) or abs(x) > 3.4e38:
                    raise ValueError("Invalid vector reference or literal")
        if used != set(range(self.count + len(self.steps) - 1)):
            raise ValueError("Orphan value in program")

    def encode(self):
        return json.dumps([self.root, self.count, self.dtype, self.steps, self.dual],
                          separators=(",", ":"), allow_nan=False)

    @property
    def unroll(self):
        # P800 SDNN cannot hoist exponential expressions out of a dynamic dot loop.
        return self.root == "dot" and any(op in ("sigmoid", "exp") for op, *_ in self.steps)

    @property
    def peak(self):
        last = {}
        for i, (_, *args) in enumerate(self.steps, self.count):
            for a in args:
                if type(a) is int:
                    last[a] = i
        return max(1 + sum(k < i <= n for k, n in last.items()) +
                   (op == "sigmoid") for i, (op, *_) in enumerate(self.steps, self.count))

    def evaluate(self, tensors, eps=0.):
        import torch
        f = torch.nn.functional
        if self.root == "dot":
            values = [f.linear(*tensors[:3]), *tensors[3:]]
        else:
            values = list(tensors[:self.count])
        if len(values) != self.count:
            raise ValueError("Incorrect expression inputs")
        for op, *args in self.steps:
            a = [values[j] if type(j) is int else j for j in args]
            values.append(getattr(torch, op)(*a))
        v = values[-1]
        if self.root == "row":
            w, b = tensors[-2:]
            y = f.layer_norm(v.float(), (w.numel(),), w.float(), b.float(), eps).to(v.dtype)
            return (y, v) if self.dual else (y,)
        return (v,)


@lru_cache(maxsize=256)
def decode(serial):
    root, count, dtype, steps, dual = json.loads(serial)
    return Program(root, count, dtype, tuple(map(tuple, steps)), dual)


def expression(p):
    for i, (op, *args) in enumerate(p.steps, p.count):
        names = ["v%d" % x if type(x) is int else repr(x) for x in args]
        if op in BINARY:
            rhs = (" " + BINARY[op] + " ").join(names)
        else:
            rhs = UNARY[op] + "(" + names[0] + ")"
        if p.dtype == "float16":
            rhs = "(" + rhs + ").to(tl.float16).to(tl.float32)"
        yield f"v{i} = {rhs}"


def source(p, stages, tile=0, rows=8):
    if not isinstance(rows,int) or rows not in (2,4,8) or rows%stages:
        raise ValueError("Unproved geometry")
    """Generate a single marked store after the expression, with explicit precision boundaries."""
    if type(stages) is not int or stages not in (1, 2):
        raise ValueError("Bad stage count")
    dot, row = p.root == "dot", p.root == "row"
    tensors = (["A", "B", "Bias"] if dot else []) + [f"X{i}" for i in range(int(dot), p.count)]
    if row:
        tensors += ["W", "Shift"]
    tensors += ["Y"] + (["R"] if p.dual else [])
    constants = ["BM", "BN", "BK"] if dot else ["WIDTH", "BLOCK", "EPS", "TILE_ROWS"]
    unroll = p.unroll
    signature = ", ".join(tensors + (["M", "N", "K: tl.constexpr" if unroll else "K"] if dot else ["M"]) +
                          [n + ": tl.constexpr" for n in constants])
    dynamic = ["M", "N"] if unroll else ["M", "N", "K"] if dot else ["M"]
    lines = ["import triton", "import triton.language as tl", "",
             f"@triton.jit(do_not_specialize={dynamic!r})", f"def composed({signature}):"]
    indent = "    "
    if dot:
        lines.extend("""    x = tl.program_id(0) * BM + tl.arange(0, BM)
    y = tl.program_id(1) * BN + tl.arange(0, BN)
    z = tl.arange(0, BK)
    bias = tl.load(Bias + y).to(tl.float32)[None, :]
    acc = tl.zeros((BM, BN), tl.float32)""".splitlines())
        lines.append("    for t in tl.static_range(0, K, BK):" if unroll else
                     f"    for t in tl.range(0, K, BK, num_stages={stages}):")
        lines.extend("""        a = tl.load(A + x[:, None] * K + (z + t)[None, :], x[:, None] < M, 0.)
        b = tl.load(B + (z + t)[:, None] + y[None, :] * K)
        acc += tl.dot(a, b, input_precision='ieee')
    base = acc.to(tl.float16).to(tl.float32) + bias
    v0 = base.to(tl.float16).to(tl.float32)
    mask = x[:, None] < M
    ix = x[:, None] * N + y[None, :]""".splitlines())
    else:
        lines.append("    col = tl.arange(0, BLOCK)[None, :]")
        if row:
            lines += ["    weight = tl.load(W + col, col < WIDTH, 0.).to(tl.float32)",
                      "    shift = tl.load(Shift + col, col < WIDTH, 0.).to(tl.float32)"]
        if stages == 2:
            lines += ["    for wave in tl.range(0, 2, num_stages=2):",
                      "        x = (wave * ((M + TILE_ROWS - 1) // TILE_ROWS) + tl.program_id(0)) * 4 + tl.arange(0, 4)[:, None]"]
            indent *= 2
        else:
            lines.append("    x = tl.program_id(0) * 8 + tl.arange(0, 8)[:, None]")
        lines += [indent + "ix = x * WIDTH + col", indent + "mask = (col < WIDTH) & (x < M)"]
    body = [f"v{i} = tl.load(X{i} + ix, mask, 0.).to(tl.float32)" for i in range(int(dot), p.count)]
    body.extend(expression(p))
    out = f"v{p.count + len(p.steps) - 1}"
    if row:
        body += [f"cur = tl.where(mask, {out}, 0.)",
                 "avg = tl.sum(cur, 1)[:, None] / WIDTH",
                 "delta = tl.where(mask, cur - avg, 0.)",
                 "var = tl.sum(delta * delta, 1)[:, None] / WIDTH",
                 "norm = (delta * tl.rsqrt(var + EPS)) * weight + shift"]
        if p.dual:
            body.append("tl.store(R + ix, cur, mask)")
        out = "norm"
    body.append(f"tl.store(Y + ix, {out}, mask)")
    if not dot:
        wave = rows // stages
        old = 8 // stages
        suffix = f" * {old} + tl.arange(0, {old})[:, None]"
        if not lines[-3].endswith(suffix):
            raise ValueError("Missing row extent")
        lines[-3] = lines[-3].removesuffix(suffix) + f" * {wave} + tl.arange(0, {wave})[:, None]"
    if tile:
        from f06_full_tile import specialize
        lines, body = specialize(p, tile, lines, body)
    return "\n".join(lines + [indent + line for line in body]) + "\n"


@lru_cache(maxsize=256)
def build(p, stages, tile=0, rows=8):
    # Keep inspect.getsource available to Triton's dependency walker. Use only
    # typed instructions and internal identifiers, never interpolate FX text.
    from importlib.util import module_from_spec, spec_from_file_location
    from pathlib import Path
    from tempfile import TemporaryDirectory
    code = source(p, stages, tile, rows)
    name = "f06_expr_" + sha256(code.encode()).hexdigest()
    directory = TemporaryDirectory(prefix="f06-expression-")
    dest = Path(directory.name) / (name + ".py")
    dest.write_text(code)
    spec = spec_from_file_location(name, dest)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.composed, directory, name


def dot_bytes(p, bm, bn, bk, stages):
    # P800 uniSRAM. Account for both source tiles, accumulator, store, vector
    # temporaries and alignment. The deployed tile generator's limits still apply.
    if (p.root != "dot" or stages not in (1, 2) or min(bm, bn, bk) < 16
            or bm % 16 or bn % 16 or bk % 16 or bm*bk > 786432 or bn*bk > 1310720):
        raise ValueError("Invalid contraction tile")
    stride = lambda n: (n + 127) // 128 * 128
    return (stages * (bm + bn) * stride(2*bk) + bm * stride(4*bn) * (p.peak + 1)
            + bm * stride(2*bn) + stride(4*bn))


@lru_cache(maxsize=2048)
def vector_ok(p, width, rows):
    if (type(width) is not int or not 64 <= width <= 1024 or width % 64
            or rows < 1 or p.root == "dot"):
        return False
    padded = 1 << (width - 1).bit_length()
    grid = max(32, 1 << ((rows-1)//8).bit_length())
    return (grid * 8 * width <= 2**25 and
            padded * 4 * 4 * (max(14, 10 + p.peak) if p.root == "row" else p.peak + 4) <= 256*1024)
