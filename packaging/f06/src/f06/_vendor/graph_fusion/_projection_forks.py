"""Expose independent matrix and row-bias launches after Inductor allocates buffers."""
import ast

from ._engine_cover import call_of, matrix_out, name, tensor_base, wrapper_guard
from ._row_tiles import _materialized_tiles, layout


def _between(stmt):
    if isinstance(stmt, ast.Delete):
        return all(isinstance(t, ast.Name) for t in stmt.targets)
    if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name):
        return False
    if tensor_base(stmt.value) is not None:
        return True
    call = call_of(stmt)
    return bool(call and name(call.func) == 'empty_strided_cuda' and not call.keywords and len(call.args) == 3
                and layout(*call.args[:2]) and name(call.args[2]) in ('torch.float16', 'torch.bfloat16',
                    'torch.float32', 'torch.float64', 'torch.int64', 'torch.int32', 'torch.bool'))


def transform(source, offset=0):
    tree = ast.parse(source)
    entry = wrapper_guard(tree)
    if entry is None:
        return source, [], {}
    method, guard, device = entry
    launches = {name(stmt.targets[0]) + '.run' for stmt in tree.body if isinstance(stmt, ast.Assign)
                and call_of(stmt) and name(stmt.value.func).endswith('.triton')}
    ios = {}
    _materialized_tiles(method, guard, {}, launches, ios)
    groups, active = [], []
    for i, stmt in enumerate(guard.body):
        if i in ios:
            inputs, output = ios[i]
            # Buffer owners account for reinterpret_tensor, views and storage reuse.
            # Public inputs share a conservative owner; expression identity also
            # distinguishes two same-shaped, unrelated caller activations.
            if active and (inputs[1] != ios[active[0]][0][1] or
                           ast.dump(stmt.value.args[1]) != ast.dump(guard.body[active[0]].value.args[1]) or
                           any(output.overlaps(w) or any(output.overlaps(v) for v in args) or
                               any(w.overlaps(v) for v in inputs) for args, w in (ios[j] for j in active))):
                if len(active) > 1:
                    groups.append(active)
                active = []
            active.append(i)
        elif not _between(stmt):
            if len(active) > 1:
                groups.append(active)
            active = []
    if len(active) > 1:
        groups.append(active)
    if not groups:
        return source, [], {}

    lines = source.splitlines(keepends=True)
    inserts, skip, records, sites = {}, set(), [], {}
    used = {n.id for n in ast.walk(method) if isinstance(n, ast.Name)}
    for indices in groups:
        start, end = indices[0], indices[-1]
        first, last = guard.body[start], guard.body[end]
        if ((start and guard.body[start-1].end_lineno == first.lineno) or
                (end+1 < len(guard.body) and guard.body[end+1].lineno == last.end_lineno)):
            continue
        # The row-bias extern runs its mm in the output dtype. Caller-owned
        # buffers sometimes have only a size/stride assertion in the wrapper.
        geometry = tuple(tuple((v.layout, v.dtype or ios[i][1].dtype) for v in (*ios[i][0], ios[i][1]))
                         for i in indices)
        temp = '_ft_bias_inputs'
        if temp in used:
            return source, [], {}
        if geometry not in sites:
            sites[geometry] = offset + len(records)
            records.append(dict(site=sites[geometry], matrix='torch.mm', cluster='torch.add',
                                placement='projection-siblings', occurrences=0, matrix_lines=[]))
        site = sites[geometry]
        rec = records[site-offset]
        rec['occurrences'] += 1
        rec['matrix_lines'].append([guard.body[i].lineno for i in indices])
        indent = ' ' * first.col_offset
        parallel = [f'if _ft_parallel({site}):', '    ' + temp + ' = []']
        for i in range(start, end+1):
            stmt = guard.body[i]
            if i not in ios:
                parallel.append('    ' + ast.unparse(stmt))
                continue
            bias, lhs, rhs = map(ast.unparse, stmt.value.args)
            out = ast.unparse(matrix_out(stmt))
            if i != end:
                parallel.extend([f'    {temp}.append(({out}, {bias}))',
                                 f'    torch.mm({lhs}, {rhs}, out={temp}[-1][0])'])
            else:
                args = f'{device}, {temp}, {lhs}, {rhs}, {bias}, {out}'
                parallel.extend([f'    if _ft_matrix_first({site}):', f'        _ft_projection_tail({args}, True)',
                                 '    else:', f'        _ft_projection_tail({args}, False)', f'    del {temp}'])
        inserts[first.lineno] = [indent + s + '\n' for s in parallel + ['else:']]
        inserts[first.lineno].extend('    ' + s for s in lines[first.lineno-1:last.end_lineno])
        skip.update(range(first.lineno, last.end_lineno+1))
    if not records:
        return source, [], {}
    output, remap = [], {}
    for n, line in enumerate(lines, 1):
        if n == guard.lineno:
            output.append(' ' * guard.col_offset + 'from triton.experimental.graph_fusion._engine_runtime import '
                          'parallel as _ft_parallel, matrix_first as _ft_matrix_first, projection_tail as _ft_projection_tail\n')
        remap[n] = len(output) + 1
        output.extend(inserts.get(n, () if n in skip else (line,)))
    result = ''.join(output)
    compile(result, '<projection-forks>', 'exec')
    return result, records, remap
