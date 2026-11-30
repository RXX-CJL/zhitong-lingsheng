# 路口级 WorldState v1：研究驱动的数据契约提案

> 日期：2026-11-27  
> 作者：ChatGPT（GPT-6），基于公开技术调研与 WebCodex 对智瞳灵声现有源码的只读核对  
> 状态：研究提案，**未实现、未授权改代码**  
> 参照：JunctionPerception 的 camera observation / site_state；智瞳灵声现有 `api/traffic/contracts.py`、`adapter.py`、`live_state.py`、`flow_counter.py`、`queue.py`、`benchmark_planner.py`。

---

## 1. 为什么需要这个契约

目前智瞳灵声的实时主链路已经能把单摄像头跟踪结果转为交通指标，但多摄像头场景下缺少统一的“路口级状态所有者”。

如果让每个摄像头各自输出车辆位置，再由前端或统计页临时拼接，会出现：
- 不同摄像头 local track_id 冲突；
- 两路摄像头在不同时间的观测被误认为同时发生；
- 同一辆车被重复计数；
- 不同摄像头 homography 的地面坐标不在同一坐标系；
- 远距离定位误差被隐藏；
- 遮挡后的旧位置继续显示，却没有说明它是外推状态；
- 摄像头离线或标定漂移时仍然输出看似正常的米制数据。

因此建议增加一个明确的路口级 WorldState。它不是新检测器，也不是新前端页面，而是连接现有 detector、tracker、traffic analytics 和未来 BEV 的中间数据层。

## 2. 设计原则

1. **一个路口只有一个 site frame。** 所有摄像头观测在进入路口指标计算前都必须转换到该坐标系。
2. **每个对象保留 camera-local ID 和 global ID。** 本地 ID 永不丢弃；全局 ID 只在关联证据足够时合并。
3. **时间戳带时钟语义。** media、capture、arrival、simulation 不可混用；时间不兼容时进入 unfused。
4. **未知就是 null。** 不知道速度、航向、尺寸、米制位置时不写 0，不把检测置信度当定位精度。
5. **不确定性可传递。** 至少为地面位置保留协方差或等价误差字段。
6. **WorldState 是唯一动态交通状态源。** 页面、指标、分析和 BEV 读取它，不各自重新融合。
7. **统计和优化仍有质量门槛。** 低质量数据可以展示，但不能默默参与配时优化。
8. **真值只用于评估。** CARLA actor ground truth、数据集真值和 oracle 轨迹不进入生产规划输入。
9. **保持单摄像头兼容。** 第一版允许一个摄像头直接产生 single 模式 WorldState，不要求一次性完成多摄像头融合。
10. **不控制真实信号机。** WorldState 先为分析和配时建议服务。

## 3. 推荐的数据分层

```
Camera Frame
  ↓
现有 YOLO / detector
  ↓
现有 VehicleTracker（camera-local ID）
  ↓
CameraObservation（每相机独立观测）
  ↓
Camera Calibration + Camera-to-Site Transform
  ↓
IntersectionWorldModel
  ├─ clock alignment
  ├─ local ID → global ID association
  ├─ position / velocity fusion
  ├─ track lifecycle（tracked / coasting / lost）
  └─ camera health / fusion quality
  ↓
IntersectionWorldState（唯一动态状态）
  ├─ FlowCounter
  ├─ QueueEstimator
  ├─ Stop-time / Delay estimator
  ├─ Signal phase mapping
  └─ Webster / later adaptive planner
  ↓
/live /statistics /BEV /experiment logs
```

### 3.1 CameraObservation：每路摄像头的局部观测

当前 `TrackObservation` 已有 track_id、ts、frame_id、class_name、bbox、confidence、ground_xy、image_xy、ground_confidence、speed_mps、camera_id 和 flags。它可以作为 CameraObservation 的迁移起点。

建议在适配层增加：
- `site_id`、`camera_id`、`local_track_id`；
- `frame_id`、`timestamp_ns`、`time_source`；
- `source_type`（live / carla / replay / dataset / oracle）；
- `image_contact_point`（bbox 底边中点或底部关键点）；
- `camera_ground_xy` 与 `site_xy`，避免混淆相机地面坐标和路口坐标；
- `velocity_site_mps`、`heading_rad`，未知时为 null；
- `position_covariance_m2`，至少 2×2；
- `calibration_version`、`calibration_validity`；
- `detection_confidence` 和 `localization_confidence` 分开；
- `validated_region` / `quality_flags[]`。

