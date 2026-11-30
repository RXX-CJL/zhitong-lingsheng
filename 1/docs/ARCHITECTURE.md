# 智瞳灵声 · 架构地图

> 2026-11-18 建立。**读这一份就能上手**，不用翻历史 handoff。
> 如果你只需要知道「代码在哪、数据怎么流、怎么跑起来」，看前三节就够了。

---

## 1. 系统是什么

智瞳灵声的产品主线是：使用路口已有摄像头采集交通运行数据，形成流量/排队/延误分析与信号配时优化建议，并用 CARLA 做可复现的对照验证。原有违规识别、事件证据和人工复核能力保留为辅助能力，不再把系统定位成电子警察或执法平台。

目标链路：

```
摄像头 / CARLA
    → YOLO 检测与 VehicleTracker 跟踪
    → 场景几何标定与统一 TrackObservation
    → FlowCounter / QueueEstimator
    → TrafficStateSnapshot
    → Webster / 感应 / 自适应候选方案
    → 安全约束校验
    → CARLA 执行与 A/B 评价
    → 优化建议和可复现报告
```

当前已实现的是若干可复用模块和离线纵向切片；实时交通主线接线、四向摄像头融合、CARLA 多相位信号控制仍在后续阶段，不能把目标架构写成现状。

| 组件 | 位置 | 端口 | 说明 |
|---|---|---|---|
| 后端 API | api/app.py | 8001 | FastAPI：实时感知、事件、交通分析、CARLA 和孪生接口 |
| 管理端 | web-admin/ | 5173 | Vue 3 + Element Plus：实时监控、孪生、事件、设备和统计 |
| 微信小程序 | wechat-miniprogram/ | — | 历史辅助入口；不属于交通优化主链路 |

**不存在**“先启动前端才能用”的要求——后端自带 MJPEG 推流和演示页。

---

## 2. 怎么跑起来

```bat
E:\output\1\start-all.bat
```

它做三件事：起后端（8001）、起前端（5173）、开浏览器。

需要局域网访问（手机/其它设备）时加参数：

```bat
start-all.bat --lan
```

**默认只绑 `127.0.0.1`，手机连不上是设计如此，不是故障。**

单独起后端：

```bash
cd api
..\.venv\Scripts\python.exe -m uvicorn app:app --host 0.0.0.0 --port 8001
```

---

## 3. 目录地图

```
1/
├── api/                      后端（Python 3.12 + FastAPI）
│   ├── app.py                入口：注册 14 个 router、CORS、静态目录
│   ├── realtime_detector.py  ★ 220KB，检测主循环，几乎所有链路都在这
│   ├── image_recognizer.py   模型加载与调用（YOLO 多模型 + 类别白名单）
│   ├── behavior_engine.py    违规判定规则（闯红灯/逆行/违停/超速…）
│   ├── violation_rules.py    规则常量与类型定义
│   ├── traffic_event_engine.py  事件状态机（触发→确认→归档）
│   ├── cloud_collaborator.py 云端二次裁决（异步，不阻塞主循环）
│   ├── speed_calibration.py  像素→米的速度标定（透视校正）
│   ├── carla_source.py       CARLA 仿真视频源
│   ├── circular_frame_buffer.py  循环帧缓存 → 事件视频落盘（H.264）
│   ├── annotation_renderer.py    画框/画文字（中文标签）
│   ├── routers/              对外 HTTP 接口，按域拆分
│   │   ├── realtime.py       ★ 77KB，实时检测的绝大部分接口
│   │   ├── violations.py     违规记录 CRUD
│   │   ├── mobile_demo.py    扫码演示页（2026-11-17 新增）
│   │   ├── twin.py           2D 俯视孪生
│   │   └── ...               设备/申诉/场景标注/云协作/小程序
│   ├── traffic/              交通状态主线（2026-11-21 新增）
│   │   ├── contracts.py      数据契约
│   │   ├── geometry.py       点线/单应/相似变换
│   │   ├── flow_counter.py   车道级流量计数
│   │   ├── queue.py          排队/停车时间
│   │   ├── webster.py        Webster 单点配时
│   │   ├── benchmark_planner.py  CARLA 感知 JSONL → 流量 → Webster 建议（2026-11-26）
│   │   ├── adapter.py        现有 tracker/标注 → 新契约│   │   ├── live_state.py     同帧检测/跟踪 → 实时流量与队列快照
│   │   ├── world_state.py    camera-local observation → 单摄像头 WorldState v1
│   │   └── sim/              单路口仿真与配时对照实验
│   ├── sind_data.py          SinD 轨迹/信号/地图 → 孪生窗口（2026-11-21）
│   └── models.py             SQLAlchemy 表定义
│
├── web-admin/                管理端（Vue 3 + Vite）
│   └── src/views/            20 个页面，实时监控 / 事件中心 / 违规列表等
│
├── zhitong/                  旧版单机程序 + 训练脚本 + K230 应用
├── tests/                    18 个测试文件（见下方"测试现状"）
├── docs/                     技术文档（本文件在这里）
├── carla/                    CARLA 仿真环境
├── presentation/             答辩 PPT 及其生成脚本
└── start-all.bat             一键启动
```

