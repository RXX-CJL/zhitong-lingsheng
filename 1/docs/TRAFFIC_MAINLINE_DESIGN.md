# 交通状态主线 · 数据契约与模块设计（v1）

> 日期：2026-11-21
> 状态：设计冻结，进入实现
> 依据：`docs/DIRECTION.md`、`docs/CLAUDE_NEXT_STEPS_2026-11-19.md`、
> `F:\AI\项目路线规划\智瞳灵声_项目方向调查与技术路线研究报告_20261120.md`
> 本文件只定义“做什么、怎么表示、怎么验收”，不代表任何功能已经实测完成。

---

## 0. 本轮范围

**做：**

1. 道路空间与交通状态的数据契约（纯 Python，可序列化）。
2. 像素/地面/路口三套坐标的转换与几何工具。
3. 车道级流量计数纵向切片：有向计数线、跨帧去重、轨迹接力、分窗口导出。
4. Webster 单点配时计算（含边界与不可行原因）。
5. 排队车辆数、队列长度、停车时间的最小实现。
6. 确定性单路口微观仿真 + 固定/Webster/感应/可信度修正四种控制器。
7. 感知误差注入（漏检、误检、延迟）与多随机种子对照实验 CLI。
8. 单元测试、集成测试、可复现实验报告。

**不做（本轮明确移出）：**

- 前端页面、数据库新表、管理端导航改造。
- CARLA / SUMO 接入（仿真器做成可替换接口，下一轮再接）。
- 多摄像头轨迹重建、BEV 网络、强化学习、V2X、K230 部署。
- 真实路口信号控制。系统只输出建议。

---

## 1. 坐标系（必须先统一，否则后面全是隐性 bug）

| 坐标系 | 定义 | 来源 |
|---|---|---|
| 图像坐标 `image` | `u` 向右，`v` 向下，像素 | 检测框、场景标注 |
| 相机地面坐标 `camera_ground` | `x` 沿相机光轴向前，`y` 向右，米 | `speed_calibration.make_unprojector()` |
| 路口坐标 `intersection` | 原点在路口中心，`+x` 东，`+y` 北，米 | 本模块定义 |

- 相机地面坐标 → 路口坐标用二维相似变换（缩放 + 旋转 + 平移），由至少 2 个已知点确定。
- 计数线和车道多边形**必须显式声明** `coordinate_space`，禁止跨空间比较。
- 没有标定时允许使用图像坐标做“过线计数”，但所有米制指标（队列长度、延误）必须返回 `UNCOMPUTABLE`，不得用默认像素当米。

---

## 2. 核心数据契约

所有契约使用 `dataclass(frozen=True)`，字段语义固定，可序列化为 JSON。

| 契约 | 关键字段 | 语义 |
|---|---|---|
| `Validity` | `status`, `reason`, `confidence`, `flags` | 每个指标必须带状态；`UNCOMPUTABLE` 必须有 `reason` |
| `CameraCalibration` | `camera_id`, `frame_size`, `method`, `homography_px_to_ground`, `rms_m`, `calibrated`, `confidence` | 标定来源与可信度；无矩阵不得标 `calibrated` |
| `Point2D` | `x`, `y` | 二维点 |
| `Lane` | `lane_id`, `approach_id`, `movement`, `polygon`, `width_m`, `validated`, `coordinate_space` | 车道几何；未标注则 `validated=False` |
| `CountingLine` | `line_id`, `approach_id`, `a`, `b`, `lane_id`, `allowed_direction`, `coordinate_space` | 有向计数线；方向由 `a→b` 的左侧/右侧定义 |
| `IntersectionGeometry` | `intersection_id`, `lanes`, `counting_lines`, `queue_zones`, `validated` | 路口几何集合；缺计数线时流量不可算 |
| `TrackObservation` | `track_id`, `ts`, `frame_id`, `class_name`, `bbox`, `confidence`, `ground_xy`, `camera_id`, `flags` | 单帧单目标观测；`ts` 为视频时间，不是墙钟 |
| `MovementCount` | `window_start/end`, `approach_id`, `lane_id`, `movement`, `count`, `valid_track_count`, `rejected_count`, `validity` | 分窗口流量 |
| `QueueMetric` | `ts`, `approach_id`, `lane_id`, `vehicles`, `length_m`, `method`, `validity` | 排队指标；无标定时 `length_m=None` |
| `DelayMetric` | `window_start/end`, `approach_id`, `kind`, `mean_s`, `sample_count`, `reference_speed_mps`, `validity` | `kind` 只能是 `stop_time` / `stop_delay` / `control_delay` |
| `Phase` | `phase_id`, `green_s`, `yellow_s`, `all_red_s`, `served_movements` | 单个相位；`served_movements` 为 `(approach, movement)` |
| `SignalPlan` | `plan_id`, `phases`, `cycle_s`, `offset_s`, `source`, `warnings` | 配时方案；构造时校验周期与相位之和 |
| `ExperimentRun` | `run_id`, `scenario_id`, `seed`, `warmup_s`, `duration_s`, `demand_vph`, `perception_condition`, `method`, `plan_id`, `metrics`, `status` | 一次可复现实验的完整描述 |

