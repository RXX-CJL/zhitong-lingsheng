# 智瞳灵声技术情报与研究地图（第一轮）

> 研究日期：2026-11-27  
> 整理与研究：ChatGPT（GPT-6）；项目现状核对：WebCodex 读取本地源码、工程方向与交接文档  
> 目的：为“已有路口摄像头 → 交通运行数据 → 信号配时优化建议 → 可复现实验验证”主线寻找可迁移技术，不改变已定产品方向。  
> 证据口径：A=官方仓库/官方文档；B=论文/会议或期刊页面；C=作者自述实验或搜索索引摘要；I=基于上述证据的工程推断。作者自报实验不等于独立复现。

---

## 0. 结论先行

本轮最重要的发现不是某个 3D 渲染库，而是一个已经把固定路口摄像头、多摄像头融合、车辆空间定位、全局 ID、车道队列和 BEV 展示串起来的开源参照项目：**JunctionPerception**。

它的架构与我们想象中的“路口版自动驾驶感知世界”高度接近，而且给出了很具体的工程教训：

1. 摄像头本地检测/跟踪与路口级世界模型应分层。每个摄像头输出自己的观测，路口级服务负责时间对齐、跨摄像头关联、融合和全局身份。
2. 世界状态必须有统一坐标系、时间基准、融合状态和不确定性；不能把不同时间、不同相机的像素坐标直接拼在一起。
3. 远距离位置误差会随标定误差迅速放大。该项目的实验表格比单一“0.55 m 中位误差”更值得看：整体只有 52% 的对象落在 2 m 内，40–60 m 区间仅 25% 在 2 m 内，60–80 m 区间仅 9% 在 2 m 内。
4. 它当前甚至移除了 3D twin，保留的是可计算的 2D 米制 BEV 与世界状态。这提醒我们：工程价值首先来自正确的空间数据，而不是模型外观。
5. 我们现有 `api/traffic/` 已有不少地基：统一 TrackObservation、相机单应、车道/计数线、流量、排队、停车时间、Webster 和 CARLA 规划桥。真正缺的是路口级 world model、多摄像头时钟与身份融合、自动化标定/地图初始化，以及有真值对照的端到端实验。

**建议的技术顺序：先把单摄像头的空间数据变成可信的路口 BEV，再做多摄像头世界状态融合；3D 场景是后续呈现层。** 不建议现阶段直接训练 BEVFormer/3D Occupancy 大模型，也不建议把无人机三维重建当作新路口部署的硬前置条件。

## 1. 与项目既定方向的关系

本地 `docs/DIRECTION.md` 明确主线为：路口已有摄像头采集车辆/行人/排队等数据，形成流量分析和信号配时优化建议，再用 CARLA 做可复现对照。项目不做电子警察、执法或市民举报平台；违规识别与证据链保留为辅助能力。

本地 `docs/ARCHITECTURE.md` 和当前 `docs/HANDOFF.md` 显示：
- CARLA frame 已进入既有 YOLO → VehicleTracker 路径，但尚未完成 CARLA Server 在线端到端运行验证。
- `api/traffic/live_state.py` 在同一帧跟踪结果上复用 adapter、FlowCounter、QueueEstimator，当前输出 60 秒流量窗口、排队车辆数/米制长度（有标定才可用）和停车时间样本。
- `GET /api/realtime/traffic/state` 已供运行中心与统计页共用。
- 实时状态仍是单摄像头；尚未定义多摄像头统一路口坐标与全局车辆身份。
- Twin2D 是历史事件 replay sidecar；SinD 是数据集真值回放，二者都没有冒充实时 YOLO 孪生。
- Webster 规划器只使用 `run.json + perception.jsonl`；ground truth 被明确禁止作为计划输入。缺少有效几何、车道、饱和流率或足够观测窗口时会拒绝或降级。

因此，本报告的 BEV、World Model、3D、ReID 等方向是对交通采集与优化主线的能力增强，不是项目改定位。尤其必须保留“感知数据用于计算建议，仿真真值用于独立评价”的数据边界。

## 2. 最接近目标形态的参照：JunctionPerception

仓库：<https://github.com/moavazpour/JunctionPerception>  
架构说明：<https://github.com/moavazpour/JunctionPerception/blob/main/docs/architecture.md>  
评估说明：<https://github.com/moavazpour/JunctionPerception/blob/main/docs/evaluation.md>  
许可证：仓库 README 标注 MIT；第三方数据、模型和地图各自保留原许可证。  
证据：A（官方仓库文档）；性能结果属于 C（作者报告，非独立复现）。

### 2.1 它具体做了什么

整体数据流：

```
每路摄像头：
视频/流 → YOLO26 检测 → ByteTrack 单相机跟踪
        → 地面接触点/车辆几何定位 → homography / BEV Kalman
        → camera observation（含位置、速度、航向、协方差、时间戳）
                               ↓
路口级 manager：
时间对齐 → 跨相机轨迹关联 → 多视角融合 → 全局 ID
        → lane queue / passing count → site_state
                               ↓
前端：
只读取 site_state → 2D 米制 BEV 绘制 + 摄像头视频/标定 UI
```

它的工程边界很清楚：
- C++ camera server 负责解码、时间戳、检测、相机内跟踪、地面定位、信号灯颜色和相机观测。
- Python manager 负责多相机时间对齐、轨迹关联、融合、全局 ID 生命周期、路口状态和车道交通指标。
- TypeScript 前端只绘制后端给出的 site state，不在浏览器重新推算车辆坐标。
- 世界模型即使浏览器没有打开，也在 manager 内运行；所有浏览器收到同一份路口状态。

### 2.2 最值得学习的数据契约

相机观测对象包含：
- `scene_id / camera_id / frame`
- `timestamp_ns / time_source`：media、capture、arrival 三种时钟语义
- `source`：live、oracle、replay
- 目标本地 ID、类别、地面位置 x/y、速度 vx/vy、航向、目标尺寸
- 位置协方差、速度不确定性、检测置信度、validated 状态
- 交通信号灯状态与置信度

路口级 `site_state` 包含：
- `coordinate_frame`：统一 site 坐标系
- `fusion.mode`：single / fused / unfused；不能融合时要写原因
- 每个摄像头的在线/过期/离线状态、时间偏移、延迟和最后帧
- `road_users[]`：全局 ID、位置、速度、航向、位置协方差、置信度、tracked/coasting 状态、首次出现/最后观测时间、由哪些相机观测
- `signals[]` 和 `traffic.lanes[]`

**迁移价值：** 我们当前 TrackObservation 已有 camera_id、ground_xy、image_xy、speed_mps、frame_id、ts、confidence 和 flags，但尚缺统一的 site_id、global_track_id、heading、position covariance、time_source、camera clock offset、fusion mode、track lifecycle 等字段。建议新增的是“路口级世界状态契约”，而不是重写现有检测器或 FlowCounter。

### 2.3 时间同步与融合的工程教训

JunctionPerception 的时间处理值得逐条吸收：
1. 录像回放采用共同 media clock；若录像起始时间不同，配置 camera time offset。
2. 带采集时间戳的图像序列使用 capture clock；实时流用 arrival clock，但 arrival 包含网络与解码延迟。
3. 输出时刻取所有新鲜摄像头最近观测时间中的最旧时刻（避免把不同时间的车辆状态直接平均）。
4. 允许短时间用速度外推到统一时刻，但同时扩大协方差。
5. 摄像头时钟类型不兼容或时差不可校正时，明确进入 unfused，而不是强行融合。
6. 全局关联使用位置/速度门限与协方差；候选接近、身份不明确时不合并。
7. 短时遮挡可 coasting，但必须有状态与超时，不能无限保留旧位置。

这是固定路口与车载 BEV 模型的关键差别之一：固定摄像头没有天然的自车坐标和统一时钟，需要自己维护 site frame 与 camera clock。

### 2.4 它的实验结果：不要只引用“0.55 米”

作者使用 TUMTraf Intersection R02、2 个摄像头、1,315 帧白天视频，以 LiDAR 3D 标签为参考；标签对齐到自建地图的 RMS 为 0.85 m。其评估表报告：

| 距摄像头距离 | 比较对象数 | 2 m 内 | 偏差 2–5 m | 附近无标签 |
|---|---:|---:|---:|---:|
| 0–40 m | 3,247 | 85% | 10% | 5% |
| 40–60 m | 3,639 | 25% | 50% | 25% |
| 60–80 m | 242 | 9% | 43% | 48% |
| 总计 | 7,128 | 52%（有标签时 62%） | 32% | 17% |

作者还报告：在 2 m 内的目标子集里，中位位置误差 0.55 m，P90 1.13 m；航向中位误差 3.8°。注意：0.55 m 是“已经落入 2 m 范围的对象”的条件统计，不是全体目标的平均定位误差。远距离表现明显下降，作者将主要原因归于相机高度估计误差和 LiDAR 标签地图对齐误差。

**结论：** 不要把“BEV 坐标”当成准确性的保证。必须报告按距离、视野区域、相机、天气和目标类别分层的误差，并把标定残差与定位不确定性带入数据契约。

### 2.5 一个反直觉但极有价值的产品决策

当前 JunctionPerception 架构文档明确记载：3D twin、VRU/conflict events、warnings、risk、waiting times 曾从当前系统职责中移除；后续 lane queue 和 passing counts 再通过架构决策加回。

这并不意味着我们永远不做 3D，而是说明：**可计算的米制 2D 世界状态是底座，三维外观不是数字孪生的必要条件。** 先把路口交通数据做准，后续叠加三维场景才有意义。

### 2.6 这个参照项目的成熟度边界

README 还明确列出：检测器使用 COCO 预训练权重，夜间和雨天会退化；当前没有 3D detection，采用平面地面模型；多相机融合要求所有摄像头标定到同一坐标系并使用同一时钟。作者报告两路摄像头同时运行时，在 RTX 3080 Laptop GPU 上约 13.7 FPS/摄像头，FP16 detector 权重相对 FP32 约 1.7 倍速度；部署需要 Docker 与 NVIDIA Container Toolkit。

这几个限制非常重要：
- 它是很有价值的工程原型和架构参照，但不能被描述为已经解决全天候、全路口、生产级部署。
- 其 13.7 FPS 是作者特定硬件/视频/模型设置的结果，不能直接推算我们 RTX 4060 Laptop 的帧率。
- 对我们来说，应优先复用其 WorldState / clock / fusion 思路，而不是直接把它的 YOLO26、Docker 运行栈或整套前端移植进现有项目。

来源：<https://github.com/moavazpour/JunctionPerception>；详细架构与评估见仓库 docs。

## 3. 自动驾驶技术：哪些值得迁移，哪些不应照搬

### 3.1 BEV：先建立统一鸟瞰空间

