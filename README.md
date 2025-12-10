# Cloud-Gaming-Real-Time-Scheduling
# Cloud Gaming Real-Time Scheduling Simulator

An interactive simulator and visualization for real-time scheduling in cloud gaming. It models video frames (I/P/B) and evaluates multiple scheduling strategies (EDF, RM, RR, TSR, HEFT) under configurable workloads, rendering a Gantt timeline and CPU utilization chart, and computing key metrics such as deadline miss rate, average runtime, and jitter.

## Features
- Real-time, preemptive simulation built on SimPy
- Multiple schedulers: EDF, RM, RR, TSR, HEFT (single-resource approximation)
- Video workload modeling via GOP sequence and distributions:
  - I-frame sizes ~ Gamma(shape, scale)
  - P/B-frame sizes ~ Lognormal(mean, sigma)
- Visualization:
  - Plotly Gantt timeline (miss tasks outlined in red)
  - CPU utilization line chart
- Metrics: count, misses, miss_rate, avg_runtime, jitter_final

## Project Layout
- `src/visualization/app.py`: Streamlit frontend (sidebar controls, run button, charts)
- `src/simulation/run.py`: Simulation loop, scheduler dispatch, stats aggregation
- `src/traffic/generator.py`: Frame sequence generation and size-to-execution-time mapping
- `src/scheduler/edf.py`, `rm.py`, `rr.py`, `heft.py`: Scheduling policies
- `src/metrics/jitter.py`: Jitter estimation
- `src/trace/events.py`: Recorder producing an events DataFrame
- `src/simulator/env.py`: SimPy environment, preemptive CPU resource, core pool

## Requirements
Install Python 3.9+ and project dependencies:

```bash
pip install -r requirements.txt
```

This installs: simpy, numpy, pandas, plotly, streamlit.

## Quick Start (Frontend)
Run the Streamlit app from the project root:

```bash
streamlit run src/visualization/app.py --server.port 8501
```

Open in your browser:
- Local: `http://localhost:8501/`
- Network (LAN): shown in the terminal after launch

Sidebar parameters:
- `Scheduler`: `edf`, `rm`, `rr`, `tsr`, `heft`
- `FPS`: frames per second
- `Duration (s)`: simulation duration
- `Deadline (ms)`: per-frame relative deadline
- `CPU capacity`: number of cores (parallel tasks)
- `GOP size`: GOP length; I followed by alternating P/B
- `Gamma shape/scale (I)`: I-frame size distribution
- `Lognormal mean/sigma (P/B)`: P/B-frame size distribution
- `Time slice (ms)`: RR/TSR time quantum

Outputs:
- Summary (stats dict): `count`, `misses`, `miss_rate`, `avg_runtime`, `jitter_final`
- Gantt Timeline: tasks per CPU resource, miss outlined in red
- CPU Monitor: utilization (%) over time

## CLI Usage
Run a simulation from the command line and print stats:

```bash
python src/cli.py --scheduler edf --fps 60 --duration 10 --deadline_ms 16.67 --cpu 1 --gop 60 --time_slice_ms 5.0
```

Or:

```bash
python -m src.cli --scheduler edf --fps 60 --duration 10 --deadline_ms 16.67 --cpu 1 --gop 60 --time_slice_ms 5.0
```

## Running Tests
The project includes `unittest`-based tests:

```bash
python -m unittest discover -s tests -v
```

## Visualization Semantics
- Color encodes `TypeMiss = FrameType + Miss/OK`; view the legend for exact classes.
- Red outlines mark tasks that missed their deadline.
- Fragmented bars indicate preemption or RR/TSR time slicing.
- Multi-core usage appears as multiple rows labeled `CPU-<id>`.

## Troubleshooting
- Entire timeline appears red: many tasks missed deadlines. Increase `CPU capacity`, loosen `Deadline (ms)`, lower `FPS`, or choose `edf`.
- Port/IP: `8501` is a local server port; access via `http://localhost:8501/`. Avoid the typo `locahost`.

## Contributing
Issues and PRs are welcome. Potential improvements include richer workload models, more schedulers, and enhanced visualizations.

## Contact
- luocho@kean.edu
- 1308070@wku.edu.cn
- 1308054@wku.edu
