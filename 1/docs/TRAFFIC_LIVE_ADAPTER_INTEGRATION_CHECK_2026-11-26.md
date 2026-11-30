# 实时跟踪输出 → 交通流量计数适配验证

- 日期：2026-11-26
- 整理者：ChatGPT（基于当前工作区源码与本轮新增测试；不代表项目负责人本人撰写）
- 性质：独立新增的验证记录，不替换现有架构文档或交接文档。

## 1. 本轮确认的接口关系

当前生产检测循环在 api/realtime_detector.py 中调用：

    self.tracked_vehicles = self.vehicle_tracker.update(
        detections, frame_width, frame_height, frame_ts=_fts
    )

项目当前以 VehicleTracker(use_bytetrack=True) 初始化跟踪器。可用时走 ByteTrackWrapper，不可用时退化为 CentroidTracker。两种轨迹记录都包含交通适配器需要的核心字段：track_id、bbox、class_name、confidence、history。

api/traffic/adapter.py 的 observations_from_tracked_vehicles() 将车辆框底边中点作为图像接触点，读取轨迹历史时间戳，并在标定可用时投影到地面坐标。没有标定时保留图像坐标并附加 UNCALIBRATED 标志，不伪造米制位置或速度。

FlowCounter 可消费适配器产生的 TrackObservation，按显式计数线完成轨迹穿越计数。

## 2. 新增验证

新增测试：api/tests/test_traffic_live_adapter_integration.py

测试路径：

VehicleTracker(ByteTrack) → observations_from_tracked_vehicles → FlowCounter

使用 12 帧连续、缓慢移动的合成车辆检测框穿过已配置的图像计数线，验证：
- ByteTrack 能维持同一 track ID；
- 适配器能读取实际跟踪器输出，而非手工拼装的轨迹字典；
- 车辆穿越计数线时只产生一次 CrossingEvent；
- FlowCounter 快照计数为 1。

执行命令：

    cd E:\outputpi
    ..\.venv\Scripts\python.exe -m pytest tests/test_traffic_live_adapter_integration.py -q

结果：**1 passed, 1 warning in 1.70s**（2026-11-26）。

## 3. 本轮没有证明的事项

本测试是算法/数据契约集成测试，不代表以下工作已经完成：
- 实时检测循环已经调用 traffic adapter；
- 实际摄像头视频已经产生可信的交通流量或排队数据；
- 相机标定和车道/进口几何已经完成；
- QueueEstimator 已在生产实时流中运行；
- Webster 已从实时流量自动生成配时；
- CARLA 信号灯控制或真实路口控制已接通。

当前 traffic 模块仍属于“算法与适配器已有、生产主链路待接入”。不得把本测试描述成实时路口端到端验证。

## 4. 建议的下一步最小接线

1. 在 RealtimeDetector 侧按 source_id/camera_id 管理持久化的 FlowCounter 与 QueueEstimator；不要每帧重建计数器。
2. 仅在新检测帧到达时更新，使用同一帧的 frame_id 与视频时间戳；避免轮询接口重复喂入同一帧。
3. 读取现有场景标注与标定配置，显式传入 adapter；没有有效计数线时返回 UNCOMPUTABLE，没有有效标定时只允许图像空间降级指标。
4. 在交通状态快照中携带 source_id、frame_id、observed_at、quality/status/flags 和窗口长度，避免把过期数据当实时结果。
5. 先新增只读交通状态 API 和独立测试，再接 Web 页面；不要把交通状态混入违规事件 API，也不要把状态建议当作信号控制命令。
6. 在进入 Webster 前增加观测窗口、进口/车道映射、饱和流率来源和过饱和检查；缺项时明确拒绝给出配时方案。

## 5. 工作区保护

本轮仅新增本测试文件与本说明文档；没有改写 realtime_detector.py、vehicle_tracker.py、traffic/adapter.py、路由或前端文件。工程原有未提交变更保持原样。