**`zhitong/` 是历史遗留**，新代码不要往那里加。主线全在 `api/`。

---

## 4. 关键链路（改代码前必看）

### 4.1 一帧是怎么走完的

```
realtime_detector.start_detection()  ← 起一个线程循环读帧
  └─ process_frame()
       ├─ _yolo_detect()           多模型串行推理（vehicle/traffic_light/helmet/lane）
       ├─ _filter_traffic_classes()  按白名单裁掉非交通类（可切 all 模式）
       ├─ tracker.update()          分配 track_id
       ├─ behavior_engine.analyze_all()  每条规则跑一遍
       ├─ _try_recognize_plates()   车牌 OCR（后台线程，限流 2 秒）
       ├─ traffic_event_engine     触发事件、写库
       └─ _draw_detection_boxes()  画框 → current_frame
```

`get_annotated_frame()` 用 `current_frame` + `last_detection_result` 画框，
`/api/realtime/stream` 把它包成 MJPEG 推出去。**手机页、管理端、演示大屏都吃这一路。**

### 4.2 事件视频怎么来

```
循环帧缓存（circular_frame_buffer）
  → save_event_video()
  → cv2.VideoWriter 写 mp4v 临时文件
  → ffmpeg 转 H.264（浏览器才播得了）
  → 失败则保留 mp4v 并告警
```

### 4.3 云端裁决

异步：主循环只把可疑帧入队，独立 worker 调豆包大模型，结果回写事件。
**不要在 `process_frame` 里同步调云端**——历史上因为这个把帧率压到 0.7 fps。

---

## 5. 配置的真相

大部分行为由**环境变量**控制，不是配置文件：

| 变量 | 默认 | 作用 |
|---|---|---|
| `YOLO_IMGSZ` | 1280 | 推理分辨率，降到 960 提速明显 |
| `FRAME_RATE` | 3 | 检测帧率上限 |
| `YOLO_MODEL_SEQUENCE` | 全部 | 只跑需要的模型，去掉 license_plate 能省 30ms |
| `BOX_PREDICTION` | 0 | 检测间隔里外推框位置，纯显示用 |
| `PLATE_INTERVAL_SEC` | 2.0 | 车牌识别限流 |
| `ZHITONG_DB_PATH` | `api/zhitong_violations.db` | 数据库位置（测试时务必覆盖） |

`start-all.bat` 里有一组实测调优值，改之前先看那里的注释。

---

## 6. 已知的坑（读到这里能省你一天）

1. **默认值会咬人**。禁停区曾经默认是"画面下半部分"，导致等红灯的车全被判违停。
   凡是场景几何（停止线、禁停区、车道方向），**没有人工标注就不该判**。

2. **静默降级是这个项目的通病**。依赖找不到 → 返回空 → 功能失效但没日志。
   已修复两处（车牌 hyperlpr3、ffmpeg shim）。遇到"功能不工作但不报错"，
   先查是不是这个模式。**新增降级路径必须留可观测信号。**

3. **`which` 找到不等于能跑**。Windows 上 `.CMD` shim 可能指向已删除的路径。

4. **测试对工作目录敏感**。从项目根跑和从 `api/` 跑结果不同。

---

## 7. 测试现状

```bash
cd api && ..\.venv\Scripts\python.exe -m pytest ../tests/ -q
```

- 17 个独立失败，多数是测试自身过时（期待的接口不存在、路径问题）
- 另有 1030 个子测试失败：`test_event_media_contract` 遍历**历史事件**逐条断言
  "视频是 H.264"，而历史事件的视频是旧代码产生的。**这个数字不会随代码改动变化。**
- 要验证转码是否正常，用新生成的事件，别跑这个测试。

---

## 8. 下一步该看哪

- 交接状态与待办 → `docs/HANDOFF.md`
- 行为规则细节 → `docs/BEHAVIOR_RULES.md`
- 手机演示操作 → `docs/MOBILE_DEMO.md`
- 事件解释器字段 → `docs/EVENT_EXPLAINER_SCHEMA.md`
- 交通状态主线设计与数据契约 → `docs/TRAFFIC_MAINLINE_DESIGN.md`
- 第一轮实验结果 → `_reports/20261121-智瞳交通主线第一轮实现与实验.md`
- 第二轮实验结果 → `_reports/20261121-智瞳交通主线第二轮-延迟感知与自适应周期.md`
- SinD 真实路口孪生 → `_reports/20261121-SinD真实路口孪生接入.md`

