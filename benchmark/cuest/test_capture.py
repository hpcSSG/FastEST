import unittest
import sys
import types
from cuestbench.trace import Trace

class TraceTests(unittest.TestCase):
    def test_callable_binding_api_link(self):
        class Binding:
            def __call__(self, **kwargs): return 0
        module = types.ModuleType('cuest.bindings')
        module.cuestDFCoulombCompute = Binding()
        previous = sys.modules.get('cuest.bindings')
        sys.modules['cuest.bindings'] = module
        try:
            ns = {'ce':module}
            exec(compile('def cuest_compute_test(x):\n ce.cuestDFCoulombCompute(n=x)\n return x\n', '/tmp/cuest_wrapper.py', 'exec'), ns)
            t = Trace(); t.start(); ns['cuest_compute_test'](4); t.stop()
            self.assertEqual(len(t.api_records), 1)
            self.assertEqual(t.api_records[0]['wrapper_call_id'], t.records[0]['call_id'])
        finally:
            if previous is None: sys.modules.pop('cuest.bindings', None)
            else: sys.modules['cuest.bindings'] = previous
    def test_disabled_does_not_emit(self):
        t = Trace()
        t.stop()
        self.assertEqual(t.records, [])

    def test_capture_actual_wrapper(self):
        ns = {}
        exec(compile('def cuest_compute_test(x):\n return x\n', '/tmp/cuest_wrapper.py', 'exec'), ns)
        t = Trace(); t.start()
        ns['cuest_compute_test'](4)
        t.stop()
        self.assertEqual(t.records[0]['function'], 'cuest_compute_test')
        self.assertEqual(t.records[0]['outputs']['value'], 4)

if __name__ == '__main__': unittest.main()
