# CARLA Camera Pose Grid Sweep 实测报告

> 日期：2026-11-27。状态：P1 已完成。实验均使用真实 CARLA Camera Sensor、项目 YOLO 与 VehicleTracker；CARLA ground truth 仅用于离线评测。没有修改生产检测、跟踪、标定或默认参数。

## 一、执行摘要

完成两轮自动化实验：

- **全因子扫描**：2 × 2 × 2 × 2 = 16 个机位组合，Town10HD_Opt，每个机位 120 帧，随机种子 20261127。
- **第二种子候选复测**：从首轮筛选 7 个候选，每个机位 240 帧，随机种子 20261128。
- 共 23 个 CARLA run，全部成功；23/23 均捕获到目标帧数，均生成 4 辆场景车辆，0 个 walkers，评测状态均为 ok；无失败 run。
- 本轮最终全量 API 测试：**244 passed，58 warnings**；扫描器专项测试 **9 passed**；脚本与测试 `py_compile` 通过；`git diff --check` 通过。
- CARLA Server 已关闭，释放仿真资源。

这轮最重要的发现：在当前 Town10HD_Opt 场景中，**低位 5.732m + 俯角 -30° + yaw 202.3° + 世界 Y 偏移 0m** 的检测表现跨两个随机种子稳定：车辆召回、最远车辆召回、best-track actor-frame coverage 和 track-ID purity 均为 100%。但该位姿的 BEV footprint IoU 中位数约 0.646、修正后接地点误差约 0.544m，说明检测最优不等于定位最优。

这只是一个 CARLA 路网、一个四车场景（其中 1 辆 autopilot、3 辆静态车）的机位筛选实验，不能直接视为真实路口的安装结论。

## 二、扫描器实现

新增：

- `scripts/run_carla_camera_pose_sweep.py`
- `api/tests/test_carla_camera_pose_sweep.py`

扫描器能力：

1. 复制基础场景 JSON，只改 Camera Sensor 的 transform；保留车辆、灯组、地图、相机分辨率、FOV 等其余配置。
2. 支持全因子网格 `--grid`，也支持自定义候选 `--poses-json`。
3. 每个机位复用现有 `run_carla_benchmark.py --camera-from-scene`，真实创建指定位姿的 CARLA Camera Sensor。
4. 自动运行 projected bbox IoU、WorldState 投影和 contact offset / tracker-heading 评测。
5. 自动汇总车辆召回、远端目标召回、best-track actor-frame coverage、ID purity、heading coverage、朝向误差、接地点误差和估计朝向 BEV IoU。
6. 自动计算多目标 Pareto 前沿，并生成 JSON、CSV、Markdown、逐 run 日志、场景配置和 SHA256。
7. 支持只生成配置而不启动 CARLA：`--grid --generate-only`。
8. 支持 `--dry-run` 预览候选、不写文件；支持 `--resume`，恢复前校验基础场景与每个机位配置的 SHA256/位姿一致性。
9. 每个机位结束后增量写入 `sweep_state.json`、进度版 `sweep_config.json`、JSON/CSV/Markdown 指标快照；中断后保留已完成机位的指标。

默认 16 点网格：

| 因子 | 水平 |
|---|---|
| 相机高度 | 5.732m、8.0m |
| 俯角 | -23.445°、-30° |
| yaw | 179.536°、202.3° |
| 世界 Y 偏移 | 0m、+2.645m |

运行方式：

```powershell
python scripts/run_carla_camera_pose_sweep.py --grid --frames 120 --warmup-frames 8 --seed 20261127
```

候选复测：

```powershell
python scripts/run_carla_camera_pose_sweep.py --poses-json api/output/camera_pose_sweeps/holdout_candidates_seed20261128.json --frames 240 --warmup-frames 8 --seed 20261128
```

## 三、全因子扫描结果（seed 20261127）

结果目录：`api/output/camera_pose_sweeps/20261127-160712/`

16/16 成功，120 帧/机位，固定 seed 20261127。

