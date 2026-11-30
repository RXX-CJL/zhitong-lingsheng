# IntersectionWorldState v1 首轮落地记录（2026-11-27）

> 整理：ChatGPT（GPT-6）
> 工程核对与实现：WebCodex
> 目标：把 JunctionPerception 的可迁移机制转化为智瞳灵声现有架构的增量能力，而非整套移植第三方系统。

## 本轮吸收的技术机制

- camera-local observation 与 intersection/site state 分层。
- 摄像头 ID + 本地 track ID 命名空间，避免把各相机局部 ID 误当作路口全局身份。
- 时间戳显式携带 clock/time_source 语义。
- 坐标系显式区分 image pixel 与 camera-local ground plane。
- 位置不确定性、航向、信号相位未知时保持 null / not_mapped，不用检测置信度代替定位误差。
- 交通指标继续复用 LiveTrafficState、FlowCounter、QueueEstimator；不复制推理器或计数器。

## 当前实现边界

WorldState v1 是单摄像头快照适配层：
- 位置不确定性、逐目标定位置信度、航向、信号相位未知时保持 null / not_mapped，不用检测置信度或相机标定置信度冒充逐目标定位置信度与误差。相机标定置信度只放在 camera 元数据上。- 现有 GET /api/realtime/traffic/state 保持原字段，新增 world_state 嵌套对象，向后兼容。
- 已标定时输出 camera-local 米制位置；未标定时只保留图像像素位置，不伪造米制坐标。
- track_key 使用 camera_id + local_track_id 命名空间；不宣称跨摄像头 global ID。
- fusion.mode=single；多摄像头融合未启用。
- heading、position covariance、site frame、signal phase mapping 未具备实测依据，明确为空/未映射。
- CARLA ground truth 不进入 WorldState 输入。

## 管理端呈现

/live 在中央区域将实时视频与空间态势面板左右并列，避免演示时滚动页面才能看到空间状态。面板直接消费同一交通状态 API 的 world_state，以 camera-local ground plane 展示当前帧车辆位置，并呈现标定、时钟、融合和质量边界。CARLA 使用 simulation clock；文件/视频源按媒体时间标记，缺少媒体时间时使用服务端到达时间。它不是 Twin2D 历史事件回放，也不是完整路口地图。

## 验收要求

1. 后端单测验证命名空间、坐标系、时间来源、未标定降级和未知字段不伪造。
2. 既有实时交通状态字段保持兼容。
3. 管理端生产构建通过。
4. 后续真实演示应使用 CARLA 实时相机源或实际摄像头视频，录制 /live 中视频与 WorldState 同步更新的几秒画面。
5. P2 继续扩展动态 CARLA 场景、多随机种子、遮挡重识别和 IDF1/HOTA；WorldState v1 不等于多摄像头融合完成。

## 当前验收结果（2026-11-27）

- 后端专项：`tests/test_world_state.py` + `tests/test_live_traffic_state.py`，6 passed，1 warning。
- 后端全量：`api/tests`，247 passed，58 warnings。
- Python 编译检查：`world_state.py`、`live_state.py`、`realtime_detector.py` 和新增测试通过。- CARLA 标定变换 smoke test：`load_scene` 成功通过兼容旧 key 找到 Town10HD_Opt / cam_A_handbook 标定，`calibration_from_scene` 返回 `camera_params`（h=5.68m、pitch=-23.445°、yaw=179.536°、FOV=90°）。用合成 bbox 底边中点 (640,600) 验证适配器得到 camera-local (5.882m, 约 0m)，WorldState 输出 unit=m、clock=simulation。**这是标定与数据链路冒烟测试，不是实际 CARLA 帧的实时验收，也不代表该点位误差已验证。**
- 管理端生产构建：首次 `npm run build` 成功，316 modules transformed，16.59s；同屏布局调整后再次构建成功，524 modules transformed，最新 6.43s。保留既有依赖注释、Sass legacy API 与 chunk size 警告。- 本轮检查时本机 8001 与 5173 端口均未监听；尚未启动 CARLA 实时源做端到端动态画面验收，因此暂不录制最终演示 GIF。
