from dataclasses import dataclass
import simpy


@dataclass
class Config:
    fps: int = 60
    duration_seconds: float = 10.0
    gamma_shape: float = 2.0
    gamma_scale: float = 1.0
    lognormal_mean: float = 1.0
    lognormal_sigma: float = 0.5
    deadline_ms: float = 16.67
    cpu_capacity: int = 1
    gop_size: int = 60
    scheduler: str = "edf"
    time_slice_ms: float = 5.0


def create_env(config: Config) -> simpy.Environment:
    return simpy.rt.RealtimeEnvironment(factor=1.0, strict=True)


def create_cpu(env: simpy.Environment, config: Config) -> simpy.PreemptiveResource:
    return simpy.PreemptiveResource(env, capacity=config.cpu_capacity)


class CorePool:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.available = list(range(capacity))

    def acquire(self):
        if self.available:
            return self.available.pop(0)
        return None

    def release(self, core_id):
        if core_id is None:
            return
        if core_id not in self.available:
            self.available.append(core_id)
