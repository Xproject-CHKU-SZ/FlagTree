"""Build the paired arm from the validated vendor-only release without changing its defaults."""
import sys

import stock_release as stock
import vendor_release as vendor


def sources():
    files = vendor.sources()
    files['vendor_comparison.py'] = (vendor.HERE/'vendor_comparison.py').read_text()
    files['measure.py'] = vendor.replace(files['measure.py'], 'vendor = VendorSelection()',
        'from vendor_comparison import Comparison\nvendor = Comparison()')
    files['measure.py'] = vendor.replace(files['measure.py'], '        task_adapter.forward=paired_task.record',
        '        paired_task.observer=vendor\n        task_adapter.forward=paired_task.record')
    files['measure.py'] = vendor.replace(files['measure.py'], "dict(route=vendor.route, graphs=vendor.graphs,",
        "dict(route=vendor.route, normal_winner=vendor.winner, graphs=vendor.graphs,")
    stream = files['stream.py']
    # Observe entry counts outside the two synchronized time intervals.
    stream = vendor.replace(stream, "            if self.mode=='score':",
        """            before = self.observer.snapshot()
            if self.mode=='score':""")
    stream = vendor.replace(stream, '                    call=eager if label', """                    baseline = self.observer.snapshot()
                    call=eager if label""")
    stream = vendor.replace(stream, '                    outputs[label]=out', """                    if label == 'eager' and any(self.observer.delta(baseline).values()):
                        raise RuntimeError('Vendor control executed a scheduled graph')
                    outputs[label]=out""")
    files['stream.py'] = vendor.replace(stream, '            rows.append(row)', """            row['fx'] = self.observer.delta(before)
            rows.append(row)""")
    files['vendor_audit.py'] = vendor.replace(files['vendor_audit.py'], "    return dict(route=route, traced_batches=", """    pairs = json.loads((out/'task-pairs.json').read_bytes())
    coverage = {}
    for key in ('score', 'pairs'):
        rows = pairs[key]
        if [x['index'] for x in rows] != expected:
            raise RuntimeError('Missing paired measurements')
        coverage[key] = sum(x['fx']['executions'] > 0 and not x['fx']['without_graph'] for x in rows)
    if any(n != len(expected) for n in coverage.values()):
        raise RuntimeError('Incomplete graph coverage. Inspect task-pairs.json')
    return dict(graph_coverage=coverage, route=route, traced_batches=""")
    for k, v in files.items():
        if k.endswith('.py'):
            compile(v, k, 'exec')
    return files


def configure(record):
    vendor.configure(record)
    record.update(experiment='direct_pair', allowed_routes=['vendor_grouped_linear'])


def verify_policy(record):
    if record.get('experiment') != 'direct_pair' or record.get('allowed_routes') != ['vendor_grouped_linear']:
        raise ValueError('Expected the direct F06 comparison')
    vendor.verify_policy(dict(record, allowed_routes=['vendor_eager', 'vendor_grouped_linear']))


def verify(folder):
    return stock.verify(folder, provider=sys.modules[__name__])


def publish(folder):
    return stock.publish(folder, provider=sys.modules[__name__])


if __name__ == '__main__':
    cfg = publish(sys.argv[1])
    print(cfg['experiment'], cfg['allowed_routes'], len(cfg['files']))
