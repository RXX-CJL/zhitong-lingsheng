# 智瞳灵声：统一系统架构与功能整合设计

> 版本：2026-11-26 v1.0
> 状态：设计基线，尚非功能验收报告
> 编写说明：本文件由 ChatGPT 基于本轮项目源码、现有工程文档和用户讨论整理；不是用户本人撰写。
> 目标：让现有检测、交通流分析、CARLA、数字孪生、信号优化和管理端形成可追溯的完整链路，禁止重复建设和功能孤岛。

---

## 0. 已确认的产品方向与设计决定

### 0.1 产品主线

智瞳灵声的主线仍以 docs/DIRECTION.md 为准：

**使用路口已有摄像头采集交通运行数据，形成交通状态分析和信号配时优化建议，并用 CARLA 做可复现的对照验证。**

它不是电子警察、执法平台或市民举报平台。原有违规识别、事件证据、人工复核等功能保留为已有能力和辅助场景，不再决定整个产品的主方向。

### 0.2 本轮已确认的设计决定

1. **管理端画面：** CARLA 实时视频与俯视数字孪生并排显示。
2. **控制开发顺序：** 先在 CARLA 中完成可验证的信号控制，再设计真实控制器适配；真实设备先只读。
3. **交通运行模式：** 高峰、平峰、深夜三种人工模式，加一个自动识别/自适应模式。
4. **摄像头视角：** 真实路口四个方向的视角由项目负责人实际选择和提供，不再让 AI 自行猜测最优角度。
5. **整合原则：** 现有有效模块优先复用。只有在源码核实后确认缺少能力，才新增模块；新增模块必须说明输入、输出、调用关系和验收方式。

### 0.3 本轮不做的事情

- 不重写现有 YOLO、VehicleTracker、FlowCounter、Webster 或 CARLA 创意工坊。
- 不另建一套与现有管理端平行的独立网站。
- 不把 SinD 数据集轨迹真值冒充智瞳视觉检测结果。
- 不把 CARLA actor 真值作为感知或配时算法输入。
- 不在没有完整相位冲突约束、黄灯/全红清空和故障回退的情况下开放信号控制。
- 不把“页面显示了数据”当成后端链路已经接通。

---

## 1. 当前工程基线：已有资产与真实边界

以下结论来自本轮对当前工作区源码和文档的检查。Graphify 只用于定位，具体行为以源码为准。

### 1.1 实时视频与感知

| 现有资产 | 当前职责 | 整合定位 |
|---|---|---|
| api/realtime_detector.py | 实时数据源、检测循环、帧处理、跟踪、状态与视频输出 | 真实视频感知主入口，优先扩展 |
| api/image_recognizer.py | YOLO 多模型检测 | 继续复用，不另建检测模型入口 |
| api/vehicle_tracker.py | 车辆跟踪 | 继续复用；多摄像头时必须给 track_id 加 camera_id 作用域 |
| api/scene_annotation.py | ROI、停止线、斑马线、车道等人工场景标注 | 作为摄像头几何配置的既有基础 |
| api/speed_calibration.py | 像素/地面坐标标定与速度换算 | 继续复用，不能用默认参数伪造米制数据 |
| api/traffic_event_engine.py | 事件状态机和事件落库 | 保留为辅助事件能力 |
| api/routers/realtime.py | 实时检测接口、状态、MJPEG、CARLA 接口 | 现有接口基础，后续统一封装 |

当前管理端 LiveMonitor.vue 使用 /api/realtime/stream 获取 MJPEG，已有实时状态、WebSocket 违规推送和轮询兜底。当前页面的数据源选择器提供视频文件、摄像头/流、本机摄像头；尚未提供 CARLA 作为正式可选项。

realtime_detector.set_source() 本身支持 camera、video、carla。CARLA 分支会复用 routers/realtime.py 的 _get_carla_source()，并挂载一个路侧摄像头。这个能力应接入新运行中心，而不是复制一套视频推流实现。

### 1.2 CARLA 接入与创意工坊

