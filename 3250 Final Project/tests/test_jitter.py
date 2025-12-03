import math
import unittest
from src.metrics.jitter import JitterCalculator


class TestJitter(unittest.TestCase):
    def test_jitter_updates(self):
        j = JitterCalculator()
        v0 = j.update(0.0, 0.0)
        self.assertEqual(v0, 0.0)
        v1 = j.update(0.01, 0.02)
        expected1 = abs((0.02 - 0.0) - (0.01 - 0.0)) / 16.0
        self.assertTrue(math.isclose(v1, expected1, rel_tol=1e-9, abs_tol=1e-9))
        v2 = j.update(0.03, 0.05)
        d2 = (0.05 - 0.02) - (0.03 - 0.01)
        expected2 = expected1 + (abs(d2) - expected1) / 16.0
        self.assertTrue(math.isclose(v2, expected2, rel_tol=1e-9, abs_tol=1e-9))