BEV（Bird's-Eye View）是把多摄像头观察到的信息投影/融合到统一俯视坐标。对我们而言，第一版 BEV 完全可以是几何方法：
- 单摄像头 bbox 底边中点 → 单应矩阵 → 地面坐标。
- 多摄像头各自投影 → 统一路口坐标。
- 车辆中心点、航向、速度、轨迹、车道、停止线、排队区、信号灯用同一坐标表达。
- 前端只渲染 WorldState，不重新做感知或几何推导。

BEVFormer（ECCV 2022）是 camera-only 多摄像头 BEV 的经典研究：用 BEV queries 从不同相机视角抽取空间特征，并通过 temporal self-attention 融合历史 BEV。官方仓库：<https://github.com/fundamentalvision/BEVFormer>；论文：<https://arxiv.org/abs/2203.17270>。

但它是自动驾驶车载多相机数据方案，不是现成的固定路口系统。其公开 model zoo 标注 BEVFormer-tiny 约 6.5 GB 显存，small 约 10.5 GB；这些数字来自仓库表格，不能直接当作我们场景下的运行需求，但足以提醒：我们当前 RTX 4060 Laptop 8GB 不适合把大型 BEV 网络训练作为第一步。

### 3.2 3D Occupancy 与 World Model

3D Occupancy 把空间离散成三维网格，估计每个格子属于道路、车辆、行人、障碍物或空闲空间；World Model 则进一步建模场景随时间的变化，并预测未来。

- OccWorld：<https://github.com/YBC0105/OccWorld>，论文 <https://arxiv.org/abs/2311.16038>。输入历史 3D occupancy，预测未来场景演化和自车运动；官方 README 说明训练/评估示例使用 RTX 4090 24 GB。
- Drive-OccWorld：<https://drive-occworld.github.io/>。将历史 BEV 特征、语义/运动条件和动作条件结合，预测未来 occupancy 与 flow，并研究面向规划的用途。

迁移时必须注意：这些模型面向“车辆作为 ego、车辆在道路中移动”的自动驾驶任务。固定路口没有单一 ego 车，而是多个交通参与者在静态路口坐标中运动。因此我们需要的是“多主体路口 World Model”，不应把 ego-motion、车辆导航动作接口直接照搬。

**工程建议：** 先做可解释的 object-centric WorldState（每辆车一个状态向量），再考虑 occupancy grid。对排队长度、车流、转向、延误、相位建议而言，结构化目标状态可能比全场景 3D voxel 更轻、更容易解释和验收。

### 3.3 3D Gaussian Splatting 与静态路口重建

3DGS 擅长从多视角影像重建高真实感场景并生成新视角；无人机摄影测量（如 OpenDroneMap/WebODM）更适合生成正射影像、点云、网格和纹理模型。

但需要区分：
- 视觉逼真：模型看起来像真实路口。
- 几何可测量：道路尺寸、车道宽度、停止线坐标有尺度和误差。
- 语义可计算：系统知道哪条是车道、停止线、人行横道、可行驶区。
- 动态同步：车辆的位置、速度、轨迹能持续更新。

3DGS 本身不会自动保证后面三项。动态街景 3DGS 研究仍需要额外的时空形变、动态掩码和深度先验；复杂动态对象、远距离目标和模型参数规模仍是问题。参考：<https://doi.org/10.1080/20964471.2025.2595830>。

**推荐定位：** 航拍/测绘/现有地图负责初始化静态路口底图；相机标定和道路语义层负责建立可计算坐标；实时视觉感知负责动态交通对象；3DGS/网格模型只是渲染资产。不能把“扫描出一个漂亮路口”当成部署完成。

## 4. 路侧感知数据集：优先级与可用性

| 数据集 | 内容与规模（官方口径） | 主要用途 | 获取/许可提醒 |
|---|---|---|---|
| SinD v2.0 | 六个信号交叉口、四个城市；高交互混合交通；轨迹、地图、信号及语义场景 | 交通行为、冲突、遮挡、轨迹与策略测试 | 完整数据需教育邮箱申请；数据集非商业；代码 Apache-2.0 |
| UrbanIng-V2X | 3 个路口、34 段约 20 秒序列；12 车载 RGB、2 车载 LiDAR、17 路侧热成像、12 路侧 LiDAR；约 71.2 万 3D 框、13 类、10 Hz | 车路协同、多相机/多传感器融合、跨视角遮挡 | Harvard Dataverse；数据 CC BY-NC-ND 4.0，代码 MIT |
| RESOLVE | 真实路口多分辨率 LiDAR 与同步相机；超过 10 万图像、约 2.6 万点云帧、约 22 万人工 3D 框（论文摘要口径） | 不同 LiDAR 分辨率下检测、3D MOT、协同融合 | 需填写数据申请表；代码已公开，数据访问需申请 |
| DAIR-V2X | 72,890 图像帧与点云帧；28 个路口；15 类；时空同步标注和标定文件 | 真实车路协同、传感器标定、昼夜/天气域差 | 清华 AIR 官方数据页面 |
| TUMTraf | 路侧相机与 LiDAR、3D 框、轨迹 ID、标定和时间戳；包含 Intersection、V2X、Event 等子集 | 路侧定位、跟踪、遮挡、事件场景评测 | Devkit MIT；数据集 CC BY-NC-ND 4.0 |
| RoScenes | 约 64,000 m² 场景范围、约 21.13M 3D 标注，面向路侧多视角 BEV | 大范围路侧 BEV 与 3D 感知研究 | 需进一步核实当前数据下载和使用条款 |

### 4.1 SinD v2.0 的重要更正

官方 README 说明 v2.0 的轨迹覆盖六个信号路口、四座城市；加入高交互场景、SOTIF 语义标签、可复现场景回放/策略测试工具链。**官方目前将 3DGS 扩展标注为“will be released soon”**，不能写成已可下载的完整正式模块。完整语义标签也需申请。

SinD v1.0 的天津子集说明中提到 7 小时、13,000 多交通参与者；不要把这一数字错误归为 v2.0 全部数据规模。数据集许可为 CC0 文本但明确排除商业用途；代码另为 Apache-2.0。  
官方仓库：<https://github.com/SOTIF-AVLab/SinD>  
v2.0 论文：<https://arxiv.org/abs/2607.16943>

### 4.2 UrbanIng-V2X：值得重点申请

它的优势不是只有 3D 标注，而是同时提供：
- 传感器内参/外参 calibration.json；
- 多传感器时间同步 timesync_info.csv；
- 路侧 LiDAR、热成像摄像头、车载多目 RGB 和车载 LiDAR；
- Lanelet2 HD map；
- 车辆状态和 track IDs；
- digital_twin 目录；
- OpenCOOD 转换与协同感知基准。

它非常适合学习“多路摄像头/传感器如何被组织成统一场景”，但序列很短（每段约 20 秒），不能直接用来验证小时级流量与信号配时效果。数据许可 CC BY-NC-ND 4.0，非商业且禁止分发修改版本。  
项目页：<https://thi-ad.github.io/urbaning/>  
代码：<https://github.com/thi-ad/UrbanIng-V2X>  
数据：<https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/A9LPY7>

### 4.3 RESOLVE：研究多分辨率感知的高价值数据集

官方仓库在 2026-06 发布 v0.1.0 数据与检测基准，并增加 3D 多目标跟踪与 agent-level cooperative perception 基准；覆盖 PointPillars、SECOND、CenterPoint、BEVFusion、UniTR 等模型。数据下载通过项目申请表。代码环境基于 Ubuntu 22.04、Python 3.10、PyTorch 2.8、CUDA 12.8、spconv v2.x。  
仓库：<https://github.com/ASU-Suo-Lab/RESOLVE>  
论文：<https://arxiv.org/abs/2606.31895>

### 4.4 DAIR-V2X 与 TUMTraf 的定位

DAIR-V2X 适合研究真实路侧/车载传感器的同步、坐标和标定文件；它是大规模、多视角、多模态数据，但协同数据中包含车端传感器，因此不能把所有能力等同于“纯固定路侧多摄像头”。

TUMTraf Intersection 的价值是可以把我们的摄像头地面投影、位置、航向和跟踪结果与 LiDAR 3D 标注对比。JunctionPerception 的评估就使用了它。TUMTraf Devkit 提供图像、点云、标注、标定数据加载和评估工具。

## 5. 相机自动标定与路口自动建图

这是“换一个路口是否要全部手画”的核心问题。现有研究不是只有人工点击，也不是已经达到零配置。

### 5.1 可利用的自动标定技术

1. **消失点 / 道路几何：** 从车道线、路缘、道路边缘和场景线结构估计相机姿态、地平线与道路方向。
2. **车辆运动约束：** 利用大量车辆的运动方向、车轮/车辆底部接触点和轨迹，估计道路平面与场景尺度。
3. **学习式标定：** Automatic Roadside Camera Calibration with Transformers（2023）同时使用场景几何和车辆语义线索，避免只依赖车道线。
4. **多传感器辅助：** MamV2XCalib（ICCV 2025）利用车端 LiDAR 与路侧相机做 targetless 标定；这对已有 V2X 车辆有价值，但我们没有车端 LiDAR 时不能直接用。
5. **雷达辅助联合标定：** 2026 年研究尝试联合估计路侧雷达—摄像头外参、时间偏移和焦距，说明标定可以由正常交通运动持续提供约束；但需要额外雷达。
6. **轨迹反馈自检：** 比如连续摄像头轨迹对齐与验证研究，可以利用轨迹匹配质量检测视野重叠、间隙和尺度错误。

代表文献：
- Automatic Roadside Camera Calibration with Transformers（2023）：<https://pmc.ncbi.nlm.nih.gov/articles/PMC10708783/>
- Leveraging traffic scenes to estimate three mutually orthogonal vanishing points（2025）：<https://doi.org/10.1016/j.kscej.2024.100111>
- MamV2XCalib（ICCV 2025）：<https://openaccess.thecvf.com/content/ICCV2025/papers/Zhu_MamV2XCalib_V2X-based_Target-less_Infrastructure_Camera_Calibration_with_State_Space_Model_ICCV_2025_paper.pdf>
- Cross-camera vehicle trajectory reconstruction in roadside surveillance networks with partial and minimal overlaps（2026）：<https://doi.org/10.1007/s44285-026-00064-9>
- Roadside Monocular Camera Calibration Based on Adaptive Structure Tensor and Hierarchical Vanishing Point Estimation（2026）：<https://doi.org/10.3390/electronics15143215>

### 5.2 推荐的“少配置部署”流程

```
新路口视频 / 航拍 / GIS / 测绘底图
      ↓
自动识别道路边界、车道线、停止线、斑马线、信号灯候选区
      ↓
估计摄像头内外参、道路平面与消失点
      ↓
生成路口拓扑草图和各相机初始地面投影
      ↓
人工确认少量地面控制点、车道方向和信号相位关系
      ↓
多摄像头坐标统一、时间同步、运行质量自检
      ↓
进入交通统计与配时建议
```

自动化目标应该是“自动生成初始配置 + 少量人工确认 + 运行中持续自检”，不是承诺“上传一段视频就能无误差完成全部标定”。

