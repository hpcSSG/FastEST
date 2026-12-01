import unittest
from cuestbench.contract import compare_outputs

class ReplayTests(unittest.TestCase):
    def test_equal_values_different_shape_fail(self):
        self.assertFalse(compare_outputs({'shape':[2,2]}, {'shape':[4]},
                                         [1,2,3,4], [1,2,3,4])['passed'])
    def test_same_inputs_numeric_error(self):
        self.assertFalse(compare_outputs({'shape':[1]}, {'shape':[1]}, [0], [1])['passed'])

if __name__ == '__main__': unittest.main()
