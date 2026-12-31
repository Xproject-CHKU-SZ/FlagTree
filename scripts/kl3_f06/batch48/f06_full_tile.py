"""Derive mask proofs from exact launch geometry, never from a bucket."""
from f06_row_grid import vector_grid, ROWS_PER_PROGRAM

def coverage(p, dims):
    if not p.dual or p.root != "row":
        return 0
    m,n,k = dims
    # Both schedules cover exactly 8 * grid rows. The second uses two
    # disjoint waves of four. Keep the masked program for every tail.
    if (type(m) is not int or type(n) is not int or m <= 0 or k != n
        or ROWS_PER_PROGRAM != 8 or vector_grid(m)*ROWS_PER_PROGRAM != m):
        return 0
    if not 64 <= n <= 1024 or n%64 or m*n > 2**25:
        return 0
    return 1

def specialize(p, tile, lines, body):
    if p.root != "row" or tile != 1:
        raise ValueError("Unproved row specialization")
    cond = "mask = (col < WIDTH) & (x < M)"
    if lines[-1].strip() != cond:
        raise ValueError("Unknown indexing")
    # This XPU backend supports vector lengths that are multiples of 64.
    # Lower directly over WIDTH so every column contributes to both sums.
    lines = [t.replace("tl.arange(0, BLOCK)", "tl.arange(0, WIDTH)").replace(", col < WIDTH, 0.)", ")") for t in lines[:-1]]
    result = []
    for t in body:
        if t.startswith("cur = tl.where(mask, ") or t.startswith("delta = tl.where(mask, "):
            t = t.replace("tl.where(mask, ", "").removesuffix(", 0.)")
        elif "tl.load(" in t or t.startswith("tl.store("):
            t = t.replace(", mask, 0.)", ")").replace(", mask)", ")")
        if "mask" in t:
            raise ValueError("Incomplete mask proof")
        result.append(t)
    return lines, result
