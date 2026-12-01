import unittest
import json
import tempfile
from pathlib import Path
from cuestbench.config import load_suite

ROOT = Path(__file__).resolve().parent

class ConfigTests(unittest.TestCase):
    def invalid_suite(self, change, measurement=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workload = json.loads((ROOT/'configs/workloads/water-hf-svp.json').read_text())
            (root/'case.json').write_text(json.dumps(workload))
            m = dict(repeat=10,warmup=3,atol=1e-7,rtol=1e-6,timeout_seconds=1800)
            if measurement: m.update(measurement)
            (root/'measurement.json').write_text(json.dumps(m))
            suite = dict(schema_version=1,measurement='measurement.json',backends=['gpu4pyscf','cuest'],
                         trace_cuest=True,workloads=['case.json'],optimizations=[])
            suite.update(change)
            (root/'suite.json').write_text(json.dumps(suite))
            with self.assertRaises(ValueError): load_suite(root/'suite.json')

    def test_reject_fractional_repeat_and_nonfinite_tolerance(self):
        self.invalid_suite({},dict(repeat=1.5))
        self.invalid_suite({},dict(atol=float('nan')))

    def test_reject_optimization_label_collision(self):
        self.invalid_suite(dict(optimizations=[dict(id='water-hf-def2-svp-gpu4pyscf')]))
        self.invalid_suite(dict(optimizations=[dict(id='../outside')]))
    def test_extended_matches_verified_matrix(self):
        suite = load_suite(ROOT/'configs/suites/extended.json')
        self.assertEqual(len(suite['workloads']),12)
        self.assertEqual(sum(len(c['operators']) for c in suite['workloads']),80)
        self.assertEqual(len({c['id'] for c in suite['workloads']}),12)
        self.assertEqual(suite['measurement']['repeat'],10)

    def test_smoke_is_subset(self):
        small = load_suite(ROOT/'configs/suites/smoke.json')
        full = load_suite(ROOT/'configs/suites/extended.json')
        self.assertEqual(len(small['workloads']),3)
        self.assertTrue({c['id'] for c in small['workloads']} <= {c['id'] for c in full['workloads']})

if __name__ == '__main__': unittest.main()
