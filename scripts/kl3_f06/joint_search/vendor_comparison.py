"""Paired measurement only. Keep the normal search winner separate from the timed treatment."""
from functools import partial

from shape_binding import make_binding
from vendor_only import VendorSelection, vendor_graph, GROUPED


class Comparison(VendorSelection):
    def select(self, adapter, entries, inputs, validate, tolerance, state, sync, **kwargs):
        selected, winner = super().select(adapter, entries, inputs, validate, tolerance, state, sync, **kwargs)
        path = state['segmented_execution']
        normal = path['public_selection']
        if GROUPED not in normal['mean_seconds'] or not self.graphs:
            raise RuntimeError('No validated vendor FX treatment. Do not compare eager to itself.')
        self.winner = winner
        self.route = GROUPED
        path.update(normal_selection=normal, segment_routes=[GROUPED], dynamic=True,
                    public_selection=dict(route=GROUPED, mean_seconds=normal['mean_seconds'],
                                          preparation=dict(mode='paired_measurement', winner=winner)))
        state['audit'][-1].update(normal_winner=winner, route=GROUPED)
        # The same guarded methods were validated by select_whole_model. Reuse
        # those exact callables and parameters even if eager won calibration.
        return (selected if winner == GROUPED else self.wrap(adapter.forward)), GROUPED

    def tower(self, adapter, entry, audit):
        # A published tower can bypass model.forward. Bind its own tensor method.
        if self.route != GROUPED:
            raise RuntimeError('No validated vendor FX treatment')
        captures = {}
        lower = partial(vendor_graph, audit=self.graphs, cpu=self.cpu)
        call, _ = make_binding(adapter, entry, lower, captures, None)
        for name, metrics in captures[entry]['methods'].items():
            self.entries[entry+'.'+name] = metrics
        audit.append(dict(route=self.route, entry=entry, state='selected',
                          methods=list(captures[entry]['methods'])))
        return call

    def snapshot(self):
        counts = self.counts()
        counts['executions'] = sum(b['executions'] for m in self.entries.values() for b in m['builds'])
        return counts

    def delta(self, before):
        after = self.snapshot()
        return {k: after[k] - v for k, v in before.items()}
