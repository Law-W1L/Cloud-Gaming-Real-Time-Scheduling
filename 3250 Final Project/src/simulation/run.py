import simpy
from typing import Tuple, Dict, Any
from src.simulator.env import Config, create_env, create_cpu, CorePool
from src.traffic.generator import generate_frames, Frame
from src.scheduler import rm as rm_mod
from src.scheduler import edf as edf_mod
from src.metrics.jitter import JitterCalculator
from src.scheduler.rr import quantum_seconds as rr_quantum, priority_for_frame as rr_prio
from src.scheduler.heft import priority_for_frame as heft_prio
from src.trace.events import Recorder


def execute_frame(env: simpy.Environment, cpu: simpy.PreemptiveResource, frame: Frame, config: Config, recorder: Recorder, jitter: JitterCalculator, scheduler_name: str, cores: CorePool):
    remaining = frame.exec_time
    while remaining > 0:
        if scheduler_name == "rm":
            prio = rm_mod.priority_for_frame(frame, config)
        elif scheduler_name == "edf":
            prio = edf_mod.priority_for_frame(frame, env.now)
        elif scheduler_name in ("rr", "tsr"):
            prio = rr_prio()
        elif scheduler_name == "heft":
            prio = heft_prio(remaining)
        else:
            prio = edf_mod.priority_for_frame(frame, env.now)
        with cpu.request(priority=prio, preempt=True) as req:
            try:
                yield req
            except simpy.Interrupt:
                recorder.on_preempt(frame.id, env.now)
                continue
            core_id = cores.acquire()
            resource_name = f"CPU-{core_id}" if core_id is not None else "CPU"
            start = env.now
            try:
                if scheduler_name in ("rr", "tsr"):
                    q = rr_quantum(config)
                    run_time = remaining if remaining < q else q
                    yield env.timeout(run_time)
                    finish = env.now
                    remaining -= run_time
                    if remaining <= 0:
                        missed = finish > frame.deadline
                        jitter.update(frame.arrival, finish)
                        recorder.on_finish(frame.id, start, finish, resource_name, frame.ftype.value, missed)
                        remaining = 0.0
                    cores.release(core_id)
                    continue
                yield env.timeout(remaining)
                finish = env.now
                missed = finish > frame.deadline
                jitter.update(frame.arrival, finish)
                recorder.on_finish(frame.id, start, finish, resource_name, frame.ftype.value, missed)
                remaining = 0.0
            except simpy.Interrupt:
                consumed = env.now - start
                if consumed < 0:
                    consumed = 0.0
                remaining -= consumed
                recorder.on_preempt(frame.id, env.now)
            finally:
                cores.release(core_id)


def run_simulation(config: Config, scheduler_name: str) -> Tuple[Any, Dict[str, Any]]:
    env = create_env(config)
    cpu = create_cpu(env, config)
    cores = CorePool(config.cpu_capacity)
    recorder = Recorder()
    jitter = JitterCalculator()
    frames = generate_frames(env, config)
    for f in frames:
        env.process(execute_frame(env, cpu, f, config, recorder, jitter, scheduler_name, cores))
    env.run(until=config.duration_seconds)
    df = recorder.to_dataframe()
    stats = {}
    if not df.empty:
        stats["count"] = int(len(df))
        stats["misses"] = int(df["Miss"].sum())
        stats["miss_rate"] = float(df["Miss"].sum()) / float(len(df))
        df["Duration"] = df["Finish"] - df["Start"]
        stats["avg_runtime"] = float(df["Duration"].mean())
    stats["jitter_final"] = float(jitter.jitter)
    return df, stats
