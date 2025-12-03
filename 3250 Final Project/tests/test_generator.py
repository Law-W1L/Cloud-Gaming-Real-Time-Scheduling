import unittest
import numpy as np
from src.simulator.env import Config
from src.traffic.generator import generate_frames, FrameType


class TestGenerator(unittest.TestCase):
    def test_generate_frames_basic(self):
        np.random.seed(42)
        cfg = Config(fps=30, duration_seconds=2.0, gop_size=30, deadline_ms=16.67)
        frames = generate_frames(None, cfg)
        self.assertEqual(len(frames), int(cfg.fps * cfg.duration_seconds))
        self.assertTrue(any(f.ftype == FrameType.I for f in frames))
        deadline_s = cfg.deadline_ms / 1000.0
        for f in frames[:10]:
            self.assertGreater(f.exec_time, 0.0)
            self.assertLessEqual(f.exec_time, deadline_s * 0.9)
            self.assertLess(abs((f.deadline - f.arrival) - deadline_s), 1e-9)