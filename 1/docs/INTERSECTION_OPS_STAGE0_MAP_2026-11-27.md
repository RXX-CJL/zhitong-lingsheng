# 智能运行中心阶段 0：UI 区块与现有接口映射

> 日期：2026-11-27
> 范围：只围绕五个工作空间和 `/live` 主链路核对当前源码。仓库存在用户未提交修改；本轮在其基础上追加小范围改动。
> 证据口径：接口与组件为源码静态核对（二级证据）；本轮未启动 CARLA、后端或浏览器，未形成运行行为证据（三级）。

## 工作空间与兼容路由

| 一级工作空间 | 主要入口 | 仍保留的子页/深链接 | 当前入口归组 |
|---|---|---|---|
| 综合总览 | `/` → `Dashboard.vue` | 原路由不变 | 独立一级入口 |
| 智能运行中心 | `/live` → `LiveMonitor.vue` | `/realtime` 重定向；`/ai-detect`、`/ai-trace`、`/twin` 页面路由保留 | 实时主入口为 `/live`；智能识别与事件轨迹复核通过原入口继续访问 |
| 交通分析与优化 | `/statistics` → `Statistics.vue` | `/collab-stats`、`/sind-twin` 保留 | 分析主入口；SinD 仍是数据集真值回放 |
| 事件与智能研判 | `/events` → `EventCenter.vue` | `/violations`、`/violations/:id`、`/events/:id`、`/disagreements`、`/appeals` 保留 | 列表/详情/审核路由归组，不删除详情页 |
| 系统管理 | 管理员 `/settings`；普通用户 `/devices` | `/devices`、`/quota`、`/system-log`、`/about` 保留 | 导航显示同一工作空间名称；路由守卫与 `adminOnly` 保持不变 |

## `/live` 区块 → 当前组件与 API

| 区块 | 现有实现 | 真实边界 / 本轮处理 |
|---|---|---|
| 检测状态、帧数和 FPS | `LiveMonitor.vue` 轮询 `getRealtimeStatus()` → `GET /api/realtime/status` | 复用现有状态；来源显示依据 `source_type`，未返回时显示“状态未报告来源” |
| 主视频 | `LiveMonitor.vue` 使用 `/api/realtime/stream` MJPEG | 保留现有视频 URL、直连后端和回退逻辑；未增加第二条视频流 |
| 当前车辆及告警 | `getRealtimeVehicles()` → `GET /api/realtime/vehicles`；现有 WebSocket `/api/realtime/violations/stream` | 保留轮询/WebSocket 生命周期和事件详情跳转 |
| CARLA 会话状态 | `getCarlaStatus()` → `GET /api/realtime/carla/status` | 本工作区当前源码由 `CarlaSessionCoordinator` 提供会话状态；新增只读状态条和 5 秒轮询 |
| CARLA 连接 | `connectCarla()` → `POST /api/realtime/carla/connect` | 复用现有 coordinator 及 world lease；新增明确的“连接 CARLA”入口。未新增断开、场景生成、信号写控制按钮 |
| 俯视轨迹 | `/twin` → `Twin2D.vue` → `/api/twin/scenes/events/tracks` | 输入是历史事件 replay sidecar；运行中心明确标成事件历史回放并保留入口，没有冒充实时孪生或混入实时主循环 |
| 流量、排队、延误 | `api/traffic/` 有契约和算法 | 当前 `realtime_detector` 主循环没有生产指标接线与运行中心读 API；页面显示“尚未接入”，不填静态值 |
| 统一同步时间轴、四路融合、信号控制 | 当前链路未提供完整数据契约/能力 | 不在本轮伪造 UI 能力或新增控制接口 |

## 阶段 1 与 2 的本轮实现

- `web-admin/src/App.vue` 将侧栏收敛为五个工作空间；详情及旧页面路由未删除。普通用户“系统管理”入口指向既有 `/devices`，管理员指向 `/settings`，未修改路由守卫。
- `web-admin/src/views/LiveMonitor.vue` 将 `/live` 标题更新为“路口智能运行中心”，增加来源、流量指标状态、CARLA 会话、Twin2D 回放边界卡片。
- `web-admin/src/api/index.js` 增加现有 CARLA status/connect 两个 API 封装，没有新增后端端点。
- CARLA 连接只表示后端会话连接成功；不代表实时检测已切到 CARLA，也不代表 CARLA 视频/俯视态势已经联动。

## 运行时链路与缺口

现有视频与检测链路仍是 `LiveMonitor.vue` → `getRealtimeStatus/getRealtimeVehicles` 与 `/api/realtime/stream` → `api/routers/realtime.py` → `realtime_detector`。CARLA 状态/连接链路是 `LiveMonitor.vue` → `getCarlaStatus/connectCarla` → 现有 `/api/realtime/carla/status|connect` → `CarlaSessionCoordinator`。以上为源码调用关系（二级证据），不是本轮浏览器或 CARLA 实测。

本轮未接 CARLA 数据源选择、俯视 world actor 画布或 traffic-state 聚合 API；CARLA 连接与检测数据源选择是两个独立操作。CARLA world 租约也不能约束不使用同一 coordinator 的外部 CARLA 客户端，具体安全边界仍按 `api/carla_session.py` 说明。

## 2026-11-27 后续增量

本节 supersedes 上述“本轮未接 CARLA 数据源选择 / traffic-state API”的阶段快照：后续实现已在原映射基础上接通 CARLA 选择器和实时交通指标。

- `LiveMonitor.vue` 的 CARLA 选项经 `connectCarla()` → `setRealtimeSource({source_type:'carla'})` → 既有 `/api/realtime/start`，进入同一 detector / YOLO / VehicleTracker 路径。
- `realtime_detector` 在 tracker 更新后调用 `LiveTrafficState`；观测来自同帧跟踪结果，并携带 `camera_id`、frame id、时间戳和来源。
- `GET /api/realtime/traffic/state` 向 `/live` 与 `/statistics` 提供同一快照。流量按当前 60 秒固定窗口；缺线/缺 lane/缺标定时按现有 contract 返回降级或不可计算。排队长度只有标定有效时才可能以米输出；停车时间不是控制延误。
- 保留缺口：Twin2D 仍是事件回放；尚无 CARLA world actor→YOLO track 的实时俯视空间转换；当前场景标注为单摄像头语义，尚无可靠的 approach/lane/phase 映射。Webster 与 CARLA A/B 未从实时快照直接驱动。
- 验证：live traffic、traffic flow/adapter/queue、CARLA session、benchmark planner 相关用例 64 passed；前端构建通过。未启动后端、浏览器或 CARLA。

## 验收状态

- [x] 五个一级入口在 App 侧栏中呈现。
- [x] `/live` 保留原实时流、车辆轮询和告警 WebSocket 生命周期。
- [x] `/realtime` 重定向和其他旧路由定义保留；详情路由未删除。
- [x] Twin2D 与 SinD 的数据来源语义没有改写成实时感知。
- [x] 实时交通指标明确标记未接入。
- [ ] 登录角色与旧路由浏览器回归：未执行。
- [x] 前端生产构建：`npm run build` 通过（2261 modules transformed）；仅有 Sass legacy API 和 chunk size 警告。
- [ ] CARLA 连接、浏览器页面行为和运行时资源释放：未实测。
