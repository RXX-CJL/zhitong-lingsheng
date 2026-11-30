# 路口智能运行中心阶段 1：现有接口映射与缺口清单

> 日期：2026-11-26
> 整理者：ChatGPT（基于当前工作区源码、前端页面和工程文档核对；不代表用户本人撰写）
> 范围：阶段 1 静态接口映射与缺口确认。未修改业务代码、未开发前端、未启动/控制 CARLA、未运行测试。
> 证据口径：以下路径均相对于项目目录 `E:\output\1`；行号来自本轮 WebCodex 读取的当前工作区快照。当前工作区原本有 79 个未提交路径，本报告仅作为新增文件，不替换既有内容。---

## 1. 结论摘要

**现有工程已经具备运行中心所需的多块基础能力，但它们尚未形成一个统一的路口运行会话。** 当前最值得复用的是：

- 实时感知和视频：`realtime_detector`、`/api/realtime/*`、`LiveMonitor.vue`。
- CARLA 接入和单路相机：`CarlaSource`、`/api/realtime/carla/*`。
- 历史事件轨迹俯视复核：`/api/twin/*`、`Twin2D.vue`。
- 交通状态计算：`api/traffic/contracts.py`、`adapter.py`、`FlowCounter`、`QueueEstimator`、`Webster`。
- 可复现实验：`run_carla_benchmark.py`、`carla_benchmark.py`、`benchmark_planner.py`。
- 场景配置：CARLA 创意工坊 v2 快照与现有配方。

阶段 1 最重要的真实缺口：

1. 管理端没有正式 CARLA 数据源入口；当前 `LiveMonitor` 选择器只有 file / stream / camera。
2. 前端 API 层没有 CARLA API 封装，也没有 Twin API 统一封装；`Twin2D` 自己直接使用 Axios。
3. CARLA 有连接、生成、切图、actor 查询接口，但没有明确的运行会话 start/stop/disconnect、会话 ID、唯一 tick 所有者或互斥协调接口。
4. `/api/realtime/carla/actors` 返回的是 CarlaSource 本实例 actor 池，不是 CARLA world 的全部车辆/行人；接口注释“所有”容易让调用方误解。
5. Twin2D 是基于历史事件 replay sidecar 的单目轨迹复核，不是 CARLA 实时俯视孪生。
6. traffic 模块已有算法和契约，但未接入 `realtime_detector` 生产循环，也没有注册对应的交通运行 API router。
7. CARLA 信号灯可读取状态；通用多相位控制、安全过渡、SignalGroup 映射和控制 API 尚未形成。闯红灯演示中的单灯置红逻辑不能视为通用控制器。
8. 工坊当前快照只保存一个 camera，`traffic_lights.group_actor_ids` 为空，尚不足以表达四向摄像头和路口相位组。

**建议：阶段 1 不新增一套平行业务 API。先明确现有接口的真实语义和所有权；下一步优先建立 CARLA 会话协调边界，再补齐最小统一运行状态读接口。前端改造应等待这份映射被确认。**

## 2. 证据范围与工作区保护

### 2.1 已阅读的基线文档

- `docs/HANDOFF.md`（当前交接文件；保留了当时的阶段记录）
- `docs/UNIFIED_SYSTEM_INTEGRATION_DESIGN.md`
- `docs/ARCHITECTURE.md`

本文件记录的是当时阶段 1 的接口映射工作范围：先明确现有接口语义、缺口和 CARLA 生命周期/唯一 tick 所有者，再推进实现；当前阶段状态以 `docs/HANDOFF.md` 顶部为准。

### 2.2 Git 基线

本轮开始时 Git 状态为 dirty：

- 33 个已跟踪文件修改；
- 46 个未跟踪路径；
- 0 个 staged；
- 共 79 个变更路径。

涉及检测器、CARLA、路由、管理端、交通模块、Graphify 工程地图和文档等。没有执行 reset、clean、stash、commit、restore 或业务文件编辑。报告作为新文件创建。

## 3. 运行中心 UI 区块 → 现有能力映射

状态说明：

- **可复用**：已有真实接口/组件可承担该区块的部分职责。
- **部分具备**：基础数据存在，但语义、完整性或生命周期不足。
- **缺失**：当前没有可直接承担该职责的生产接口/模块。
- **不可混用**：存在同名/相似页面，但数据语义不同，不能直接冒充目标能力。