| 机位候选 | Vehicle recall | Far recall | Track coverage | ID purity | Heading coverage | Heading error median | Contact error | BEV IoU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5.732m / -30° / 202.3° / Y+0 | **100.0%** | **100.0%** | **100.0%** | **100.0%** | 89.5% | 0.63° | 0.543m | 0.646 |
| 5.732m / -30° / 179.536° / Y+0 | 81.5% | **100.0%** | 75.0% | 72.4% | 87.5% | 0.26° | 0.534m | 0.676 |
| 5.732m / -30° / 179.536° / Y+2.645 | 82.7% | 31.7% | 75.0% | 90.7% | 89.5% | 0.69° | 0.406m | **0.688** |
| 5.732m / -23.445° / 202.3° / Y+0 | 74.8% | 0.0% | 74.8% | 100.0% | 89.5% | 0.51° | **0.204m** | 0.661 |
| 8m / -30° / 179.536° / Y+0 | 75.0% | 0.0% | 75.0% | 100.0% | 89.5% | 0.45° | 0.391m | 0.684 |
| 8m / -30° / 202.3° / Y+0 | 77.3% | 9.2% | 75.0% | 100.0% | 89.5% | 0.74° | 0.559m | 0.658 |

全因子 16 点中有 9 个非支配候选。完整逐点结果见 `sweep_report.md` 和 `sweep_results.csv`。

### 因子边际均值（描述性统计）

| 因子 | 水平 | 平均 Vehicle recall | 平均 Far recall | 平均修正接地点误差 | 平均 BEV IoU |
|---|---|---:|---:|---:|---:|
| 高度 | 5.732m | 82.7% | 41.5% | 0.456m | 0.674 |
| 高度 | 8m | 75.4% | 1.8% | 0.478m | 0.668 |
| 俯角 | -30° | 83.3% | 42.6% | 0.477m | 0.669 |
| 俯角 | -23.445° | 74.9% | 0.6% | 0.456m | 0.672 |
| yaw | 179.536° | 76.5% | 16.6% | 0.450m | 0.680 |
| yaw | 202.3° | 81.6% | 26.7% | 0.483m | 0.661 |

初步趋势：低位与更陡俯角提升本场景检测召回和远端目标召回；yaw 202.3° 提高车辆召回，但平均 BEV IoU 较低、接地点误差略大。存在明显交互效应，不能把边际均值理解为普适规律。

## 四、第二随机种子复测（seed 20261128）

结果目录：`api/output/camera_pose_sweeps/20261127-162158/`

7/7 成功，240 帧/机位。

| 机位候选 | Vehicle recall | Far recall | Track coverage | ID purity | Heading coverage | Heading error median | Contact error | BEV IoU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5.732m / -30° / 202.3° / Y+0 | **100.0%** | **100.0%** | **100.0%** | **100.0%** | 89.5% | 0.64° | 0.544m | 0.646 |
| 5.732m / -30° / 202.3° / Y+2.645 | 99.8% | **100.0%** | 99.8% | 100.0% | 89.5% | 0.93° | 0.499m | 0.666 |
| 5.732m / -30° / 179.536° / Y+0 | 78.2% | **100.0%** | 78.2% | 100.0% | 89.5% | 0.31° | 0.382m | **0.695** |
| 5.732m / -23.445° / 202.3° / Y+0 | 74.9% | 0.0% | 74.9% | 100.0% | 89.5% | 0.52° | **0.181m** | 0.661 |
| 8m / -30° / 179.536° / Y+0 | 75.0% | 0.0% | 75.0% | 100.0% | 89.5% | 0.45° | 0.383m | 0.684 |
| 8m / -30° / 202.3° / Y+0 | 76.2% | 5.0% | 75.0% | 100.0% | 89.5% | 0.74° | 0.555m | 0.658 |

### 两个种子共同支持的结论

- **检测优先候选**（5.732m / -30° / yaw202.3° / Y+0）：两个种子 Vehicle recall、Far recall、Track coverage、ID purity 均为 100%；heading error median 0.632–0.637°。BEV IoU 约 0.646，修正接地点误差约 0.544m。
- **高召回备选**（5.732m / -30° / yaw202.3° / Y+2.645）：两个种子 Vehicle recall 99.6–99.8%，Far recall 和 ID purity 均 100%；BEV IoU 约 0.666–0.667，接地点误差约 0.499–0.511m。
- **BEV / 接地点折中候选**（5.732m / -30° / yaw179.536° / Y+0）：两个种子 Far recall 均 100%，BEV IoU 0.676–0.695，接地点误差 0.382–0.534m；但 Vehicle recall 78.2–81.5%，且首轮 ID purity 仅 72.4%，稳定性仍需检查。
- **低接地点误差候选**（5.732m / -23.445° / yaw202.3° / Y+0）：两种子接地点误差 0.181–0.204m，但 Far recall 均为 0，Vehicle recall 约 74.8%；不能作为整体感知最佳机位。

## 五、补充候选筛查（seed 20261130）