| 现有资产 | 当前职责 | 整合定位 |
|---|---|---|
| api/carla_source.py | CARLA 连接、相机、车辆/行人生成、天气、同步 tick、状态读取 | CARLA 适配层基础 |
| api/routers/realtime.py | /api/realtime/carla/status、connect、spawn、next-scene、actors | 现有管理 API 基础 |
| scripts/run_carla_benchmark.py | CARLA 场景运行与感知评测入口 | 离线可复现实验入口 |
| api/carla_benchmark.py | 感知记录、真值分离、匹配评价 | 感知评测能力 |
| carla/仿真输出/场景快照/last_session.json | 创意工坊保存的场景快照 | 必须继续复用的场景配置 |
| carla/启动CARLA创造工坊.bat | 现有工坊启动入口 | 不另造场景编辑器 |

已检查的 last_session.json 是 carla_creator_workshop_scene_v2，地图为 Town10HD_Opt，包含天气、车辆/道具配置、信号灯配置和一个相机位姿（1600×900、FOV 95）。其中 traffic_lights.group_actor_ids 当前为空数组。它不是四方向摄像头配置，也尚未提供完整的路口相位映射。

api/carla_source.py 已能读取 CARLA 世界中的红绿灯状态；但通用的多相位信号控制接口尚不存在。当前 set_state(Red) 的写入用法出现在闯红灯演示专用线程中，不能当作通用相位控制器。后续必须新增有安全约束的控制适配器，而不是把该演示逻辑直接扩展成任意控制接口。

还需注意两个现有边界：

- get_traffic_lights() 遍历 CARLA 世界中的红绿灯；get_actors_state() 只返回当前 CarlaSource 实例管理的车辆/行人池。若场景由工坊或其他客户端生成，不能假设 /carla/actors 返回世界内全部车辆。评测已有 get_all_actors_state() 可读取世界全部车辆/行人，二者语义必须区分。
- CARLA 同步模式只能有明确的 tick 所有者。实时检测与离线 benchmark 若同时操作同一个 world，可能争抢 tick 或重复推进场景。新运行中心必须有运行会话协调，不能让两个任务同时成为仿真主控。

### 1.3 交通状态与配时算法

现有 api/traffic/ 已具备相当多可复用能力：

- contracts.py：Validity、CameraCalibration、Lane、CountingLine、IntersectionGeometry、TrackObservation、MovementCount、QueueMetric、DelayMetric、Phase、SignalPlan、ExperimentRun 等数据契约。
- geometry.py：图像/地面几何计算、点线多边形和投影。
- adapter.py：现有 tracker / scene_annotation 到交通契约的适配。
- flow_counter.py：有向计数线穿越、去重、轨迹 ID 接力、分窗口流量统计。
- queue.py：排队车辆数、队列长度和停车时间估计；无有效标定时不会伪造米制长度。
- webster.py：Webster 单点配时计算；过饱和或约束无解会返回不可计算原因。
- sim/：固定、Webster、感应和自适应等确定性仿真实验能力。
- benchmark_planner.py：把 CARLA benchmark 的 perception.jsonl 转成 TrackObservation，复用 FlowCounter，再构造 WebsterInputs，输出 signal_plan.json。

当前交通状态模块尚未接入 realtime_detector 的生产主循环。benchmark_planner 是离线文件规划器，不是实时控制器；当前几何输入主要按单路相机配置解析，不能直接视为四摄像头实时融合系统。若缺计数线、有效车道、相位、饱和流率或足够观测窗口，它会明确降级或拒绝生成方案，这是必须保留的工程规则。

### 1.4 数字孪生和既有管理端

| 现有资产 | 当前数据源/职责 | 不应误解为 |
|---|---|---|
| web-admin/src/views/LiveMonitor.vue，路由 /live | 实时检测视频、状态和事件 | 不是 CARLA 多视角控制中心 |
| web-admin/src/views/Twin2D.vue，路由 /twin | 事件 sidecar + 单目反投影 + 地面轨迹，用于事件复核 | 不是当前实时全路口数字孪生 |
| web-admin/src/views/SindTwin.vue，路由 /sind-twin | SinD 轨迹真值、信号时序和地图回放 | 不是本系统 YOLO 实时检测，也不控制信号机 |
| web-admin/src/App.vue | 现有导航、布局、页面标题和权限入口 | 不能另建平行管理端 |
| web-admin/src/api/index.js | 统一 Axios 请求封装 | 当前尚无完整 CARLA/交通运行中心 API 封装 |
| web-admin/src/stores/auth.js | 当前可见的 Pinia auth store | 尚无统一交通运行状态 store |