| 运行中心区块 | 现有实现与证据 | 当前状态 | 阶段缺口 |
|---|---|---|---|
| 顶部运行状态 | `GET /api/realtime/status`；`GET /api/realtime/carla/status`；`GET /api/realtime/carla/actors` | 部分具备 | 多个接口拼接，没有统一 intersection/runtime snapshot；缺数据新鲜度、会话 ID、当前 tick owner、统一错误状态 |
| CARLA 连接状态 | `POST /api/realtime/carla/connect`、`GET /api/realtime/carla/status` | 可复用但不完整 | 没有 disconnect；status 响应不含其 docstring 声称的地图/actor 数量 |
| 主视频 | `GET /api/realtime/stream` MJPEG；`GET /api/realtime/snapshot` 快照；LiveMonitor 已使用 stream | 可复用 | LiveMonitor 尚未提供 CARLA 数据源选择；CARLA 视频需要按现有 source → start 流程接入 |
| 俯视车辆位置 | `GET /api/realtime/carla/actors` 返回 CARLA actor 的 world location / rotation / velocity | 部分具备 | 当前只返回本实例 actor 池；缺地图/进口/车道/相位组叠加和稳定坐标契约 |
| 历史轨迹俯视 | `GET /api/twin/scenes`、`/events`、`/tracks`；Twin2D | 可复用但不可冒充实时 | 输入是事件 replay sidecar，需保留为事件复核入口；不能直接拿它充当 CARLA 实时孪生 |
| SinD 对照回放 | `GET /api/twin/sind/recordings`、`/tracks`；SindTwin | 可复用但不可混用 | 是数据集轨迹真值回放，不是本系统 YOLO 实时感知，也不控制 CARLA |
| 流量/排队/延误 | `api/traffic/contracts.py`、`adapter.py`、`flow_counter.py`、`queue.py` | 算法模块已具备，生产链路缺失 | 尚未接入 realtime_detector 主循环；没有运行中心可调用的 traffic-state API |
| 配时建议 | `webster.py`、`benchmark_planner.py`、`scripts/plan_carla_signals.py` | 离线规划可复用 | 输入来自 benchmark 文件；不是实时规划服务，也不是 CARLA 控制器 |
| 信号灯状态 | `CarlaSource.get_traffic_lights()`；`/api/realtime/carla/actors` 的 `traffic_lights` | 只读具备 | 需要 SignalGroup / approach 映射；目前只有 actor ID、位置、灯色 |
| 信号控制 | 闯红灯演示中存在针对单灯的 `set_state(Red)` | 不可复用为通用控制 | 缺相位组、冲突矩阵、最小绿、黄灯、全红、行人清空和故障回退 |
| 模式控制 | `CarlaSource.spawn_vehicles(n)` 等随机数量生成；traffic.sim 有实验控制策略 | 部分具备/离线 | 没有高峰、平峰、深夜、自动需求模式 API；数量生成不等于按进口/转向需求配置 |
| 实验/A-B | CARLA benchmark CLI + run 目录 + planner JSON | 离线能力具备 | 没有管理端实验会话 API；缺少运行协调和统一实验登记 |
| 运行日志 | Python 日志、benchmark run 文件、事件数据库 | 分散具备 | 缺少按 intersection/session 聚合的运行事件、控制动作和人工接管日志 |

## 4. 已存在的 HTTP API 清单

### 4.1 实时检测与视频

路由定义：`api/routers/realtime.py`，router prefix 为 `/api/realtime`（第 32 行）。

| 方法 | 路径 | 请求/响应要点 | 运行中心用途 |
|---|---|---|---|
| POST | `/api/realtime/source` | Body：`source_type`（camera/video/carla）、可选 `video_path`、`camera_index`；返回 `success/source_type/message` | 切换到 CARLA 时复用，不应另造视频入口 |
| POST | `/api/realtime/start` | Body：`camera_index`、`video_path`；启动检测循环；运行中或证据未保存完会返回 409 | 启动感知 |
| POST | `/api/realtime/stop` | 停止检测并等待未完成事件证据 | 停止感知；不等于关闭 CARLA 会话 |
| GET | `/api/realtime/status` | `{success:true,data:<detector status>}` | 检测状态、帧数、FPS、当前数据源等 |
| GET | `/api/realtime/stream` | MJPEG StreamingResponse | 复用现有主视频流 |
| GET | `/api/realtime/snapshot` | 单帧 base64 JPEG | 兼容性快照 |
| GET | `/api/realtime/vehicles` | 当前跟踪车辆列表 | LiveMonitor 现有车辆面板 |
| WebSocket | `/api/realtime/violations/stream` | 违规事件推送 | 可保留事件通知，不作为运行状态唯一数据源 |
| GET | `/api/realtime/events` 等 | 事件列表、详情、关键帧、replay、复核 | 运行中心异常事件跳转既有事件中心/证据链 |

