"""Cost common row tilings in microseconds. Hardware measurements override priors."""
import json
import math
import os

_DEFAULT = {
    'launch_us': 8., 'fork_us': 22., 'copy_bytes_per_us': 100_000.,
    'matrix_flops_per_us': 10_000_000., 'element_bytes': 4.,
}


def cost_profile():
    measured = json.loads(os.environ.get('FLAGTREE_P800_ROW_COSTS', '{}'))
    result = {**_DEFAULT, **measured}
    for key in _DEFAULT:
        if not math.isfinite(result[key]) or result[key] <= 0:
            raise ValueError('Invalid row planner calibration for ' + key)
    for key in ('stages', 'graphs'):
        table = result.setdefault(key, {})
        if any(not math.isfinite(v) or v <= 0 for v in table.values()):
            raise ValueError('Invalid measured durations in ' + key)
    return result


def resolve_costs(tiles, supplied):
    profile = {**_DEFAULT, **supplied}
    stages = dict(profile.get('stages', {}))
    for tile in tiles.values():
        if tile.key in stages:
            continue
        if tile.engine == 'matrix':
            service = tile.work / profile['matrix_flops_per_us']
        else:
            width = getattr(tile, 'element_bytes', None) or profile['element_bytes']
            service = tile.work * width / profile['copy_bytes_per_us']
        stages[tile.key] = service + profile['launch_us']
    return {**profile, 'stages': stages}
