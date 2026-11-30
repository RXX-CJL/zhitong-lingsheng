# CARLA 接地点偏移修正实验（2026-11-27）

> 整理：ChatGPT（GPT-6）  
> 研究参照：JunctionPerception（MIT）  
> 工程执行：WebCodex  
> 本文只记录离线实验，不修改生产定位默认行为。

> **后续更新（2026-11-27）**：本文第 4 节 BEV footprint 评测最初使用 CARLA heading oracle。后续已补充不依赖 GT 轨迹筛选的 VehicleTracker heading 估计，七组结果与 paired IoU 见 [CARLA_TRACKER_HEADING_EXPERIMENT_2026-11-27.md](CARLA_TRACKER_HEADING_EXPERIMENT_2026-11-27.md)。本文保留原始中心偏移实验数据作为基线。

## 1. 研究问题

现有 SpeedCalibrator 将检测框 bottom-center 反投影到地面，得到 camera-local 米制接地点近似值。但 CARLA 对照显示，它与 actor transform 原点存在约 1.0–1.5 m 的系统前向偏差。

这不一定是相机标定失败。图像 bbox bottom-center 更接近可见接地点，而 actor transform 是车身参考原点，两者不是同一个物理点。若要让车辆轨迹进入统一 WorldState，需要明确并修正参考点定义。

## 2. 开源参照：JunctionPerception ray_offset

本轮检查 JunctionPerception 的 correct_contact_bias 源码与 configs/classes.yaml。其思路是沿相机到接触点的射线，将可见接触点向车辆 footprint 中心方向移动：

- 有航向时，补偿距离约为 0.5 × (|L cos θ| + |W sin θ|)；
- 无航向时，使用 0.5 × L；
- L/W 是类别车辆尺寸，θ 是车辆航向与相机射线方向的夹角。

我们没有直接把完整公式搬进生产代码，而是建立离线比较，测试类别先验、YOLO 预测类别和缩放系数。

本轮使用的类别尺寸先验来自 JunctionPerception 的 MIT 配置：
- car：4.5 × 1.8 m
- truck：8.0 × 2.5 m
- motorcycle：2.1 × 0.8 m

## 3. 本轮对照的几种方法

1. Raw bottom-center：不做任何修正。
2. GT class prior / no heading：按 CARLA actor blueprint 选择类别尺寸，使用完整的无航向半车长补偿。
3. YOLO predicted class prior / no heading：按匹配检测的实际 YOLO 类别选择尺寸，使用完整半车长补偿。
4. **YOLO predicted class prior / half scale / no heading**：将上述补偿距离缩小为 50%，即沿相机射线移动约 0.25 × 类别长度。
5. GT class prior + CARLA heading：使用 CARLA 真值航向的完整 ray_offset 公式。
6. CARLA bbox dimensions + CARLA heading：用 CARLA 3D bbox 反算真实长宽，再用真值航向；属于 oracle 对照，不是生产可用输入。

## 4. 七组 CARLA 实验结果

前四组使用同一 Town10HD_Opt baseline 相机几何，改变车辆距离或相对朝向；后三组改变相机高度/俯角、偏航或横向位置。误差是修正后估计点到 CARLA actor 原点的距离。

| 场景 | 车辆朝向 | 样本 | Raw 中位误差 | 50% scaled ray offset 中位误差 | 候选 P90 |
|---|---|---:|---:|---:|---:|
| moving-car | 近似沿相机视线 | 117 | 1.316 m | 0.358 m | 0.613 m |
| distance-sweep | 多车、以沿视线为主 | 312 | 1.499 m | 0.477 m | 0.683 m |
| crosswise-car | 约 90° 横向 | 80 | 1.041 m | 0.106 m | 0.116 m |
| diagonal-car | 约 45° 斜向 | 80 | 1.466 m | 0.355 m | 0.381 m |
| camera8m-pitch30 | 高位正对（z=8m，pitch=-30°） | 303 | 1.551 m | 0.441 m | 0.534 m |
| camera-yaw202 | 同安装点，仅 yaw=202.3° | 400 | 1.571 m | 0.613 m | 0.941 m |
| camera-oblique | 横向移动 + yaw=202.3° | 389 | 1.700 m | 0.456 m | 0.702 m |

### 4.1 按车辆类别

moving-car：
- car：98 个样本，Raw 1.422 m → 候选 0.400 m；
- motorcycle：19 个样本，Raw 0.621 m → 候选 0.230 m。

