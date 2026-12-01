"""Dependency-free configuration loader; no GPU imports."""
import json
import math
from pathlib import Path
from .contract import OPERATIONS

def load_suite(path):
    path = Path(path).resolve()
    suite = json.loads(path.read_text())
    if 'case' in suite:
        suite = dict(schema_version=1,
            measurement=str(Path(__file__).resolve().parent.parent/'configs/measurement/default.json'),
            backends=['gpu4pyscf','cuest'], trace_cuest=True,
            workloads=[str(path)], optimizations=[])
    if suite['schema_version'] != 1: raise ValueError('Unsupported schema version')
    suite['measurement'] = json.loads((path.parent/suite['measurement']).read_text())
    m = suite['measurement']
    if type(m['repeat']) is not int or type(m['warmup']) is not int:
        raise ValueError('repeat/warmup must be integers')
    if m['repeat'] < 1 or m['warmup'] < 0 or not math.isfinite(m['timeout_seconds']) or m['timeout_seconds'] <= 0:
        raise ValueError('Invalid measurement counts/timeout')
    if any(not math.isfinite(m[k]) or m[k] < 0 for k in ('atol','rtol')):
        raise ValueError('Tolerances must be finite and nonnegative')
    if set(suite['backends']) != {'gpu4pyscf','cuest'} or len(suite['backends']) != 2:
        raise ValueError('Two distinct reference backends required')
    cases = []
    for name in suite['workloads']:
        c = json.loads((path.parent/name).read_text())
        if not c['id'] or any(ch not in 'abcdefghijklmnopqrstuvwxyz0123456789_-' for ch in c['id']):
            raise ValueError('Unsafe workload ID')
        if c['method'] not in ('hf','pbe0'): raise ValueError('Unknown method')
        if not c['operators'] or not set(c['operators']) <= set(OPERATIONS):
            raise ValueError('Unsupported operators')
        if 'xc' in c['operators'] and c['method']=='hf': raise ValueError('HF has no XC')
        if 'pcm' in c['operators'] and not c['pcm']: raise ValueError('PCM not configured')
        cases.append(c)
    if len({c['id'] for c in cases}) != len(cases): raise ValueError('Duplicate workload IDs')
    suite['workloads'] = cases
    labels = {'environment'}
    def reserve(label):
        if not label or any(ch not in 'abcdefghijklmnopqrstuvwxyz0123456789_-' for ch in label):
            raise ValueError('Unsafe output label')
        if label in labels: raise ValueError('Duplicate output label: '+label)
        labels.add(label)
    for c in cases:
        for suffix in suite['backends'] + (['trace'] if suite['trace_cuest'] else []) + c['operators']:
            reserve(c['id']+'-'+suffix)
    for c in suite['optimizations']: reserve(c['id'])
    return suite