### 3.2 CameraCalibration 与 site frame

建议分成两步变换，不要把每路摄像头的地面投影矩阵直接假定为同一世界坐标：

```
image pixel (u, v)
    ↓ H_camera_px_to_ground
camera ground frame (x_c, y_c)
    ↓ T_site_from_camera_ground
site frame (x_s, y_s)
```

- `H_camera_px_to_ground`：现有 homography，适用于近似平面路面。
- `T_site_from_camera_ground`：把每个相机地面局部坐标变换到统一路口坐标；可先用 2D similarity/rigid transform，复杂场景再扩展。
- `site_frame`：记录原点、轴方向、单位、地图锚点和版本。
- `calibration_quality`：控制点数量、RMS、覆盖区域、验证状态、有效时间。
- 相机变焦、云台移动、安装角变化或地图版本变化时，必须使旧标定失效或进入 degraded。

当前 `CameraCalibration` 已有 homography、rms_m、calibrated、confidence；但它还不能独立表达“相机地面 frame → 统一 site frame”的变换。

## 4. IntersectionWorldState v1 建议结构

以下是结构草案，不是现有 API 的真实返回值，也不是已经写入代码的 schema。

```json
{
  "schema": "intersection_world_state",
  "schema_version": "1.0",
  "site_id": "carla_town03_junction_01",
  "run_id": "run_20261127_001",
  "seq": 18420,
  "t_ns": 1732700000000000000,
  "clock": "simulation",
  "source_type": "carla",
  "coordinate_frame": {
    "id": "site_local_enu",
    "unit": "m",
    "origin": "declared_site_anchor",
    "x_axis": "east",
    "y_axis": "north",
    "z_axis": "up"
  },
  "fusion": {
    "mode": "single",
    "reason": null,
    "fresh_camera_count": 1,
    "stale_camera_count": 0
  },
  "cameras": [
    {
      "camera_id": "north_cam_01",
      "state": "ok",
      "time_source": "simulation",
      "time_offset_ms": 0,
      "lag_ms": 0,
      "frame_id": 18420,
      "calibration_version": "calib_v3",
      "calibration_status": "ok",
      "last_observed_t_ns": 1732700000000000000
    }
  ],
  "road_users": [
    {
      "global_id": "north_cam_01:track:42",
      "class": "car",
      "status": "tracked",
      "position": {"x": 12.4, "y": 8.7, "z": null},
      "position_covariance_m2": [0.16, 0.01, 0.01, 0.25],
      "velocity": {"vx": 2.1, "vy": 0.3},
      "speed_mps": 2.12,
      "heading_rad": 0.14,
      "length_m": null,
      "width_m": null,
      "detection_confidence": 0.91,
      "localization_confidence": 0.72,
      "validated": true,
      "first_seen_t_ns": 1732699998000000000,
      "last_observed_t_ns": 1732700000000000000,
      "observed_by": [
        {
          "camera_id": "north_cam_01",
          "local_track_id": 42,
          "frame_id": 18420,
          "t_ns": 1732700000000000000
        }
      ],
      "quality_flags": []
    }
  ],
  "signals": [
    {
      "signal_id": "north_through",
      "state": "red",
      "confidence": 0.96,
      "observed_by": ["north_cam_01"],
      "phase_id": null,
      "mapping_status": "unmapped"
    }
  ],
  "traffic": {
    "window_s": 60,
    "lanes": [],
    "flow_counts": [],
    "queue_metrics": [],
    "stop_time_metrics": []
  },
  "quality": {
    "status": "degraded",
    "reason": "single-camera mode; global cross-camera association not active",
    "flags": ["SINGLE_CAMERA"]
  }
}
```

注意：
- 上述时间戳只是 schema 示例，不是当前项目真实时间。
- `global_id` 示例使用 camera_id + local ID 命名空间，单摄像头模式可保证不冲突；多摄像头融合后由 WorldModel 维护。
- `position_covariance_m2` 示例数值仅展示字段形状，不能作为真实误差或默认参数。
- `phase_id=null` 是有意的：看见红灯不等于知道该信号灯属于哪个进口/相位。