关键实现证据：

- `api/routers/realtime.py:32-45`：路由 prefix 和检测请求模型。
- `api/routers/realtime.py:45-125`：start / stop / status / snapshot。
- `api/routers/realtime.py:249-283`：MJPEG stream。
- `api/routers/realtime.py:1294-1316`：source 切换。
- `api/realtime_detector.py:889-1039`：camera/video/carla 数据源切换。
- `api/realtime_detector.py:1110-1130`：CARLA 分支从 CarlaSource 取帧。
- `web-admin/src/views/LiveMonitor.vue:475`：现有页面 stream URL。
- `web-admin/src/views/LiveMonitor.vue:742-762`、`:840-842`：状态和车辆轮询。

### 4.2 CARLA 接口

路由定义：`api/routers/realtime.py:1254-1435`。

| 方法 | 路径 | 请求字段 | 当前响应/行为 | 结论 |
|---|---|---|---|---|
| GET | `/api/realtime/carla/status` | 无 | `success`、`connected`、`controller_type`、`message` | 只确认连接；实际没有返回 docstring 所说的地图和 actor 数量 |
| POST | `/api/realtime/carla/connect` | 无 | 固定连接 `127.0.0.1:2000`，返回 success/connected/message | 可复用；地址端口目前不可由请求配置 |
| POST | `/api/realtime/carla/spawn` | `vehicles` 默认 20、`walkers` 默认 10 | actor ID 列表及成功数量 | 随机数量生成，不是方向化交通需求配置 |
| POST | `/api/realtime/carla/next-scene` | `town?` 或 `scene?` | town 分支调用 `load_town`；scene=violation 生成闯红灯演示车 | 复用已有场景切换/演示入口；不是统一 session start |
| GET | `/api/realtime/carla/actors` | 无 | `actors`、`actor_count`、`traffic_lights`、`violator`、`controlled_approach` | 可用于初期 CARLA 可视化，但 actor 范围有限 |

**当前没有找到以下运行中心 API：**

- `POST /api/realtime/carla/disconnect` 或等价公开断开接口；
- CARLA camera registry / 多相机列表与状态接口；
- session create/start/stop/close 与 session ID；
- tick owner / lease / busy 状态或 benchmark 互斥接口；
- 通用 signal groups / phases 查询与安全控制接口；
- 运行中心统一 runtime snapshot 接口。

证据：`api/routers/realtime.py:1258-1435` 当前 CARLA 路由区段只定义上述端点；`api/app.py:133-148` 注册的 router 中也没有独立 traffic/intersection runtime router。

### 4.3 Twin 与标定接口

**Twin2D 的实际数据契约：**

- `GET /api/twin/scenes`：按 replay 视频尺寸聚合场景，返回标定可用性、replay 数量、样例、有效范围占比等；有 60 秒缓存（`api/routers/twin.py:572-637`）。
- `GET /api/twin/events`：返回可回放事件，可选 `scene`、`limit`、`from_db`、判罚类型和日期过滤（`api/routers/twin.py:663-682`）。
- `GET /api/twin/tracks`：按 `event_id` 或 `scene` 读取 sidecar，要求匹配可用标定；返回轨迹、calib、geometry、valid_radius 等（`api/routers/twin.py:883-966`）。

Twin2D 前端在 `web-admin/src/views/Twin2D.vue:178` 设置 API base 为 `/api/twin`，并在 `:310-419` 直接调用 scenes/events/tracks。其输入是事件视频 replay sidecar，轨迹点由 bbox 底边中点反投影，且有 15m 有效半径边界（`api/routers/twin.py:20-36`）。

**判断：Twin2D 的绘图、轨迹表达、几何可视化逻辑可作为后续组件复用对象；其事件选择、sidecar 读取、单目标定和时间轴加载逻辑不能直接充当实时 CARLA twin 数据层。**

场景标定 API 位于 `api/routers/scene.py`，已检索到场景列表、配置读写、标定预览、AI 建议和首帧接口（路由定义约第 56–249 行）。它可复用为每个 camera/source 的人工几何配置入口，但当前不是 intersection/camera registry。