---

## 9. 交通状态主线（2026-11-21 新增）

**定位**：用路口已有摄像头做流量采集 → 交通指标 → Webster/感应配时建议 → 单路口仿真对照。

**代码**：`api/traffic/`。`adapter.py` 负责把现有 tracker / 场景标注转成新契约；`live_state.py` 已接入 detector 同帧跟踪结果，复用 FlowCounter / QueueEstimator 生成实时交通快照；`world_state.py` 在其上包装单摄像头 WorldState v1。多摄像头 site frame / global ID 融合仍未实现。`sim/` 是纯 Python 确定性仿真，不依赖 CARLA。
**测试**：

```bash
cd api && ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_*.py -q
```

**跑对照实验**：

```bash
cd api && ..\.venv\Scripts\python.exe -m traffic.sim.cli --quick
```

输出在 `1/reports/traffic_sim/<时间戳>/`，含 `summary.csv`、`summary.json` 和逐次 JSON。

**三条边界**：

1. 仿真结果不能代表真实路口；感知误差率目前是“已知校准参数”，不是从真实视频估计的。
2. `corrected_lower` 的“好结果”已查实是退化成最小绿循环，不能当方法有效。
3. 未修改 `realtime_detector.py` 主流程；接线要单独授权。

**第二轮（同日）新增**：`LatencyAwareEstimator`、`SharedCycleController`（固定/自适应周期），
以及 `shared*` / `shared_adaptive*` 方法。结论：感知修正的效果取决于饱和状态——
欠饱和时修正反而让延误上升，过饱和时才改善。详细结果见
`_reports/20261121-智瞳交通主线第二轮-延迟感知与自适应周期.md`。

---

## 10. SinD 真实路口孪生（2026-11-21 新增）

**页面**：`web-admin/src/views/SindTwin.vue`，路由 `/sind-twin`，入口在左侧「运行工作台」。

**后端**：

- `api/sind_data.py`：读 SinD 轨迹 CSV / 信号灯 CSV / 地图 JSON，构建时间窗、车辆、统计、规则建议。
- `api/routers/sind_twin.py`：`GET /api/twin/sind/recordings`、`GET /api/twin/sind/tracks`。

**数据**：SinD 公开样本（长春/重庆/天津/西安）的**轨迹真值**（10Hz）+ 8 路灯时序 + 地面地图。
公开仓库没有视频文件；完整视频需向清华 SOTIF 申请。

**边界**：

1. 当前是真实记录**回放**，不是实时视频流。
2. 轨迹是数据集标注真值，不是本系统 YOLO 检测结果。
3. 信号灯只按同步变化聚类为相位组，未映射到具体进口。
4. 建议是离线规则，不控制真实信号机。
5. SinD 为非商业许可；使用需引用。

**测试**：`api/tests/test_sind_twin.py` 8 个；与交通模块合计 116 passed。

---

## 11. CARLA 感知评测（2026-11-26 新增）

**定位**：把 CARLA 演示从“仿真器真值冒充视觉检测”改成
“智瞳真实视觉检测 + CARLA 真值独立评测”，为下一阶段配时优化提供可信感知数据。

**入口**：

- `scripts/run_carla_benchmark.py`：只连 CARLA、加载地图/工坊场景、固定 seed、
  挂路侧相机，然后调用感知会话。
- `api/carla_benchmark.py`：数据契约、投影匹配、TP/FP/FN、可复现元信息、文件分区。
- `api/tests/test_carla_benchmark.py`：无需 CARLA/YOLO 的离线测试。

**数据流**：

```
CARLA 摄像头帧 → image_recognizer.multi_model_detect → VehicleTracker
               → perception.jsonl
CARLA world actors → ground_truth.jsonl（只评测，不回流检测）
               → evaluation.json（投影点-框一对一匹配）
```

**边界**：

1. 检测阶段不读 CARLA actor 位置/速度/灯态。
2. 相机几何缺失或 camera frame 与 tick 未对齐 → 评测 `uncomputable`，不造数。
3. 未建模遮挡，召回偏保守；只用参考点投影，不是 3D 框。
4. 本机 CARLA Server 未运行，仿真端到端未验证；离线测试 31 passed。

**详细说明**：`docs/CARLA_PERCEPTION_BENCHMARK.md`。

---

## 12. CARLA 信号配时规划桥接（2026-11-26 新增）

**定位**：把第一阶段的 `perception.jsonl` 接进现有流量计数与 Webster 算法，
产出 `signal_plan.json`；**不控制 CARLA 信号灯**。

