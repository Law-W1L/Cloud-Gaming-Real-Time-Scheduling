import numpy as np
from dataclasses import dataclass
from enum import Enum
from typing import List, Tuple


class FrameType(str, Enum):
    I = "I"
    P = "P"
    B = "B"


@dataclass
class Frame:
    id: int
    ftype: FrameType
    arrival: float
    deadline: float
    exec_time: float


def gop_sequence(gop_size: int) -> List[FrameType]:
    seq: List[FrameType] = []
    if gop_size <= 0:
        return seq
    seq.append(FrameType.I)
    for i in range(1, gop_size):
        if i % 2 == 0:
            seq.append(FrameType.P)
        else:
            seq.append(FrameType.B)
    return seq


def sample_size(ftype: FrameType, gamma_shape: float, gamma_scale: float, ln_mean: float, ln_sigma: float) -> float:
    if ftype == FrameType.I:
        return float(np.random.gamma(gamma_shape, gamma_scale))
    return float(np.random.lognormal(ln_mean, ln_sigma))


def size_to_exec_time(ftype: FrameType, size: float, deadline_s: float) -> float:
    base = 0.003
    if ftype == FrameType.I:
        base = 0.006
    k = 0.001
    t = base + k * size
    if t > deadline_s * 0.9:
        t = deadline_s * 0.9
    if t < 0.001:
        t = 0.001
    return t


def generate_frames(env, config) -> List[Frame]:
    frames: List[Frame] = []
    interval = 1.0 / float(config.fps)
    deadline_s = config.deadline_ms / 1000.0
    gop = gop_sequence(config.gop_size)
    total = int(config.duration_seconds * config.fps)
    for idx in range(total):
        ftype = gop[idx % len(gop)] if gop else FrameType.P
        arrival = float(idx) * interval
        size = sample_size(ftype, config.gamma_shape, config.gamma_scale, config.lognormal_mean, config.lognormal_sigma)
        exec_time = size_to_exec_time(ftype, size, deadline_s)
        deadline = arrival + deadline_s
        frames.append(Frame(id=idx, ftype=ftype, arrival=arrival, deadline=deadline, exec_time=exec_time))
    return frames