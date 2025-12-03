# Cloud Gaming Real-Time Scheduling

## 环境准备
- 创建并启用虚拟环境
```
python3 -m venv .venv
source .venv/bin/activate
```
- 安装依赖
```
pip install -r requirements.txt
```

## 命令行仿真
- 运行 EDF 或 RM 调度，打印统计与前几条事件
```
python -m src.cli --scheduler edf --duration 5 --fps 60
python -m src.cli --scheduler rm  --duration 5 --fps 60
```
- 常用参数
```
--fps 60
--duration 10
--deadline_ms 16.67
--cpu 1
--gop 60
--gamma_shape 2.0 --gamma_scale 1.0
--ln_mean 1.0 --ln_sigma 0.5
```

## 前端可视化（Streamlit + Plotly）
- 启动
```
streamlit run src/visualization/app.py --server.port 8501
```
- 浏览器访问：`http://localhost:8501/`
- 侧边栏调参后点击 `Run Simulation`，页面展示：
  - Summary：统计指标
  - Gantt Timeline：按帧类型着色的时间线
  - CPU Monitor：并发与利用率折线

## 运行测试
- 使用内置 `unittest`
```
python -m unittest -v
```
- 预期：通过 `tests/test_jitter.py`、`tests/test_generator.py`、`tests/test_simulation.py`

## 打包说明
- 可选安装打包工具
```
pip install build
```
- 生成分发包
```
python -m build
```
- 产物位于 `dist/`，可通过 `pip install dist/*.whl` 安装

## 目录结构
```
src/
  simulator/env.py
  traffic/generator.py
  scheduler/rm.py
  scheduler/edf.py
  metrics/jitter.py
  trace/events.py
  simulation/run.py
  visualization/app.py
  cli.py
tests/
  test_jitter.py
  test_generator.py
  test_simulation.py
requirements.txt
README.md
```

## DEBUG
- `ModuleNotFoundError: src`：使用 `streamlit run` 启动时已在 `app.py` 中自动修复；如果通过其他方式运行，请确保项目根目录在 `PYTHONPATH` 或从项目根运行。
- 甘特图无显示：将 Duration/FPS 调高，或增大分布参数；点击 `Run Simulation` 后等待刷新。