### 5.3 何时平面单应不够

- 地面基本平坦、镜头固定：单应矩阵是低成本且可解释的首选。
- 路口有坡道、拱桥、明显高差：单一平面单应会产生系统误差，需分区平面、局部地形或 3D 几何。
- 远距离像素接触点误差被透视放大：必须做距离分层误差评估。
- 镜头有明显畸变：先做内参/畸变校正，再估计 homography。
- 相机被调整或变焦：标定需失效并重新确认，不能继续使用旧矩阵。

## 6. 多摄像头跟踪与轨迹融合

跨摄像头不是把两个 ByteTrack 的 ID 拼接。推荐按四层解决：

1. **相机内局部跟踪：** 每个摄像头独立检测与跟踪，保留 camera_id + local_track_id。
2. **坐标与时间归一：** 投影到同一 site frame；统一时间戳或估计 offset。
3. **候选关联：** 先按道路拓扑、可达时间、运动方向、速度范围和空间距离过滤，再用外观 ReID。
4. **全局身份管理：** 对明确匹配的轨迹合并 global_id；有歧义时不合并；遮挡短时 coasting；输出观测来源和不确定性。

2026 年的“Cross-camera vehicle trajectory reconstruction…”明确采用轨迹级外观特征 + 运动约束 + 时空可行性过滤，并通过局部轨迹拼接和短间隙补偿形成连续轨迹。论文指出，部分重叠或最小重叠比完全无重叠更容易可靠关联；完全无重叠仍是未来扩展问题。

**对我们的第一版建议：**
- CARLA 中先放置两个视角部分重叠的固定相机；
- 用 CARLA actor transform 作为独立评测真值；
- 各相机先单独跑现有检测与跟踪；
- 先用地面坐标 + 时间窗 + 速度/方向约束做全局关联；
- 最后才评估是否需要外观 ReID。
这样可以先回答“几何与时间信息本身能解决多少”，避免一开始把算力和复杂度都压在 ReID 网络上。

## 7. 交通流、排队与信号配时：从可用基线走向更强方法

### 7.1 现有系统已有的能力

源码核对确认：
- `contracts.py` 已定义 CameraCalibration、Lane、CountingLine、IntersectionGeometry、TrackObservation、MovementCount、QueueMetric、DelayMetric、Phase、SignalPlan、ExperimentRun。
- `geometry.py` 有点线穿越、点在多边形内、homography 和二维相似变换。
- `adapter.py` 将实时 detector / scene_annotation 输出转换为统一 TrackObservation；没有标定时 ground_xy 与 speed_mps 保持 None。
- `flow_counter.py` 以轨迹跨越有向计数线为核心，带去重、track ID 切换接力和车道缺失降级。
- `queue.py` 能统计排队车辆数、米制队列长度和停车时间；没有标定/停止线时米制长度不可用；停车时间明确不是控制延误。
- `live_state.py` 当前是单摄像头实时聚合器，场景签名或 camera_id 变化时重建计数器。
- `benchmark_planner.py` 从感知 JSONL 构造 Webster 输入；要求显式几何、车道、相位与饱和流率，默认最低观测窗口 300 秒；不读 ground_truth.jsonl。

这意味着我们不用重造流量/排队模块。下一阶段应让它们接收路口级 world state，而不是直接让每个摄像头单独计算后简单相加。

### 7.2 Webster 不是终点

Webster 是适合单点、固定周期、流量已知情况下的经典配时基线。FHWA 的信号配时资料指出，传统 Webster 周期公式基于随机到达和固定时间控制等假设；在接近饱和时会变得不稳定。因此：
- 保留 Webster 作为第一个可解释的基线；
- 不把一次短视频窗口外推成全天流量；
- 对接近饱和、排队溢出、到达成团、行人请求和多路口协调，后续必须比较其他方法。

建议逐步增加的比较对象：
1. 固定配时（当前基线）。
2. Webster 静态周期优化。
3. 感应式/车辆间隙控制（actuated）。
4. Max-Pressure（更适合研究多路口网络；单点需要审查实际相位与最小绿约束）。
5. 强化学习仅作为更后期研究，必须有安全约束、基线和多随机种子，不要作为第一阶段方案。

### 7.3 CARLA 与 SUMO 的分工

- CARLA：高保真 3D 场景、摄像头视角、车辆 actor 真值、视觉感知链路和展示。
- SUMO：成熟的交通流仿真、路网/车辆需求、信号灯程序与交通指标。
- OpenCDA：公开的 CARLA + SUMO 联合仿真框架，适合研究感知/控制与交通流的协同。

SUMO TraCI 支持 setPhase、setPhaseDuration、setProgram、setProgramLogic 等控制方式。官方文档建议的一种安全做法是让 SUMO 自己管理黄灯/全红过渡，控制器只决定当前绿灯何时结束/下一相位，而不是每一帧直接写 RYG 状态。  
SUMO 信号灯文档：<https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html>  
TraCI 信号状态控制：<https://sumo.dlr.de/docs/TraCI/Change_Traffic_Lights_State.html>  
OpenCDA：<https://opencda-documentation.readthedocs.io/en/stable/>

**建议：** 近期继续用 CARLA 完成单路口感知真值对照和信号 A/B；当需要大量需求组合、长时段统计或多路口网络时，再评估 SUMO。不要为了“技术栈更全”立即把 CARLA、SUMO、OpenCDA 全部接入。

## 8. 建议的目标架构：路口级交通世界状态

建议将系统分为五层：

### A. 静态路口模型（Intersection Map）
- intersection_id、site coordinate frame、地图版本；
- 道路边界、进口道、车道 polygon/centerline、转向关系；
- 停止线、计数线、排队区、人行横道、冲突区域；
- 信号灯组、相位与受控 movement 的映射；
- 摄像头安装位姿、内参、外参、视野范围和标定质量。

### B. 摄像头观测层（Camera Observation）
每帧输出：
- camera_id、frame_id、capture timestamp、time_source；
- camera-local track_id、class、bbox、contact point；
- projected ground position、velocity、heading；
- detection confidence、localization covariance、calibration version；
- source_type（live / carla / replay / dataset）。

### C. 路口世界模型（Intersection World Model）
负责：
- camera clock alignment；
- camera-local ID → global ID；
- multi-camera association / fusion；
- track lifecycle（tracked / coasting / lost）；
- position covariance / confidence propagation；
- camera state（online / stale / offline）；
- fusion state（single / fused / unfused）。

### D. 交通指标层（Traffic Analytics）
只消费 WorldState：
- 分进口/车道/转向流量；
- 排队车辆数、队列长度、停车时间；
- 控制延误（只有具备自由流参考时间/速度时才计算）；
- 饱和流率、车道组、相位需求；
- 数据质量与置信区间。

### E. 优化与仿真层（Planning & Evaluation）
- Webster / actuated / max-pressure 等候选；
- 相位互斥、最小绿、最大绿、黄灯、全红、行人清空时间等安全约束；
- 生成建议而非真实路口直接控制；
- CARLA/SUMO 同场景、同需求、同 seed 对照；
- 感知指标与控制效果指标分开评价。

## 9. 推荐实施路线与可验收实验

### 阶段 0：冻结数据语义（不改主线）
明确 live / carla / replay / dataset / oracle 各种来源；每个指标带时间窗、单位、有效性、来源和置信度。已有 contract 可扩展，不应另造平行数据模型。

### 阶段 1：CARLA 单摄像头空间验证
- 选一个固定路口和固定摄像头；
- 从 CARLA 读取 camera transform、intrinsic/FOV 和 actor transform；
- 用现有 YOLO/Tracker 输出 bbox 底边中点；
- 用人工控制点/仿真相机参数生成 homography；
- 将视觉估计与 actor ground truth 独立比较。

验收指标：位置误差 MAE/RMSE/P50/P90；按距离分层；速度误差；方向误差；track fragmentation/ID switches；标定点 RMS；流量计数误差。

注意：ground truth 只用于评价，不得混入 signal planner 输入。

### 阶段 2：CARLA 双摄像头与路口 WorldState
- 两个摄像头视野部分重叠；
- 各自独立 tracking；
- 两台相机映射到同一地面坐标；
- 人为设置轻微时间偏移，验证同步补偿；
- 加入遮挡、相机离线、帧延迟和错误标定场景；
- 实现 global_id、coasting、unfused 等状态。

验收指标：IDF1/HOTA/ID switches、跨相机匹配 precision/recall、位置融合误差、错误合并率、未合并率、时钟偏移残差。

### 阶段 3：真实视频与人工几何校验
- 选已有真实路口视频；
- 少量人工控制点和停止线/车道标注；
- 对流量、排队车辆数、队列长度做人工抽样真值；
- 按画面区域和距离分层，检查远距离误差；
- 先保证“不确定时不输出米制值”。

验收指标：流量计数绝对误差/相对误差、queue count MAE、queue length MAE（m）、stop-time error、不可计算率和降级原因分布。

### 阶段 4：公开数据集复核
- SinD：轨迹、地图、信号、交通交互、遮挡与风险场景。
- TUMTraf Intersection：摄像头地面位置/航向对 LiDAR 标注。
- UrbanIng：时钟同步、标定、车路协同和多相机融合。
- DAIR-V2X：真实跨模态数据格式和标定流程。
- RESOLVE：后续研究不同传感器分辨率对检测与跟踪的影响。

### 阶段 5：交通控制 A/B
同一路网、同一需求、同一 seed、多次重复：
- Fixed-time baseline；
- Webster；
- Actuated；
- 后续可增加 Max-Pressure。
记录平均延误、95th percentile delay、最大/平均排队、吞吐量、停车次数、行人等待和溢出次数。必须先验证相位安全、黄灯/全红和冲突 movement，再讨论优化幅度。

### 阶段 6：三维视觉层
只有在 2D WorldState 的位置和轨迹已经可信后，才把 3D 网格/3DGS/航拍重建场景作为底图。动态车辆由 global_id 和世界坐标驱动；视觉模型不能反过来替代可计算几何。

## 10. 风险、限制与反模式

1. **不要把检测框中心当作车辆地面位置。** 车辆接触点通常用 bbox 底边中点或底部关键点；但遮挡、坡道和车辆姿态会引入误差。
2. **不要把单应矩阵当作万能 3D。** 它只适合近似平面地面；高差、坡道、桥面和镜头畸变需要更复杂模型。
3. **不要把不同摄像头 local_track_id 直接当 global_id。**
4. **不要在时钟不一致时融合。** 时间戳不可信时明确 unfused。
5. **不要把模型置信度等同于定位置信度。** 检测置信度高，位置也可能因远距离透视而很不准。
6. **不要只报告一个全局误差。** 必须按距离、相机、天气、类别、视野区域和遮挡状态分层。
7. **不要把 3DGS 的视觉质量当作测量精度。**
8. **不要把短窗口流量外推为可信小时级流量。** 本地 planner 已设置 300 秒最低观测窗口和 degraded/trial 语义。
9. **不要把停车时间称作控制延误。** 当前 QueueEstimator 明确只输出 stop_time。
10. **不要把 Webster 当作高饱和路口的最终最优解。**
11. **不要把数据集许可忽略。** SinD、UrbanIng、TUMTraf 的数据均有非商业限制；代码许可与数据许可不同。
12. **不要因论文/仓库存在就声称已落地。** 论文结果、作者实验、我们本机测试和真实路口实测必须分开。