SinD 路由由 `api/routers/sind_twin.py` 注册，已有 recordings/tracks；它属于离线数据集真值回放，必须与实时视觉检测和 CARLA world 状态区分。

## 5. 前端现状与复用边界

### 5.1 LiveMonitor

- 路由：`/live`，定义于 `web-admin/src/router/index.js:33-39`。
- 主视频：`/api/realtime/stream`，定义于 `LiveMonitor.vue:475`。
- 状态和车辆：轮询 `/realtime/status`、`/realtime/vehicles`（`LiveMonitor.vue:840-842`）。
- 违规推送：WebSocket `/api/realtime/violations/stream`（`LiveMonitor.vue:662-675`）。
- 当前数据源选择器仅有 file、stream、camera（`LiveMonitor.vue:47-51`）；没有 CARLA 选项。
- 页面已有“当前生效源”与输入框分离、标定跟随真实运行源等成熟逻辑，应保留。

**复用结论：** 主视频流、检测状态、事件推送和实时车辆列表应继续复用；不要复制第二套视频采集/推流循环。CARLA 入口应接入同一 source/detector 主链路，并补齐 CARLA 生命周期协调。

### 5.2 Twin2D 与 SindTwin

- `/twin` → `Twin2D.vue`（`router/index.js:71-75`）：事件 sidecar 轨迹复核。
- `/sind-twin` → `SindTwin.vue`（`router/index.js:77-81`）：SinD 轨迹真值回放。
- 两者都不是 CARLA 实时孪生；不得把它们的数据标签或数据加载逻辑混成实时路口状态。

### 5.3 API 封装现状

- `web-admin/src/api/index.js:81-97` 有通用 Axios `request` 与直连后端的 `realtimeRequest` 两个实例；实时实例绕过 Vite 代理以避免 MJPEG 代理阻塞。
- `web-admin/src/api/index.js:279-398` 有实时检测和事件相关封装。
- 本轮对 `web-admin/src/api/index.js` 搜索 `carla` 和 `/api/twin` 均为 0 命中：当前没有 CARLA/Twin 的统一 API 方法封装。
- Twin2D 直接 import Axios 并请求 `/api/twin`，未复用 index.js 的统一业务 API 模块。
- 当前可见 Pinia store 只有 auth.js（与设计文档一致）；没有 intersection/runtime store。

**整合建议：** 后续应把新增 CARLA/runtime/twin 读取封装集中到统一 API 层，保留实时流直连后端的现有技术原因；不要让新页面各自拼 URL 或复制状态。是否新增 Pinia store，待运行中心与 LiveMonitor 确认共享状态边界后再定。

## 6. CARLA 会话生命周期与 tick 所有权

### 6.1 当前实际生命周期

| 步骤 | 当前实现 | 证据/限制 |
|---|---|---|
| 获取实例 | `routers.realtime._get_carla_source()` 懒加载全局实例 | `api/routers/realtime.py:1258-1272` |
| 连接 | `POST /carla/connect`；或 `set_source(carla)` 内部自动连接 | `realtime.py:1338-1349`；`realtime_detector.py:927-940` |
| 选择为检测源 | `POST /realtime/source {source_type:carla}` | `realtime.py:1294-1316` |
| 传感器 | CARLA 分支挂载一台路侧相机，默认分辨率由环境变量决定 | `realtime_detector.py:941-954`；`carla_source.py:287-380` |
| 场景标定 | 以 `carla:<map>:cam_A_handbook:<width>x<height>` 作为标注 source id 加载 | `realtime_detector.py:956-989` |
| 交通生成 | 默认由 `CARLA_TRAFFIC_N` 补足场上车辆数 | `realtime_detector.py:992-1017` |
| 开始检测 | `POST /realtime/start` 启动检测循环；若 source=carla，会检查已连接而不重新打开本机摄像头 | `realtime.py:45-103` |
| 取帧 | 检测循环从 `CarlaSource.get_frame()` 读取最新帧 | `realtime_detector.py:1110-1130` |
| 停止检测 | `POST /realtime/stop` 停检测、等待证据保存、释放普通 capture 并清空检测帧缓存 | `realtime_detector.py:3924-3967` |
| 断开/清理 | `CarlaSource.disconnect()` 可停止违规车线程、关闭同步模式、销毁本实例登记的 actor 并 reset | `carla_source.py:718-775`；但当前没有对应公开 CARLA disconnect API |

