import os
import sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import pandas as pd
import streamlit as st
import plotly.express as px
from src.simulator.env import Config
from src.simulation.run import run_simulation


def main():
    st.set_page_config(page_title="Cloud Gaming Scheduler", layout="wide")
    st.title("Cloud Gaming Real-Time Scheduling")
    with st.sidebar:
        scheduler = st.selectbox("Scheduler", ["edf", "rm", "rr", "tsr", "heft"], index=0)
        fps = st.slider("FPS", 30, 120, 60)
        duration = st.slider("Duration (s)", 5, 60, 10)
        deadline = st.slider("Deadline (ms)", 5.0, 33.3, 16.67)
        cpu_capacity = st.slider("CPU capacity", 1, 4, 1)
        gop_size = st.slider("GOP size", 10, 120, 60)
        gamma_shape = st.slider("Gamma shape (I)", 0.5, 10.0, 2.0)
        gamma_scale = st.slider("Gamma scale (I)", 0.1, 10.0, 1.0)
        ln_mean = st.slider("Lognormal mean (P/B)", 0.1, 5.0, 1.0)
        ln_sigma = st.slider("Lognormal sigma (P/B)", 0.1, 2.0, 0.5)
        time_slice_ms = st.slider("Time slice (ms)", 1.0, 20.0, 5.0)
        run_btn = st.button("Run Simulation")

    if run_btn:
        cfg = Config(
            fps=fps,
            duration_seconds=float(duration),
            gamma_shape=float(gamma_shape),
            gamma_scale=float(gamma_scale),
            lognormal_mean=float(ln_mean),
            lognormal_sigma=float(ln_sigma),
            deadline_ms=float(deadline),
            cpu_capacity=int(cpu_capacity),
            gop_size=int(gop_size),
            scheduler=scheduler,
            time_slice_ms=float(time_slice_ms),
        )
        df, stats = run_simulation(cfg, scheduler)
        st.subheader("Summary")
        st.write(stats)
        if df is not None and not df.empty:
            df = df.sort_values("Start")
            df_dt = df.copy()
            df_dt["StartDT"] = pd.to_datetime(df_dt["Start"], unit="s", origin="unix")
            df_dt["FinishDT"] = pd.to_datetime(df_dt["Finish"], unit="s", origin="unix")
            df_dt["TypeMiss"] = df_dt.apply(lambda r: f"{r['Type']}_{'Miss' if r['Miss'] else 'OK'}", axis=1)
            fig = px.timeline(df_dt, x_start="StartDT", x_end="FinishDT", y="Resource", color="TypeMiss")
            fig.update_yaxes(autorange="reversed")
            for tr in fig.data:
                if isinstance(tr.name, str) and tr.name.endswith("_Miss"):
                    tr.update(marker=dict(line=dict(color="red", width=2)))
            st.subheader("Gantt Timeline")
            st.plotly_chart(fig, use_container_width=True)

            events = []
            for _, r in df.iterrows():
                events.append((float(r["Start"]), 1))
                events.append((float(r["Finish"]), -1))
            events.sort(key=lambda x: x[0])
            t_series = []
            conc_series = []
            curr = 0
            for t, d in events:
                curr += d
                t_series.append(t)
                conc_series.append(curr)
            util = [min(c, cpu_capacity) / float(cpu_capacity) * 100.0 for c in conc_series]
            mon_df = pd.DataFrame({"Time": t_series, "Concurrent": conc_series, "Utilization": util})
            fig2 = px.line(mon_df, x="Time", y="Utilization", title="CPU Utilization (%)")
            st.subheader("CPU Monitor")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No events captured.")


if __name__ == "__main__":
    main()
