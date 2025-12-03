from typing import Union
from src.traffic.generator import Frame, FrameType
from src.simulator.env import Config


def period_seconds(ftype: FrameType, config: Config) -> float:
    frame_period = 1.0 / float(config.fps)
    if ftype == FrameType.I:
        return frame_period * float(config.gop_size)
    return frame_period


def priority_for_frame(frame: Frame, config: Config) -> Union[int, float]:
    p = period_seconds(frame.ftype, config)
    return p