SinD 页面必须继续显示数据集真值、相位未映射具体进口、离线回放等边界。SinD 的非商业许可和引用要求也必须保留。后续可以把它作为算法回放/历史对照入口，但不能与 CARLA 实时感知数据混为一谈。

---

## 2. 目标架构：统一业务状态，不做巨型单体

目标不是让所有代码写进一个文件，而是让所有模块围绕同一个路口配置、同一套数据契约和明确的运行会话协作。

### 2.1 目标数据流

1. 数据源适配：真实摄像头 / 视频 / CARLA 摄像头。
2. 感知：复用 image_recognizer 和 VehicleTracker，产生逐摄像头观测。
3. 空间归一化：复用 scene_annotation、speed_calibration 和 traffic.geometry，将像素点映射到摄像头地面坐标，再转换到路口统一坐标。
4. 多摄像头关联：对跨画面重复出现的车辆做关联；track_id 必须带 camera_id 作用域，不能直接假定不同相机的 track_id 全局唯一。
5. 交通状态：复用 FlowCounter、QueueEstimator 和现有契约，形成按进口/车道/转向的流量、排队和停车指标。
6. 信号观测：读取 CARLA/真实控制器状态，同时使用视觉识别做灯色交叉核验。
7. 决策：复用 Webster 和现有仿真控制器，生成候选方案；策略层只消费带质量状态的数据。
8. 安全验证：检查相位冲突、黄灯、全红、最小绿、行人清空时间和故障回退。
9. 执行适配：第一阶段只执行 CARLA；真实设备先只读，后续经授权再讨论控制。
10. 评价与报告：CARLA 真值只用于实验评价，不回流感知/规划输入；同场景、同随机种子做 A/B。

### 2.2 统一的核心对象

优先扩展现有契约，不另起互不兼容的 DTO。

| 核心对象 | 主要字段/职责 | 复用或扩展 |
|---|---|---|
| IntersectionConfig | intersection_id、地图/路口坐标系、进口道、车道、转向、几何版本 | 以 IntersectionGeometry 为核心扩展 |
| CameraConfig | camera_id、approach_id、方向、视频源、分辨率、机位、标定、ROI、启用状态 | 复用 scene_annotation / CameraCalibration |
| SignalGroupConfig | group_id、控制器/Actor 映射、服务进口和转向、冲突关系 | 基于 Phase / SignalPlan 扩展 |
| TrackObservation | track_id、camera_id、时间戳、帧号、bbox、image_xy、ground_xy、置信度、质量标记 | 直接复用现有契约并补充相机作用域 |
| SignalObservation | state、phase_id、remaining_s、source、observed_at、quality、controller_health | 新增统一观测契约 |
| TrafficStateSnapshot | 时间窗、各进口流量、队列、停车时间、饱和状态、有效性 | 组合 MovementCount / QueueMetric / DelayMetric |
| TrafficDemandProfile | peak/off_peak/night/auto、各方向到达率、转向比例、行人需求、车辆类型比例 | 新增配置对象 |
| ControlPolicy | fixed/webster/actuated/adaptive、参数和安全约束 | 复用 Webster 与 sim/controllers 的思路 |
| SignalPlan | 相位、绿/黄/全红、周期、来源、警告 | 复用现有 SignalPlan |
| ExperimentRun | 场景、seed、交通需求、感知条件、策略、指标和状态 | 复用现有 ExperimentRun |

所有观测和指标都应携带来源、时间、质量状态和适用坐标空间。缺数据时返回不可计算原因，不能填 0 假装正常。

---

## 3. 四方向摄像头与路口几何

### 3.1 摄像头配置原则

真实路口按北、南、东、西四个进口方向建立四个逻辑摄像头位。方向命名以现场确认的路口坐标为准，不根据画面推测罗盘方向。

每个摄像头至少记录：

- camera_id、intersection_id、approach_id。
- 视频源类型与地址/设备标识。
- 图像宽高、帧率、旋转/镜像信息。
- 机位高度、俯仰、偏航、滚转（可获取时）。
- 标定方式、单应矩阵、标定残差和置信度。
- 停止线、车道多边形、计数线、排队区域、信号灯 ROI。
- 配置版本、生效时间、人工确认状态。