**入口**：

- `scripts/plan_carla_signals.py`：读 benchmark run 目录，写
  `signal_plan.json`；无几何时写 `geometry_required` + 模板。
- `api/traffic/benchmark_planner.py`：TrackObservation 构建、显式几何解析、
  观测窗口、FlowCounter 聚合、Webster 输入映射与状态裁决。
- `api/tests/test_benchmark_planner.py`：25 个 Fake run 离线测试。

**数据流**：

```
perception.jsonl（tracked_vehicles / 带 track_id 的 detections）
  → TrackObservation（bbox 底边中点）
  → FlowCounter（复用现有计数线/去重/轨迹接力）
  → Approach flow vph
  → WebsterInputs（显式 lanes + 可追溯饱和流率）
  → signal_plan.json
```

**硬边界**：

1. `ground_truth.jsonl` 永不读取；`evaluation.json` 只作质量上下文。
2. 无 CountingLine → `geometry_required`，不默认画线；无有效车道数 → `uncomputable`。
3. 观测窗口默认最低 300s；更短只出 `trial`/`degraded` 试算。
4. 饱和流率缺省拒绝；默认参考值必须显式确认并标记为假设。
5. `signal_group_metadata.applied=false`；多相位互斥与控制留待下一阶段。

**测试**：`api/tests/test_benchmark_planner.py` 25 passed；
相关 traffic/benchmark 套件 131 passed；API 全量 198 passed。
CARLA 端到端仍未验证（本机 Server 未运行）。

**详细说明**：`docs/CARLA_SIGNAL_PLANNING.md`。

---

## 13. 统一路口运行中心整合设计（2026-11-26）

本节是下一阶段设计基线，详细说明见 docs/UNIFIED_SYSTEM_INTEGRATION_DESIGN.md。

**目标**：把现有实时感知、CARLA、Twin2D、SinD 回放、traffic 流量/排队/Webster、实验报告和管理端整合成统一路口运行链路，不重复造轮子。

**现有复用关系**：

- 实时感知：realtime_detector → image_recognizer → VehicleTracker。
- 几何：scene_annotation + speed_calibration → traffic.contracts / geometry。
- 交通分析：adapter → TrackObservation → FlowCounter / QueueEstimator → Webster。
- CARLA：CarlaSource + realtime 路由已有连接/生成/场景/状态接口；benchmark 和规划器仍是独立离线入口。
- 前端：LiveMonitor 是实时视频入口；Twin2D 是事件轨迹复核；SindTwin 是 SinD 真值回放。三者数据语义不同，不能混称实时孪生。

**设计决定**：视频与俯视孪生并排；先 CARLA 后真实控制器；高峰/平峰/深夜人工模式 + 自动模式。真实控制器先只读。

**关键缺口**：四路摄像头配置与跨相机关联、统一路口运行状态、CARLA 单一 tick 所有者、多相位控制与安全过渡、实时 FlowCounter/Queue 接线、CARLA 同场景 A/B。

**当前边界**：尚未实现新运行中心页面、四路实时视频、多相位 CARLA 控制、真实控制器接入；CARLA 端到端仍需启动服务实测。不得把离线测试通过写成仿真实验通过。

---

## 14. CARLA 会话协调器（2026-11-26 阶段 2）

**新增**：`api/carla_session.py`。实时 API 通过进程内 `CarlaSessionCoordinator` 唯一持有 `CarlaSource`；独立 benchmark 通过 `CarlaWorldLease` 与 API 会话互斥。

- `GET /api/realtime/carla/status` 增加 session_id、state、simulation_mode、lease_held、tick_owner、perception_active。
- `POST /api/realtime/carla/connect` 取得 CARLA world 租约；冲突返回 409。
- `POST /api/realtime/carla/disconnect` 仅在感知停止、tick owner 释放后执行本实例资源清理。
- `POST /api/realtime/stop` 只停止感知，不自动断开 CARLA；异步模式不会因此暂停 CARLA Server。
- benchmark runner 在整个会话期间持有同一 endpoint 锁，并在 finally 中断开和释放。
- 同步模式由实时检测循环推进 tick；异步模式禁止手动 tick，并按 frame ID 避免重复处理缓存帧。

**验证**：新增 `api/tests/test_carla_session.py`；会话契约 + benchmark 离线测试 40 passed，1 个现有弃用警告。5 个相关 Python 文件编译通过。

**未验证**：本轮未启动 CARLA Server，未做仿真端到端、camera/tick 对齐或多进程实机联调。项目锁只约束接入 `CarlaWorldLease` 的智瞳入口，不约束外部 CARLA 客户端。

**详细实施记录**：`docs/CARLA_SESSION_COORDINATOR_STAGE2.md`。