## 11. 当前最值得追踪的开源项目与论文

| 名称 | 研究对象 | 入口 |
|---|---|---|
| JunctionPerception | 路侧多相机 BEV / 全局 ID / site world state | <https://github.com/moavazpour/JunctionPerception> |
| UrbanIng-V2X | 多车、多路侧、多模态协同感知 | <https://github.com/thi-ad/UrbanIng-V2X> |
| RESOLVE | 多分辨率路侧 LiDAR-camera 融合 | <https://github.com/ASU-Suo-Lab/RESOLVE> |
| SinD v2.0 | 多城市路口轨迹、语义风险、策略测试 | <https://github.com/SOTIF-AVLab/SinD> |
| DAIR-V2X | 车路协同多模态数据 | <https://air.tsinghua.edu.cn/DAIR-V2X/english/index.html> |
| TUMTraf Devkit | 路侧相机/LiDAR/3D标注工具链 | <https://github.com/tum-traffic-dataset/tum-traffic-dataset-dev-kit> |
| RoScenes | 大规模路侧多视角 BEV | <https://roscenes.github.io/> |
| BEVFormer | 多摄像头 BEV 特征融合 | <https://github.com/fundamentalvision/BEVFormer> |
| OccWorld | 3D occupancy 世界状态预测 | <https://github.com/YBC0105/OccWorld> |
| Drive-OccWorld | 4D occupancy/flow 预测与规划 | <https://drive-occworld.github.io/> |
| OpenCDA | CARLA + SUMO 联合仿真 | <https://opencda-documentation.readthedocs.io/en/stable/> |
| OpenDroneMap / WebODM | 航拍静态场景摄影测量 | <https://www.opendronemap.org/> / <https://www.webodm.org/> |

## 12. 本轮形成的决策建议

**P0（立即做，低风险）：** 以 JunctionPerception 的 camera observation / site_state 为参照，设计智瞳灵声的路口级 WorldState v1 数据契约；先把现有单摄像头 LiveTrafficState 包装成单相机 site state，保持原有 FlowCounter/QueueEstimator/Webster 不动。

**P1（首个实证突破）：** 用 CARLA ground truth 做“图像检测 → 地面投影 → 轨迹 → 米制 BEV”的误差对照，按距离分层。先证明确实能定位，再讨论 3D。

**P2（核心创新空间）：** 双摄像头统一坐标、时钟同步、跨摄像头全局 ID 与不确定性融合。这里是现有项目与单摄像头 YOLO 方案的关键差异化方向。

**P3（部署效率）：** 自动识别车道/停止线/道路边界，结合少量人工控制点生成新路口配置；建立标定质量自检与失效告警。

**P4（展示增强）：** 先把 BEV 做成易读的真实路口态势图，再考虑航拍模型/3DGS/3D车辆。3D视觉不能优先于交通指标可信度。

**P5（控制验证）：** Webster 作为可解释基线，逐步增加 actuated 和 Max-Pressure；用 CARLA/SUMO 同场景、多 seed 对照。

---

## 13. 参考来源与检索记录

检索日期：2026-11-27。以下以官方仓库、项目页、论文和官方文档为主。该列表是第一轮技术情报，不代表系统综述已穷尽全部论文。

### 路侧感知与世界模型
- JunctionPerception README / Architecture / Evaluation：<https://github.com/moavazpour/JunctionPerception>；<https://github.com/moavazpour/JunctionPerception/blob/main/docs/architecture.md>；<https://github.com/moavazpour/JunctionPerception/blob/main/docs/evaluation.md>
- RoScenes：<https://roscenes.github.io/>
- BEVFormer：<https://arxiv.org/abs/2203.17270>；<https://github.com/fundamentalvision/BEVFormer>
- OccWorld：<https://arxiv.org/abs/2311.16038>；<https://github.com/YBC0105/OccWorld>
- Drive-OccWorld：<https://drive-occworld.github.io/>

### 数据集
- SinD v2.0：<https://github.com/SOTIF-AVLab/SinD>；<https://arxiv.org/abs/2607.16943>
- UrbanIng-V2X：<https://thi-ad.github.io/urbaning/>；<https://github.com/thi-ad/UrbanIng-V2X>；<https://arxiv.org/abs/2510.23478>；<https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/A9LPY7>
- RESOLVE：<https://github.com/ASU-Suo-Lab/RESOLVE>；<https://arxiv.org/abs/2606.31895>
- DAIR-V2X：<https://air.tsinghua.edu.cn/DAIR-V2X/english/index.html>
- TUMTraf Devkit：<https://github.com/tum-traffic-dataset/tum-traffic-dataset-dev-kit>

### 标定与轨迹关联
- Automatic Roadside Camera Calibration with Transformers：<https://pmc.ncbi.nlm.nih.gov/articles/PMC10708783/>
- Orthogonal vanishing points for traffic-scene calibration（2025）：<https://doi.org/10.1016/j.kscej.2024.100111>
- MamV2XCalib（ICCV 2025）：<https://openaccess.thecvf.com/content/ICCV2025/papers/Zhu_MamV2XCalib_V2X-based_Target-less_Infrastructure_Camera_Calibration_with_State_Space_Model_ICCV_2025_paper.pdf>
- Cross-camera vehicle trajectory reconstruction（2026）：<https://doi.org/10.1007/s44285-026-00064-9>
- Roadside monocular camera calibration with hierarchical vanishing points（2026）：<https://doi.org/10.3390/electronics15143215>
- Radar-camera roadside calibration review（2026）：<https://doi.org/10.3390/vehicles8060137>

### 3D 重建与仿真/控制
- Dynamic street-scene Gaussian Splatting（2025）：<https://doi.org/10.1080/20964471.2025.2595830>
- OpenCDA：<https://opencda-documentation.readthedocs.io/en/stable/>
- SUMO traffic lights / TraCI：<https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html>；<https://sumo.dlr.de/docs/TraCI/Change_Traffic_Lights_State.html>
- FHWA Traffic Signal Timing Manual：<https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter3.htm>
- FHWA Signal Timing on a Shoestring, Signal Timing Toolbox：<https://ops.fhwa.dot.gov/Publications/signal_timing/03.htm>

### 本地项目依据
- `docs/DIRECTION.md`
- `docs/ARCHITECTURE.md`
- `docs/HANDOFF.md`

- `docs/CARLA_SIGNAL_PLANNING.md`
- `api/traffic/contracts.py`
- `api/traffic/geometry.py`
- `api/traffic/adapter.py`
- `api/traffic/live_state.py`
- `api/traffic/flow_counter.py`
- `api/traffic/queue.py`
- `api/traffic/benchmark_planner.py`

## 14. 尚未完成的研究任务

- 对 JunctionPerception 的每个关键模块进行源码级逐文件复核，并检查其 commit 时间、依赖、硬件需求和真实可运行性。
- 逐项读取 SinD v2.0 的 DATASETS.md、语义标签 schema、测试工具链和 license，明确哪些文件公开、哪些需要申请。
- 申请 UrbanIng-V2X、SinD、RESOLVE、TUMTraf 数据，建立统一数据格式转换与许可台账。
- 对比更多路侧多摄像头 MOT / ReID / trajectory association 方法，尤其是非重叠视野和城市路网场景。
- 系统检索 2024–2026 年 camera-only roadside BEV、自动地图构建、交通信号控制与视觉交通测量论文。
- 对现有 CARLA 场景、相机位置、actor ground truth、信号灯相位映射做实际运行验证。
- 用真实视频人工抽样真值评估现有单应投影和队列长度。
- 研究新路口自动初始化所需最小人工配置量、控制点数量与误差界限。

**研究完整性声明：** 本轮结合公开搜索、官方仓库文件、论文页面和本地源码做了第一轮交叉核对；未下载全部论文全文、未申请受限数据、未独立复现第三方模型，也未启动 CARLA 实验。任何第三方报告的指标均标注为作者报告，不作为智瞳灵声自身成绩。

## 15. 补充发现：更多专门面向路侧/路口的公开数据集

这批数据集进一步说明：路侧感知不是自动驾驶的边缘话题，而是已有独立 benchmark 和长期研究积累。

| 数据集 | 官方/论文披露规模 | 更适合回答的问题 | 使用提醒 |
|---|---|---|---|
| **Rope3D（CVPR 2022）** | 50,000 张路侧图像、超过 150 万个 3D 目标；相机安装位置、规格、视角和天气存在差异 | 纯视觉路侧单目 3D 检测；不同相机几何条件下的目标尺寸/深度估计 | 不是多摄像头融合数据集；数据访问和许可需在官方页面核对 |
| **IPS300+（ICRA 2022）** | 14,198 帧；每帧平均约 319.84 个标注；路口中心覆盖约 3,000 m²，延伸距离约 300 m | 高密度、强遮挡的路口多模态感知压力测试 | 适合检验拥挤场景；不等同于小时级信号配时数据 |
| **RoScenes（ECCV 2024）** | 64,000 m² 场景、约 2,113 万个 3D 标注；多视角路侧感知 | 大范围 BEV、跨相机布局变化、场景覆盖和稠密交通 | 官方仓库明确商业使用严格禁止；数据条款需审查 |
| **TUMTraf-Accid3nD** | 5 个同步传感器；111,945 个事故标注帧、约 263 万 3D 框/实例分割/2D 框及 track ID | 事故与极端长尾事件、3D 追踪和轨迹预测 | 高速路事故数据，不是常规信号路口流量 benchmark |

来源：
- Rope3D CVPR 2022：<https://openaccess.thecvf.com/content/CVPR2022/html/Ye_Rope3D_The_Roadside_Perception_Dataset_for_Autonomous_Driving_and_Monocular_CVPR_2022_paper.html>；官方数据页 <https://thudair.baai.ac.cn/rope>。
- IPS300+ ICRA 2022：<https://arxiv.org/abs/2106.02781>；官方入口 <http://www.openmpd.com/column/IPS300>。
- RoScenes ECCV 2024：<https://arxiv.org/abs/2405.09883>；<https://roscenes.github.io/>；官方仓库许可提示 <https://github.com/roscenes/RoScenes>。
- TUMTraf-Accid3nD：<https://accident-dataset.github.io/>。

### 15.1 数据集组合建议

- **单目路侧 3D：** Rope3D。
- **拥挤路口与遮挡：** IPS300+、SinD。
- **大范围多摄像头 BEV：** RoScenes。
- **真实同步标定与多传感器融合：** DAIR-V2X、UrbanIng-V2X、RESOLVE、TUMTraf。
- **事故/冲突长尾场景：** TUMTraf-Accid3nD、SinD v2.0。
- **流量与信号控制：** SinD 轨迹与 CARLA/SUMO 实验仍需结合；以上 3D 检测数据集不能替代长时间交通需求数据。