用户提供现场视角后，应由管理端标定工具逐路配置。AI 可以辅助建议 ROI，但不能未经确认自动决定车道和停止线。

### 3.2 多摄像头坐标与去重

每路摄像头先完成自身图像到地面坐标的标定，再通过至少两个可靠公共地面控制点或其他可验证方法转换到统一 intersection 坐标系。

不同摄像头的局部 track_id 不可直接比较。初期优先通过摄像头负责的进口区域和计数线划分统计责任，避免重叠区域重复计数；之后再引入跨摄像头轨迹关联。未验证跨摄像头关联前，不得把四路检测数简单相加当作路口总流量。

### 3.3 CARLA 四向视角

CARLA 也应由一个 CarlaSource/运行协调器管理同一 world，在同一个仿真 tick 下采集多个 camera sensor。不能为四路视频创建四个独立 world tick 主控。

现有 attach_camera 是单摄像头入口，现有环境变量机位也只代表一个相机。后续应在现有 CarlaSource 上增加 camera registry / 多传感器管理，而不是复制四份 CarlaSource。

---

## 4. 信号灯状态：控制器主通道 + 视觉辅助通道

### 4.1 双通道状态

- 主状态通道：CARLA TrafficLight API 或真实信号控制器/平台接口，提供相位、灯色、时间和设备状态。
- 视觉辅助通道：摄像头识别灯具实际显示颜色、熄灭、遮挡和异常。
- 一致性检查：比较两路状态、时间戳和映射关系，输出一致、冲突、过期、不可用等状态。

“控制器下发绿灯”不等于“灯具实际亮绿灯”；“视觉看见绿灯”也不等于控制器真实相位就是绿灯。必须同时记录来源和时间，不能把预测剩余时间冒充控制器实测剩余时间。

### 4.2 CARLA 阶段

CARLA 先实现信号灯 Actor 到 SignalGroupConfig 的显式映射。工坊快照当前 group_actor_ids 为空，需在工坊/管理端标注并保存映射，不能按 Actor ID 顺序猜方向。

多相位控制必须包含：

- 明确的相位组和服务进口/转向。
- 相位冲突矩阵。
- 绿灯最小/最大时长。
- 黄灯过渡。
- 全红清空时间。
- 行人过街和清空时间。
- 当前相位、切换原因、计划与实际状态日志。
- 控制器异常、仿真中断或状态不确定时的安全回退。

不允许管理端直接对任意 Actor 发任意 set_state 指令。必须由统一 SignalController 校验方案后执行。

### 4.3 真实设备阶段

真实控制器先做只读适配：读取相位、灯色、剩余时间（若设备真实提供）、故障码和通讯健康。协议、权限和厂商差异逐设备确认。

真实路口控制仍以优化建议和人工决策为当前产品边界。任何后续写控制试点都需要授权、设备侧安全联锁、独立故障回退和人工接管；不能把 CARLA 可控等同于真实设备可控。

---

## 5. 交通模式与控制策略必须解耦

### 5.1 交通需求模式

| 模式 | 交通需求配置 | 主要观测目标 |
|---|---|---|
| 高峰期 | 高到达率、方向不均衡、转向比例、行人需求和突发流量可配置 | 排队溢出、延误、通行能力 |
| 平峰期 | 中等流量、方向变化较缓 | 空放绿灯、平均延误和效率 |
| 深夜期 | 低流量、间歇到达、可能出现长时间无车 | 无效等待、需求响应和安全约束 |
| 自动模式 | 依据连续观测窗口中的到达率、排队、占有率等判断需求档位 | 自动识别置信度、模式切换滞回和稳定性 |

每种模式要有独立、可复现的参数文件，包含车辆到达率、方向比例、左直右比例、车辆类型、行人需求、持续时间、seed 和变化曲线。当前 spawn_vehicles(n) 主要是随机生成数量，不等于已经实现按进口和转向控制的交通需求场景。

自动模式应有最短驻留时间、阈值滞回和人工覆盖，避免高峰/平峰之间频繁抖动。

### 5.2 控制策略

