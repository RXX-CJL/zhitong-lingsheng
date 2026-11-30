# 第一轮研究决策摘要（2026-11-27）

整理与研究：ChatGPT（GPT-6）  
项目现状核对：WebCodex  
用途：给后续研究、Claude Code / DSH / WebCodex 协作提供共同依据。

## 结论

1. 不要先做 3D。先做路口级、米制、带不确定性的 2D BEV / WorldState。
2. 最接近的开源参照是 JunctionPerception：相机本地检测跟踪 → 地面定位 → camera observation → 路口级时钟同步与多相机融合 → global ID → lane traffic → site_state → BEV UI。
3. JunctionPerception 的结果提醒我们远距离定位很脆弱：其报告中 0–40 m 有 85% 的对象在 2 m 内，40–60 m 只有 25%，60–80 m 只有 9%。0.55 m 中位误差只对落在 2 m 内的子集成立，不能泛化为整体误差。
4. 我们已有 TrackObservation、homography、FlowCounter、QueueEstimator、LiveTrafficState、Webster planner；现在是单摄像头主链路，缺路口级 world model、多摄像头时间同步与全局 ID。
5. SinD v2.0、UrbanIng-V2X、RESOLVE、DAIR-V2X、TUMTraf 是第一批值得申请/复核的数据集。受限数据要登记许可，不能把非商业数据用于商业分发。
6. Webster 保留为可解释基线；后续再比较 actuated 和 Max-Pressure。SUMO 可负责成熟交通流与信号控制仿真，CARLA 继续负责视觉/3D/感知验证。
7. 航拍重建/ODM/3DGS 是静态场景初始化与展示层，不会自动产生可测量道路拓扑或实时动态车辆。
8. 额外值得纳入数据集清单：Rope3D（50k 路侧图像、1.5M+ 3D 目标，单目路侧 3D）、IPS300+（14,198 高密度路口帧）、RoScenes（64,000 m² / 21.13M 3D 标注，但禁止商业使用）、TUMTraf-Accid3nD（事故长尾场景）。
9. 最新的 HeightFusion++（Scientific Data，2026-11-19）覆盖 600 m 连续路段、7 个路侧点位、13 路 RGB、11 路 LiDAR、2 路 4D 毫米波雷达，提供恶劣天气与 PTP 时间同步案例；但模型训练算力远超当前设备。
10. 还应加入 CORP（18 cameras / 9 LiDARs / 205k images / 102k point clouds）与 RCooper（50k images / 30k point clouds，路口与走廊）。
11. BEVHeight/BEVHeight++ 是专门为高位路侧摄像头设计的 camera-only 3D BEV 方向，值得后续与现有 homography 做对照；但训练和推理资源必须实测。
12. 自动航拍车道拓扑生成已有研究，2026 年一项工作在 Sydney 数据上的 F1 为 0.63，因此地图应先自动生成草案，再人工核验车道连接和信号 movement。
13. 智能路口数字孪生综述的可访问 arXiv v1 纳入 85 篇独立文献（初始 544 篇），区分 digital shadow 的单向同步与 true digital twin 的双向反馈；当前智瞳灵声更适合表述为实时数字影子/建议型孪生原型，后续按 SIL → HIL → shadow mode → phased live deployment 升级，不必立即控制真实信号机。
14. 2025 年已有 CARLA-SUMO + 4 cameras + 64-line LiDAR 的路侧数字孪生仿真论文，采用 YOLOv5 + PointPillars 决策级晚融合；但只做仿真数据，远距离、夜雨雾和 VRU 泛化不足，且使用 RTX 3090。
15. UTDT（2026）是更直接的交通流数字孪生基准，包含单路口 MOT、多路口轨迹关联、轨迹修复和孪生同步；但论文承认当前离线处理，仓库示例偏 CARLA 轨迹回放，公开代码有硬编码数据库密码，不能直接运行/复用。
16. InfraOcc（2026）提供 290 段固定路侧 occupancy 序列，静态基础设施占 occupied voxels 97.3%，动态目标中位占据比例 1.8%；支持把静态地图与动态交通对象分层建模。
17. Infrastructure-Centric World Models 提出固定路侧的 temporal depth（长期观察同一地点）与车载 spatial breadth（覆盖多地点）互补，是适合我们长期积累路口规律的研究方向，但属于 vision preprint。
18. 单目路侧物理参数估计论文报告 0.26m 日间/0.27m 夜间距离误差、0.41km/h 速度误差，但使用 DGPS、IMU、激光测距仪、罗盘和棋盘格标定；不能称为免标定方案。
19. DGT 2026 在线跨摄像头跟踪报告 90 FPS，但 IDF1 61.19/70.49，且不提供米制 site frame；可研究 global ID 管理，不替代几何标定。
20. OpenAlex 第一轮范围检索 8 个检索式、370 条去重记录（2024–2026），已保存原始 JSON、摘要和 65 条启发式候选清单。
21. IntDT 是可申请的多场景路侧双 LiDAR 数据集：10 个场景、80 线、220m，IntDT-S 12k 帧/338k 3D 框/1988 tracks，IntDT-D 6k 帧/198k 3D 框/1034 tracks；签署协议后向研究者开放，可作为未来空间定位/跟踪外部真值，但不是 camera-only。
22. 2026 RL 综述指出 RL 部署受算力、数据效率、泛化、sim-to-real 和感知不确定性制约；MaxPressure 在公平性、spillback、走廊协调等多目标下也可能次优。
23. 2026 Bayesian sensing boundary 研究发现观测距离不是越远越好，远端自由流车辆可能增加噪声；摄像头 ROI 应结合当前/下一周期可服务车辆和队列消散范围确定。
24. 控制比较顺序建议：fixed-time → Webster → queue-responsive actuated → MaxPressure → RL/MARL；所有算法使用同一需求、seed、安全约束和多维指标。
25. 真实交通样本约一个月，适合可行性和初步时段分析，不足以代表全年/节假日/异常事件；结果必须按时段与场景分层，并将仿真补充数据明确标识。
34. WorldState v1 首轮实现采用单摄像头适配，不重写 detector/tracker/FlowCounter；camera-local track key、time_source、坐标空间和 quality flags 显式化。未知 heading / position covariance / site frame / signal phase 保持 null 或 not_mapped。该实现仅是数据契约与管理端实时展示的第一步，不代表多摄像头融合完成。
26. 2026-11-27 已在 CARLA 0.9.16 完成实际端到端检测/跟踪/真值评测。100 帧距离扫描中，26.8/33.7/47.5m 三辆车匹配召回 100%，56.6m 卡车 12%；车辆组总体 P=100%、R=78%、F1=87.64%，仅为单场景受控结果。
27. 两组移动 Tesla 轨迹的相机几何反投影速度回归误差分别 +1.82% 与 -0.28%；bottom-center 到 CARLA actor 原点残差中位数约 1.3–1.5m，主要是前向参考点偏移，不能直接当作标定误差。
28. CARLA GT 现已保存 3D bbox 8 个世界坐标角点，仍只进入 ground_truth.jsonl；下一步用其做 footprint / projected 3D bbox 评测和 ray_offset 修正，不回流感知或规划。
29. benchmark 修正了真实模型预热、同地图重复 load_world 超时，并增加 benchmark-only ByteTrack high/new 阈值参数；生产默认值保持不变。全量 api/tests 223 passed，58 warnings。
30. JunctionPerception 与 BEVHeight_Plus 已 shallow clone 到 F:/AI/项目路线规划/third_party，均为 MIT。前者适合作为 WorldState/多摄像头架构参照，不整套替换；后者依赖 PyTorch 1.9/MMCV 1.4 旧栈，暂不安装进主环境。
31. 新增 projected 3D bbox → 2D detection bbox IoU 交叉评测。距离扫描场景在 IoU 0.05–0.30 下仍是 312/0/88，56.6m 卡车召回仍 12%，说明该场景远距漏检不是 actor-reference-point 匹配假象；移动汽车场景则显示 IoU 阈值敏感性，必须并列报告两套口径。
32. 目前已具备两套独立评测口径：actor reference point 与 image-plane projected 3D bbox IoU。前者保留历史可比性，后者更贴近可见车身框；两者差异和 IoU 阈值敏感性必须公开，不应挑选最漂亮的数字。
33. JunctionPerception-style contact offset 离线对照扩展到 7 组场景，覆盖 baseline、横向/斜向车辆及 3 种相机位姿；YOLO 预测类别 + 50% scaled ray offset 中位残差为 0.106–0.613m。完整 half-length 在部分场景过度补偿。未改生产 SpeedCalibrator，仍需真实摄像头/不同路口验证。
34. CARLA Camera Sensor 位姿对照：同一组 4 车场景下，8m/-30°/yaw179.54° 的最远卡车召回只有 3%；同安装点仅将 yaw 改为 202.3° 后，卡车召回达到 100%、车辆 F1 99.8%。横向移位后卡车召回 89%，但 contact offset 中位误差从 0.613m 降到 0.456m。相机位姿是部署优化变量，不能只优化总 F1。

## 优先路线

- P0：定义 IntersectionWorldState v1，不重写现有 traffic modules。
- P1：CARLA 单摄像头投影误差实验，actor ground truth 只用于评估。
- P2：CARLA 双摄像头部分重叠场景，验证时钟同步、global_id、coasting、unfused。
- P3：真实视频 + 少量控制点，验证流量、排队数、队列长度。
- P4：SinD / TUMTraf / UrbanIng 数据集复核。
- P5：BEV 稳定后再做三维场景层。

## 硬性边界

- 不改项目主线：摄像头交通采集 → 分析 → 配时建议 → CARLA 验证。
- 不用 CARLA ground truth 作为规划器输入。
- 不用未标定几何伪造米制数据。
- 不把停车时间称为控制延误。
- 不把历史回放或数据集真值称为实时感知。
- 不把 3DGS 视觉逼真当作几何精度。
- 不把论文结果写成项目自身实测结果。

完整分析见：`docs/RESEARCH_LANDSCAPE_2026-11-27.md`。
