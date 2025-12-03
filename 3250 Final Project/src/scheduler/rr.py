from src.simulator.env import Config


def quantum_seconds(config: Config) -> float:
    return float(config.time_slice_ms) / 1000.0


def priority_for_frame() -> int:
    return 0
