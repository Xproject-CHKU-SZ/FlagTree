"""Content identities for the code and launch order actually exercised by a plan."""
import ast
from hashlib import sha256


def digest(value):
    return sha256(value.encode()).hexdigest()


def _control(test, fn):
    if (isinstance(test, ast.Call) and isinstance(test.func, ast.Name)
            and test.func.id == fn and len(test.args) == 1
            and isinstance(test.args[0], ast.Constant) and type(test.args[0].value) is int):
        return test.args[0].value
    return None


class _Order(ast.NodeTransformer):
    def __init__(self, site, first):
        self.site, self.first = site, first

    def visit_If(self, stmt):
        neg = isinstance(stmt.test, ast.UnaryOp) and isinstance(stmt.test.op, ast.Not)
        test = stmt.test.operand if neg else stmt.test
        if _control(test, '_ft_matrix_first') == self.site:
            return stmt.body if self.first != neg else stmt.orelse
        return self.generic_visit(stmt)


def identity(source):
    tree = ast.parse(source)
    blocks = [n for n in ast.walk(tree) if isinstance(n, ast.With) and len(n.items) == 1
              and isinstance(n.items[0].context_expr, ast.Call)
              and ast.unparse(n.items[0].context_expr.func) == 'torch.cuda._DeviceGuard']
    if len(blocks) != 1:
        return digest(source), None
    block, = blocks
    body, block.body = block.body, []
    prefix = digest(ast.dump(tree))
    parts = []
    for stmt in body:
        site = _control(stmt.test, '_ft_parallel') if isinstance(stmt, ast.If) else None
        if site is None:
            parts.append(digest(ast.dump(stmt)))
        else:
            choices = [tuple(digest(ast.dump(s)) for s in stmt.orelse)]
            for first in (True, False):
                module = ast.parse(ast.unparse(stmt.body))
                selected = _Order(site, first).visit(module)
                choices.append(tuple(digest(ast.dump(s)) for s in selected.body))
            parts.append((site, choices))
    return prefix, parts


def executable_key(signatures, modes):
    order = {'single': 0, 'matrix-first': 1, 'cluster-first': 2}
    result = []
    for prefix, parts in signatures:
        pieces = [prefix]
        if parts is None:
            # A wrapper with additional device guards is opaque here. Its
            # execution order may still depend on the requested stream modes.
            result.append(digest(prefix + repr(tuple(modes))))
            continue
        for p in parts:
            if isinstance(p, str):
                pieces.append(p)
            else:
                site, choices = p
                pieces.extend(choices[order[modes[site]]])
        result.append(digest(''.join(pieces)))
    return tuple(result)