控制策略是另一条维度：

- fixed：固定周期基线。
- webster：根据有效流量静态计算候选配时。
- actuated：根据检测需求延长或跳过允许的相位。
- adaptive：根据交通状态和约束持续调整。

例如“高峰 + Webster”和“深夜 + 感应控制”都应是合法组合。不能把高峰模式硬编码成某一个控制算法。

Webster 是静态设计方法，不应被描述为实时自适应算法。实时控制策略应与现有确定性仿真中的控制器实现和实验结果保持一致。

### 5.3 深夜节能和特殊优先

深夜低流量的目标是减少无需求时的空放和等待，不是把信号灯直接熄灭。必须保留必要的安全相位、最小绿灯、黄灯/全红、行人过街和非机动车保护。若研究亮度节能，需要设备本身支持且符合规范。

特殊优先应由可信的优先请求触发，例如经授权的紧急车辆或公交优先，而不是仅凭“某方向人少”就随意切换。所有优先请求必须经过相位冲突和清空时间验证。

---

## 6. 管理端整合方案

### 6.1 新页面定位

新增页面建议命名为“路口智能运行中心”，建议路由 /intersection-ops。它是现有管理端的统一操作入口，不是新建独立前端。

布局采用本轮已确认的“实时视频 + 俯视数字孪生并排”：

1. 顶部运行状态：路口、数据源、CARLA 连接、检测状态、当前模式、控制策略、数据新鲜度。
2. 左侧/主区域视频：当前主视角与四向摄像头切换；后续支持四路画面同时查看。
3. 右侧/主区域俯视孪生：车辆位置、轨迹、进口方向、队列、停止线和相位组。
4. 模式控制区：高峰、平峰、深夜、自动；展示当前生效参数。
5. 信号状态区：当前相位、控制器状态、剩余时间来源、视觉一致性、异常。
6. 优化区：当前方案、候选方案、有效性/降级原因、人工确认、A/B 实验入口。
7. 运行日志：场景、配置版本、seed、控制命令、异常和人工接管记录。

页面应优先使用现有设计系统、导航、权限和组件。减少装饰性渐变、发光卡片、虚构数字和 AI 风格文案，整体接近专业交通控制/工业监控软件。

### 6.2 现有页面如何复用

- LiveMonitor：复用实时视频、状态、事件推送和视频接入逻辑；不要复制第二套 MJPEG 推流。
- Twin2D：复用单目反投影和轨迹表达中可抽取的组件/几何逻辑；保留事件复核页面，不把它直接改成实时页面。
- SindTwin：保留数据集回放与算法参考入口，清楚显示真值来源和许可；不作为实时车辆感知来源。
- EventCenter / EventDetail：保留事件和证据链入口；可从运行中心跳转查看异常事件。
- Settings / DeviceList：复用设备与权限管理，不在新页面再造一套设备管理。
- web-admin/src/api/index.js：新 API 封装集中到统一请求层；禁止页面各自拼接接口、各自维护重复状态。
- Pinia：当前可见 store 只有 auth.js。只有当运行中心、监控和孪生确实需要共享运行会话状态时，再新增一个明确职责的 intersection/runtime store，不要把所有业务塞进 auth store。

### 6.3 后端接口策略

初期通过适配层复用已有 /api/realtime、/api/twin 和 CARLA 能力；稳定后再逐步收敛到以 intersection_id 为主键的统一业务 API。

建议后续接口域（设计建议，非当前已实现接口）：

- GET /api/intersections：路口配置列表。
- GET /api/intersections/{id}/runtime：统一运行状态。
- GET /api/intersections/{id}/cameras：四路摄像头状态和配置。
- GET /api/intersections/{id}/traffic-state：流量、队列、延误和有效性。
- GET /api/intersections/{id}/signals：控制器/视觉双通道信号状态。
- GET /api/intersections/{id}/plans：候选与历史配时方案。
- POST /api/intersections/{id}/simulation/start|stop：CARLA 仿真会话控制。
- POST /api/intersections/{id}/mode：设置交通需求模式。
- POST /api/intersections/{id}/policy：设置仿真控制策略。
- POST /api/intersections/{id}/plans/{plan_id}/apply：仅 CARLA 适配器，经过安全校验后应用。
- GET /api/intersections/{id}/experiments：实验与 A/B 结果。