在两轮 23-run 主扫描后，又对 6 个低位机位候选进行了 240 帧筛查，输出目录：`api/output/camera_pose_sweeps/20261127-195402/`。6/6 成功，全部捕获 240 帧；基础场景、模型、阈值和车辆布置保持不变。

| 机位（高度 / pitch / yaw） | Vehicle / far recall | Track continuity | ID purity | Heading coverage | 接地点误差（候选） | BEV IoU |
|---|---:|---:|---:|---:|---:|---:|
| 5.732m / -27° / 198° | 100% / 100% | 99.79% | 99.79% | 87.72% | **0.232m** | 0.666 |
| 5.732m / -27° / 202.3° | 100% / 100% | 100% | 100% | 89.47% | 0.276m | 0.663 |
| 5.732m / -30° / 198° | 100% / 100% | 99.90% | 100% | 89.47% | 0.418m | 0.672 |
| 5.732m / -30° / 202.3° | 100% / 100% | 100% | 100% | 89.47% | 0.552m | 0.647 |
| 5.732m / -30° / 206° | 100% / 100% | 100% | 100% | 89.47% | 0.241m | 0.654 |
| 5.732m / -33° / 198° | 100% / 100% | 99.17% | 99.79% | 87.72% | 0.434m | **0.676** |

这组筛查显示：在当前四车单场景中，六个候选的车辆召回与最远目标召回均达到 100%，但接地点误差（0.232–0.552m）和 BEV IoU（0.647–0.676）仍有明显差异。`-27°/198°` 的接地点误差最低，`-33°/198°` 的 BEV IoU 最高；不能仅凭检测召回选出通用机位。该组是同一基础场景下的补充筛查，不等于跨种子复测，也不改变生产标定参数。

完整结果见 `sweep_report.md`、`sweep_results.json`、`sweep_results.csv`；逐机位原始 run 位于 `api/output/carla_experiments/`。

## 六、指标口径与限制

- Vehicle recall 来自现有基准的车辆参考点评测；Far recall 来自投影 3D bbox 与检测框 IoU=0.1 的最远 GT actor 召回。两者不是同一个指标。
- Track coverage 定义为每个 GT actor 的最佳单一 tracker ID 匹配帧数 / 该 actor GT 帧数，按 actor 帧汇总；可惩罚 ID 碎片化，但不等同于 IDF1/HOTA。
- ID purity 是轨迹关联中主导 actor 观测数 / 已匹配观测数。
- Heading coverage/error 仅在离线阶段用 CARLA 真值速度 ≥0.8m/s 定义移动评测子集；速度和 CARLA yaw 不参与估计器输入。
- BEV footprint IoU 使用 VehicleTracker 轨迹估计朝向；没有使用 CARLA oracle heading。
- 接地点修正误差使用 50% scaled class-prior 候选，仅作为比较指标；不修改生产 SpeedCalibrator 默认。
- 当前基础场景只有 4 辆车，其中 1 辆 autopilot、3 辆静态车。两种子仍属于单地图、单机位基准场景，不足以证明真实路口泛化。
- 世界 Y 偏移是 CARLA 世界坐标 Y 方向位移，不应误读为严格垂直于相机光轴的横向平移。

## 七、工程输出

主工程：

- 扫描器：`scripts/run_carla_camera_pose_sweep.py`
- 测试：`api/tests/test_carla_camera_pose_sweep.py`
- 全因子输出：`api/output/camera_pose_sweeps/20261127-160712/`
- 第二种子复测：`api/output/camera_pose_sweeps/20261127-162158/`
- 自定义候选清单：`api/output/camera_pose_sweeps/holdout_candidates_seed20261128.json`

全因子目录包含 16 份场景配置、benchmark 与评测日志、JSON/CSV/Markdown 结果；holdout 目录包含 7 份配置和同样的报告证据。各 CARLA run 原始数据保存在 `api/output/carla_experiments/`。

## 八、下一步

1. 在 CARLA 增加多辆同时运动的车辆、弯道/转向、横穿、遮挡后重识别和不同车道方向，检查当前最优机位是否只是对当前直线路径有效。
2. 用更多随机种子复测前 2–3 个候选，并引入 IDF1/HOTA 或等价的序列级身份指标。
3. 对真实路口固定摄像头视频人工标注少量车辆接地点、车道和运动方向，验证 CARLA 中发现的机位偏差。
4. 在通过真实视频验证前，不把任何机位直接写入生产默认或包装为真实路口最佳安装角度。
