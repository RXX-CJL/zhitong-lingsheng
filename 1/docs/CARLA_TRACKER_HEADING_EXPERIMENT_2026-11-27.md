# CARLA VehicleTracker 朝向估计与 BEV 评测

> 日期：2026-11-27。阶段：P0 已完成。仅修改离线评测脚本和测试，没有修改生产 VehicleTracker、SpeedCalibrator 或默认定位参数。

## 结论

从 VehicleTracker 的连续轨迹估计车辆运动朝向，在七组 CARLA 场景中得到 **87.2% 的运动样本覆盖率**；对可估计且 CARLA 真值速度不低于 0.8 m/s 的 287 个样本，朝向误差中位数 **0.774°**、P90 **2.341°**。同一批样本上，50% scaled ray-offset 中心修正的 BEV footprint IoU 中位数为 **0.6733**，CARLA 真值朝向上界为 **0.6740**，差值仅 **-0.0007**。

这说明在当前 CARLA 样本中，基于轨迹的朝向估计已足以支持离线 footprint 评测，不必把 CARLA actor yaw 注入预测矩形。结果仍是单一 CARLA 路网/相机实验，不代表真实路口泛化。

## 数据链与防止真值泄漏

1. `scripts/evaluate_carla_world_projection.py` 新增 `project_tracker_trajectories()`：逐帧读取 `perception.jsonl` 的全部 `tracked_vehicles`，取 tracker bbox 底边中点，通过现有 `SpeedCalibrator.unproject` 投影到 camera-local (forward, right) 米制平面。
2. 轨迹样本仅包含 frame/time、track_id、类别和投影坐标；构建时不读取 CARLA ground_truth，也不依赖 GT 匹配筛选轨迹观测。
3. `scripts/evaluate_carla_contact_offset.py` 按 track_id 聚合轨迹，对每个评测时刻只使用当前时刻之前的最近 1.0 秒历史，分别对 forward/right 坐标做线性最小二乘回归，以速度向量的 `atan2(v_right, v_forward)` 得到朝向。
4. 估计器参数：至少 4 个采样点、时间跨度至少 0.35 s、首尾净位移至少 0.75 m、回归速度至少 0.8 m/s。低速、静止、历史不足时返回 unknown，不强行填入朝向。
5. CARLA GT 只在后续评测阶段用于计算角度误差、真值 footprint polygon 和 oracle 上界；不进入朝向估计。预测矩形尺寸来自 YOLO 类别先验；类别缺失时回退到通用 car 先验，不读取 GT 类别。

## 七组场景结果

“移动样本”仅用于离线统计，定义为 CARLA 真值速度 ≥0.8 m/s；该速度不参与估计器。

| 场景 | 评测样本 | 朝向估计数 | 移动样本估计数/总数 | 移动覆盖率 | 朝向误差中位数/P90 | 估计 heading IoU / oracle IoU |
|---|---:|---:|---:|---:|---:|---:|
| moving-car | 117 | 82 | 82/94 | 87.2% | 1.20° / 3.16° | 0.703 / 0.703 |
| distance-sweep | 312 | 78 | 52/59 | 88.1% | 0.53° / 1.40° | 0.684 / 0.684 |
| crosswise-car | 80 | 0 | 0/0 | n/a | n/a | n/a |
| diagonal-car | 80 | 0 | 0/0 | n/a | n/a | n/a |
| camera8m-pitch30 | 303 | 64 | 51/58 | 87.9% | 0.45° / 1.17° | 0.683 / 0.683 |
| camera-yaw202 | 400 | 69 | 51/60 | 85.0% | 0.72° / 1.12° | 0.656 / 0.659 |
| camera-oblique | 389 | 64 | 51/58 | 87.9% | 0.93° / 2.68° | 0.662 / 0.664 |

crosswise/diagonal 两组 CARLA 真值车辆最大速度约 0.43 m/s，低于估计门槛，因此没有伪造 heading；这是预期的拒绝行为，不是评测失败。

## 汇总结果

### 朝向估计

- 全部 GT 匹配评测样本：1,681。
- 有效朝向估计：357（21.2%）；整体比例偏低，主要因为样本中包含大量静止车辆和两组静态场景。
- CARLA 真值速度 ≥0.8 m/s 的样本：329；成功估计 287，覆盖率 **87.2%**。
- 移动样本角度误差：中位数 **0.774°**，P90 **2.341°**。

### 同一批移动样本上的 BEV footprint IoU

| 预测矩形 | 朝向来源 | 中位 IoU | P10 IoU |
|---|---|---:|---:|
| 原始中心 + YOLO 尺寸 | VehicleTracker 估计 | 0.4176 | 0.3223 |
| 原始中心 + YOLO 尺寸 | CARLA yaw oracle | 0.4177 | 0.3196 |
| 50% scaled offset 中心 + YOLO 尺寸 | VehicleTracker 估计 | **0.6733** | 0.6369 |
| 50% scaled offset 中心 + YOLO 尺寸 | CARLA yaw oracle | **0.6740** | 0.6412 |

估计 heading 的 50% offset IoU 与 oracle 中位差为 -0.0007。中心修正带来的收益远大于当前朝向估计误差带来的损失。

## 工程改动

- `scripts/evaluate_carla_world_projection.py`
  - 新增独立的 `project_tracker_trajectories()`，保留完整 tracker 轨迹投影。
  - `position_samples` 继续作为 GT 匹配后的评测行；`tracker_trajectory_samples` 作为独立的估计输入。
- `scripts/evaluate_carla_contact_offset.py`
  - 新增因果轨迹朝向估计、低运动拒绝、角度误差审计、估计 heading footprint IoU 和 paired oracle 比较。
- `api/tests/test_carla_contact_offset.py`
  - 覆盖轨迹朝向、静止拒绝、未来帧隔离和短时间窗拒绝。
- `api/tests/test_carla_world_projection_tracker_history.py`
  - 覆盖完整 tracker 轨迹提取、无效 bbox 拒绝和不依赖 GT 输入。

## 验证

- `pytest api/tests -q`：**235 passed，58 warnings**。
- 四个相关 Python 源码/测试文件 `py_compile` 通过。
- `git diff --check` 通过；仅存在既有工作区 CRLF/LF 提示。
- 七组 CARLA run 的 `world_projection_eval.json/.md` 与 `contact_offset_eval.json/.md` 均已重新生成。

## 当前限制与下一步

- 当前主要是近似直线运动；弯道、转向、倒车、遮挡后 ID 重建和多车交汇仍需专门验证。
- VehicleTracker 的图像 bbox bottom-center 反投影可能受检测框抖动和车辆姿态变化影响；低速时拒绝输出是必要的。
- 真实视频还没有人工标注 heading 真值，不能宣称已达到真实路口 0.77°。
- 下一步优先实现 camera pose grid sweep，把检测召回、track continuity、heading coverage、BEV IoU 放进统一 Pareto 评测；随后用真实视频标注验证偏差。
- 生产默认保持不变；本阶段没有改动 `api/vehicle_tracker.py` 或 `api/speed_calibration.py`。