不要为了接口命名先造空路由。每个端点必须对应真实服务、真实数据和测试。CARLA 控制写接口必须与真实控制器只读接口隔离。

---

## 7. CARLA 运行会话与实验协议

### 7.1 单一仿真会话所有者

新增运行中心前先明确 CARLA 会话生命周期：连接、地图、场景、天气、车辆生成、摄像头、tick、信号控制、停止和清理。所有模块通过一个运行协调器访问同一 CarlaSource/world。

同一个 world 同一时刻只允许一个 tick 所有者。实时检测、benchmark 和 A/B 实验需要互斥或使用明确的独立 world/端口。不得通过多个客户端同时 world.tick() 来“共享实时画面”。

### 7.2 场景配置复用

继续读取现有创意工坊 v1/v2 场景配置。新增字段必须保持旧配置向后兼容：

- intersection_id / scenario_id。
- cameras[]：四向或更多相机的位姿、分辨率、FOV、用途。
- traffic_lights.groups[]：Actor 映射、进口方向、服务车道和相位。
- demand_profile：各进口到达率、转向比例和行人需求。
- phase_plan：相位顺序、绿/黄/全红、冲突约束。
- seed / weather / map / vehicles / props。

工坊仍负责地图、机位、车辆、道具和场景编辑；管理端负责运行、监控、配置选择和实验。不要另造一个与工坊不兼容的场景编辑器。

### 7.3 A/B 实验

基线方案和优化方案必须使用相同场景、需求配置、seed、warmup 和仿真时长。每次运行保存场景配置哈希、模型版本、几何版本、相位配置、策略版本和运行日志。

主要评价指标：

- 平均延误、平均等待和停车时间分布。
- 平均/最大排队车辆数与队列长度。
- 各进口通行量和公平性。
- 空放绿灯比例、相位切换次数。
- 车辆通过率、拥堵溢出和异常事件。
- 算法计算耗时与控制动作次数。

CARLA 真值可用于计算实际等待、队列和通行结果，但绝不能作为智瞳感知或配时算法输入。报告必须区分视觉观测、CARLA 真值、规划建议和实际执行方案。

---

## 8. 分阶段实施与验收门槛

| 阶段 | 目标 | 主要复用资产 | 完成门槛 |
|---|---|---|---|
| 0. 基线冻结 | 确认接口、配置和当前行为 | DIRECTION、ARCHITECTURE、HANDOFF、Graphify | 现有能力、风险和数据源边界有文档 |
| 1. 运行中心骨架 | 管理端显示 CARLA 视频 + 俯视孪生、状态、模式 | LiveMonitor、Twin2D、现有 CARLA API | 页面使用真实接口；无伪造实时数据 |
| 2. CARLA 会话协调 | 单一连接、场景、相机、tick 和生命周期 | CarlaSource、工坊 v2、benchmark | 无双 tick；运行停止/重启可恢复 |
| 3. 四向摄像头配置 | 四路摄像头注册、人工标定、统一坐标 | scene_annotation、speed_calibration、traffic contracts | 每路配置可保存、校验、版本追踪 |
| 4. 实时交通状态 | 检测/跟踪到流量、队列和延误 | YOLO、VehicleTracker、FlowCounter、QueueEstimator | 实时数据链路通过真实视频/仿真验证，质量状态正确 |
| 5. 信号双通道 | CARLA 灯态 + 视觉交叉核验 | get_traffic_lights、现有灯色识别 | 信号组映射经人工确认，异常状态可解释 |
| 6. CARLA 多相位控制 | 固定基线与候选配时安全执行 | Webster、SignalPlan、CARLA adapter | 冲突矩阵、黄灯/全红、最小绿和故障回退测试通过 |
| 7. 模式与自适应 | 三种人工需求模式 + 自动识别 | CARLA 生成器、traffic.sim 控制思想 | 同 seed 可复现；自动模式有滞回和人工覆盖 |
| 8. A/B 评价 | 同场景同需求同 seed 对比 | ExperimentRun、CARLA benchmark、报告 | 至少多个 seed；结果可复现，数据源隔离 |
| 9. 真实路口只读 | 接入真实摄像头和信号控制器状态 | camera adapter、controller read adapter | 协议、时钟、状态新鲜度和视觉冲突有验证 |
| 10. 授权试点评估 | 讨论是否允许真实设备写控制 | 安全审查、设备厂商接口 | 另行授权；不得由本设计文档自动开放 |

