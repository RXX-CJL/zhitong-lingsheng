# CARLA 信号配时规划 · 第二阶段纵向切片

> 日期：2026-11-26
> 入口：`scripts/plan_carla_signals.py`
> 核心逻辑：`api/traffic/benchmark_planner.py`
> 测试：`api/tests/test_benchmark_planner.py`

---

## 0. 这一版解决什么问题

第一阶段已经能产出 `perception.jsonl`（智瞳真实视觉检测 + 跟踪）和
`evaluation.json`（CARLA 真值独立评测），但两条链路是分开的：

```
感知：CARLA 摄像头 → 智瞳检测/跟踪 → perception.jsonl
评测：CARLA actor 真值 → ground_truth.jsonl → evaluation.json
```

本阶段只做一件事：**把 `perception.jsonl` 的跟踪结果接进现有
`FlowCounter`，再按显式进口/相位配置构造 `WebsterInputs`，输出可审计的
`signal_plan.json`**。

```
run.json + perception.jsonl                 （唯一允许的计划输入）
    └─► TrackObservation                     bbox 底边中点 = 接触点
         └─► FlowCounter                     复用现有去重/轨迹接力/计数线
              └─► MovementCount / CrossingEvent
                   └─► 每进口流量（vph）
                        └─► WebsterInputs → compute_webster
                             └─► signal_plan.json
```

**不做**：不控制 CARLA 信号灯，不实现多相位互斥/切换，不把
Webster 建议写回仿真器。这些是下一阶段。

---

## 1. 数据边界（硬规则）

| 文件 | 用途 | 是否参与计划 |
|---|---|---|
| `run.json` | run_id、params_digest、dt、状态 | 是 |
| `perception.jsonl` | 检测框 + 跟踪结果 | **是，唯一数据源** |
| `evaluation.json` | precision/recall/F1 质量上下文 | 只作报告，不参与计算 |
| `ground_truth.jsonl` | CARLA actor 位置/速度/数量 | **永不读取** |

实现上：

- 读取函数只构造 `run.json`、`perception.jsonl`、`evaluation.json` 三个路径；
  任何 `ground_truth.jsonl` 路径都会触发 `RuntimeError`。
- 测试 `test_ground_truth_file_is_never_opened` 用 `builtins.open` 监视器
  断言规划过程从未打开该文件；同时把 `ground_truth.jsonl` 写成非法 JSON，
  一旦误读就会立刻失败。
- `evaluation.json` 的 F1 只是独立质量参考，**不是**已校准的真实误差率，
  也不用于放大/缩小流量。

---

## 2. 运行方式

```bash
cd E:\output\1

# 1) 没有几何：输出 geometry_required + 可编辑模板，不画线
.venv\Scripts\python.exe scripts\plan_carla_signals.py ^
  --run-dir api\output\carla_experiments\<run>

# 2) 填好几何后生成计划
.venv\Scripts\python.exe scripts\plan_carla_signals.py ^
  --run-dir api\output\carla_experiments\<run> ^
  --geometry E:\path\to\geometry.json ^
  --scene-config E:\path\to\scene.json

# 3) 没有实测饱和流率时，必须显式确认默认参考值
.venv\Scripts\python.exe scripts\plan_carla_signals.py ^
  --run-dir <run> --geometry <geometry.json> ^
  --accept-default-saturation
```

输出默认写到 `<run-dir>/signal_plan.json`；几何缺失时另写
`<run-dir>/geometry.template.json`（已存在时不覆盖，除非 `--force-template`）。

退出码：

| 码 | 含义 |
|---|---|
| `0` | 计划已生成（`ok` / `degraded`；degraded 可能是短窗口试算） |
| `3` | `geometry_required` / `uncomputable`；`signal_plan.json` 仍会写出 |
| `2` | 参数或文件读取错误 |

---

## 3. 显式几何配置

规划器**不会**从画面自动画计数线，也不会假设车道。几何必须由人工提供：

