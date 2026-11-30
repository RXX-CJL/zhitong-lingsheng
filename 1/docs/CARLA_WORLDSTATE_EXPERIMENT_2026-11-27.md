# CARLA → WorldState 第一轮实测记录（2026-11-27）

> 整理：ChatGPT（GPT-6）  
> 工程执行与文件核对：WebCodex  
> 目的：把路侧相机检测、跟踪、米制反投影与 CARLA 真值对照，建立后续路口级 BEV / WorldState 的可复现实验起点。  
> 重要边界：CARLA ground truth 只用于离线评测，不进入 YOLO、VehicleTracker、FlowCounter、QueueEstimator 或信号规划器。

## 1. 本轮实际完成

1. 启动 CARLA 0.9.16 / Town10HD_Opt，使用现有 CarlaSource 摄像头和生产检测入口。
2. 摄像头 BGR 帧送入 image_recognizer.multi_model_detect，再经过 TRAFFIC_CLASS_WHITELIST 与现有 VehicleTracker(ByteTrack)。
3. CARLA actor transform、速度、交通灯状态独立写入 ground_truth.jsonl。
4. 对齐同一仿真帧后，用相机几何把 CARLA actor 参考点投影到图像，做原有 TP/FP/FN 评测。
5. 新增 GT-only bbox_world_vertices，每个 actor 保存 CARLA 3D bounding box 的 8 个世界坐标角点；感知链路看不到这些字段。
6. 新增 scripts/evaluate_carla_world_projection.py：把检测框 bottom-center 反投影到相机局部米制坐标，与 CARLA actor 原点和轨迹速度比较。
7. 新增 scripts/render_carla_bev_evidence.py：从同一实验输出生成离线 SVG/HTML BEV 证据页，叠加真值轨迹、反投影点、车辆 footprint 和误差摘要。

## 2. 实验 A：移动车辆单摄像头链路

**运行目录**

api/output/carla_experiments/worldstate-moving-car-3dbox-20261127

- CARLA：0.9.16 / Town10HD_Opt
- 摄像头：960×540，水平 FOV 90°
- 相机位姿：世界坐标约 (-15.72, -63.145)，离地高 5.732 m，俯角 -23.445°，偏航 179.536°
- 仿真：同步模式 20 Hz，记录 100 帧，5 帧真实模型预热
- 场景：两辆静止/近静止摩托车 + 一辆 autopilot Tesla Model 3
- 感知：项目现有 YOLOv8s vehicle 模型 + ByteTrack
- 本次 benchmark 显式设置 track_high_threshold=0.3、tracker_new_track_threshold=0.3；这只是实验参数，生产默认值未被改动

### 2.1 检测与跟踪

| 指标 | 结果 |
|---|---:|
| 车辆 TP / FP / FN | 115 / 7 / 185 |
| 车辆 Precision | 94.26% |
| 车辆 Recall | 38.33% |
| 车辆 F1 | 54.50% |
| 感知帧数 | 100 |
| 推理时间 P50 / P90 | 43.5 / 51.0 ms |
| Tesla 主轨迹 | Track 1 与 CARLA actor 65 关联 93 个观测 |

这是一个很短的单路口、单摄像头实验；召回低的主要风险包括遮挡、静止目标的检测不稳定，以及当前评测仍采用 actor reference point 匹配。不能把这些数字宣传成普遍模型精度。

### 2.2 米制反投影与速度

SpeedCalibrator 使用本次 CARLA 相机实际几何参数，构造 camera_geometry 反投影。对检测框 bottom-center 反投影后：

| 指标 | 结果 |
|---|---:|
| 有效检测—真值匹配 | 117 |
| bottom-center 到 actor 原点残差中位数 | 1.316 m |
| 残差 P90 | 1.684 m |
| 前向系统偏差中位数 | -1.314 m |
| 横向系统偏差中位数 | -0.015 m |
| 反投影轨迹回归速度 | 7.542 m/s |
| CARLA 同时间窗轨迹回归速度 | 7.408 m/s |
| 速度相对误差 | +1.82% |

**解释：** 位置误差主要沿相机前向，横向偏差很小。bottom-center 代表可见接地点近似，而 CARLA actor transform 是车身参考原点，两者本来就不是同一个物理点。1.3–1.4 m 的偏移不能直接称为相机标定误差；它更像是 contact point → footprint center 的参考点偏移。JunctionPerception 的 ray_offset / box_fit 思路值得用于下一步验证。