### 2.1 状态规则

| 状态 | 使用条件 |
|---|---|
| `OK` | 所有前置条件满足，置信度正常 |
| `DEGRADED` | 能算但不可信：未标定、低置信、轨迹中断、只到进口道级别 |
| `UNCOMPUTABLE` | 前置条件缺失：无计数线、无车道、无标定却要算米制、数据不足 |

**硬规则：**

- 场景几何没标注 → `UNCOMPUTABLE`，不用默认值兜底。
- 能算车数但算不了米 → `DEGRADED`，`length_m=None`，并在 `flags` 里带 `UNCALIBRATED`。
- 转向不可靠 → `movement="unknown"`，只出进口道总流量，不伪造左转/右转。
- 所有外部输入（检测置信度、标定残差）必须进入 `confidence` 计算，不能只写一个主观分数。

---

## 3. 流量计数算法

### 3.1 有向线段穿越

对计数线 `a→b` 和连续两点 `p_prev→p_cur`：

```
side(p) = cross(b - a, p - a)
```

- `side` 变号且交点落在线段 `a→b` 内 → 发生一次穿越。
- `side_prev > 0, side_cur < 0` 记为 `pos_to_neg`，反之为 `neg_to_pos`。
- 若计数线声明 `allowed_direction`，反向穿越不计入，只累加 `rejected_count`。

### 3.2 去重与轨迹接力

- 同一 `track_id` 对同一条线只计一次；2 秒内的抖动穿越直接丢弃。
- 轨迹丢失去重：目标消失 ≤2 秒、新目标出现位置距消失点 ≤8 米、运动方向余弦 ≥0.7、
  且候选唯一时，判定为同一辆车的 ID 切换，继承已计线集合，并打 `TRACK_SWITCH` 标记。
- 接力后置信度乘 0.8；候选不唯一时不接力，宁可少计也不重复计。

### 3.3 分窗口聚合

- 默认 60 秒窗口，按视频时间对齐。
- 输出按 `(window, approach, lane, movement)` 聚合，带唯一轨迹数、拒绝数、状态、置信度。
- 导出 JSON 与 CSV；CSV 列固定，方便后续做人工真值对比。

---

## 4. Webster 单点配时

### 4.1 输入

- 每相位：设计流量 `q_i`（vph）、饱和流率 `s_i`（vphpl）、车道数 `n_i`。
- 启动损失 `startup_lost_s`、黄灯 `yellow_s`、全红 `all_red_s`。
- 周期上下限、最小/最大绿灯。

### 4.2 计算

```
y_i = q_i / (s_i * n_i)
Y   = Σ y_i
L   = Σ (startup_lost + yellow + all_red)
C_o = (1.5L + 5) / (1 - Y)
C   = clamp(C_o, C_min, C_max)
g_eff_i = (y_i / Y) * (C - L)      # 有效绿灯
g_i     = g_eff_i + startup_lost   # 物理绿灯
```

- `Y >= 1` → `UNCOMPUTABLE`，原因“需求超过通行能力（过饱和）”。
- 最小绿灯约束用注水法重分配；若 `Σ min_green > C - L`，返回不可行原因。
- 输出必须包含 `y_i`、`g_eff_i`、`g_i`、饱和度 `x_i` 和全部告警，不能只给一个周期数。

### 4.3 边界

