# Project 4 Cloud Gaming — Analysis

## 架构总览
- 数据流：负载生成 → 调度（RM/EDF，可抢占） → 事件记录 → 指标计算（延迟/抖动） → 前端可视化（甘特+CPU监控）
- 关键技术：`SimPy rt.RealtimeEnvironment`（与真实时间同步）、`PreemptiveResource`（基于优先级的抢占）、`Plotly timeline` 与 `Streamlit` 实时刷新

## 模块作用与关系
- `src/simulator/env.py`
  - `Config`：集中配置（FPS、GOP、分布参数、deadline、CPU核数等）
  - `create_env`：创建 `RealtimeEnvironment`
  - `create_cpu`：创建 `PreemptiveResource`（容量=CPU核数）
- `src/traffic/generator.py`
  - `FrameType`/`Frame`：帧类型与帧结构（到达、截止、执行时间）
  - `gop_sequence`：生成 GOP 序列（I/P/B）
  - `sample_size`：按 I 用 `Gamma`，P/B 用 `Lognormal` 抽样尺寸
  - `size_to_exec_time`：将尺寸映射为执行时间（限制不超过 0.9×deadline）
  - `generate_frames`：按 FPS 与时长生成帧流（计算到达、截止与执行时间）
- `src/scheduler/rm.py`
  - `priority_for_frame`：静态优先级，周期越短优先级越高（用于资源请求）
- `src/scheduler/edf.py`
  - `priority_for_frame`：动态优先级，取绝对截止时间（越早优先级越高）
- `src/scheduler/rr.py`
  - `quantum_seconds`：时间片长度（毫秒→秒）
  - `priority_for_frame`：统一优先级，结合时间片在执行阶段切分任务（轮转）
- `src/scheduler/heft.py`
  - `priority_for_frame`：以剩余执行时间作为优先级近似 HEFT 的“最早完成”思想（单资源近似为短剩余优先）
- `src/metrics/jitter.py`
  - `JitterCalculator.update`：按 RFC 3550 迭代计算抖动（平滑系数 1/16）
- `src/trace/events.py`
  - `Recorder`：记录任务完成事件与抢占事件，输出 `DataFrame`（用于可视化）
- `src/simulation/run.py`
  - `execute_frame`：每帧请求 CPU，按调度器给定 `priority` 执行；处理中途抢占；完成时记录事件与抖动
    - RR/TSR：在执行阶段按 `time_slice_ms` 切割为多次片段执行，形成轮转公平
    - HEFT：以 `remaining` 为优先级，倾向短作业先执行，近似最早完成策略
  - `run_simulation`：装配环境、生成帧、启动所有任务，运行到指定时长；返回事件表与统计
- `src/visualization/app.py`
  - 侧边栏参数配置与 `Run Simulation` 按钮
  - 甘特图：按 `Task` 分行，颜色区分 I/P/B；CPU 监控：并发→利用率折线
  - 路径修复：启动时将项目根加入 `sys.path`
- `src/cli.py`
  - 命令行入口：选择调度器与参数，打印统计与事件示例
- `tests/`
  - `test_jitter.py`：抖动迭代的数值校验
  - `test_generator.py`：帧生成数量、截止与执行时间约束
  - `test_simulation.py`：EDF/RM 仿真基本正确性与事件列完整性

## 事件数据格式（用于甘特）
- 列含义：
  - `Task`：任务（帧）ID
  - `Start` / `Finish`：开始与结束时间（秒，基于仿真时钟）
  - `Resource`：资源名称（当前为 `CPU`）
  - `Type`：帧类型（I/P/B）
  - `Miss`：是否截止违约（`Finish > Deadline`）
- 可视化时转换为日期列：`StartDT` / `FinishDT`（提升时间轴渲染稳定性）

## 指标说明
- 延迟（Latency）：`Finish - Arrival`，在当前实现中展示为运行区间长度（可扩展为端到端）
- 抖动（Jitter，RFC 3550）：按 `J(i) = J(i-1) + (|D(i-1,i)| - J(i-1))/16` 迭代更新，`D(i-1,i) = (R_i - R_{i-1}) - (S_i - S_{i-1})`
- 截止违约率（Miss Rate）：违约数量 / 总完成数量
- 平均运行时长（avg_runtime）：任务运行区间平均值

## 前端参数作用（侧边栏）
- `Scheduler`（edf / rm / rr / tsr / heft）：选择调度策略
  - `edf`：截止越早优先级越高
  - `rm`：周期越短优先级越高
  - `rr/tsr`：时间片轮转；由 `Time slice (ms)` 控制片段长度
  - `heft`：以剩余时间为优先级近似最早完成（单资源近似）
- `FPS`：每秒帧数；越高任务越密集，CPU负载越大
- `Duration (s)`：仿真持续时间；越长，事件与统计更充分
- `Deadline (ms)`：每帧相对截止时间；越短更容易违约；用于 EDF 的绝对截止计算
- `CPU capacity`：CPU 并发资源容量（核数）；越大允许同时运行的任务越多，违约概率下降
- `Time slice (ms)`：RR/TSR 的片段长度；片段越短，切换更频繁，公平性更强但上下文切换成本更高（仿真中以片段划分表示）
- `GOP size`：图像组大小；决定 I 帧出现频率（I 帧更重，更易触发抢占）
- `Gamma shape (I)` / `Gamma scale (I)`：I 帧尺寸分布参数；增大提升 I 帧执行时间
- `Lognormal mean (P/B)` / `Lognormal sigma (P/B)`：P/B 帧尺寸分布参数；增大提升平均或波动幅度

## 典型运行流程
1. 选择参数并点击 `Run Simulation`
2. 仿真生成帧并按调度策略竞争 CPU 资源；发生抢占时记录事件
3. 完成后展示 Summary（统计）与两张图（甘特、CPU 监控）

## 调优建议
- 观察甘特：I 帧（蓝）若显著更长，说明配置使 I 帧工作量偏大；可调低 `Gamma scale/shape`
- 观察 CPU 利用率：长期逼近 100% 时，增加 `CPU capacity` 或降低 FPS/分布均值
- 违约率偏高：增大 `Deadline(ms)` 或减少帧执行时间（分布参数）

## 常见问题
- 甘特图只有一整块：将 `y` 设置为 `Task` 分行（已在前端实现）；增大时长或分布参数让条形更可见
- `ModuleNotFoundError: src`：确保从项目根启动；`app.py` 已自动加入根路径到 `sys.path`
- 旧版 Mermaid 不支持 `mindmap`：使用 Flowchart 版或升级 Mermaid（与本项目无直接关系）

## 参考入口与路径
- 仿真入口：`python -m src.cli --scheduler edf --duration 5 --fps 60`
- 前端启动：`streamlit run src/visualization/app.py`
- 关键代码参考：
  - 可视化时间转换与绘图：`src/visualization/app.py:46-53`
  - 抢占异常保护与记录：`src/simulation/run.py:19-24`
  - 抖动计算：`src/metrics/jitter.py:1-17`

---
本分析文件用于课程项目报告与答辩说明，便于快速理解代码结构、参数含义与调优方向。