速度采用同一时间窗的轨迹线性回归，而不是逐帧相邻差分；这可以显著降低检测框抖动造成的速度噪声。

## 3. 实验 B：距离分层扫描

**运行目录**

api/output/carla_experiments/worldstate-distance-sweep-20261127

场景中放置 4 辆车，均落在已验证的 CARLA 道路 waypoint 附近；一辆 Tesla autopilot，其余车辆静止。相机和模型参数与实验 A 相同，记录 100 帧。

### 3.1 不同距离的检测召回

| CARLA actor | 中位相机深度 | 画面内真值帧 | 匹配帧 | 该 actor 召回 |
|---|---:|---:|---:|---:|
| Tesla Model 3 | 26.76 m | 100 | 100 | 100% |
| Audi TT | 33.69 m | 100 | 100 | 100% |
| Lincoln MKZ | 47.45 m | 100 | 100 | 100% |
| Carlacola Truck | 56.63 m | 100 | 12 | 12% |

| 总体车辆指标 | 结果 |
|---|---:|
| TP / FP / FN | 312 / 0 / 88 |
| Precision | 100% |
| Recall | 78% |
| F1 | 87.64% |
| 检测类别计数 | car 310、truck 2 |

这组结果只代表当前摄像头、光照、车型、背景和距离布置。它提示：在该视角和场景下，约 20–47 m 的三辆车检测较稳定，而 56.6 m 的大型卡车召回明显下降。大型卡车大部分帧还被 COCO 模型归类为 car，说明“检测到车辆”与“车辆类别正确”必须分开报告。

### 3.2 跟踪连续性

- 3 辆近/中距离车辆各有一个稳定 track ID，覆盖 100 帧。
- 56.6 m 卡车仅有 6 帧进入 tracker 输出，尚不足以形成稳定轨迹。
- 远距离瓶颈不只是坐标换算，还包括检测置信度、目标像素尺寸和 ByteTrack 新轨迹门槛。

### 3.3 米制轨迹速度

移动 Tesla 的 100 个匹配样本：

- 反投影轨迹回归速度：2.209 m/s
- CARLA 同时间窗轨迹回归速度：2.215 m/s
- 相对误差：-0.28%

这个结果与实验 A 的 +1.82% 一起，说明在两个短 CARLA 场景中，现有相机几何 + 轨迹回归已经表现出值得继续研究的米制速度能力；仍需更多距离、车型、转弯、遮挡和随机种子复核。

### 3.4 位置参考点残差

- 匹配样本：312
- bottom-center 到 actor 原点残差中位数：1.499 m
- P90：1.632 m
- 前向偏差中位数：-1.493 m
- 横向偏差中位数：-0.129 m

### 3.5 投影 3D bbox IoU 交叉评测

新增 `scripts/evaluate_carla_projected_bbox_iou.py`，将 CARLA 3D bbox 的 8 个顶点投影到图像平面，再与 YOLO 2D 检测框做 IoU 一对一匹配。注意：这是 **image-plane projected 3D-box IoU**，不是 3D IoU，也没有遮挡建模。

距离扫描场景在 IoU 阈值 0.05 / 0.10 / 0.20 / 0.30 下，车辆组指标完全相同：TP=312、FP=0、FN=88，P=100%、R=78%、F1=87.64%。各 actor 召回也保持 26.5m/33.4m/47.2m 三辆车 100%，56.1m 卡车 12%。因此，本次卡车低召回不是旧 actor-reference-point 匹配方式造成的假象。

移动汽车场景的 IoU 评测对阈值更敏感：

| IoU 阈值 | TP / FP / FN | Precision | Recall | F1 |
|---:|---:|---:|---:|---:|
| 0.05 | 117 / 7 / 183 | 94.35% | 39.00% | 55.19% |
| 0.10 | 117 / 7 / 183 | 94.35% | 39.00% | 55.19% |
| 0.20 | 104 / 20 / 196 | 83.87% | 34.67% | 49.06% |
| 0.30 | 99 / 25 / 201 | 79.84% | 33.00% | 46.70% |

这说明评测必须报告 IoU 阈值敏感性。当前保留 actor-reference-point baseline 与 projected-bbox IoU 两套口径，不用单一指标替换另一套。新增测试 `api/tests/test_carla_projected_bbox_iou.py` 锁定 IoU、图像边界裁剪和匹配行为。

### 3.6 接地点偏移修正的离线候选

进一步参考 JunctionPerception 的 ray_offset，新增 `scripts/evaluate_carla_contact_offset.py`，对 raw bottom-center、完整类别半车长、YOLO 预测类别和 50% scaled ray offset 做对照。七组 CARLA 场景的结果：

