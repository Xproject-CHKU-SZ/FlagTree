"""Add layout-aware candidates to the scored F06 search."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "feature_binding"))
import build_features

replace = build_features.cooperative.replace
ROUTES = (
    'inductor_strided_weighted_gates',
    'inductor_strided_gates',
    'inductor_gated_regions',
    'inductor_row_boundary',
)


def build(parent, *, only=None, delegate=False, schedule='inductor_row_boundary'):
    if only is not None and schedule not in ROUTES + ('inductor_weighted_gates',):
        raise ValueError("unknown paired route")
    routes = ROUTES if only is None else (schedule,)
    files = build_features.build(parent, delegate=delegate)
    files["reduction_boundary.py"] = (HERE / "reduction_boundary.py").read_text()
    files["gated_regions.py"] = (HERE / "gated_regions.py").read_text()
    files["weighted_rms.py"] = (HERE / "weighted_rms.py").read_text()
    search = files["model_search.py"]
    search = replace(search, "    if policy == 'preserve_operator':",
                     """    protected = policy == 'inductor_row_boundary'
    weighted = policy in ('inductor_weighted_gates', 'inductor_strided_weighted_gates')
    strided_only = policy in ('inductor_strided_gates', 'inductor_strided_weighted_gates')
    gated = policy == 'inductor_gated_regions' or weighted or strided_only
    if protected or gated:
        policy = 'inductor_native'
    if policy == 'preserve_operator':""")
    search = replace(search, "    def compile_graph(gm, examples):",
                     """    def compile_graph(gm, examples):
        if protected:
            from reduction_boundary import partition
            boundary = {}
            gm = partition(gm, boundary)
            if not any(boundary[k] for k in ('norms', 'attention', 'softmax')):
                raise ValueError("no repeated reduction boundary")
            notes.setdefault('reduction_boundaries', []).append(boundary)""")
    search = replace(search, "        capture = state.get('p800_graph_capture') or {}",
                     """        if gated:
            from gated_regions import lower_regions
            return lower_regions(gm, examples, lower, audit, with_rms=weighted, strided_only=strided_only)
        capture = state.get('p800_graph_capture') or {}""")
    search = replace(search, "    policy = PolicyCache(folder.parent,",
                     f"""    extra = []
    for spec in specs:
        if spec['policy'] == 'inductor_native':
            for name in {routes!r}:
                extra.append(dict(spec, policy=name, id=spec['id'].replace('inductor_native', name)))
    specs = extra + specs
    policy = PolicyCache(folder.parent,""")
    if only is not None:
        # Paired measurements compare the same precision plan. They use an
        # independent file identity and cannot populate a normal search cache.
        search = replace(search, "    specs = extra + specs",
                         f"""    specs = [item for item in extra if item['precision'] == {only!r} and item['policy'] == {schedule!r}]
    assert len(specs) == 1""")
    search = replace(search, "        trial.samples = {k: x[2] for k, x in ctx.items()}",
                     """        audit.setdefault('lowering_notes', {})[spec['id']] = trial.notes
        trial.samples = {k: x[2] for k, x in ctx.items()}""")
    files["model_search.py"] = search
    # This release admits only complete same-batch results within the strict
    # two-sided window. Historical runners and their cache identities stay fixed.
    policy = replace(files["model_policy.py"], "A relative loss of exactly 5% is allowed.",
                     "Require an absolute relative difference strictly below 5%.")
    policy = replace(policy, "passed=s >= threshold,", "passed=abs(s-b) < Decimal('.05') * b,")
    files["model_policy.py"] = policy
    for name, text in files.items():
        compile(text, name, "exec")
    return files
