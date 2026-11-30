# CARLA 感知评测 · 第一阶段纵向切片

> 日期：2026-11-26
> 入口：`scripts/run_carla_benchmark.py`
> 核心逻辑：`api/carla_benchmark.py`
> 测试：`api/tests/test_carla_benchmark.py`

---

## 0. 这一版解决什么问题

旧 `scripts/run_carla_demo.py` 的“闯红灯”结果由
`detect_red_light_violations(lights, actors)` 直接读 CARLA actor 的位置/速度/灯态判定，
**不是智瞳视觉检测的结果**。把它当感知演示，等于拿仿真真值冒充视觉能力。

本切片把两件事彻底分开：

```
CARLA 摄像头 BGR 帧
   └─► image_recognizer.multi_model_detect  （生产检测入口）
        └─► TRAFFIC_CLASS_WHITELIST 过滤
             └─► VehicleTracker(ByteTrack)    （生产跟踪入口）
                  └─► perception.jsonl        只含检测框/跟踪结果

CARLA world actors（位置/速度/灯态）
   └─► ground_truth.jsonl                  只用于评测，不回流检测
        └─► evaluation.json               投影匹配 + TP/FP/FN
```

**硬边界**：

1. 检测阶段不读取 CARLA actor 状态、速度或灯态。
2. 真值与感知分开落盘；`perception.jsonl` 里没有 `actors` 字段，
   `ground_truth.jsonl` 里没有 `detections` 字段（有测试锁定）。
3. 没有相机几何 / 没有 tick 对齐 / 没有同帧真值时，评测返回
   `uncomputable` 或 `no_data`，指标为 `null`，不编数。
4. 不改旧演示脚本、不动 `realtime_detector.process_frame` 的 CARLA 分支，
   避免影响现有后端。

---

## 1. 怎么跑

```bash
cd E:\output\1

# 只验证 CARLA 是否在线，不加载场景、不跑检测
.venv\Scripts\python.exe scripts\run_carla_benchmark.py --preflight

# 随机交通流
.venv\Scripts\python.exe scripts\run_carla_benchmark.py ^
  --town Town03 --seed 20261126 --frames 300

# 复用工坊场景配置（推荐；不重造场景编辑器）
.venv\Scripts\python.exe scripts\run_carla_benchmark.py ^
  --scene-config "E:\path\to\scene.json" --camera-from-scene ^
  --seed 20261126 --frames 300
```

默认输出：

```
api/output/carla_experiments/<YYYYmmdd-HHMMSS>-<town>-seed<seed>-<uuid8>/
├── run.json             run 元信息（状态/seed/地图/场景哈希/相机/模型/actor 数）
├── perception.jsonl     逐帧智瞳检测 + 跟踪
├── ground_truth.jsonl   逐帧 CARLA actor 真值 + 灯态
└── evaluation.json      逐帧匹配 + TP/FP/FN + precision/recall/F1
```

每次运行自动建唯一目录，不覆盖历史结果。加 `--save-frames` 会额外保存原始帧。

---

## 2. 输出字段

### run.json（节选）

| 分区 | 关键字段 |
|---|---|
| 顶层 | `run_id`, `status`, `reason`, `created_at`, `completed_at`, `params_digest` |
| `seed` | `python`, `numpy`, `traffic_manager.applied/seed/reason`, `notes` |
| `scene` | 工坊配置 `path` / `sha256` / `map` / `vehicle_count` |
| `camera` | `width/height/fov`, `source`（cli/scene/env_default）, `geom`（含位姿） |
| `simulation` | `sync`, `fixed_delta_seconds`, `fps`, `frames_requested`, `warmup_frames` |
| `perception` | `models_requested`, `effective_model_sequence`, `model_paths`, `confidence_threshold` |
| `matching` | 方法、像素容差、最大深度、`occlusion_modeled=false` |
| `actors` | 场景/随机车辆与行人的 requested/spawned、初始/最终计数 |

### perception.jsonl