distance-sweep：
- car：300 个样本，Raw 1.511 m → 候选 0.479 m；
- truck：12 个样本，Raw 1.023 m → 候选 0.429 m。

distance-sweep 中，远处 truck 有 10/12 次被 YOLO 归类为 car，候选方法按 YOLO 实际预测类别选择先验，而不是按 CARLA 真值类别。这种类别混淆在本组数据中碰巧给出了更合适的接地点补偿，但不能把“错分类”当作算法设计目标；必须在更多车型上验证。

### 4.2 与完整半车长公式比较

完整半车长补偿并不总是更好：
- crosswise 场景中，GT class + CARLA heading 的中位误差为 0.241 m，half-scale no-heading 为 0.106 m；
- diagonal 场景中，GT class + CARLA heading 为 0.578 m，half-scale no-heading 为 0.355 m；
- 完整无航向半车长补偿在 crosswise 场景反而把误差从 1.041 m 增加到 1.212 m。

这表明 bottom-center 的实际参考点并不等于理论车身端点；完整 half-length 可能过度补偿。当前相机下，缩小一半的射线补偿更接近观测到的系统偏移。

### 4.3 缩放系数的观察

同一批数据内拟合的最优系数（仅作诊断）：
- car：moving-car 0.595、distance-sweep 0.539、crosswise 0.463、diagonal 0.651、camera8m 0.627、camera-yaw202 0.719、camera-oblique 0.725；
- motorcycle：moving-car 0.521；
- truck：distance-sweep 仅 2 个被 YOLO 标为 truck 的样本，0.289；camera8m 3 个样本，0.436；camera-yaw202 100 个样本，0.279；camera-oblique 76 个样本，0.436；
- bus：camera-oblique 7 个样本，0.273。不同相机位姿/类别的拟合系数并不恒定。

固定 0.5 是一个有希望的折中值，但并非已经验证的通用参数。前四组实验共享 baseline 相机安装位姿；后三组改变了相机高度/俯角、偏航或横向位置。新增相机位姿实验中，候选中位误差仍为 0.441–0.613 m，但 P90 可达 0.941 m；这是初步的跨位姿证据，不等于跨真实摄像头或跨路口泛化。相机位姿对远距检测召回的影响见 `docs/CARLA_CAMERA_POSE_EXPERIMENT_2026-11-27.md`。

## 4.4 新增：以 CARLA 3D footprint center 作为第二种真值参考

此前误差表以 CARLA actor transform origin 为目标点。为避免把 actor 原点与车身 footprint 中心混为一谈，新增评测从 CARLA 3D bbox 的最低面四角取世界 XY 均值，再转换到 camera-local (forward, right)，与相同的检测候选点比较。该参考完全依赖 CARLA ground truth，只用于离线评估。

七组场景合计 1,681 个有效匹配样本：

| 估计方法 | 样本 | footprint-center 中位误差 | P90 |
|---|---:|---:|---:|
| Raw bottom-center | 1,681 | 1.535 m | 1.778 m |
| YOLO 类别先验 + 50% scaled ray offset | 1,681 | 0.474 m | 0.737 m |

分场景结果：

| 场景 | 样本 | Raw 中位误差 | 50% scaled 候选中位误差 | 候选 P90 |
|---|---:|---:|---:|---:|
| moving-car | 117 | 1.345 m | 0.371 m | 0.625 m |
| distance-sweep | 312 | 1.515 m | 0.497 m | 0.689 m |
| crosswise-car | 80 | 1.038 m | 0.128 m | 0.137 m |
| diagonal-car | 80 | 1.485 m | 0.379 m | 0.404 m |
| camera8m-pitch30 | 303 | 1.555 m | 0.443 m | 0.540 m |
| camera-yaw202 | 400 | 1.600 m | 0.624 m | 0.941 m |
| camera-oblique | 389 | 1.712 m | 0.484 m | 0.703 m |

这一口径下候选方法仍显著优于 raw bottom-center，但它只证明“在当前 CARLA GT footprint 定义下更接近 bbox footprint center”，不代表真实车辆接地点误差，也不代表生产可达到同等精度。原有 actor-origin 指标保留，不与 footprint-center 指标混合。

## 4.5 新增：BEV footprint polygon IoU

