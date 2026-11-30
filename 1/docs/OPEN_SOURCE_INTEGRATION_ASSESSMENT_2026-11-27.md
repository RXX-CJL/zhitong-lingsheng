# 智瞳灵声开源技术落地评估（2026-11-27）

> 整理：ChatGPT（GPT-6）  
> 仓库克隆与本机核对：WebCodex  
> 目的：区分“值得借鉴的成熟模块”“可直接运行的完整系统”和“暂不适合本机环境的研究代码”，避免为了追新技术破坏现有项目。

## 1. 本轮已下载的开源仓库

两个仓库均以 shallow clone 方式放在项目目录之外的研究区：

| 仓库 | 本地目录 | 固定 commit | License | 当前状态 |
|---|---|---|---|---|
| JunctionPerception | F:/AI/项目路线规划/third_party/JunctionPerception | 0525c3bd4e2bf92c55a0451f0af75d662d037599 | MIT | 已克隆、工作区干净 |
| BEVHeight_Plus | F:/AI/项目路线规划/third_party/BEVHeight_Plus | 32c67433f8facca6ea3976cfc03c14f9932ed9a2 | MIT | 已克隆、工作区干净 |

官方入口：
- JunctionPerception：https://github.com/moavazpour/JunctionPerception
- BEVHeight++：https://github.com/yanglei18/BEVHeight_Plus

本轮只下载源码并检查许可证、架构和依赖；没有把它们复制进主项目，没有安装依赖，没有下载权重或数据集，也没有执行模型训练。

## 2. JunctionPerception：最值得借鉴的完整路侧系统

### 2.1 它解决什么问题

项目定位是固定摄像头路口的实时米制 BEV 数字孪生：
- 每个固定摄像头独立检测、跟踪、定位；
- 单摄像头 observation 携带位置、速度、航向、协方差和时间源；
- Python site/world manager 负责多摄像头时间同步、空间对齐、融合、global ID 和车道级交通状态；
- TypeScript Web Console 展示摄像头视频、标定、BEV twin、回放和交通分析。

README 的架构图是：

~~~text
固定摄像头
  -> C++ camera server：detect / track / localize
  -> Python site world model：align / fuse / global IDs / lanes
  -> TypeScript web console：BEV twin / videos / calibration
~~~

它不是单纯的 3D 模型展示，而是“单摄像头局部观测 → 路口级统一世界状态 → BEV 呈现”的系统。

### 2.2 源码复核得到的高价值机制

本轮检查了核心 C++ 代码，不只读 README：

- include/jp/core/world_state.hpp
- include/jp/localization/track_localizer.hpp
- include/jp/localization/keypoint_footprint.hpp
- src/apps/jp_run.cpp
- src/apps/jp_eval.cpp

值得迁移的机制：

1. **camera observation 与 site world state 分层**：单摄像头 schema 只描述某一 camera/frame 的 observation，site manager 再负责 global ID 和融合。不要把 camera-local ID 当作全路口 global ID。
2. **时间来源显式化**：schema 有 media / capture / arrival 等 time_source，避免把视频时间、采集时间、服务器到达时间混为一谈。
3. **地面接触点不只用 bbox bottom-center**：提供 none、ray_offset、box_fit 等模型；还支持底部四角关键点投影估计 footprint 中心、航向和长宽。
4. **不确定性进入状态**：图像像素噪声经 homography 后变成随距离变化的各向异性地面协方差；遮挡时扩大不确定性。
5. **轨迹生命周期机制**：常速度 Kalman、Mahalanobis innovation gate、连续拒绝后 re-anchor、低速航向保持、长时间未观测后清理。
6. **评测不只看 mAP**：位置误差按距离分层，另报 heading/speed error、MOTA、IDF1、ID switches、BEV footprint IoU、3D IoU，并把 detected-but-misplaced 与普通漏检区分。

这些是工程机制，不应把它的阈值数字原样复制到智瞳灵声；需要用我们的 CARLA ground truth 和真实视频抽样真值重新标定。

### 2.3 论文/仓库自报结果的正确读法

README 给出 TUMTraf S110 两摄像头、1315 帧的结果：
- 0–40 m：85% 的目标位置在真值 2 m 内；
- 40–60 m：25% 在 2 m 内；
- 更远距离表现继续下降；
- README 中的约 0.54–0.57 m 中位误差只针对“落在 2 m 内的子集”，不能当作全体目标误差。

它还报告 RTX 3080 Laptop GPU 双摄像头约 13.7 FPS/摄像头；这不是 RTX 4060 Laptop 的实测性能。

### 2.4 为什么不整套并入主项目

它是完整工程，但不是一段 Python 库：
- 需要 Docker 和 NVIDIA Container Toolkit；
- C++/CUDA camera server，CMake + vcpkg；
- Python site manager；
- TypeScript Web Console；
- README 当前使用 YOLO26，不是我们现有 YOLOv8s；
- 需要自己配置模型、数据目录、摄像头和地图标定。

**决策：不整体替换智瞳灵声。** 保留为架构和算法参照，优先迁移其 camera observation / site world state 分层、time_source、协方差、contact-point 修正、track coasting 和距离分层评价。现有 YOLO、VehicleTracker、LiveTrafficState、FlowCounter、QueueEstimator 继续复用。

