import unittest
import numpy as np
from src.simulator.env import Config
from src.simulation.run import run_simulation


class TestSimulation(unittest.TestCase):
    def test_run_simulation_edf(self):
        np.random.seed(123)
        cfg = Config(fps=30, duration_seconds=2.0, cpu_capacity=1, gop_size=30, deadline_ms=16.67)
        df, stats = run_simulation(cfg, "edf")
        self.assertIn("count", stats)
        self.assertGreater(stats["count"], 0)
        self.assertIn("miss_rate", stats)
        self.assertGreaterEqual(stats["miss_rate"], 0.0)
        self.assertLessEqual(stats["miss_rate"], 1.0)
        self.assertIn("avg_runtime", stats)
        self.assertGreater(stats["avg_runtime"], 0.0)
        self.assertIn("jitter_final", stats)
        self.assertFalse(df.empty)
        for col in ["Task", "Start", "Finish", "Type", "Miss"]:
            self.assertIn(col, df.columns)

    def test_run_simulation_rm(self):
        np.random.seed(123)
        cfg = Config(fps=30, duration_seconds=2.0, cpu_capacity=1, gop_size=30, deadline_ms=16.67)
        df, stats = run_simulation(cfg, "rm")
        self.assertIn("count", stats)
        self.assertGreater(stats["count"], 0)
        self.assertIn("miss_rate", stats)
        self.assertGreaterEqual(stats["miss_rate"], 0.0)
        self.assertLessEqual(stats["miss_rate"], 1.0)
        self.assertFalse(df.empty)