| 场景 | 样本 | Raw 中位误差 | YOLO 类别 + 50% scale 中位误差 | 候选 P90 |
|---|---:|---:|---:|---:|
| 移动车辆 | 117 | 1.316 m | 0.358 m | 0.613 m |
| 距离扫描 | 312 | 1.499 m | 0.477 m | 0.683 m |
| 横向车辆（约 90°） | 80 | 1.041 m | 0.106 m | 0.116 m |
| 斜向车辆（约 45°） | 80 | 1.466 m | 0.355 m | 0.381 m |

前四组使用 baseline 相机安装位姿，后三组分别改变高度/俯角、偏航或横向位置。50% scale 在七组场景中均降低了中位残差，但 P90 与类别拟合系数仍有差异；这是初步跨位姿证据，不是跨真实摄像头/路口验证。完整 half-length 在部分场景过度修正；50% scale 仍不得直接设为生产默认。详细分析见 `docs/CARLA_CONTACT_OFFSET_EXPERIMENT_2026-11-27.md`。

误差仍主要沿前向，支持下一步验证车辆类别/尺寸相关的接地点偏移修正，而不是重新发明一套相机标定模型。

### 3.7 Camera Sensor 位姿对照

CARLA benchmark 已可通过场景 JSON 的 camera.transform 和 `--camera-from-scene` 改变 Camera Sensor 的真实安装位置/旋转；这不是 Spectator 观察视角。四种位姿在同一组 4 车、同一模型/随机种子下的检测结果：

| 位姿 | 高度 / 俯角 / 偏航 | 车辆 P/R/F1 | 最远卡车召回 |
|---|---|---:|---:|
| Baseline | 5.73m / -23.45° / 179.54° | 100.0 / 78.0 / 87.6% | 12% |
| 高位正对 | 8m / -30° / 179.54° | 100.0 / 75.8 / 86.2% | 3% |
| 高位偏航 | 8m / -30° / 202.3° | 99.5 / 100 / 99.8% | 100% |
| 高位斜侧 | 8m / -30° / 202.3°，横向移位 2.65m | 95.8 / 97.2 / 96.5% | 89% |

只在高位相机上改变 yaw（179.54° → 202.3°），最远卡车召回从 3% 提升到 100%，说明相机朝向会显著改变远端车道可见性。横向移动后，远距召回降至 89%，但接地点偏移中位误差从 0.613m 降至 0.456m，显示检测与米制定位之间存在多目标权衡。

这组结果证明 camera pose 应作为部署配置与优化变量，但仍只是单个 CARLA 场景。详细对照见 `docs/CARLA_CAMERA_POSE_EXPERIMENT_2026-11-27.md`；自动汇总脚本为 `scripts/compare_carla_camera_poses.py`。

## 4. 一个需要保留的反例：摩托车静态场景

smoke-town10hd-moto-20261127 只放置两辆摩托车、40 帧：

- 车辆 Precision 72.73%，Recall 10%，F1 17.58%；
- YOLO 只在少量帧检出 motorcycle；
- 原始 ByteTrack 默认 track_high_thresh=0.5、new_track_thresh=0.6 时没有形成轨迹。

后续阈值对照发现，仅降低 new_track_thresh 不够；检测置信度约 0.49 时，还会被 track_high_thresh=0.5 排除。将两者都显式设置为 0.3 后，移动车辆场景出现稳定轨迹。

**处理原则：** 新增 benchmark 参数以便做受控阈值实验，但生产默认值保持原样，不擅自全局降低阈值。应使用更多真实视频和 CARLA 场景做 Precision/Recall/IDF1 对照后，再决定生产参数。

## 5. 本轮工程改动

1. scripts/run_carla_benchmark.py：若 CARLA 当前地图已是目标地图，跳过重复 load_world，避免对同一大地图重载造成 RPC 超时。
2. api/carla_benchmark.py：warmup_frames 现在真正执行模型推理预热，并在记录前重置 tracker；此前只推进仿真帧，无法预热 YOLO/CUDA。
3. api/carla_benchmark.py / scripts/run_carla_benchmark.py：新增 benchmark 级 tracker_high_threshold 和 tracker_new_track_threshold，默认值保持 0.5 / 0.6。
4. api/vehicle_tracker.py：给 ByteTrackWrapper / VehicleTracker 增加可选阈值参数，默认行为不变。
5. api/carla_source.py：CARLA actor 真值记录可选捕获 3D bounding box 的 8 个世界坐标顶点。
6. api/carla_benchmark.py：只把上述顶点写入 ground_truth.jsonl；perception.jsonl 仍完全不含 CARLA actor/真值。
7. 新增 scripts/evaluate_carla_world_projection.py、scripts/render_carla_bev_evidence.py、scripts/evaluate_carla_projected_bbox_iou.py、scripts/evaluate_carla_contact_offset.py 和 scripts/compare_carla_camera_poses.py。