```json
{"schema_version":"1.0","frame_id":120,"simulation_time":6.0,
 "alignment":"sync_camera_frame","inference_ms":71.2,
 "detections":[{"class_name":"car","bbox":[420.0,510.0,610.0,700.0],"confidence":0.83}],
 "tracked_vehicles":[{"id":3,"track_id":3,"class_name":"car","bbox":[...],"speed":...}]}
```

### ground_truth.jsonl

```json
{"schema_version":"1.0","frame_id":120,"simulation_time":6.0,"world_frame":120,
 "actors":[{"id":37,"type":"vehicle","blueprint":"vehicle.tesla.model3",
            "location":{"x":...,"y":...,"z":...},"rotation":{...},"velocity":...}],
 "traffic_lights":[{"id":9,"location":{...},"state":"red"}]}
```

### evaluation.json

`status` 取值：

| status | 含义 |
|---|---|
| `ok` | 有相机几何、帧对齐、至少一帧有同类真值或检测 |
| `degraded` | 有部分帧无法对齐，其余仍评测 |
| `uncomputable` | 无相机几何 / 全部帧未对齐 / 异步模式；`summary=null` |
| `no_data` | 帧对齐但画面内既无同类真值也无检测；`summary=null` |

匹配规则：

1. CARLA actor 参考点用**同一相机几何**投影到像素；
2. 只保留落在画面内、深度在 `--max-depth-m` 内的真值；
3. 投影点与同类检测框的像素距离 ≤ `--match-tolerance-px` 才成为候选；
4. 按距离升序做**一对一**贪心匹配；
5. 车辆组与行人组分开统计，不跨组匹配。

已知局限（结果里显式记录）：

- **未建模遮挡**：画面内被遮挡的真值仍可能算 FN，召回偏低（保守）。
- 只用 actor 参考点投影，不是 3D 框投影；密集场景可能错配，结果标记为近似。
- 只统计 `car/truck/bus/motorcycle/bicycle` 与 `person/pedestrian`。
- walker 导航由 CARLA 服务端随机，Python seed 只能固定生成数量/蓝图选择，
  不能保证行人路径级复现。

---

## 3. 可复现措施

- 启动前 `random.seed(seed)`、`numpy.random.seed(seed)`。
- 场景加载后、生成交通前调用 TrafficManager 的
  `set_random_device_seed(seed)`（版本不支持则 `applied=false` 写进 run.json）。
- 同步模式默认开启：每帧 `world.tick()` 后等摄像头 `image.frame >= tick_frame`；
  只有 `image.frame == tick_frame` 才标记 `sync_camera_frame`，否则记为
  `sync_frame_mismatch`，评测不会拿旧帧冒充当前 tick。
- run.json 记录实际生效模型序列与模型文件路径、置信度阈值、匹配参数、场景配置哈希。
- 输出目录唯一，重复运行不覆盖。

---

## 4. 本机验证到哪一步（2026-11-27 更新）

已验证：

- `api/tests/test_carla_benchmark.py`：**34 passed**。
- `api/tests/` 全量：**223 passed，58 warnings**（依赖/既有弃用警告）。
- `api/carla_benchmark.py`、`api/carla_source.py`、`api/vehicle_tracker.py`、五个新增评测/比较脚本 `py_compile` 通过。
- CARLA 0.9.16 `Town10HD_Opt` 本机实际启动；`--preflight` 成功连接。
- 完成多组 CARLA→摄像头帧→YOLO→ByteTrack→ground truth→evaluation 端到端运行，包括 100 帧移动汽车、100 帧距离扫描、80 帧横向车辆和 80 帧斜向车辆。
- 新增 GT-only `bbox_world_vertices`（每 actor 8 个 3D 世界坐标角点）；未进入 `perception.jsonl`。
- 新增米制反投影评估和离线 BEV 证据页，结果见 `docs/CARLA_WORLDSTATE_EXPERIMENT_2026-11-27.md`。

本轮实测仍有明确限制：单路口、单摄像头、少量车型、短时段；没有做多摄像头融合、恶劣天气、遮挡专项或信号控制 A/B。不能把这轮受控实验表述为真实路口泛化验证。
---