```json
{
  "schema_version": "planner-geometry/1.0",
  "intersection_id": "Town03_J1",
  "frame_width": 1280,
  "frame_height": 720,
  "coordinate_space": "image",
  "calibration": {
    "method": "none",
    "homography_px_to_ground": null,
    "confidence": 0.0
  },
  "counting_lines": [
    {
      "line_id": "north_in",
      "approach_id": "north",
      "a": {"x": 0, "y": 300},
      "b": {"x": 1280, "y": 300},
      "allowed_direction": "pos_to_neg",
      "coordinate_space": "image"
    }
  ],
  "lanes": [
    {
      "lane_id": "north_through_1",
      "approach_id": "north",
      "movement": "through",
      "polygon": [{"x": 0, "y": 0}, {"x": 640, "y": 0},
                  {"x": 640, "y": 360}, {"x": 0, "y": 360}],
      "validated": true,
      "coordinate_space": "image"
    }
  ],
  "phases": [
    {
      "phase_id": "P_north_south",
      "approach_ids": ["north", "south"],
      "movements": ["through"],
      "lanes": 2,
      "saturation_flow_vphpl": 1800,
      "saturation_source": "现场实测/设计规范"
    }
  ],
  "saturation_flow_vphpl": 1800,
  "saturation_source": "现场实测/设计规范",
  "webster_parameters": {
    "startup_lost_s": 2.0,
    "yellow_s": 3.0,
    "all_red_s": 1.0,
    "cycle_min_s": 40.0,
    "cycle_max_s": 120.0,
    "min_green_s": 8.0,
    "max_green_s": 60.0
  }
}
```

要点：

1. **计数线必须有 `approach_id`**；方向由 `a -> b` 和 `allowed_direction` 决定。
2. 上面的 `calibration.method=none` 是明确的未标定示例；不要把单位矩阵当作真实相机标定。
   `coordinate_space=image` 时只保证计数；没有真实 `calibration` 也能计数，
   但所有米制指标降级。
3. `coordinate_space=ground` 时，点必须是米制坐标；可以额外提供
   `calibration.homography_px_to_ground`，把 bbox 底边中点从像素投到地面。
4. `ground_points` / `camera_height_m+camera_pitch_deg+fov_deg` 会复用现有
   `speed_calibration` 求解单应，不另造坐标系；求解失败会显式警告并按未标定处理。
5. `lanes` 为空或 `validated=false` 时，流量可以按进口统计，但**不能**构造
   `WebsterInputs`。
6. `phases` 为空时，规划器按“每个进口一个相位”试算，并标记
   `phase_source=derived_one_per_approach` + `degraded`；这不是完整路口方案。

---

## 4. `signal_plan.json` 字段

| 分区 | 关键字段 |
|---|---|
| 溯源 | `source_run_id`, `source_run_status`, `source_params_digest`, `geometry_config_sha256`, `source_files`, `ground_truth_usage` |
| 几何 | `intersection_id`, `geometry`（计数线/车道/标定） |
| 窗口 | `observation_window`：`start_s/end_s/duration_s/frames_used/min_required_s/trial` |
| 感知摘要 | `perception_summary`、`rejected_samples` |
| 流量 | `approaches[]`（count / flow_vph / lane_ids / validity）、`lane_flows[]`、`crossing_events[]` |
| 排队 | `queue`：`length_m=null`，状态 `degraded`，原因显式 |
| 饱和流率 | `saturation_flow.phases[phase] = {value, source, confirmed, traceable}` |
| 相位 | `phases[]`：设计流量、车道数、饱和流率、来源；`phase_source` |
| Webster | `plan.cycle_s`、每相位 `green_s/yellow_s/all_red_s`、`y_total`、`degree_of_saturation`、`warnings`、`applied_to_carla=false` |
| 约束 | `constraints`：启动损失/黄灯/全红/周期上下限/最小最大绿 |
| 质量上下文 | `perception_quality_context`（evaluation.json 摘要，仅参考） |
| 信号分组 | `signal_group_metadata`：工坊 `traffic_lights` 的 actor 分组/时长，`applied=false` |
| 其他 | `validity`、`warnings`、`limitations` |

不可计算时 `plan=null`，`validity.reason` 写明原因。

---

## 5. 状态语义

| status | 含义 | plan |
|---|---|---|
| `ok` | 几何完整、窗口足够、饱和流率可追溯、Webster 有解 | 有 |
| `degraded` | 仍能出方案，但有明确降级原因：未标定、短窗口试算、默认饱和流率假设、相位/车道推导 | 有 |
| `uncomputable` | 缺有效车道数、缺饱和流率、观测为空、Webster 过饱和/无解 | `null` |
| `geometry_required` | 没有几何配置或没有计数线 | `null` + 模板 |

