from dataclasses import dataclass
from typing import List, Dict, Any
import pandas as pd


@dataclass
class TaskEvent:
    task_id: int
    start: float
    finish: float
    resource: str
    ftype: str
    deadline_missed: bool


class Recorder:
    def __init__(self):
        self.events: List[TaskEvent] = []
        self.preempts: List[Dict[str, Any]] = []

    def on_start(self, task_id: int, t: float, resource: str, ftype: str):
        pass

    def on_finish(self, task_id: int, start: float, finish: float, resource: str, ftype: str, missed: bool):
        self.events.append(TaskEvent(task_id=task_id, start=start, finish=finish, resource=resource, ftype=ftype, deadline_missed=missed))

    def on_preempt(self, task_id: int, t: float):
        self.preempts.append({"task_id": task_id, "time": t})

    def to_dataframe(self) -> pd.DataFrame:
        data = [{"Task": e.task_id, "Start": e.start, "Finish": e.finish, "Resource": e.resource, "Type": e.ftype, "Miss": e.deadline_missed} for e in self.events]
        return pd.DataFrame(data)