在 camera-local (forward, right) 平面，将 CARLA 3D bbox 最低面四角构成 GT footprint polygon；将候选中心与车辆长宽先验构成预测矩形，使用凸多边形裁剪计算 IoU。为单独观察中心修正和尺寸先验的影响，预测矩形方向暂时使用 CARLA actor heading，因此这是**oracle-heading 离线诊断**，不是生产可用的完整 BEV 估计。

七组场景共 1,681 个样本：

| 候选 | 尺寸 | 朝向 | 中位 IoU | P10 IoU |
|---|---|---|---:|---:|
| Raw bottom-center | YOLO 类别尺寸 | CARLA heading（oracle） | 0.423 | 0.294 |
| 50% scaled ray-offset center | YOLO 类别尺寸 | CARLA heading（oracle） | **0.689** | **0.590** |
| GT footprint center（上界参考） | YOLO 类别尺寸 | CARLA heading（oracle） | 0.781 | 0.630 |
| Raw bottom-center | CARLA bbox 实际尺寸（oracle） | CARLA heading（oracle） | 0.424 | 0.299 |
| 50% scaled ray-offset center | CARLA bbox 实际尺寸（oracle） | CARLA heading（oracle） | 0.752 | 0.620 |

分场景中位 IoU：

| 场景 | Raw + YOLO 尺寸 | 50% offset + YOLO 尺寸 | GT center + YOLO 尺寸 |
|---|---:|---:|---:|
| moving-car | 0.466 | 0.689 | 0.781 |
| distance-sweep | 0.439 | 0.686 | 0.845 |
| crosswise-car | 0.300 | 0.781 | 0.781 |
| diagonal-car | 0.204 | 0.710 | 0.781 |
| camera8m-pitch30 | 0.438 | 0.733 | 0.845 |
| camera-yaw202 | 0.388 | 0.651 | 0.813 |
| camera-oblique | 0.360 | 0.667 | 0.845 |

在 oracle heading 条件下，50% offset 将中位 BEV IoU 从 0.423 提升至 0.689；用 CARLA 实际 bbox 尺寸时从 0.424 提升至 0.752。说明中心偏移修正不仅改善点误差，也改善了矩形 footprint 重叠。但朝向仍由 CARLA 真值提供，真实系统必须从连续轨迹估计 heading，并在 held-out 场景上重新验证。GT footprint center 只作为上界参考，不能进入生产推理。

## 5. 结论

1. 当前 bottom-center → actor origin 的偏差具有明显系统性，值得做 reference-point correction。
2. 直接使用完整 half-length ray_offset 会过度补偿；在七组场景中，50% scaled、YOLO predicted class、no-heading 版本的中位误差为 0.106–0.613 m。
3. 该候选方法不需要静止车辆的航向，具有工程吸引力；但类别先验和相机视角变化仍可能改变结果。
4. CARLA 真实航向/3D bbox 只用于分析对照，不会被生产感知链路读取。
5. **本轮没有修改 SpeedCalibrator 或生产配置。** 不应把 0.5 写成默认常量，也不应把这七组实验说成已完成标定。

## 6. 下一步验证

P0：在更多真实相机安装点、朝向、FOV 和不同路口验证同一 0.5 系数；当前 CARLA 结果仍不足以作为生产参数。  
P1：增加 30°、60°、转弯、车辆靠边、遮挡和不同车身尺寸场景。  
P2：将类别尺寸与检测置信度联合建模；类别不确定时应扩大位置协方差，而不是盲目应用错误尺寸。  
P3：在真实视频中选取人工确认的车辆接地点/车身中心样本，验证偏移方向和量级。  
P4：通过 held-out camera/scene 验证后，再考虑把 contact_offset_scale 作为 SpeedCalibrator 的可选配置；默认关闭，保留 raw bottom-center 作为基线。

## 7. 复现实验

脚本：
- scripts/evaluate_carla_world_projection.py
- scripts/evaluate_carla_contact_offset.py

每个 CARLA run 目录内会生成：
- world_projection_eval.json / .md
- contact_offset_eval.json / .md

七组 run 目录：
- api/output/carla_experiments/worldstate-moving-car-3dbox-20261127
- api/output/carla_experiments/worldstate-distance-sweep-20261127
- api/output/carla_experiments/worldstate-crosswise-car-20261127
- api/output/carla_experiments/worldstate-diagonal-car-20261127
- api/output/carla_experiments/worldstate-camera8m-pitch30-20261127
- api/output/carla_experiments/worldstate-camera-yaw202-retry-20261127
- api/output/carla_experiments/worldstate-camera-oblique-20261127