这些数据集的标注粒度、时间跨度、视角、许可和传感器配置差异很大，不能只按“帧数”排名。对智瞳灵声而言，优先选择能验证当前明确假设的数据：坐标标定、轨迹连续性、排队测量、转向流量与信号相位映射。

## 16. 研究工具与引文核验记录

### 16.1 已安装的研究 Skill

通过 WebCodex 的 Skills CLI 安装了 K-Dense Scientific Agent Skills 中的 `literature-review`（v1.11），全局路径：`~/.agents/skills/literature-review`。其工作流覆盖研究范围规划、多数据库检索、筛选、数据提取、综合、引文核验和文档生成。官方说明：<https://www.skills.sh/k-dense-ai/scientific-agent-skills/literature-review>。

该 Skill 的可选 `parallel-cli` 需要单独安装并进行 Parallel 账号/API 认证；本轮没有安装/认证该服务，因为当前已有可用的网页检索，不需要额外引入未授权凭据。Skill 安装器报告：Gen 风险评估 Safe、Socket 0 alerts、Snyk Medium Risk；Skill 具有 Read/Write/Edit/Bash 权限，后续调用前仍需遵守最小权限与人工审阅原则。

### 16.2 搜索插件状态

- 当前网页检索已可用，第一轮研究没有被缺少插件阻塞。
- Scite（论文引用脉络/证据）和 Firecrawl（网页抓取/结构化提取）已通过插件目录提出连接建议；连接需要用户在界面中确认，本轮不将其记作已连接或已安装。

### 16.3 DOI 核验

使用已安装 Skill 自带的 `verify_citations.py` 对本报告中的 DOI 做注册与 Crossref 元数据核验：最新一轮共识别 22 个 DOI，22 个 DOI Handle 均已注册，0 个未解析；其中 3 个数据集 DOI（Harvard Dataverse 1 个、Figshare 2 个）在 Crossref 中无可用元数据，但 DOI Handle 已注册（不代表 DOI 无效，需以 Dataverse/DataCite/Figshare 页面为准）。核验 JSON：`docs/RESEARCH_LANDSCAPE_2026-11-27_citation_report.json`。

该脚本只检查 DOI 注册与 Crossref 元数据，不证明引用内容支持对应论点，也不执行撤稿/更正状态检查。URL 可访问性和论点支持仍需人工抽查。

## 17. 最新路侧数据发现：HeightFusion++（Scientific Data，2026-11-19）

这是本轮发现的最新且很有价值的路侧数据资源之一。论文于 **2026-11-19** 以 Scientific Data 开放获取 Data Descriptor 形式发布，作者明确说明这是提前公开、可引用的版本，后续可能替换为最终 Version of Record。

### 17.1 数据规模与传感器配置

- 沿约 600 m 连续道路部署 7 个路侧感知点，覆盖两个路口和中间道路段。
- 13 台 RGB 摄像头（2K，25 Hz）。
- 11 台 LiDAR：6 台 128 线机械式、2 台 125 线固态、3 台 32 线盲区补偿 LiDAR。
- 2 台 Continental 4D 毫米波雷达（20 Hz）。
- 数据采集覆盖晴天、雨天、雾天、雨夜和拥堵等场景。
- 25 段 clip、1,162 个参考时间戳、8,134 个同步帧、约 164,447 个 3D 标注框。
- 论文提供 camera/LiDAR/radar 三模态融合基线、时序细化和轨迹后处理代码。

### 17.2 对我们最有价值的不是模型，而是工程设计

1. **连续路段而非孤立路口：** 七个路侧点沿 600 m 布置，强调连续覆盖与相邻传感器视野重叠。这适合研究多摄像头/多传感器跨点位关联。
2. **PTP 时间同步：** 论文描述主交换机提供 Precision Time Protocol，同步精度达到亚微秒级。这个级别对我们当前纯视频原型不是硬性要求，但它说明高质量多传感器融合必须把时钟作为基础设施设计，而不是把帧到达时间当作真实采集时间。
3. **盲区补偿：** 32 线 LiDAR 被专门用于近场盲区补偿；路口点位和中间路段点位采用不同传感器组合，说明部署应根据道路几何和视野需求配置，而不是每个点位机械复制同一套传感器。
4. **恶劣天气：** 雨夜和雾天数据有助于研究相机单模态的退化边界，以及未来相机 + 雷达/LiDAR 的互补性。
5. **模型算力：** 论文实验服务器配置为 2×RTX 6000 Ada + 2×RTX A6000（单模型实验使用单 GPU）。它适合做数据集与架构参考，不意味着我们当前 RTX 4060 Laptop 8GB 可以直接训练其完整三模态模型。

### 17.3 数据获取与许可

- 路口 A/B 数据：<https://doi.org/10.6084/m9.figshare.34554918>
- 连接道路段数据：<https://doi.org/10.6084/m9.figshare.34556145>
- 代码：<https://github.com/ADVRC-Wangbw/heightfusion_plusplus>
- 论文：<https://www.nature.com/articles/s41597-026-08810-y>

下载或再分发前仍需核对 Figshare 条目实际 license、文件体量和数据使用条款；不能仅根据论文开放获取就推断数据可商业使用。

## 18. 再补充两类多摄像头路侧数据集

### 18.1 CORP：校园/园区路侧多视角数据

CORP 面向大学校园和公共区域，而不是传统城市干道。官方资料披露：18 台摄像头、9 台 LiDAR，超过 205,000 张图像和 102,000 个点云；标注包含 2D/3D 框、实例分割和跨帧/跨视角 ID，适合研究多视角轨迹连续性、实例身份和复杂园区道路。它对未来扩展到校园/园区路口有参考价值，但场景分布与城市信号路口不同。

- 官方项目页：<https://corp-dataset.github.io/>
- 论文：<https://arxiv.org/abs/2404.03191>

### 18.2 RCooper：真实路侧协同感知

RCooper（CVPR 2024）包含 50,000 张图像和 30,000 个点云，覆盖路口与走廊两类真实场景，10 个语义类别，提供 3D 框和轨迹标注，并建立 3D 检测与跟踪 benchmark。论文特别强调单个路侧点位会受到感知范围与盲区限制，多点协作可以扩大覆盖，但复杂路口中检测不稳定仍会给 tracking 带来困难。

- CVPR 论文：<https://openaccess.thecvf.com/content/CVPR2024/html/Hao_RCooper_A_Real-world_Large-scale_Dataset_for_Roadside_Cooperative_Perception_CVPR_2024_paper.html>
- 官方代码与数据入口：<https://github.com/AIR-THU/DAIR-RCooper>
- arXiv：<https://arxiv.org/abs/2403.10145>

### 18.3 对数据集优先级的更新

如果要先申请/下载一小批数据，建议顺序调整为：
1. **SinD**：路口轨迹、交通灯和语义交互，最贴近交通行为分析。
2. **TUMTraf Intersection / V2X**：可用 LiDAR 与相机真值检验空间定位、跟踪和遮挡。
3. **UrbanIng-V2X / RCooper**：多点位、跨相机/传感器、全局关联与协作感知。
4. **HeightFusion++**：最新连续路段、多模态、恶劣天气与时钟同步研究。
5. **CORP / RoScenes**：大范围多视角与复杂布局泛化。
6. **Rope3D / IPS300+**：单目路侧 3D 和高密度场景专项评测。

注意：以上优先级按智瞳灵声当前研究假设排序，不是数据集综合质量排名。

## 19. 专门为路侧摄像头设计的 3D BEV：BEVHeight 系列

这一组研究非常值得单独看，因为它直接指出：**车载 BEV 模型不能简单迁移到高位路侧摄像头。**

### 19.1 为什么车载 BEV 在路侧会退化

路侧摄像头通常安装在较高位置，俯视角更大，视野覆盖范围更远。对于远处车辆，车辆顶部与地面在图像中的视差/深度差会迅速缩小，传统基于相机中心深度回归的视觉 BEV 方法更难学习稳定的 3D 位置。BEVHeight 的核心思路不是只回归像素深度，而是回归目标相对地面的高度线索，以获得更适合路侧视角的几何表达。

- BEVHeight（CVPR 2023）：<https://arxiv.org/abs/2303.08498>；官方代码 <https://github.com/ADLab-AutoDrive/BEVHeight>。
- BEVHeight++（TPAMI 2025）：在 height-based 表达基础上结合 height 与 depth encoding，增强 2D→BEV 投影；官方预训练模型已发布：<https://github.com/yanglei18/BEVHeight_Plus>；论文 DOI <https://doi.org/10.1109/TPAMI.2025.3549711>。

BEVHeight 论文报告在 DAIR-V2X-I、Rope3D 等路侧基准上优于当时的视觉 BEV 基线；官方代码仓库的训练说明使用 8 GPU。BEVHeight++ 有预训练权重，但是否能在我们 8 GB 显存设备上以合适帧率运行，必须实际测试，不能从论文指标推断。

补充代码级核对：BEVHeight++ 官方 README 明确给出 8-GPU 训练与评估命令，采用多套 DAIR-V2X-I、Rope3D、KITTI、KITTI-360、Waymo 配置；2025-02-03 公告已释放预训练模型。它说明这条路线有可复用的公开实现和 checkpoint，但也说明其默认研发环境是多 GPU 研究环境。我们不应在笔记本上直接尝试完整训练；若要验证，只能先研究单卡推理、输入缩放、FP16、batch=1 和显存峰值，并与现有 YOLO+homography 做同数据集对照。官方 README：<https://github.com/yanglei18/BEVHeight_Plus>。

### 19.2 这与我们现有单应投影是什么关系

- 现有 homography：几何明确、计算轻、适合近似平面路面；但依赖地面平面假设，远距离误差对像素定位和标定残差敏感。
- BEVHeight/BEVHeight++：学习图像特征到路侧 3D/BEV 的投影，能学习目标高度和深度线索；但需要训练数据、模型推理资源、标注和域适配。
- 推荐关系：保留现有几何投影作为基线和可解释路径；BEVHeight++ 作为后续可选增强分支，与 homography 在相同真实/仿真数据上做误差、速度、显存和域外测试。

### 19.3 进一步研究：概率化高度/深度

MonoPHD（2026-05-19 在线发表）研究单目路侧 3D 检测中的概率化高度与深度估计，强调高度和深度的互补信息以及实例几何关系。它值得我们关注的原因是：如果 3D 定位要服务交通统计，输出不应只有一个坐标点，还应表达定位不确定性。论文：<https://doi.org/10.1177/09544070261442621>。

## 20. 自动生成车道拓扑：已有方法，但精度提醒我们保留人工确认

### 20.1 从航拍影像推断路口车道连接关系