## 3. BEVHeight++：路侧 Camera-only BEV 的研究参照

### 3.1 价值

BEVHeight++ 是专门面向高位路侧摄像头的 camera-only 3D BEV 检测方向，研究图像特征如何转换到鸟瞰/地面空间，适合与现有 homography + 几何反投影做对照。

它值得作为后续模型研究候选，但不应成为当前 WorldState v1 的前置依赖。当前更重要的是证明几何投影、车辆 footprint、轨迹和坐标契约可信。

### 3.2 依赖兼容性风险

仓库安装说明依赖：
- PyTorch 1.9.0；
- mmcv-full 1.4.0；
- mmdet 2.19.0；
- mmdet3d 0.18.1；
- 自定义 CUDA voxel pooling 扩展；
- Docker / GPU 编译环境。

这是一套较旧的 MMDetection3D 技术栈，与当前项目 Python 3.12 的主环境不匹配。不要直接在 E:/output/1/.venv 中 pip install，也不要为了它降级主项目 PyTorch。

**决策：暂不运行训练或安装依赖。** 如果后续要验证，单独建立隔离 Docker/Conda 环境，先验证预训练模型推理和显存占用，再决定是否投入。RTX 4060 Laptop 8GB 不适合直接开展大型 BEV 模型训练。

## 4. 与智瞳灵声当前技术资产的对应关系

| 智瞳灵声现有资产 | 可借鉴开源机制 | 当前建议 |
|---|---|---|
| YOLOv8s 检测 | JunctionPerception detector abstraction | 保留现有检测器，统一输出 contract |
| VehicleTracker / ByteTrack | Kalman、coasting、re-anchor、uncertainty | 先修复阈值实验与轨迹评价，不重写 tracker |
| SpeedCalibrator / homography | ray_offset / box_fit / footprint keypoints | 优先做接地点→车身中心偏移实验 |
| CARLA benchmark | 3D bbox / range bins / IDF1 / BEV IoU | 继续增加真值字段和距离分层评测 |
| LiveTrafficState / FlowCounter | site state、lane mapping、global IDs | 单摄像头 observation 稳定后再做 site-level fusion |
| Twin2D / Web 管理端 | BEV console | 先呈现米制 2D BEV，再叠加 3D 场景 |

## 5. 当前已经具备的实验依据

2026-11-27 本机 CARLA 0.9.16 实测：
- 100 帧、4 车距离扫描：约 26.8 / 33.7 / 47.5 m 三辆车的匹配召回为 100%；56.6 m 卡车为 12%。这是单场景结果，不是普遍精度。
- 移动 Tesla 的地面轨迹回归速度与 CARLA 真值轨迹回归速度相差约 1.82%；另一组距离扫描速度误差约 -0.28%。
- bottom-center 反投影到 actor 原点有约 1.3–1.5 m 的前向偏差，说明应先解决 reference point/contact point，而不是简单归因于标定失败。
- CARLA ground truth 现在保存 3D bounding box 的 8 个世界坐标角点，但当前 evaluator 尚未用它们做 3D box IoU。

详细结果见：
- docs/CARLA_WORLDSTATE_EXPERIMENT_2026-11-27.md
- api/output/carla_experiments/worldstate-distance-sweep-20261127/world_projection_eval.md
- api/output/carla_experiments/worldstate-distance-sweep-20261127/worldstate_bev_evidence.html

## 6. 最终技术选择

1. **近期主线：几何 BEV + uncertainty-aware WorldState。** 不先训练 BEVHeight++，不先做完整 3D Occupancy。
2. **中期主线：多摄像头 site-level fusion。** 复用 JunctionPerception 的架构分层，但保持智瞳灵声自己的 API、数据模型和 Web 管理端。
3. **远期主线：静态场景 3D 与动态交通层分离。** 无人机/地图/重建是静态道路初始化手段，动态车辆仍由摄像头感知和跟踪产生。
4. **评测优先于炫技。** 每次改动都要能用 CARLA ground truth 或真实视频人工抽样真值说明位置、速度、ID、距离和不确定性是否改善。

本轮没有引入外部代码到生产路径；两个仓库都保留在 F:/AI/项目路线规划/third_party，作为可追溯的研究依赖。

## 7. 首轮消化结果（2026-11-27）

JunctionPerception 的核心分层机制已开始转化为主项目自己的实现：新增 `api/traffic/world_state.py`，由现有 `LiveTrafficState` 将 TrackObservation 包装为单摄像头 WorldState v1；`GET /api/realtime/traffic/state` 在保持旧字段兼容的前提下增加 `world_state`。管理端 `/live` 增加消费同一 API 的实时空间态势面板。

当前只吸收 camera-local observation、ID 命名空间、clock 语义、坐标空间和质量边界；没有复制其 C++/CUDA detector、site fusion manager 或 Web Console。多摄像头时钟同步、global ID、协方差估计和跨相机融合仍是后续研究任务。

BEVHeight_Plus 仍只作为模型对照研究仓库，不安装旧版依赖，不进入生产运行路径。