## 5. 第二阶段：把可信流量接进配时优化（2026-11-26 已实现离线链路）

本阶段已新增：

- `api/traffic/benchmark_planner.py`：只读 `run.json` + `perception.jsonl`
  （`evaluation.json` 仅作质量上下文），把跟踪结果转成 `TrackObservation`，
  复用 `FlowCounter` 计数，再按显式几何/相位构造 `WebsterInputs`。
- `scripts/plan_carla_signals.py`：输出 `signal_plan.json`；没有几何时返回
  `geometry_required` 和可编辑模板，不默认画线。
- `api/tests/test_benchmark_planner.py`：25 个离线测试，无 CARLA/YOLO。

接线路径：

```
perception.jsonl（tracked_vehicles + detections）
  └─► api/traffic/contracts.TrackObservation
        ts=simulation_time, frame_id, class_name, bbox 底边中点, confidence
  └─► api/traffic/flow_counter.FlowCounter
        需要显式 CountingLine / Lane；没有几何 -> geometry_required，不用默认值
  └─► 按进口聚合 MovementCount / CrossingEvent
  └─► api/traffic/webster.compute_webster
        design_flow_vph = 观测窗口内计数 / 窗口秒数 * 3600
        饱和流率必须可追溯；缺省拒绝，默认参考值需显式确认
```

**重要边界**：

1. `ground_truth.jsonl` **不参与规划**，只用于 `evaluation.json` 的独立评测。
2. 短于 300 秒的观测窗口只输出低置信度试算，不得外推成小时级可信结论。
3. 图像空间计数线可以计数，但没有可靠标定时米制排队长度 `length_m=null`。
4. 工坊 `traffic_lights.group_actor_ids/durations` 仅保存为元数据
   （`signal_group_metadata.applied=false`），本轮未写入 CARLA 信号灯。
5. 本轮**没有**做多相位互斥、相位切换或固定配时 A/B 仿真。

详细说明：`docs/CARLA_SIGNAL_PLANNING.md`。

**Webster 单元测试通过 ≠ CARLA 配时优化实验通过。** 本轮没有做任何配时控制。

---

## 6. 2026-11-27 WorldState 实测补充

### 6.1 距离分层实验

运行目录：`api/output/carla_experiments/worldstate-distance-sweep-20261127`

| 车辆 | 中位深度 | 100 帧内匹配帧 | 召回 |
|---|---:|---:|---:|
| Tesla Model 3 | 26.76 m | 100 | 100% |
| Audi TT | 33.69 m | 100 | 100% |
| Lincoln MKZ | 47.45 m | 100 | 100% |
| Carlacola Truck | 56.63 m | 12 | 12% |

车辆组总体 TP/FP/FN = 312/0/88，Precision=100%，Recall=78%，F1=87.64%。这只代表该固定相机、该场景和当前模型；56.6m 卡车召回明显下降，且类别多数被模型标为 car。

### 6.2 米制速度对照

- 移动 Tesla 场景：反投影轨迹回归 7.542 m/s，CARLA 同时间窗真值轨迹回归 7.408 m/s，相对误差 +1.82%。
- 距离分层场景：反投影轨迹回归 2.209 m/s，真值轨迹回归 2.215 m/s，相对误差 -0.28%。

采用同时间窗线性回归，避免逐帧检测框抖动直接放大速度误差。

### 6.3 位置偏差与下一步

检测框 bottom-center 反投影到 CARLA actor 原点的残差中位数约 1.3–1.5 m，且主要沿相机前向，横向偏差较小。这包含接地点与 actor 原点之间的车身几何偏移，不能直接当作相机标定误差。已完成一轮 JunctionPerception-style ray_offset 离线对照，详见 6.5。

新增脚本：
- `scripts/evaluate_carla_world_projection.py`
- `scripts/render_carla_bev_evidence.py`
- `scripts/evaluate_carla_projected_bbox_iou.py`：用 CARLA 3D bbox 8 顶点投影框与 YOLO 2D bbox 做 IoU 交叉评测。
- `scripts/evaluate_carla_contact_offset.py`：比较 raw bottom-center 与类别先验 ray-offset 的米制位置误差。
- `scripts/compare_carla_camera_poses.py`：汇总不同 CARLA Camera Sensor 位姿下的检测、远距召回、接地点误差和速度误差。