2026 年一篇信号交叉口车道拓扑研究，利用航拍影像和简化 OpenStreetMap 道路图，检测道路对象、分类车道属性，并预测 lane-to-lane connectivity adjacency matrix。论文报告在 Sydney 数据上的 lane topology F1 为 **0.63**。

这很重要：自动生成车道图已不是空想，但 F1 0.63 也说明它目前更适合作为“地图初稿生成器”，不适合不经核验就直接驱动配时或冲突判断。特别是左转专用道、掉头、非保护转向、行人相位与多车道连接，需要人工或额外数据确认。

论文：<https://doi.org/10.1016/j.trip.2025.101779>。

### 20.2 航拍影像 + 路侧 LiDAR 的跨模态地图构建

2025 年的 Cross-Modal Lane-Level Map Construction for Roadside LiDAR Data 将航拍影像提供的建筑边缘/车道中心线信息，与路侧 LiDAR 中的建筑轮廓和车辆轨迹结合，使用自动旋转对齐与仿射变换生成 lane-level map，目标是减少连续 LiDAR 扫描车道边界的成本。它支持路口和非路口道路段。

论文：<https://doi.org/10.1109/JSEN.2025.3619443>。

### 20.3 对新路口部署的启发

建议把“自动建图”拆成两个产物：
1. **几何底图草案：** 航拍/地图/视频产生道路边界、车道中心线、停止线候选和坐标范围。
2. **交通拓扑配置：** 车道方向、转向连接、受控 movement、信号相位和冲突关系，由规则推断 + 少量人工确认完成。

只要地图生成结果没有经过拓扑验证，系统就可以展示检测和原始轨迹，但不应将它当作已验证的车道级流量/信号优化输入。

## 21. 关键总览文献：Digital Twins for Intelligent Intersections（2026 online first）

本轮 OpenAlex 检索发现一篇几乎直接回答我们研究范围的综述：**Digital Twins for Intelligent Intersections: A Literature Review**，作者 Alben Rome Bagabaldo、Jürgen Hackl。2025-10-06 的 arXiv v1 预印本：<https://arxiv.org/abs/2510.05374>；2026 online-first 期刊记录 DOI：<https://doi.org/10.1016/j.trip.2026.102352>，期刊卷期标注为 *Transportation Research Interdisciplinary Perspectives*, Volume 41, January 2027。当前可访问的完整方法与正文以 arXiv v1 为准；该版本检索覆盖 2015-01 至 2025-05，不能误认为覆盖全部 2026 新研究。若最终期刊版筛选数量与预印本不同，需以最终全文再次核实。

### 21.1 综述范围

arXiv v1 报告初始检索 544 篇，经相关性筛选后纳入 85 篇独立文献，并按五个维度组织。五个主题的计数存在交叉，不能简单相加为独立文献数。2026 online-first 期刊版是否调整了纳入数量，本轮未能从可访问全文核实，因此本报告采用可直接检查的 v1 数字 85。
1. Architectures and Integration Frameworks（架构与集成框架）；
2. Data Pipelines and Simulation Fidelity（数据管线与仿真保真度）；
3. AI/ML for Twin-Enabled Traffic Control（数字孪生驱动的 AI/ML 交通控制）；
4. Human-Centered Safety, VRUs, and Ethics（以人为中心的安全、弱势道路使用者与伦理）；
5. Scaling, Orchestration, and Network Integration（规模化、编排与网络集成）。

### 21.2 最重要的概念区分：Digital Shadow 与双向同步的 True Digital Twin

预印本明确区分单向 digital shadow 与 true digital twin：digital shadow 自动镜像物理系统的实时数据，但没有能力影响或控制物理系统；true digital twin 应与物理对应体持续双向同步，并能够执行改变、测量其效果，再将结果反馈到模型。本报告使用“twin-complete”时只是工程讨论中的简写，并非作者在论文中提出的正式分类术语。

据此，智瞳灵声当前以真实视频更新状态、输出流量/排队和配时建议，并用 CARLA 做离线验证，但没有与真实信号控制器形成物理双向反馈，因此严谨表述更接近 **real-time digital shadow / advisory digital-twin prototype（实时数字影子/建议型数字孪生原型）**，而不是 twin-complete operational digital twin。这个定位不是降级，而是避免答辩/论文中过度宣称；未来可通过 operator-in-the-loop、shadow mode、分阶段部署逐步提升成熟度。

### 21.3 对我们最有用的验证与部署路线

预印本明确提出的部署验证顺序是 **Simulation-in-the-Loop (SIL) → Hardware-in-the-Loop (HIL) → Shadow Mode Deployment → Phased Live Deployment**。Shadow mode 中，系统接收真实现场传感器数据，与现有控制器并行生成决策，但不实际执行；将建议记录下来并与真实结果比较。只有通过严格 shadow-mode 验证后，才逐步引入现场执行，并保留人工监督和安全覆盖。本项目可以在此之前增加自己的 planning-only / advisory 阶段；这两个名称是我们的项目成熟度标签，不是该预印本的正式阶段名称。

它建议报告：车道几何、转向 movement、相位和清空时间；需求和转向流量；传感器位置、遮挡、采样率、融合逻辑和缺失数据处理；标定参数；不同时间/天气/事故场景的验证覆盖；不确定性；刷新率、同步延迟和算力；平均与高分位延误、队列、吞吐、停车、VRU 安全和公平性指标。

### 21.4 它指出的核心研究缺口

- 物理到虚拟的持续同步与双向反馈不足；
- 缺少对真实世界不确定性、丢帧、传感器漂移和天气变化的验证；
- 行人、自行车等 VRU 的行为建模和安全指标不足；
- 不同供应商、路口和城市之间的互操作性不足；
- 从单个路口扩展到走廊/城市网络时，编排、治理和运维仍不成熟。

**对项目策略的影响：** 我们不需要为了“完整数字孪生”立即接管真实信号机。先把数据同步、可信状态、建议可解释性、仿真对照和人工监督做好，形成可验证的 advisory/shadow 系统，反而更符合当前研究界对可信部署的要求。

来源：ScienceDirect 开放获取综述 <https://www.sciencedirect.com/science/article/pii/S2590198226005178>；预印本 <https://arxiv.org/abs/2510.05374>。

## 22. 单目路侧测量：与我们速度/距离标定问题直接相关

论文：**Physical Parameters Estimation Using Roadside Monocular Vision**，IET Intelligent Transport Systems，2026-01-09 online；开放获取但许可为 CC BY-NC-ND（非商业、禁止改编）。<https://doi.org/10.1049/itr2.70138>

### 22.1 方法

- YOLOv5 检测车辆/行人，先取 bbox 底边中点作为地面接触点，再通过局部图像裁剪、颜色校正、形态学、Canny 边缘检测寻找车辆底部轮廓最低点，修正接触点。
- 使用相机内外参与几何模型将像素映射到 3D 世界坐标，计算点到点距离、点到车距离、车间距、速度、车辆高度与 GNSS 地理位置。
- 其详细实验并非“无需标定”：每台相机使用厘米级 DGPS 获取相机地面投影点，IMU 获取 pitch（0.05°），激光测距仪测相机离地高度，罗盘测光轴地面投影方位；再用棋盘格和 Zhang 标定法做内参/畸变校正。
- 研究假设目标在地面平面上，非平面地形被列为未来工作。

### 22.2 作者报告的结果

- Scene 1：30–180 m 远距离 P2P 距离误差，白天平均 0.26 m、夜间平均 0.27 m。
- Scene 1 综合：速度误差 0.41 km/h、定位误差 0.50 m、车辆高度误差 0.11 m。
- Scene 4（天津一个真实路口）：点到车距离误差 0.38 m、速度误差 1.53 km/h、定位误差 0.85 m、高度误差 0.09 m。
- 处理时间：RTX 3090 上 2560×1440 图像约 0.02–0.11 s；Ascend 310 上 640×640 图像约 0.02–0.04 s。不同分辨率和硬件不可直接比较。

### 22.3 对智瞳灵声的价值与限制

这是当前最贴近“只用已有单目路侧摄像头估计车辆物理量”的公开研究之一。它的地面接触点修正方法值得对照我们当前 bbox bottom-center 方案；它也证明在经过高质量标定后，单目相机可以估计较长距离的交通物理量。

但必须正确理解它的条件：它不是零配置自动标定；相机高度、姿态、焦距、方位和内参需要可靠测量。对我们现有在线视频，如果没有 DGPS/IMU/激光测距等安装数据，就需要用控制点/已知距离/地面几何建立替代标定，并报告更大的不确定性。不能直接照搬论文的 0.26 m / 0.41 km/h 指标作为项目预期。

## 23. CARLA-SUMO 路侧多传感器数字孪生基线（2025）

论文：**Digital twin intersection based on roadside multi-sensor data fusion**，Digital Transportation and Safety 4(4), 242–250，2025-12-31 online。<https://doi.org/10.48130/dts-0025-0023>。开放许可 CC BY 4.0。

### 23.1 系统结构

- CARLA-SUMO 联合仿真生成同步 RGB 图像和 LiDAR 点云。
- 一个 64 线 LiDAR + 四台相机部署在路口中央附近，安装高度 3.17 m；LiDAR 20 Hz、约 500k points/s、100 m 范围；相机 640×480、FOV 90°。
- 相机分支 YOLOv5，LiDAR 分支 PointPillars；先分别检测，再将 LiDAR 3D box 投影到相机图像，使用 3D 框中心投影点是否落入 2D box 的包含关系做匹配；匹配成功后共享两种传感器信息，未匹配则按单模态置信度阈值保留。
- 最终以固定背景视图展示 BEV 融合结果、2D 相机视图和 3D LiDAR 视图。

### 23.2 结果与限制

作者报告 YOLOv5 mAP 超过 90%，PointPillars 约 60%；测试服务器为 RTX 3090 24 GB。近距离目标效果较好，远距离目标因图像分辨率与点云稀疏而退化。论文明确承认：数据完全由 CARLA-SUMO 仿真生成，传感器噪声与真实世界仍有差异；未充分验证雨雾、夜间、行人和非机动车等场景；数据集需向通讯作者申请。

### 23.3 对我们的价值

这篇论文给出了一条清晰的“CARLA-SUMO 产生同步多模态数据 → 单模态检测 → 标定投影 → 决策级晚融合 → BEV 数字孪生”的可复现路线。它适合未来在我们系统增加 LiDAR 时参考；当前没有 LiDAR，不能照搬 PointPillars 分支。它也提醒我们：仿真中 mAP 高不等于真实路口已经可靠。

## 24. UTDT：最直接的交通流数字孪生对照项目（2026）

论文：**UTDT: A Baseline Benchmark for Urban Traffic Flow Digital Twins via Roadside LiDAR–Camera Fusion**，IEEE Transactions on Intelligent Transportation Systems 27(5), 5930–5941，2026。DOI：<https://doi.org/10.1109/TITS.2026.3651290>。代码：<https://github.com/OpenHUTB/traffic_twin>。