- Webster 是**静态设计方法**，不是实时自适应控制。
- 过饱和、流量缺失、相位冲突、约束无解时，返回“不可生成有效建议”及原因。
- 仿真里 Webster 只作为静态参照；实时对照用感应控制。

---

## 5. 仿真实验协议

### 5.1 场景

- 标准四岔路口，四个进口（N/E/S/W），每个进口左/直/右三条车道。
- 四相位：NS 直行+右转 → NS 左转 → EW 直行+右转 → EW 左转。
- 黄灯 3 秒、全红 1 秒、启动损失 2 秒。
- 车流：泊松到达，固定种子；转向比例可配置。
- 需求档：低流量（600 vph）、均衡（1200 vph）、非均衡（NS 900 / EW 300）、突发（基础 800，中间 5 分钟 +600）。

### 5.2 方法

| 方法 | 输入 | 说明 |
|---|---|---|
| `fixed` | 固定方案 | 基线 |
| `webster` | 名义需求 | 静态设计参照 |
| `actuated` | 原始检测计数 | 工程基线 |
| `corrected` | 校准后的计数估计 | 待验证方法 |

### 5.3 感知条件

| 条件 | 漏检率 | 误检率 | 延迟 | 控制器看到 |
|---|---|---|---|---|
| `ideal` | 0 | 0 | 0 | 真值 |
| `normal` | 10% | 1 次/分钟 | 2 秒 | 原始检测 |
| `degraded` | 30% | 3 次/分钟 | 5 秒 | 原始检测 |
| `corrected` | 30% | 3 次/分钟 | 5 秒 | 校准后的估计 |

**限制：** 仿真的校准参数是“已知误差率”，相当于理想校准器；真实系统必须从标注数据估计。
报告里必须写明这一点，不能把仿真结果当成“校准已经解决”。

### 5.4 指标

- 平均等待时间、平均延误、平均/最大排队车辆数、平均/最大队列长度（米）。
- 通行量（vph）、每车平均停车次数、各进口等待公平性。
- 信号切换次数、控制器计算耗时。
- 报告均值、标准差、样本数、随机种子；不只挑最好的一次。

### 5.5 可复现

- 保存配置、种子、原始逐车结果、汇总 CSV、运行日志。
- 同一 `scenario + seed + method + condition` 重复运行结果必须逐字节一致。

---

## 6. 模块边界

```
api/traffic/
├── contracts.py     数据契约（纯标准库，可序列化）
├── geometry.py      点/线/多边形/单应投影/相似变换
├── flow_counter.py  有向计数线、去重、轨迹接力、分窗口导出
├── queue.py         排队车辆数、队列长度、停车时间
├── webster.py       Webster 单点配时
├── adapter.py       现有 tracker / scene_annotation → 新契约
└── sim/
    ├── intersection.py  确定性四岔路口微观仿真
    ├── controllers.py   固定/Webster/感应/可信度修正
    ├── perception.py    漏检/误检/延迟注入与计数校准
    ├── metrics.py       指标累计与汇总
    ├── runner.py        多场景 × 多方法 × 多感知条件 × 多随机种子
    └── cli.py           命令行入口
```

**不修改现有 `realtime_detector.py` / `behavior_engine.py` 的主流程。**
本轮只提供纯函数模块和适配器；接线到实时链路放在下一轮，避免在未提交的工作区上叠加风险。

---

## 7. 验收标准

1. `api/tests/` 下新增测试全部通过；不依赖数据库、不依赖 CARLA。
2. 同一段合成轨迹重复运行，流量计数结果一致；同一 track 不重复计数；反向穿越被拒绝。
3. 未标定时 `QueueMetric.length_m is None` 且状态为 `DEGRADED`；无计数线时流量状态为 `UNCOMPUTABLE`。
4. Webster 用手算样例校验，误差 < 0.01 秒；过饱和输入返回不可行原因。
5. 仿真同一 `scenario + seed + method + condition` 两次运行结果完全一致。
6. 实验 CLI 能产出逐次 JSON + 汇总 CSV，包含全部四种方法、四种感知条件、至少 3 个种子。
7. 报告里明确区分：仿真真值、原始检测、校准后估计；不宣称“感知提升等于控制提升”。

---

## 8. 待负责人确认