## 5. 状态与降级语义

### 5.1 Fusion mode

| mode | 含义 | 允许做什么 |
|---|---|---|
| `single` | 只有一个有效摄像头或单摄像头路口 | 单摄像头流量/队列；不宣称跨相机全局融合 |
| `fused` | 摄像头时钟兼容、坐标已校准、匹配证据充分 | 统一车辆状态与去重后的路口级指标 |
| `unfused` | 时间或空间条件不满足，或匹配存在不可消解歧义 | 分相机显示；不做跨相机身份合并和重复去重 |

### 5.2 Track lifecycle

- `tracked`：当前时间窗内有真实相机观测。
- `coasting`：短时未观测，但允许基于运动模型外推；必须同时增长协方差，并显示最后观测时间。
- `lost`：超过配置保留时间，不再参与当前流量/排队指标。
- global_id 在同一 run 内不复用；回放 seek、loop 或重启时 run_id 变化。

### 5.3 Quality

所有米制指标都应继承相机标定和对象定位质量：
- `ok`：几何和数据质量满足计算条件。
- `degraded`：可以展示/计数，但精度或条件不满足完整要求。
- `uncomputable`：不能可靠计算，必须给 reason。
- detection confidence 不能替代 localization covariance。
- `unknown` 不得被替换为 0。

## 6. 交通指标如何接入

当前 `FlowCounter`、`QueueEstimator` 和 `Webster planner` 不需要推倒重来。

推荐迁移顺序：
1. 单摄像头：将现有 TrackObservation 转为 CameraObservation，再包装为 `fusion.mode=single` 的 WorldState。
2. 指标层先继续使用现有 FlowCounter / QueueEstimator；只把输入 ID 改成命名空间安全的 global_id。
3. 多摄像头：只有 WorldModel 已完成时间对齐和身份关联后，才把去重后的全局轨迹送入指标层。
4. queue count、flow count 只统计 global_id，避免同一车辆被两路摄像头重复计算。
5. 米制队列长度仍要求可靠标定、停止线和车道几何；world model 不会自动补齐缺失几何。
6. stop_time 与 control_delay 继续分开；不能因为有了 WorldState 就把停车时间改名为控制延误。
7. Webster 输入仍然只来自感知生成的 traffic metrics；CARLA ground truth 仅用于离线评估。

## 7. 推荐的最小可行实现边界

**第一版只做单摄像头 passthrough，不先做 ReID、不先做 3D occupancy。**

交付：
- schema 定义与序列化测试；
- 单相机 CameraObservation adapter；
- site frame 元数据与坐标声明；
- WorldState builder（single 模式）；
- 将当前 LiveTrafficState 嵌入 WorldState；
- API 暂时保持现有 `/api/realtime/traffic/state` 兼容；
- 前端可选展示一张最简 BEV，但不新增一级工作空间。

第二版才做：
- 两路 CARLA 摄像头；
- camera clock offset；
- site frame transform；
- global ID association；
- covariance-aware matching；
- coasting / stale / unfused。

## 8. 必须通过的验收实验

| 场景 | 验收点 | 不能发生的错误 |
|---|---|---|
| 单摄像头正常 | 输出 WorldState，旧流量/队列结果一致 | 迁移导致旧指标口径漂移 |
| 两摄像头重叠 | 同一辆车只保留一个 global_id | 重复计数或错误合并 |
| 部分视野重叠 | 轨迹 handoff 使用道路拓扑、时空和外观证据 | 仅凭颜色/类别合并 |
| 时钟偏移 | offset 估计/配置后状态对齐 | 不同时间观测直接融合 |
| 摄像头 stale/offline | 状态降级，停止使用过期观测 | 旧车辆位置持续伪装实时 |
| 遮挡 | 短时 coasting 并扩大不确定性 | 无限外推、误报精确位置 |
| 标定漂移 | 验证残差异常，进入 degraded/unfused | 继续输出可信米制数据 |
| 远距离目标 | 误差按距离分层 | 只报一个全局平均值掩盖远端失败 |
| 目标身份歧义 | 不合并并记录 ambiguity | 为了画面完整强行合并 |
| CARLA 真值评估 | 真值只用于评估 | ground_truth 进入 planner 输入 |