**注意：** 主 evaluation.json 仍按 actor reference point 投影匹配；另有独立脚本使用 3D bbox 顶点做 image-plane projected 3D-box IoU 交叉评测。它不是 BEV footprint IoU，也不是真正的 3D IoU；遮挡仍未建模。

## 6. 复现实验命令

~~~powershell
# 先启动 CARLA 0.9.16，地图 Town10HD_Opt
E:/output/1/.venv/Scripts/python.exe scripts/run_carla_benchmark.py --preflight

# 距离分层场景
E:/output/1/.venv/Scripts/python.exe scripts/run_carla_benchmark.py --scene-config "carla/仿真输出/_worldstate_distance_sweep_scene.json" --vehicles 0 --walkers 0 --frames 100 --warmup-frames 5 --width 960 --height 540 --fov 90 --confidence 0.25 --tracker-new-track-threshold 0.3 --tracker-high-threshold 0.3 --seed 20261127 --run-id worldstate-distance-sweep-20261127

# 米制轨迹反投影评估与 BEV 证据页
E:/output/1/.venv/Scripts/python.exe scripts/evaluate_carla_world_projection.py --run-dir "api/output/carla_experiments/worldstate-distance-sweep-20261127"
E:/output/1/.venv/Scripts/python.exe scripts/render_carla_bev_evidence.py --run-dir "api/output/carla_experiments/worldstate-distance-sweep-20261127"
E:/output/1/.venv/Scripts/python.exe scripts/evaluate_carla_projected_bbox_iou.py --run-dir "api/output/carla_experiments/worldstate-distance-sweep-20261127"
E:/output/1/.venv/Scripts/python.exe scripts/evaluate_carla_contact_offset.py --run-dir "api/output/carla_experiments/worldstate-distance-sweep-20261127"
~~~

## 7. 验证与边界

本轮全量 api/tests：**223 passed**，58 warnings（均为依赖/既有弃用警告）；五个新增评测/比较脚本及相关 Python 模块 py_compile 通过。

本轮没有：
- 将 CARLA 真值输入生产检测器或信号规划器；
- 把 50% scaled contact-offset 候选写入 SpeedCalibrator 或生产默认配置；
- 控制 CARLA 交通信号灯或做配时 A/B；
- 安装 BEVHeight++ 的旧版 PyTorch/MMCV 依赖；
- 把 JunctionPerception 的 C++ 服务直接并入主项目；
- 声称已经实现实时 3D Occupancy 或跨摄像头融合。

## 8. 下一步优先级

1. **P0：扩大 camera-pose held-out 验证**：本轮已比较 baseline、高位正对、高位偏航和高位斜侧四种位姿；下一步做 yaw/pitch/height/横向位置网格扫描，加入更多路口与真实视频，并以多目标指标筛选，不把候选系数写入生产默认。
2. **P1：改进评测**：已新增 image-plane projected 3D bbox IoU 交叉评测；下一步扩展到 BEV footprint IoU，并对遮挡目标单独标记，不把遮挡一律计为普通 FN。
3. **P2：扩大 CARLA 场景**：不同距离、车型、车速、转弯、天气、光照、遮挡、多个随机种子；报告 Precision/Recall、IDF1、位置 P50/P90、速度误差和 track continuity。
4. **P3：真实视频抽样真值**：用少量人工控制点和人工选帧核对反投影，不把 CARLA 精度直接外推到真实摄像头。
5. **P4：路口级 WorldState**：单摄像头 observation 先稳定，再做多摄像头时间同步、global ID、unfused/coasting 状态。
6. **P5：BEV 稳定后再叠加 3D 场景**；不要以模型外观逼真度替代位置/轨迹误差验收。

**当前结论：** 已从“CARLA 能否接上 YOLO”推进到“能否在真实感知输出上构造米制轨迹并用 CARLA 真值验证”。这是 WorldState 的实质性第一步，但距离多摄像头、全天候、真实路口级 3D twin 仍有明确的验证工作。
