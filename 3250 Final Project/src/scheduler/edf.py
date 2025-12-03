from typing import Union
from src.traffic.generator import Frame


def priority_for_frame(frame: Frame, now: float) -> Union[int, float]:
    return frame.deadline