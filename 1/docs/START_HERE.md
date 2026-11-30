# 智瞳灵声 · 工程入口

> 当前唯一入口。更新日期：2026-11-27。新对话、新协作者和本地开发均从这里开始，不再逐份翻阅历史交接文件。

## 先读这三份

1. [DIRECTION.md](DIRECTION.md)：产品主线、已排除路线和判断依据。
2. [ARCHITECTURE.md](ARCHITECTURE.md)：当前系统结构、数据流、接口和运行方式。
3. [HANDOFF.md](HANDOFF.md)：唯一有效的当前状态、已验证成果、工作区注意事项和下一项实施任务。

## 需要时再读

- [AI_ENGINEERING_INDEX.md](AI_ENGINEERING_INDEX.md) 与 [AI_ENGINEERING_GUIDE.md](AI_ENGINEERING_GUIDE.md)：跨模块定位源码和 Graphify 查询。
- CARLA_PERCEPTION_BENCHMARK.md、CARLA_SIGNAL_PLANNING.md：CARLA 感知评测与离线信号配时规划。
- CARLA_WORLDSTATE_EXPERIMENT_2026-11-27.md、CARLA_CONTACT_OFFSET_EXPERIMENT_2026-11-27.md、CARLA_CAMERA_POSE_EXPERIMENT_2026-11-27.md：最新实测数据和实验边界。
- [CARLA_TRACKER_HEADING_EXPERIMENT_2026-11-27.md](CARLA_TRACKER_HEADING_EXPERIMENT_2026-11-27.md)：VehicleTracker 朝向估计、BEV IoU 无 oracle-heading 评测与七组 CARLA 结果。
- [CARLA_CAMERA_POSE_GRID_SWEEP_2026-11-27.md](CARLA_CAMERA_POSE_GRID_SWEEP_2026-11-27.md)：16 点全因子机位扫描、第二随机种子候选复测与 Pareto 结果。
- [CARLA_ASSET_MODIFICATIONS.md](CARLA_ASSET_MODIFICATIONS.md)：CARLA 交通灯资产修改的当前 SHA256、备份状态和未完成验收项。
- OPEN_SOURCE_INTEGRATION_ASSESSMENT_2026-11-27.md：已下载开源仓库的落地评估。
- UNIFIED_SYSTEM_INTEGRATION_DESIGN.md：管理端统一运行中心设计背景。

## 统一工程规则

- 新功能优先接入 api/、web-admin/ 现有主链路，不在旧目录重复造轮子。
- 先复用现有检测、跟踪、标定、交通状态、CARLA 会话和管理端能力；每次改动都做最小可验证闭环。
- CARLA ground truth 只用于评估，不进入生产检测、跟踪或规划输入。
- 没有人工几何标注/有效标定时，不输出伪造的车道级或米制指标。
- 不把单场景仿真指标包装成真实路口泛化结论；不直接控制真实交通信号机。
- 保留现有未提交修改。禁止为了“清洁工作区”执行 reset、clean、stash 或未经确认的批量删除。

## 文件组织

- docs/HANDOFF.md 是唯一有效的当前交接文件；旧日期交接文件不再作为接手入口。
- 实验原始数据保留在 api/output/carla_experiments/；精选实验副本与研究归档位于 F:/AI/项目路线规划/实验成果/。
- 开源仓库隔离在 F:/AI/项目路线规划/third_party/，不得直接把未经适配的研究代码并入生产链路。
- 历史过程记录、原始证据和当前可执行文档分开管理；不确定价值的文件不删除。

## 接续方式

新对话只需打开本文件和 HANDOFF.md，从 HANDOFF 中“下一项实施任务”继续。完成一个可验证功能后，更新 HANDOFF 的状态、测试结果和下一项任务。