### 第一轮建议的实际开发顺序

优先完成阶段 1 和阶段 2 的设计拆分与最小接线：先让管理端能看到 CARLA 当前画面、俯视车辆、地图、连接状态和当前模式；再把场景快照和 CARLA 会话统一起来。不要先开发自动控制算法，也不要先做复杂前端动画。

---

## 9. 风险、未验证项与禁止过度宣称

1. 本轮检查时没有证据表明 CARLA Server 正在运行；之前的离线测试通过不代表 CARLA 端到端运行通过。
2. CARLA 感知评测 31 个离线测试通过；API 全量测试曾为 198 passed。具体运行时结果必须以新执行的验证为准。
3. benchmark_planner 目前是文件输入的离线规划器；实时感知到 FlowCounter 的生产接线尚未完成。
4. 目前只有单相机 benchmark 设计，不是四路摄像头融合。
5. CARLA 当前通用信号灯读取已存在，但通用多相位控制、安全过渡和 A/B 评价尚未实现。
6. 工坊快照中的信号灯 group_actor_ids 为空，尚未完成人工方向/相位映射。
7. 当前 /carla/actors 的车辆/行人列表来自 CarlaSource 自身 actor 池，不应误认为完整世界真值；需要评估是否改用 get_all_actors_state。
8. SinD 是离线数据集真值回放，非实时 YOLO 视频，且有非商业许可要求。
9. 四个真实路口摄像头的具体视角、视频协议、信号控制器厂商/协议、授权和数据时钟尚待负责人提供。
10. 真实路口当前仍以只读监测和配时建议为边界。CARLA 仿真中可控不代表真实信号机可控。

---

## 10. 工程协作与防孤岛约束

所有参与者（ChatGPT、Claude Code、DSH、反重力及其他辅助工具）遵守：

1. 先读 docs/DIRECTION.md、docs/ARCHITECTURE.md、docs/HANDOFF.md、docs/AI_ENGINEERING_INDEX.md，再检查相关源码。
2. 新功能先搜索已有实现；优先复用，避免重复检测器、重复数据契约、重复页面和重复场景编辑器。
3. 新模块必须说明输入、输出、调用者、被调用者、状态归属、错误降级和测试。
4. 页面不得用假数据伪装真实连接；未接通显示“未接入/不可用/等待配置”。
5. 所有指标有状态和原因；未标定不输出米制结果，未映射不猜进口方向。
6. CARLA 真值与视觉感知严格分离；真实控制器读写与仿真控制器严格隔离。
7. 统一 intersection_id、camera_id、approach_id、lane_id、signal_group_id、phase_id 和 schema_version。
8. 修改代码后运行相关测试；修改架构或模块边界后更新架构文档和 Graphify 工程地图。
9. 不清理、不重置、不 stash、不覆盖用户已有未提交改动；没有明确要求不提交、不推送、不部署。
10. 任何“完成”声明都要附命令输出、接口响应、测试结果或实际画面证据，并明确验证范围。

---

## 11. 当前最重要的下一步

1. 让 Claude/DSH 阅读本设计与 HANDOFF，先核对是否存在遗漏的已有 CARLA 工坊接口/信号控制能力。
2. 在不改旧功能的前提下，形成阶段 1 的接口映射表：新运行中心各区域分别读取哪个现有 API，缺口是什么。
3. 明确 CarlaSource 的唯一会话所有者和多摄像头 sensor registry 方案。
4. 等负责人提供四个方向的真实摄像头视角后，再定 CameraConfig 和统一坐标标定方案。
5. 实际启动 CARLA，先完成一个场景、一台路侧相机的端到端 smoke test；确认后再扩展四相机和信号控制。

**最终判断：** 智瞳下一阶段最有价值的工作不是堆叠更多 AI 功能，而是把已经存在的感知、几何、流量、孪生、仿真和配时能力接成一条有数据溯源、有安全边界、有可复现实验的完整链路。