输出：`world_projection_eval.json/.md`、`worldstate_bev_evidence.html`。主 evaluator 仍保留 actor reference point baseline；新增独立 projected-bbox IoU evaluator 使用 3D bbox 顶点做交叉评测。

### 6.4 投影 3D bbox IoU 交叉评测

距离扫描场景在 IoU 阈值 0.05 / 0.10 / 0.20 / 0.30 下均得到 TP/FP/FN=312/0/88，P=100%、R=78%、F1=87.64%；56.6m 卡车仍只有 12% 召回。由此确认这组场景的远距卡车漏检不是 actor 原点匹配方式造成的评测假象。

移动汽车场景在 IoU 0.05/0.10 时为 TP/FP/FN=117/7/183，P=94.35%、R=39.00%；阈值升到 0.20/0.30 后指标下降，说明必须报告阈值敏感性。该方法是 image-plane projected 3D-box IoU，不是 3D IoU，也未建模遮挡。测试 `api/tests/test_carla_projected_bbox_iou.py`：3 passed。

### 6.5 Contact-point offset 候选

借鉴 JunctionPerception 的 ray_offset，新增离线脚本 `scripts/evaluate_carla_contact_offset.py`。同一相机下四组车辆朝向/场景中，使用 YOLO 预测类别、无航向、将默认 ray-offset 距离缩小为 50% 的候选：

| 场景 | 样本 | Raw 中位误差 | 候选中位误差 | 候选 P90 |
|---|---:|---:|---:|---:|
| 移动车辆 | 117 | 1.316 m | 0.358 m | 0.613 m |
| 距离扫描 | 312 | 1.499 m | 0.477 m | 0.683 m |
| 横向车辆 | 80 | 1.041 m | 0.106 m | 0.116 m |
| 斜向车辆 | 80 | 1.466 m | 0.355 m | 0.381 m |

前四组使用 baseline 相机，后三组改变相机高度/俯角、偏航或横向位置。完整半车长公式在部分场景过度补偿；50% scale 仅为研究候选，没有改动 SpeedCalibrator 或生产默认值。类别误判也会影响尺寸先验。详细记录：`docs/CARLA_CONTACT_OFFSET_EXPERIMENT_2026-11-27.md`；单元测试：`api/tests/test_carla_contact_offset.py`（4 passed）。

当前不应把该候选写入生产默认值。下一步优先改变相机高度、俯角和 FOV，进行 held-out camera 验证。

### 6.6 Camera Sensor 位姿对照

benchmark 通过 scene JSON + `--camera-from-scene` 可以改变真实 Camera Sensor 位姿。相同 4 车场景的四种相机位姿对照：

| 位姿 | 高度 / 俯角 / 偏航 | Vehicle P/R/F1 | 最远卡车召回 |
|---|---|---:|---:|
| Baseline | 5.73m / -23.45° / 179.54° | 100.0 / 78.0 / 87.6% | 12% |
| 高位正对 | 8m / -30° / 179.54° | 100.0 / 75.8 / 86.2% | 3% |
| 高位偏航 | 8m / -30° / 202.3° | 99.5 / 100 / 99.8% | 100% |
| 高位斜侧 | 8m / -30° / 202.3°，横向移位 2.65m | 95.8 / 97.2 / 96.5% | 89% |

在相机 x/y/z、俯角、FOV 不变时，仅改变偏航 179.54° → 202.3°，最远卡车召回从 3% 提升到 100%。说明相机朝向对远端车道可见性影响极大。横向移动后，检测指标略降，但接地点候选误差从 0.613m 降至 0.456m，存在多目标权衡。

详细报告：`docs/CARLA_CAMERA_POSE_EXPERIMENT_2026-11-27.md`；汇总脚本：`scripts/compare_carla_camera_poses.py`。这只是单个 CARLA 场景的位姿实验，尚不能直接推导真实路口的最佳安装角度。
