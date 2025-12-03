import unittest
import numpy as np
from src.simulator.env import Config
from src.simulation.run import run_simulation


class TestRRHEFT(unittest.TestCase):
    def test_rr_scheduler(self):
        np.random.seed(7)
        cfg = Config(fps=30, duration_seconds=2.0, cpu_capacity=1, gop_size=30, deadline_ms=16.67, time_slice_ms=5.0)
        df, stats = run_simulation(cfg, "rr")
        self.assertIn("count", stats)
        self.assertGreater(stats["count"], 0)
        self.assertFalse(df.empty)

    def test_heft_scheduler(self):
        np.random.seed(7)
        cfg = Config(fps=30, duration_seconds=2.0, cpu_capacity=1, gop_size=30, deadline_ms=16.67)
        df, stats = run_simulation(cfg, "heft")
        self.assertIn("count", stats)
        self.assertGreater(stats["count"], 0)
        self.assertFalse(df.empty)