1. `F:\AI\SinD` 数据集能否作为离线验证/真值使用（许可、引用方式）。
2. 是否有真实路口视频 + 人工计数真值；没有则真实视频验证留空并标注。
3. 下一轮是否允许把流量模块接入 `realtime_detector` 主流程（本轮故意不动）。

---

## 9. 第一轮实现状态（2026-11-21）

**已实现：** 本文件第 0 节列出的全部内容。测试 `api/tests/test_traffic_*.py` 实测 108 passed（第一轮 97 + 第二轮 11）。

**实验输出：** `1/reports/traffic_sim/20261121-full-3seeds-v5/`
（5 场景 × 10 个有意义组合 × 3 种子 = 150 次运行）

**关键结果：**

- 稳定未饱和需求下，感应控制相对固定配时降低平均延误 31%–37%，Webster 降低 24%–32%。
- 严重感知（漏检 60% / 误检 10 次/分 / 延迟 10s）让感应控制延误在 balanced 上升 25.1%、high 上升 13.7%。
- 均值去偏修正不稳定：balanced −0.9%、high −8.1%、burst +11.4%。
- 下界修正的“好结果”已查实是退化成最小绿循环（high+severe 下 95% 的控制周期目标绿灯等于最小绿），不能当方法有效。

**详细报告：** `_reports/20261121-智瞳交通主线第一轮实现与实验.md`

**外部审查：** 已向 Trae CN 队列提交只读审查请求
`trae-f88b7599-6ef9-4bba-a34d-0f5b41c4225f`（未消耗模型配额；Trae 主动打开会话后才会读取）。

---

## 10. 第二轮实现状态（2026-11-21 同日）

**新增：**

- `LatencyAwareEstimator`：去偏计数 + 最近窗口线性趋势 + 前向预测 + 区间。
- `SharedCycleController`：固定/自适应周期，按需求比例分配绿灯；需求来源可为原始、均值、延迟。
- 仿真补 `arrivals` / `dropped_count`；运行器新增 `shared*` / `shared_adaptive*` 方法。
- 测试 **108 passed**。

**关键结果：**

- 固定共享周期下，周期长度的影响远大于修正方法；48s（最小绿）最好，80s 明显更差。
- 自适应周期下，修正的效果取决于饱和状态：
  - 欠饱和：原始少计 → 短周期 → 延误更低；均值修正让延误上升 9%–15%。
  - 过饱和：方向反转；均值修正延误 56.25s、通行 4092.5 vph、丢弃 5.9%，
    优于原始自适应 63.89s / 3972.5 / 7.1%，也优于固定配时 65.82s / 3960 / 7.7%。
- `shared_adaptive_mean` 与 `shared_adaptive_latency` 完全相同：周期边界样本太少，
  延迟估计退化为均值。要让延迟感知有意义，必须改为控制间隔级更新。

**报告：** `_reports/20261121-智瞳交通主线第二轮-延迟感知与自适应周期.md`

**实验输出：** `1/reports/traffic_sim/20261121-adaptive-3seeds-v8/`

---

## 11. SinD 真实路口孪生（第三轮，2026-11-21）

**目标：** 让负责人直接在管理端看到真实路口，而不是只看离线报告。

**实现：**

- `api/sind_data.py`：SinD 轨迹 CSV（10Hz）+ 信号灯 CSV + 地面地图 → 时间窗、车辆、统计、规则建议。
- `api/routers/sind_twin.py`：`/api/twin/sind/recordings`、`/api/twin/sind/tracks`。
- `web-admin/src/views/SindTwin.vue`：`/sind-twin` 页面，左侧菜单「真实路口孪生」。
- 测试 `api/tests/test_sind_twin.py` 8 个；与交通模块合计 116 passed。

**页面内容：** SinD 记录/时间窗选择、回放、路口地图、车辆（按速度着色）、信号相位组、右栏排队/均速/流量/建议/边界。

**边界：**

1. 公开 SinD 样本没有视频文件；当前是轨迹真值回放，不是实时视频流。
2. 信号相位组未映射到具体进口。
3. 建议是离线规则，不控制真实信号机。
4. 非商业许可，使用需引用。

**报告：** `_reports/20261121-SinD真实路口孪生接入.md`