### 24.1 论文提出的四个模块

1. 单路口多目标跟踪；
2. 多路口轨迹关联；
3. 轨迹推断与恢复；
4. 孪生同步。

其单路口感知使用 LiDAR-camera 融合，论文正文提到 PointPillars 3D 检测与 YOLOv4 2D 检测；跨路口使用 ReID 与时空约束关联；轨迹平滑后驱动车辆在 CARLA 中复现。评估指标包含 TOR、RMOTA、RMOTP、MPE、MaxPE、FPE、MLE、MLOE、Mean Delay 等。

### 24.2 关键限制：论文不是实时系统

论文在 Limitations/Future Directions 中明确承认当前系统仍依赖 offline processing，尚不能满足 real-time requirements；未来才计划通过算法加速、并行计算和 online framework migration 改善实时性。它还指出 LiDAR PointPillars 精度、车辆图像 ReID 特征提取、跨路口 ID 关联都会把误差传递到孪生轨迹。

### 24.3 代码仓库核对

README 主要展示两类能力：
- Town10 中根据 waypoint 驱动车辆，包含轨迹平滑、PID/行为控制；
- 从真实路口过车记录（路口、车道、方向、过车时间等）查数据库映射到 CARLA 世界坐标，再按时间在仿真中生成车辆并导航到下一路口。

因此它对我们最有价值的是“真实过车记录 → CARLA actor 注入 → 轨迹/孪生精度评价”的思路，而不是可直接移植的实时视频检测链。README 与论文的系统范围并不完全等同，复用前必须逐文件确认。另：公开代码中存在硬编码 MySQL root 密码（`12345`），且仓库未在本轮确认明确许可证；不要直接运行或复制凭据，先做安全与许可审查。

## 25. 固定路侧世界模型：InfraOcc 与 Infrastructure-Centric World Models

### 25.1 InfraOcc（2026-08-31 preprint）

论文：<https://arxiv.org/abs/2608.30657>；代码/数据计划：<https://github.com/yanglei18/InfraOcc>。

- 290 段固定路侧坐标系下的多模态序列；密集 voxel semantic occupancy 标注；提供 camera-only、LiDAR-only 和 multimodal 评估。
- 官方 README 进一步披露：215 段 train、75 段 evaluation；每帧固定占据体范围约 [-64,64]×[-64,64]×[-4.8,1.6] m，voxel 0.4 m，网格 320×320×16；两个路侧单元各有 1 台 Ouster OS1-128 和 2 台 1920×1080 Axis 相机，GPS 时间同步。
- 数据源来自 V2XPnP Sequential Dataset；车载 LiDAR 仅用于离线补全静态背景标注，benchmark 输入仍限制为固定路侧 camera、LiDAR 或二者融合。
- 作者发现静态基础设施占全部 occupied voxels 的 97.3%，动态参与者在单个位置上的中位占据帧比例仅 1.8%。
- ProSD-Occ 把 occupancy 拆为静态结构证据与动态残差，再组合成统一场景；作者报告 camera-only dynamic mIoU 相对最强 baseline 提升 23.5%，多模态 overall mIoU 为 65.87。
- 截至本轮检查，GitHub 已公开代码、配置和 camera-only / LiDAR-only / multimodal checkpoint；训练示例使用 4 GPUs。README 提供数据目录和转换脚本，但没有直接下载链接；底层 V2XPnP 原始传感器流需从官方数据渠道另行获取。当前未下载完整数据、未复现 checkpoint；仓库许可证也尚未核实，使用前要确认。

**对我们最重要的结论：** 固定路侧视角与车载视角不同。道路、建筑、路缘和设施是长期稳定的静态支架，车辆/行人是短暂动态事件。WorldState 应将静态地图和动态交通对象分层；未来若做 occupancy，应优先研究 static-to-dynamic evidence，而不是把每一帧当成完全独立的体素分类。

### 25.2 Infrastructure-Centric World Models（2026-04 preprint）

论文：<https://arxiv.org/abs/2604.17651>。这是一篇提出研究愿景和架构方向的 preprint，不是已完成部署验证的产品。

它提出一个有启发性的互补关系：固定路侧传感器拥有 **temporal depth**（长期持续观察同一空间，积累罕见事件、行为分布和长期规律）；车载传感器拥有 **spatial breadth**（覆盖更多道路和不同场景）。其路线分三阶段：
1. 质量感知的不确定性传播与生成式场景理解；
2. 物理约束的预测动力学与多主体反事实推理；
3. 通过 latent alignment 做 V2X 协同世界模型。

对智瞳灵声而言，长期固定摄像头恰好适合累积路口的时段流量、排队规律、异常事件和稀有冲突场景。我们不必复制车载 VLA，而应研究“固定路口长期时序记忆 + 多主体交通动力学 + 反事实配时评估”。

## 26. 跨摄像头在线跟踪与硬件时间同步

### 26.1 Dynamic Global Tracking（DGT，Scientific Reports 2026）

论文：<https://www.nature.com/articles/s41598-026-35768-z>；全文：<https://pmc.ncbi.nlm.nih.gov/articles/PMC12902085/>。

DGT 将跨摄像头关联放入在线跟踪循环，而不是先离线生成所有轨迹再聚类；采用 Hybrid Fusion Module（HFM）处理不同相机分辨率/尺度差异，Stable Trajectory Manager（STM）管理进入、离开、遮挡和轨迹稳定性，并通过 iterative matching/Hungarian matching 维护 global ID。作者报告 HST 数据集上 IDF1 为 61.19（speed 版本）或 70.49（performance 版本），速度版本约 90 FPS。

它适合作为“在线全局 ID 管理”的研究参照，但 HST 数据集与我们路口交通指标任务不同；其 global ID 不会自动给出可靠米制位置、车道拓扑或信号 movement。因此可以与 WorldState 结合，而不能替代 site frame 和标定。

### 26.2 硬件触发式时间同步（2026）

论文：<https://arxiv.org/abs/2607.15889>；硬件设计与代码：<https://github.com/shiva-THI/hardware-trigger-time-sync-lidar-cameras>。

该研究使用 LiDAR 同步脉冲作为参考，给多台相机生成可编程延迟的硬件触发信号；在 3 路路侧相机 + LiDAR 系统验证，再扩展到 7 路车载相机 + LiDAR。它说明高精度多传感器系统可以通过硬件触发而不完全依赖网络到达时间。

对我们当前已有 CCTV，通常无法改造摄像机触发线；近期仍应使用 PTS/capture timestamp、时钟 offset 和质量检测。若未来自建多摄像头路侧硬件，PTP 或硬件触发才应纳入设备方案。

### 26.3 CLIFE：边缘端路侧 VRU 融合（2026）

论文：<https://arxiv.org/abs/2607.16154>。CLIFE 研究 camera-LiDAR late fusion、targetless online calibration 和轻量 tracking，在 Chattanooga 的 12 个信号路口部署评估；代表路口使用 Jetson AGX Thor，late-fusion core 报告 53.2 FPS。它强调行人/自行车等 VRU 在遮挡、夜间和恶劣天气下的价值。

它是未来多传感器/弱势交通参与者扩展的方向，不是我们当前 camera-only + RTX4060 的直接可移植方案。

## 27. OpenAlex 文献范围检索记录

本轮通过已安装的 literature-review Skill 工作流，使用 OpenAlex Works API 做了 2024-01-01 至 2026-11-27 的范围检索：8 个检索式，每式最多取相关性排序前 50 条，去重后 **370 条记录**。各检索式匹配数与实际返回数如下：

| 检索式 | 日期范围内匹配数 | 返回数 |
|---|---:|---:|
| roadside camera BEV 3D object detection | 719 | 50 |
| roadside camera calibration vehicle trajectories vanishing point | 112 | 50 |
| multi-camera vehicle tracking cross-camera re-identification traffic intersection | 3,643 | 50 |
| roadside cooperative perception camera lidar radar | 981 | 50 |
| lane topology mapping signalized intersection aerial imagery | 27 | 27 |
| traffic signal timing optimization camera queue estimation intersection | 882 | 50 |
| traffic digital twin roadside perception world model | 1,166 | 50 |
| 3D occupancy world model autonomous driving BEV | 1,806 | 50 |

原始去重数据：`docs/research_sources/openalex_roadside_intersection_scoping_2026-11-27.json`；可读摘要：`docs/research_sources/openalex_roadside_intersection_scoping_2026-11-27.md`；标题/摘要启发式筛选的 45 条直接相关 + 20 条可迁移候选：`docs/research_sources/openalex_curated_shortlist_2026-11-27.md`。

这是一轮 scoping search，不是穷尽性系统综述；每个检索式只取前 50 条，检索词也会影响覆盖。370 条中包含不相关或只可间接迁移的记录，必须继续人工筛选、阅读全文、核对数据可用性和许可证。OpenAlex cited_by_count 只能辅助发现，不等于论文质量或证据强度。

## 28. IntDT：可申请获取的多场景路侧双 LiDAR 数据集

这是 Int2sec 路线的进一步扩展，数据集名为 **IntDT: A Large-scale Roadside Dual-Lidar Dataset**，对应论文 *IntDT: A comprehensive roadside dual-lidar dataset and benchmarks for urban intersection digital twins*（International Journal of Applied Earth Observation and Geoinformation, 2025, DOI <https://doi.org/10.1016/j.jag.2025.104980>）。

### 28.1 数据规模与任务

官方 GitHub README 披露：
- 10 个城市路口场景、8 类目标；80 线双 LiDAR，最远量程约 220 m。
- **IntDT-S**：单 LiDAR 视角，约 12,000 帧、338,000 个 3D 框、1,988 条 track。
- **IntDT-D**：双 LiDAR 融合视角，约 6,000 帧、198,000 个 3D 框、1,034 条 track。
- 任务包括 3D 目标检测、半监督 3D 检测、3D MOT、运动物体分割和点云补全。
- 目标类别覆盖 vehicle、pedestrian、cyclist 等；评估按 0–30 m、30–50 m、50–100 m 等距离分层。

### 28.2 获取方式

官方仓库：<https://github.com/Geo3DSmart/IntDT>。数据对研究人员免费开放，但需下载并签署数据使用协议，再发送给仓库 README 指定邮箱（wen.xiao@cug.edu.cn）；官方说明通常一周内发送下载链接。协议内容与再分发限制必须先读，README 未给出可自由商业使用的许可。

### 28.3 对智瞳灵声的价值

IntDT 的价值是高质量路侧 3D 真值和多场景覆盖，可用于评估车辆 3D 定位、轨迹 ID、双视角遮挡补偿和距离分层误差；它不是现成的纯摄像头算法，也不能替代我们当前 camera-only 路线。若能申请到数据，可作为未来验证多摄像头/多传感器 WorldState 的外部 benchmark。

论文与数据入口：<https://doi.org/10.1016/j.jag.2025.104980>；<https://github.com/Geo3DSmart/IntDT>。