**短窗口规则**：默认最低有效观测窗口 `300s`。窗口更短时：

- 仍输出 Webster 方案，但 `observation_window.trial=true`；
- 整体 `status=degraded`，`confidence<=0.3`；
- `warnings` 明确写“短时流量外推到小时仅作试算，不得视为可信优化”。

**饱和流率规则**：

- 必须来自相位配置、调用方参数或几何配置，并记录来源；
- 缺省时拒绝生成方案（`saturation_flow.status=missing`）；
- 只有 `--accept-default-saturation` 才允许用默认参考值 `1800 vphpl`，
  并标记 `source=assumed_default`、`confirmed=true`、`traceable=false`，
  同时写入警告。默认值不是本路口实测值。

---

## 6. 指标口径必须分开说

| 类别 | 当前状态 |
|---|---|
| 真实感知数据 | 需要 CARLA 在线跑第一阶段 benchmark；本机当前 CARLA 不在线，**本轮未产生新的真实 perception.jsonl** |
| 真值评估 | `evaluation.json` 的 precision/recall/F1；只作质量上下文，不参与计划 |
| 流量统计 | `FlowCounter` 从感知 JSONL 计数；离线测试用 Fake JSONL 验证链路 |
| Webster 建议 | 纯算法输出；测试证明输入映射/约束/拒绝路径，不代表真实路口优化效果 |
| CARLA 实际信号控制 | **未做**。本轮不写入信号灯、不做 A/B 仿真 |

**Webster 单元测试通过 ≠ 交通优化实验通过。** 本轮没有做任何信号控制实验。

---

## 7. 本机验证到哪一步

已验证（离线，无需 CARLA / YOLO / OpenCV）：

```bash
cd api && ..\.venv\Scripts\python.exe -m pytest tests/test_benchmark_planner.py -q
# 25 passed
```

覆盖：

- `tracked_vehicles` / `detections` → `TrackObservation`，bbox 底边中点接触点；
- `frame_id`、`simulation_time`、`track_id`、`class_name`、`confidence` 原样传入；
- 同一 track 抖动重复穿越只计一次；
- 无几何 / 无计数线 → `geometry_required` + 空模板；
- 图像空间计数线无标定仍计数，但 `flow_validity=degraded`；
- 显式单应把像素接触点投到地面，地面空间计数线可用；
- 短窗口 → `trial=true` + `degraded`；
- 两进口流量映射到两相位，`flow_vph` 与 `design_flow_vph` 可手算核对；
- 缺饱和流率 → `uncomputable`；显式确认后才出假设方案；
- 缺有效车道数 → `uncomputable`，但流量仍输出；
- `ground_truth.jsonl` 从未被打开；
- `evaluation.json` 仅作为质量上下文；
- 工坊信号分组元数据保存但 `applied=false`；
- CLI 的 help / geometry_required / 正常计划三条路径。

相关既有测试：

```bash
cd api && ..\.venv\Scripts\python.exe -m pytest ^
  tests/test_benchmark_planner.py tests/test_traffic_flow.py ^
  tests/test_traffic_webster.py tests/test_traffic_queue.py ^
  tests/test_traffic_contracts.py tests/test_traffic_geometry.py ^
  tests/test_traffic_adapter.py tests/test_carla_benchmark.py -q
# 131 passed

cd E:\output\1 && .venv\Scripts\python.exe -m pytest api/tests -q
# 198 passed
```

未验证：

- 真实 CARLA benchmark 输出上的端到端数值（当前 CARLA Server 不在线）；
- 相机标定/地面投影在真实场景中的误差；
- 多相位互斥、相位切换、黄灯/全红过渡的实际控制；
- 固定配时 vs Webster 的 CARLA A/B 效果。

---

## 8. 下一阶段

1. 在 CARLA 上跑同一场景、同一 seed 的第一阶段 benchmark，拿到真实
   `perception.jsonl` 与 `evaluation.json`。
2. 用现场标注填几何配置（计数线/车道/相位/饱和流率），确认观测窗口 ≥300s。
3. 生成 `signal_plan.json`，人工审查 `validity`、`warnings`、流量与相位映射。
4. 下一轮单独授权后，再实现 CARLA 信号灯写入、多相位互斥和固定配时 A/B 对照。
   控制效果必须用 CARLA 真值指标（延误/排队/通行量）评估，不能拿感知 F1 代替。
