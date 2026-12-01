import unittest
from cuestbench.contract import tensor_info, compare, validate_operation, compare_application

class FakeTensor:
    shape = (2, 3)
    strides = (24, 8)
    dtype = 'float64'
    nbytes = 48

class ContractTests(unittest.TestCase):
    def test_missing_gradient_and_failed_application(self):
        x = dict(status='ok', energy=1, gradient=[[0,0,0]])
        self.assertFalse(compare_application(x, dict(status='ok', energy=1))['passed'])
        self.assertFalse(compare_application(x, dict(status='error'))['passed'])
        self.assertTrue(compare_application(x,x)['passed'])
    def test_tensor_shape(self):
        self.assertEqual(tensor_info(FakeTensor())['shape'], [2, 3])
        self.assertEqual(tensor_info(123), {'kind': 'scalar', 'value': 123})
        self.assertEqual(tensor_info({'density':FakeTensor()})['density']['shape'], [2,3])

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            validate_operation('fake')

    def test_nonfinite_rejected(self):
        self.assertFalse(compare([float('nan')], [1.0])['passed'])
        self.assertIsNone(compare([float('nan')], [1.0])['max_abs'])
        self.assertTrue(compare([1.0], [1.0 + 1e-10])['passed'])

if __name__ == '__main__':
    unittest.main()