## 29. 信号优化研究更新：感知范围、可解释基线与 RL 的边界

### 29.1 2026 RL 综述给出的现实判断

**Intelligent traffic signal control based on reinforcement learning: a survey**，Artificial Intelligence Review，2026-03-09，DOI：<https://doi.org/10.1007/s10462-026-11530-9>。该综述将信号控制分为 fixed-time、actuated 和 adaptive，并指出 RL/DRL 虽适合复杂动态状态和多路口协调，但真实部署受四类问题制约：高计算成本、数据需求大、跨场景泛化弱、仿真到现实（sim-to-real）差距；真实感知还有噪声、不完整观测、传感器不确定性和安全约束。综述也指出 MaxPressure 在标准假设下具有良好吞吐特性，但它逐步优化局部 pressure proxy，可能在公平性、spillback 防止和走廊协调等多目标上次优。

对智瞳灵声的意义：当前不要为了“智能”直接跳到 DQN/PPO。先把真实交通状态、车道 movement、排队和相位映射做可信，再用可解释基线比较；RL 只适合作为后续探索，而且必须有多场景、多随机种子和安全约束。

### 29.2 一个很有价值的新问题：摄像头究竟需要看多远？

**Optimal Sensing Boundary Identification for Adaptive Signal Timing via Bayesian Online Learning**，Sustainability 2026-09-07，DOI：<https://doi.org/10.3390/su18179194>。

作者提出：信号决策的上游观测距离并非越长越好。离停止线太近可能被排队车辆遮挡；太远的自由流车辆可能与当前周期决策无关，反而增加计算量、降低状态特征的区分度。方法将观测前缀长度建模为概率变量，通过 Bayesian posterior 更新识别对当前绿灯分配最有用的上游范围，再用 KNN 加权回归预测 green split。

作者在 10,368 个仿真场景中验证了收敛效果，但论文明确说明训练和验证完全在仿真环境中，尚未验证真实检测噪声和驾驶人异质性。

**迁移价值：** 摄像头视野、ROI、停止线距离和排队区不应只按“看得越远越好”配置；应结合车速、到达时间、当前/下一周期的可服务车辆、队列消散范围来确定有效观测边界。可把它作为后续摄像头部署与数据窗口选择的研究方向，而不是立即照搬 KNN 模型。

### 29.3 2026 年其他值得对照的信号优化工作

| 研究 | 核心方法 | 对我们的启发 / 限制 |
|---|---|---|
| Optimization of approach traffic signal control scheduling for four-phase intersections（Scientific Reports，2026-11-11）<https://doi.org/10.1038/s41598-026-76390-3> | 结合 queue length 与 green capacity 的解析延误函数，基于 Wardrop equilibrium 构造双层优化，优化各进口 green split | 比纯 RL 更可解释；但依赖已知 travel demand 与流量均衡假设，需用实测数据检验 |
| Traffic Signal Control for Connected Intersections using Shared Traffic Information to Minimize Network-Wide Fuel Consumption（2026-08-28）<https://doi.org/10.1016/j.scsadv.2026.100099> | 相邻路口共享上游交通信息，优化网络燃油消耗 | 作者报告相对 coordinated NEMA baseline 每车燃油降低 7.2%，上游共享再带来约 0.6% 改善；适合未来走廊协同，不是单路口第一阶段 |
| Queue-Responsive Adaptive Signal Control vs. Webster Optimization（Future Transportation 2026）<https://www.mdpi.com/2673-7590/6/2/92> | SUMO 中比较固定配时、Webster、队列响应式 TraCI 控制 | 单路口仿真报告 adaptive 相对 fixed delay 降低 14.3%，Webster 降低 4.8%；结果受该场景和需求设置限制，不能当作普遍提升率 |
| Coordinated Adaptive Signal Control for Closely Spaced Urban Intersections（2026-11-04）<https://www.mdpi.com/2673-7590/6/6/254> | 两个相邻路口的协调自适应控制，考察延误重新分配和 spillback | 提醒我们不能只看网络平均延误，要报告各进口公平性、最大队列和回溢风险 |
| Online closed-loop traffic signal control scheme updating using learning-based turning ratio prediction（2026-06）<https://doi.org/10.1016/j.cacaie.2026.100048> | 学习转向比例并在线更新闭环信号控制 | 转向比例是从车辆轨迹走向信号优化的重要中间量；应先保证 movement 分类可靠 |

### 29.4 推荐给智瞳灵声的控制算法比较顺序

1. **Fixed-time baseline**：明确现有方案、相位序列、周期、绿信比和黄/全红时间。
2. **Webster**：以可靠流量和饱和流率为输入，作为可解释的静态优化基线。
3. **Queue-responsive actuated**：使用队列/到达间隙和最小/最大绿灯，作为第一种在线响应策略。
4. **MaxPressure**：等有可信 lane-to-lane movement、下游队列和溢出风险后再比较；单路口场景要明确 pressure 的上下游定义。
5. **RL / MARL**：最后研究，重点验证泛化、安全约束、仿真到真实的差距，不把训练回报当成实际改善。

所有方法应在相同路网、同一需求 profile、同一 CARLA/SUMO seed、相同黄灯/全红/最小绿/最大绿/行人清空约束下重复实验。至少报告平均延误、P95 延误、平均/最大队列、吞吐、停车次数、燃油/CO₂、TTC 冲突、各进口公平性和 spillback 次数。

### 29.5 真实观测窗口的统计边界

当前项目可用真实交通样本约一个月，适合做初步时段特征、转向流量、排队分布和方法可行性评估，但不足以单独证明全年、季节性、节假日或异常事件下的普遍效果。建议：
- 按工作日/周末、早高峰/平峰/晚高峰、天气和异常事件分层，不要只报全月均值；
- 对样本不足的分层标注置信区间或“不足以评价”；
- 将 CARLA/SUMO 用于补充可控需求和稀有场景，但明确仿真数据与真实数据的来源差异；
- 论文/答辩中将结果表述为“在当前采样期和实验场景下的验证”，避免泛化到所有路口。

## 30. JunctionPerception 源码级复核：不只是 bbox 底边投影

本轮进一步读取了该仓库的核心 C++ 文件，而不只依赖 README/架构文档：
- <https://github.com/moavazpour/JunctionPerception/blob/main/include/jp/core/world_state.hpp>
- <https://github.com/moavazpour/JunctionPerception/blob/main/include/jp/localization/track_localizer.hpp>
- <https://github.com/moavazpour/JunctionPerception/blob/main/include/jp/localization/keypoint_footprint.hpp>
- <https://github.com/moavazpour/JunctionPerception/blob/main/src/apps/jp_run.cpp>
- <https://github.com/moavazpour/JunctionPerception/blob/main/src/apps/jp_eval.cpp>

### 30.1 WorldState 的真实边界

代码里的 schema v2 注释写得很明确：它是**单个摄像头在一个 frame 的观察结果**，不是多摄像头融合后的全路口状态。字段包括 scene_id、camera_id、frame、timestamp_ns、time_source（media/capture/arrival）、source（live/oracle/replay）、objects[] 和 signals[]。每个对象有 local ID、类别、vru/rider、x/y、vx/vy、speed、speed_std、heading、heading_source、position covariance（xx/xy/yy）、confidence、length/width、validated。

Schema v2 还明确删除了 events、zones 和 turning flags，理由是这些内容不再由该模块计算；同时增加 camera_id 和 time_source。这与我们应保持 WorldState 精简、职责单一的判断一致。路口级 global ID 与融合由 manager 层处理，不能把 camera-local schema 误当成最终 site schema。

### 30.2 地面接触点定位比简单 bottom-center 更复杂

TrackLocalizer 提供三种接触点模型：
- `none`：直接使用 bbox 底边中点；
- `ray_offset`：根据相机射线和类别尺寸近似修正可见接触点到车辆 footprint 中心；
- `box_fit`：结合相机模型，将类别尺寸的 3D box 拟合到 2D 检测框；若目标贴近图像边界或拟合失败则回退 ray_offset。

它还支持四个底部角点 keypoints：将四角投影到地面，得到 footprint 中心、车辆航向和长宽。角点置信度不足、尺寸比例不合理或接近地平线时会拒绝使用。这个方法有机会改善单纯 bbox bottom-center 的偏差，但依赖可用的车辆角点模型/关键点检测，不能凭空获得。

### 30.3 不确定性和异常轨迹处理

源码中的 LocalizerOptions 具体体现了不确定性意识：
- 图像 bbox 底部像素噪声经过 homography 后变成各向异性的地面测量协方差，沿相机射线方向误差更大，并随距离变化；再加 footprint/calibration 的误差下限。
- 使用常速度 Kalman filter；创新量采用 2 自由度 Mahalanobis gate，默认阈值 18.4；连续 3 帧被拒绝后 re-anchor，避免轨迹永久卡在旧位置。
- 发生遮挡时，位置标准差可放大 5 倍；轨迹超过 5 秒未见则丢弃。
- 速度不够可靠或车辆静止时，不强行从位置抖动推算航向；低速时保留上一次 heading。角点可以为静止车辆提供方向和 footprint。

这些具体数值是 JunctionPerception 在其数据与模型下的默认值，不应直接复制成智瞳灵声的参数；值得迁移的是“测量协方差、创新门限、遮挡增噪、重锚、生命周期和方向置信度”这些机制。

### 30.4 评估体系也值得复用

`jp_eval` 不只计算一个 mAP，而是对每帧定位结果与 TUMTraf LiDAR 真值做关联，输出：
- precision / recall / false positives / unlabelled；
- position error mean/median/P90；
- heading error、speed error；
- MOTA、IDF1、ID switches；
- BEV footprint IoU、3D IoU、车辆长宽误差；
- 按类别和距摄像头距离分组的结果；
- 将“检测到了但位置超出匹配门限”的 displaced 对象单独统计，避免把定位错位误记成普通漏检。

`jp_run` 可以直接输出每帧 JSONL camera observation、tracks CSV、BEV debug video 和 overlay video；它还会用 calibration validated region 标记对象是否落在已验证区域内。其 timing 统计会排除 warm-up，并明确吞吐量不包含 decoding，因此论文对比时必须区分模型推理帧率与完整摄像头端到端帧率。

### 30.5 对智瞳灵声的具体迁移建议

1. 不重写 YOLO/VehicleTracker；先在 adapter 中增加 contact-point source、heading_source、position covariance、speed_std、validated_region 和 source/time_source。
2. 将 bbox bottom-center 保留为 baseline，再用现有类别尺寸与相机参数评估 ray_offset/box_fit；先用 CARLA ground truth 比较，确认收益后再保留。
3. 对远距离/遮挡目标按协方差降权，不能只看 detector confidence。
4. 评估报告加入 range bins、position P50/P90、heading/speed error、ID switches、displaced objects 和 validation coverage。
5. 单摄像头 WorldState 与 site-level WorldState 分开命名和版本化，避免后续多摄像头扩展时破坏旧 API。