### 6.2 单实例复用：有意图，但尚未完全强制

`realtime_detector.set_source()` 会尝试从 `routers.realtime._get_carla_source()` 复用路由层实例，修复过去两个 CarlaSource 实例各自连接、挂相机和 tick 的问题（`realtime_detector.py:915-935`）。

但同一段代码在导入/复用失败时会回退到 `CarlaSource()` 新建实例（`:931-935`）。因此：

- 正常导入路径下有共享实例；
- 代码结构上仍允许第二实例被创建；
- 未来运行中心应把 CarlaSource 所有权移至明确的 coordinator/service，而不是依赖 detector 反向 import router 的隐式耦合；
- 复用失败时应显式报告不可用，不应静默创建另一个 world client。

### 6.3 tick 竞争风险

已确认的 tick 路径：

1. `CarlaSource.tick()` 在同步模式调用 `world.tick()`，异步模式调用 `wait_for_tick()`（`carla_source.py:701-713`）。
2. 实时检测循环在 CARLA 分支只有在 `get_frame()` 返回 None 时才调用 `tick()`（`realtime_detector.py:1111-1124`）。
3. benchmark 的同步采集每帧主动 `source.tick()`，然后按 world frame 等待对应 camera frame（`carla_benchmark.py:876-889`）。
4. `scripts/run_carla_benchmark.py` 自己 new 一个 `CarlaSource()`，连接、加载地图、设置同步模式、生成 actor、挂相机、运行 session，最后在 finally 中调用 disconnect（`:202-210`、`:222-285`、`:292-296`）。

这意味着 benchmark 与后端实时检测虽然各自有 CarlaSource 对象，却可能连接同一个 CARLA server/world。当前没有跨进程锁、session lease 或“当前 tick owner”登记。若两条链路并发，可能争抢同步 tick；benchmark 的 disconnect 还会将 world 同步模式切回异步，影响另一个会话。

**不能把“路由层共享一个 CarlaSource”误认为“整个项目只有一个 tick owner”。** 它只解决后端内部实例重复的一部分，不解决独立 benchmark 进程/其他 CARLA 客户端的竞争。

另一个需要在阶段 2 验证的边界：实时检测循环的 tick 触发条件是“当前帧为空”，而不是每次成功消费帧后显式推进。当前未对同步模式下该循环做端到端验证，不能宣称同步 CARLA 实时模式已可靠。

### 6.4 停止与断开不是同一件事

`realtime_detector.stop()` 没有调用 `self.carla_source.disconnect()`，也没有在该方法中销毁 CARLA camera/actor（`realtime_detector.py:3924-3967`）。这意味着停止检测不等于关闭仿真连接。

`CarlaSource.disconnect()` 会清理 `_spawned_actors` 中由该实例登记的 actor，并把 world 的同步模式关闭（`carla_source.py:718-775`）。这是一种有副作用的强清理动作，不能未经会话所有权判断就作为普通 Stop 按钮的实现。

阶段 2 应把操作拆成至少三个语义：

- **Stop perception**：停止检测循环，不销毁场景；
- **Stop simulation/session**：停止本运行会话的控制/采集并保留或清理场景，按策略决定；
- **Disconnect & cleanup**：由明确 owner 执行传感器、actor、world settings 的清理和断开。

## 7. 场景快照、摄像头与信号组现状

已读取 `carla/仿真输出/场景快照/last_session.json`：

- format：`carla_creator_workshop_scene_v2`；
- map：`Town10HD_Opt`；
- 仅有一个 `camera` 对象（1600×900、FOV 95、单个位姿）；
- `traffic_lights.group_actor_ids = []`；
- 有 Green/Yellow/Red 时长、phase=Green、running=false；
- 没有 `cameras[]` 四方向注册表，也没有可用的 signal group → approach/phase 映射。

证据：`carla/仿真输出/场景快照/last_session.json:1-63`。

`CarlaSource.attach_camera()` 每次只维护 `self._camera` 一个 sensor，重复调用会先停止/销毁旧相机再创建新相机（`carla_source.py:287-380`）。当前不是多传感器 registry。

`CarlaSource.get_traffic_lights()` 能读取 world 内灯 Actor 的 ID、world location 和 red/yellow/green/off/unknown 状态（`carla_source.py:629-654`）。但没有读取结果到 signal group 的人工映射。

