import argparse
from src.simulator.env import Config
from src.simulation.run import run_simulation


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--scheduler", choices=["rm", "edf", "rr", "tsr", "heft"], default="edf")
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--duration", type=float, default=10.0)
    p.add_argument("--deadline_ms", type=float, default=16.67)
    p.add_argument("--cpu", type=int, default=1)
    p.add_argument("--gop", type=int, default=60)
    p.add_argument("--time_slice_ms", type=float, default=5.0)
    p.add_argument("--gamma_shape", type=float, default=2.0)
    p.add_argument("--gamma_scale", type=float, default=1.0)
    p.add_argument("--ln_mean", type=float, default=1.0)
    p.add_argument("--ln_sigma", type=float, default=0.5)
    return p.parse_args()


def main():
    args = parse_args()
    cfg = Config(
        fps=args.fps,
        duration_seconds=float(args.duration),
        deadline_ms=float(args.deadline_ms),
        cpu_capacity=int(args.cpu),
        gop_size=int(args.gop),
        gamma_shape=float(args.gamma_shape),
        gamma_scale=float(args.gamma_scale),
        lognormal_mean=float(args.ln_mean),
        lognormal_sigma=float(args.ln_sigma),
        scheduler=args.scheduler,
        time_slice_ms=float(args.time_slice_ms),
    )
    df, stats = run_simulation(cfg, args.scheduler)
    print(stats)
    if df is not None:
        print(df.head())


if __name__ == "__main__":
    main()
