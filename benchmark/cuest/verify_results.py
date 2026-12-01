"""Fail closed on missing/failed tasks, application errors or broken trace links."""
import argparse
import json
from pathlib import Path

p = argparse.ArgumentParser(); p.add_argument('root'); a = p.parse_args()
root = Path(a.root)
jobs = json.loads((root/'suite.json').read_text())
failures = [j['label'] for j in jobs if j['returncode'] != 0]
replays = []
for path in root.glob('*.json'):
    data = json.loads(path.read_text())
    if isinstance(data,dict) and 'operator' in data:
        replays.append(data)
        if not data['results'].get('validation',{}).get('passed'): failures.append(path.name)
apps = json.loads((root/'application_validation.json').read_text())
failures += [a['case'] for a in apps if not a['passed']]
api_names, functions = set(), set()
api_count = 0
for path in root.glob('*-trace/trace.json'):
    records = json.loads(path.read_text())
    calls = json.loads((path.parent/'api_calls.json').read_text())
    ids = {r['call_id'] for r in records}
    functions.update(r['function'] for r in records)
    if not calls: failures.append(str(path.parent)+': no actual API calls')
    for call in calls:
        api_names.add(call['api']); api_count += 1
        cid = call['wrapper_call_id']
        if cid is not None and cid not in ids: failures.append(str(path)+': missing call ID')
specs = [json.loads(p.read_text()) for p in root.glob('*-gpu4pyscf/spec.json')]
summary = dict(passed=not failures, jobs=len(jobs), replay_comparisons=len(replays),
    application_comparisons=len(apps), actual_api_calls=api_count,
    unique_apis=sorted(api_names), wrapper_functions=sorted(functions), failures=failures,
    loads=[{k:s[k] for k in ('case','basis','method','pcm','natm','nao','naux')} for s in specs])
(root/'verification.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
if failures: raise SystemExit(1)