源码中的 `tl.set_state(Red)` 位于闯红灯演示专用车辆控制逻辑（`carla_source.py:997-1017`），并非通用 SignalController。工坊配方 JSON 中出现 `tl_durations`、`restore_traffic_lights` 等字段，只能证明配方保存了信号灯相关动作配置，不能据此认定运行中心已有安全的多相位控制 API。

## 8. 交通状态与配时链路：哪些能接，哪些还没接

### 8.1 已有模块

- `contracts.py`：Validity、QualityFlag、CameraCalibration、IntersectionGeometry、TrackObservation、MovementCount、QueueMetric、DelayMetric、Phase、SignalPlan、ExperimentRun 等契约；每项指标应携带有效性和原因（文件开头及第 21 行起）。
- `adapter.py`：把 realtime_detector / scene_annotation 数据转为交通契约；未标定时不伪造 ground_xy / speed_mps（`adapter.py:1-8`、`:38-88`）。
- `flow_counter.py`：计数线穿越、去重和流量统计。
- `queue.py`：队列与停车时间估计。
- `webster.py`：Webster 候选配时计算。
- `sim/`：固定、Webster、感应、自适应等确定性仿真实验。
- `benchmark_planner.py`：从 benchmark 文件构造 TrackObservation，复用 FlowCounter，产出 signal_plan.json。

### 8.2 当前断点

- 对 `api/realtime_detector.py` 搜索 `FlowCounter`、`QueueEstimator`、`benchmark_planner`、`TrafficStateSnapshot` 没有命中，说明这些模块尚未接入实时检测器主流程。
- `api/app.py:133-148` 注册了 realtime、twin、sind_twin 等 router，但没有 traffic/intersection runtime router。
- `benchmark_planner.py` 明确只允许读取 `run.json`、`perception.jsonl` 和可选 `evaluation.json`；禁止读取 `ground_truth.jsonl`（`benchmark_planner.py:14-26`、`:53-60`）。
- 默认最小观测窗口为 300 秒；缺少计数线/车道/饱和流率等条件时应返回 geometry_required / uncomputable，而不是伪造配时（模块 docstring 和参数常量）。

**推荐接线方式：** 先由 detector 输出带 `camera_id`、帧时间、track_id、图像点和质量标记的观测；调用既有 adapter 转为 TrackObservation；由 FlowCounter/QueueEstimator 形成带 Validity 的窗口指标；Webster 只生成候选方案。不要把 CARLA actor 真值输入感知/规划主链路。

## 9. 阶段 1 缺口清单与优先级

| ID | 缺口 | 级别 | 当前证据 | 建议 |
|---|---|---|---|---|
| G01 | 管理端无 CARLA 数据源选择 | P1 | LiveMonitor 选择器只有 file/stream/camera | 后续在既有数据源选择流程中接入 CARLA，不复制视频管线 |
| G02 | 前端缺 CARLA API wrappers | P1 | api/index.js 搜索 carla 为 0 命中 | 统一封装 status/connect/source/spawn/scene/actors |
| G03 | 无统一 CARLA session owner | P0 | router singleton + detector fallback new instance | 建 coordinator/service，所有者显式且唯一 |
| G04 | 无跨进程 tick 互斥 | P0 | benchmark 自建 CarlaSource 并自行 tick/disconnect | 加 session lease/互斥；实时检测与 benchmark 不得同时控制同一 world |
| G05 | 无公开 disconnect/cleanup API | P1 | 当前 CARLA router 无 disconnect endpoint | 设计独立 Disconnect & cleanup，需 owner 校验 |
| G06 | Stop 与 disconnect 语义混淆风险 | P1 | detector.stop 不断开 CarlaSource | 拆分停止感知、停止仿真、断开清理 |
| G07 | actor endpoint 语义不完整 | P1 | /carla/actors 使用 get_actors_state | 明确 own actors vs world actors；返回范围字段，避免误称全世界车辆 |
| G08 | 无 camera registry / 四向机位 | P1 | attach_camera 单 sensor；snapshot 只有 camera | 扩展 cameras[] 与 sensor registry，向后兼容 v2 |
| G09 | 无 SignalGroup/Phase 映射 | P1 | group_actor_ids 空数组 | 工坊/配置人工映射，不按 actor ID 顺序猜方向 |
| G10 | 无通用安全信号控制器 | P0（开放控制前） | 仅闯红灯演示 set_state(Red) | 新建独立 SignalController；先仿真，必须含冲突/黄灯/全红/最小绿/回退 |
| G11 | Twin2D 数据不是实时 | P1 | /api/twin/tracks 读事件 sidecar | 保留旧页；实时 twin 使用 CARLA actors + 几何/时间戳新契约 |
| G12 | traffic 生产主链路未接线 | P1 | detector 无 traffic 模块调用命中；无 traffic router | 复用 adapter/FlowCounter/QueueEstimator/Webster，先只读指标 |
| G13 | 无统一 intersection runtime API | P1 | 当前状态分散在 realtime/CARLA/twin 接口 | 形成轻量聚合读接口；先聚合，不重写底层服务 |
| G14 | 运行模式/策略没有运行中心 API | P2 | 仅随机数量 spawn 与离线 sim 策略 | 先定义 DemandProfile 与 ControlPolicy；分开模式和算法 |
| G15 | 实验会话未纳入管理端 | P2 | benchmark 仅 CLI/文件输出 | 后续由 coordinator 启动/观察实验并登记 run metadata |

