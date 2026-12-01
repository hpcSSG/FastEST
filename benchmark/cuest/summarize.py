import argparse
import json
from pathlib import Path
from cuestbench.contract import compare_application

p = argparse.ArgumentParser(); p.add_argument('root'); a = p.parse_args()
root = Path(a.root)
lines = ['# cuEST benchmark results', '',
 'Synchronized host latency includes official GPU4PySCF adapter overhead. '
 'Tracing runs are diagnostic and excluded from timings.', '',
 '| Case/operator | GPU4PySCF median ms | cuEST median ms | Max abs error | Pass |',
 '|---|---:|---:|---:|---|']
for path in sorted(root.glob('*.json')):
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or 'operator' not in data: continue
    r = data['results']; v = r.get('validation', {})
    def ms(n): return f"{r[n]['median_seconds']*1000:.4f}" if r[n]['status']=='ok' else 'ERROR'
    lines.append(f"| {path.stem} | {ms('gpu4pyscf')} | {ms('cuest')} | {v.get('max_abs','—')} | {v.get('passed',False)} |")
lines += ['', '## Application comparisons', '', '| Case | Energy difference Eh | Gradient max abs Eh/Bohr | Pass |', '|---|---:|---:|---|']
application_validation = []
for path in sorted(root.glob('*-gpu4pyscf/application.json')):
    other = root/path.parent.name.replace('-gpu4pyscf','-cuest')/'application.json'
    if not other.exists(): continue
    x, y = json.loads(path.read_text()), json.loads(other.read_text())
    v = compare_application(x,y)
    application_validation.append(dict(case=path.parent.name, **v))
    lines.append(f"| {path.parent.name.removesuffix('-gpu4pyscf')} | {v.get('energy',{}).get('max_abs','—')} | {v.get('gradient',{}).get('max_abs','—')} | {v['passed']} |")
(root/'application_validation.json').write_text(json.dumps(application_validation,indent=2))
inventory = []
for path in sorted(root.glob('*-trace/trace.json')):
    records = json.loads(path.read_text())
    seen = set()
    for r in records:
        if not r['function'].startswith('cuest_compute_'): continue
        key = (r['function'], json.dumps(r['inputs'], sort_keys=True))
        if key in seen: continue
        seen.add(key)
        inventory.append(dict(case=path.parent.name, **r))
(root/'operator_inventory.json').write_text(json.dumps(inventory, indent=2))
lines += ['', '## Coverage', '', f'{len(inventory)} distinct wrapper/input signatures captured. See operator_inventory.json and per-case api_calls.json.', '',
 'Independent replay: overlap, hcore, J, K, J/K, XC, PCM and total analytic gradient when available. '
 'Replay uses the same saved density and MO state. Individual gradient suboperators are captured but not independently replayed. '
 'Raw pointer shapes remain unresolved; Python wrapper tensor shapes are observed.', '',
 'The fixed geometries are test inputs, not claimed optimized structures or a statistically representative user workload distribution.']
(root/'REPORT.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