## 9. 与 JunctionPerception 的对应关系

| JunctionPerception 概念 | 智瞳灵声现状 | 建议 |
|---|---|---|
| camera observation schema | TrackObservation + adapter | 扩展时间语义、定位不确定性、标定版本 |
| site frame / homography | CameraCalibration + geometry | 新增 camera-ground → site transform |
| site world model | 尚未形成多摄像头 manager | 新增独立 WorldModel，不塞进前端 |
| global IDs | 当前 tracker ID 与局部 track handoff | 保留 local ID，新增 global ID |
| clock alignment | ts / frame_id 已存在，跨相机时钟未统一 | 明确 media/capture/arrival/simulation |
| camera health | 有实时状态，但不是多相机 freshness contract | 增加 ok/stale/offline 与 lag |
| covariance / uncertainty | 有 confidence / validity / flags，缺位置协方差 | 分离检测置信度与定位误差 |
| lane traffic | FlowCounter / QueueEstimator 已存在 | 改为消费去重后的全局轨迹 |
| BEV renderer | Twin2D 是事件回放 | 新增实时 BEV 时只读取 WorldState |

## 10. 明确不做的事

- 不在本提案阶段修改项目代码。
- 不替换现有 YOLO、VehicleTracker、FlowCounter、QueueEstimator。
- 不把历史事件轨迹或 SinD 真值伪装成实时检测。
- 不把 CARLA ground truth 作为流量或配时规划输入。
- 不在没有相机标定/车道几何时输出米制队列长度。
- 不默认每个新路口都要无人机 3D 扫描。
- 不以 3D 画面逼真度作为 WorldState 正确性的验收指标。
- 不直接控制真实交通信号机。

## 12. 从 JunctionPerception 源码借鉴的定位与滤波机制（研究项，不是默认参数）

源码复核发现，JunctionPerception 并不只是把 bbox 底边中点过 homography。它提供三种接触点模型：
- `none`：直接使用底边中点；
- `ray_offset`：按相机射线和车辆类别尺寸，将可见接触点修正到 footprint 中心；
- `box_fit`：用相机模型将类别尺寸的 3D box 拟合到 2D bbox，边界/拟合失败时回退 ray_offset。

它还可以利用四个底部角点投影估计车辆 footprint 中心、航向、长度和宽度。角点可见性不足或尺寸不符合类别比例时会拒绝使用。

其 Localizer 采用常速度 Kalman filter，测量噪声通过 homography 映射为随距离变化的各向异性协方差（沿相机射线方向更大）；使用 Mahalanobis innovation gate、连续拒绝后 re-anchor、遮挡时放大位置不确定性、低速时保持上次 heading、长时间未观测后删除轨迹等机制。

迁移时只借鉴机制，不直接复制其默认参数（例如 gate=18.4、连续 3 帧 re-anchor、遮挡噪声 5 倍、forget 5 秒），因为这些值依赖其相机、检测器和 TUMTraf 数据。第一步应在 CARLA ground truth 和真实视频抽样真值上重新标定参数。

其评估还将定位错位（detected but misplaced）与普通漏检分开，并报告按距离分层的位置误差、heading/speed error、MOTA、IDF1、ID switches、BEV footprint IoU 和 3D IoU。建议作为智瞳灵声后续感知评价报告的候选指标。

## 11. 参考

- JunctionPerception architecture：<https://github.com/moavazpour/JunctionPerception/blob/main/docs/architecture.md>
- JunctionPerception evaluation：<https://github.com/moavazpour/JunctionPerception/blob/main/docs/evaluation.md>
- Cross-camera trajectory reconstruction（2026）：<https://doi.org/10.1007/s44285-026-00064-9>
- BEVFormer：<https://arxiv.org/abs/2203.17270>
- SinD v2.0：<https://github.com/SOTIF-AVLab/SinD>
- UrbanIng-V2X：<https://github.com/thi-ad/UrbanIng-V2X>
- TUMTraf Devkit：<https://github.com/tum-traffic-dataset/tum-traffic-dataset-dev-kit>