## 10. 推荐的最小实施顺序（供阶段 2 拆解，不在本轮实施）

1. **冻结接口语义**：确认 `source → start → status → stream/actors → stop` 现有链路；明确 stop 不等于 disconnect。
2. **先建立 CARLA coordinator**：唯一 CarlaSource 所有者、生命周期状态、session_id、tick owner、互斥状态；benchmark 要么纳入协调器，要么使用独立 server/port/world。
3. **补齐最小只读 runtime 聚合**：返回检测状态、CARLA 连接/地图、camera 状态、actor/traffic-light 快照、frame/timestamp、数据质量与错误原因；每个字段注明来源，不伪造。
4. **明确 live twin 数据契约**：CARLA world 坐标、地图/相机坐标、actor 方向、帧时间、数据来源；不要直接复用 Twin2D 的单目地面坐标假设。
5. **接入 traffic adapter**：先对实时检测观测做只读 FlowCounter/QueueEstimator 试算，Validity/Quality 状态随数据流传递。6. **信号组配置与安全控制另立阶段**：先只读灯态与人工映射，再实现仿真控制；未通过安全门槛前 UI 控制入口不可用。
7. **最后才进行页面整合**：新页面复用 LiveMonitor 视频流/状态、Twin2D 绘图可复用部分、现有事件证据入口；旧路由保持可用。

## 11. 阶段 1 验收标准

- [x] 三份指定基线文档已读取。
- [x] Git dirty 状态与 79 个未提交路径已记录；未清理、未重置、未暂存、未提交。
- [x] 已核对实时检测、CARLA、Twin、场景标注、traffic、benchmark 的相关接口与源码位置。
- [x] 已区分 Twin2D、SinD、CARLA 实时 actors 三种不同数据语义。
- [x] 已识别 CARLA singleton fallback、stop/disconnect、benchmark tick 竞争和 actor 范围问题。
- [x] 已形成 UI 区块映射、现有 API 清单、缺口优先级与下一阶段建议。
- [ ] 未执行 CARLA Server 端到端验证（本轮范围外，且未启动 CARLA）。
- [ ] 未运行测试（本轮只读映射与文档产出，不以历史测试结果冒充本轮验证）。

## 12. 尚待确认的问题

1. CARLA 创意工坊当前运行进程是否会自行推进 world tick？需要在真实运行时观察，不能仅凭本轮静态源码判断。
2. 未来运行中心的 CARLA session 是由后端 API 独占，还是需要兼容工坊外部进程？这决定互斥协议和连接所有权。
3. 工坊中信号灯配方的实际执行代码与保存快照之间的完整调用链，需要单独核对；当前 JSON 配置不足以证明通用相位控制能力。
4. 当前 CARLA 世界坐标系和 Twin2D 单目地面坐标系之间的统一路口坐标变换尚未定义。
5. 真实路口四向摄像头视角仍由项目负责人提供；本轮不假设其方向、标定和设备协议。

---

**阶段 1 判断：** 现有系统的主要问题不是缺少视频、车辆、孪生或配时算法，而是这些模块缺少统一的运行会话、数据契约与所有权协调。下一阶段应优先解决 CARLA 单一会话/tick owner，再补只读聚合接口；不要先做前端壳子，更不要把 Twin2D 历史事件回放误接成实时数据。
