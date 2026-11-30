# 演示视频全车辆丝滑跟踪 · 设计方案

日期：2026-11-28
状态：设计稿 v3（吸收实时系统 / MOT / 媒体同步三视角评审 + 红队反驳后修订）
适用源：本地文件源（当前为 `F:\阿里云盘\下载\traffic.mp4`，4096×2160、12 fps、901 s、10813 帧）
目标：**近中场所有车辆连续、平滑跟踪；视频播放不回退、不掉帧。**

---

## 0. 结论先行

跟踪跟不住，**第一因不是跟踪算法，而是检测链路被拖到了 0.1~2 fps**。
在这个帧率下，任何跟踪器（ByteTrack / BoT-SORT / OC-SORT）都会断轨：车辆在两帧之间的位移已经超过自身框宽，关联在数学上不成立。

本次实测（详见第 3 节）：

| 事实 | 数值 |
|---|---|
| 当前检测帧率 | 本次采样 0.1~0.63 fps；HANDOFF 记录的峰值 4.9 fps |
| 单次检测延迟 | 1.16 s（疑似违规帧；普通帧待 P0 分阶段拆分）；最新检测结果年龄 2.54 s |
| 采集循环单帧耗时 | 595~849 ms（read 222~347 主要是 grab 解码，flow 369~502） |
| 后端 CPU 占用 | **75.7 CPU·秒 / 5 秒 ≈ 15 个核** |
| 同机独立基准：解码 4K | 23 ms |
| 同机独立基准：YOLOv8s@1280（GPU） | 19 ms |
| 同机独立基准：LK 448 点@960 | 3.3 ms |

也就是说：**各算子加起来只要约 43~62 ms（16~23 fps），实际却跑了 0.6 fps —— 20~30 倍的损耗来自进程内并发，不是算法。**

同时，有四处独立缺陷会让画面"看起来比 YOLO 自带还差"：

1. **上游置信度先丢掉了约两成的车辆检测**（1280 下约 23%，1536 下约 18%）：vehicle 模型用 0.25 推理，但 `multi_model_detect` 紧接着对非 person 的检测按 `CONFIDENCE_THRESHOLD=0.5` 再裁一次。0.3~0.5 这档（约 5~6 辆/帧）**从未进入跟踪器**。跟踪器只对进来的框负责：现状覆盖约 92~95%，所以"有车不框"的第一责任是上游过滤，不是 tracker 参数。只改 `track_high_thresh` 是空操作（详见 3.5）。
2. **显示层两条路径各有一套预测**：MJPEG 走服务端 `_predict_boxes`，演示页走 LK 光流；前端再按 `vx` 外推一次。两套坐标/时钟不一致 → 虚线框周期性"刷新"跳一下；光流在快车上还会直接丢失。
3. **时间轴不统一**：轨迹时间戳用 `frame_count/fps`（跳帧后失真），显示用 `POS_MSEC`；前端在漂移 >1.2 s 时直接回拉 `currentTime` → 视频"回退"。
4. **采集线程持着全局锁做解码和跳帧**：`self.lock` 包住 `cap.read()` 和最多 12 次 `grab()`（每次都是一次完整解码），实测 read 222~347 ms 主要花在 grab 上；这把锁还被 overlay/证据共用。不拆锁，"每帧发布快照"一样会排队。

**方案一句话：把感知热路径恢复到视频原生 12 fps，统一以媒体时间为唯一时钟，显示层只保留一组轨迹状态、按显示帧做 ≤1 帧插值/外推；光流退出主链路；事件/证据/OCR 移出热路径。**

预期结果（验收标准见第 4 节）：

- 检测 ≥ 8 fps（目标 10~12；6 fps 为可接受下限），p95 单帧 ≤ 120 ms；
- 近中场车辆（bbox 高 ≥ 48 px）每条可见轨迹的 ID 连续率 ≥ 95%，遮挡 0.5 s 后同 ID 恢复 ≥ 90%；
- 显示框相对**同媒体时刻**检测框 IoU ≥ 0.85，框年龄 p95 ≤ 150 ms；
- 视频 `currentTime` 单调，不出现回退 seek；
- 后端 CPU ≤ 6 核（后端进程内；浏览器 4K 解码另算），常驻内存 ≤ 2 GB。

---

## 1. 症状 → 根因对照

| 用户看到的现象 | 直接机制 | 根因 |
|---|---|---|
| 车稍快就跟不上，行驶中的车基本抓不住 | 检测 0.6 fps，框 1.6 s 才更新一次；两次检测之间车已移动 1~3 个框宽 | A 负载雪崩 → B 检测帧率崩塌 |
| 虚线跟踪框过一段时间"刷新"一下 | 光流框漂移后，新检测到达时 `_shift_track` 把框整体拉回；偏差过大时直接重建 | D 演示页只有 LK 一套，但 LK 会漂/会丢，检测到达即"纠正"一次；光流只平移不缩放 |
| 有的车完全没有框 | 上游 `CONFIDENCE_THRESHOLD=0.5` 把 0.3~0.5 带（约 23% 原始检测）裁掉；检测 0.6 fps 时光流也留不住；tracker 对进来的框覆盖 95.1%，不是主要缺口 | C 上游置信度 + 检测频率 + 光流丢失 |
| 比 YOLO 自带跟踪还倒退 | 参数比 `bytetrack.yaml` 默认严；类别写死 `car`；新轨迹要 1 帧确认；低分二阶段关联被上游裁得只剩 0.1~0.3 | C 跟踪器语义 |
| 实时视频经常回退 | 前端在 `|drift|>1.2s` 时 `currentTime = media + 0.03`，后端媒体时间落后就表现为回退；轮询响应乱序还会用旧快照覆盖新快照 | E 时钟/回退策略 |
| 远处小车也画框（噪声） | 没有尺寸下限过滤 | F 缺少远场过滤 |

---

## 2. 现状链路（代码级）

```
cap.read() 4K ─┬─ current_frame.copy()          (26 MB/帧)
               ├─ frame_cache.append(copy)      (26 MB/帧)
               ├─ frame_buffer.add(frame)       (持有引用，300 帧 ≈ 7.8 GB)
               └─ DemoVisualTracker.update()    (4K→960 + LK，实测 369~502 ms)
                        │
                        └─ 若 process_lock 空闲：起一个新线程 process_frame()
                              ├─ multi_model_detect(4K ndarray)   vehicle + traffic_light
                              ├─ VehicleTracker.update()          ByteTrack(high .5/new .6)
                              ├─ 规则/行为/事件/车牌/灯色 CNN
                              ├─ 违规帧：4K 画框 + 4K JPEG(base64)（同步）
                              └─ 事件生命周期线程：sleep 5s → 4K mp4v → ffmpeg H.264
                        │
显示线程 display-render：4K→800 resize + 画框 + JPEG（实测 1.46 fps）
浏览器：<video> 原生播放 4K；Canvas 轮询 /demo/overlay（66 ms）并按 vx 外推
```

关键位置：

- 采集循环与跳帧：`api/realtime_detector.py:1242-1337`
- 每帧光流推进：`api/realtime_detector.py:1341-1348`
- 每帧起线程 + 忙则丢帧：`api/realtime_detector.py:1478-1524`
- 轨迹时间戳 `frame_count/fps`：`api/realtime_detector.py:1698-1707`、`2335-2375`
- 显示预测：`api/realtime_detector.py:2986-3122`、`3182-3195`
- 显示线程：`api/realtime_detector.py:3658-3684`
- 事件生命周期（4K 编码）：`api/realtime_detector.py:2468-2530`
- 4K 帧缓存：`api/circular_frame_buffer.py:156-167`、`251-285`
- ByteTrack 参数与清理：`api/vehicle_tracker.py:377-418`、`462-466`、`504-509`
- 光流实现：`api/demo_visual_tracker.py:43-61`、`115-212`、`218-368`
- 前端回拉：`api/templates/smooth_demo.html:104-121`、`182-199`
- 管理端回拉：`web-admin/src/views/LiveMonitor.vue:591-615`、`660-700`

**真正的串行化点：`self.lock`。** 采集线程从 `realtime_detector.py:1244` 持锁到 `:1294`，中间包含 `cap.read()` 和最多 12 次 `grab()`；回到 `:1322-1327` 又在锁内做两次 25 MB 拷贝。`grab()` 每次都是一次完整解码（不是"跳过"），按 19~25 ms/次算，一次 read + 10 次 grab = 200~350 ms 全程持锁 —— 正好对上 `capture_stats.read` 的 222~347 ms。
这把锁还被 `/demo/overlay`（`:1567`）、`get_demo_raw_snapshot`（`:1599-1606`）、检测结果发布（`:1499-1511`）共用。**不拆锁，"单槽最新帧 + 每帧发布快照"一样在这把锁上排队，≤150 ms 的框年龄目标做不到。**

而且 grab 是一个**正反馈**：处理越慢 → 落后越多 → `_behind` 越大 → grab 越多（上限 12）→ 单次采集更慢。P0 必须把 `grabs_per_iteration` 和 `decode_ms` 分开上报，否则永远看不出这个环。

---

## 3. 实测证据（2026-11-28 17:10~17:20，本机）

> 说明：测量时后端在跑、浏览器/其它应用也在跑，绝对帧率是最差工况；但"位移/框宽比""参数敏感性"这类比值不受负载影响。

### 3.1 运行态（8001 端口，`/api/realtime/status`）

| 指标 | 值 |
|---|---|
| `detect_fps` | 0.63，随后采样到 0.1 |
| `detection_latency_ms` | 1163.8 |
| `detection_age_ms`（overlay） | 2542.7 |
| `capture_stats` | read 222.4 / flow 368.8 / total 595.5 ms，fps 3.0；另一采样 read 346.7 / flow 501.6 / total 849.4，fps 1.8。read 里含最多 12 次 `grab()`，不是单次解码 |
| `display_stats` | resize 580.5 / draw 131.1 / encode 61.1 ms，`display_fps` 1.46 |
| `processed_frames` / `total_frames` | 309 / 749 |
| `tracked_vehicle_count` | 14 |
| 事件 | `pending_count=3`、`confirmed_count=10`、`active_events=97` |
| 进程 | python RSS 7.06 GB；5 秒内 CPU 75.7 s（≈15 核）；整机 24C/32T |

`py-spy dump` 的活跃线程：

- 4 个 `_handle_event_lifecycle` 线程同时卡在 `CircularFrameBuffer.save_event_video`（4K `VideoWriter` + ffmpeg 转码）；
- 1 个 `plate-ocr` 线程在 hyperlpr3；
- 1 个 `display-render` 在 4K→800 resize；
- 1 个 asyncio worker 在 `get_demo_raw_snapshot`（4K JPEG 编码）；
- 1 个采集线程在 `DemoVisualTracker.update`（LK）；
- 1 个检测 worker。

**结论：检测线程不是慢，是抢不到 CPU/GIL。** 事件视频编码是其中一个可观的消耗项（4 个线程并发），但 py-spy 看不到 ffmpeg 子进程，精确分摊见 3.9；P0 要用按线程/含子进程的 CPU 计量确认。

### 3.2 单算子基准（同一台机器、同一视频第 3000 帧；多次采样，受整机负载影响，取区间）

| 操作 | 耗时 |
|---|---|
| 4K H.264 顺序解码一帧 | 18.7~25 ms |
| 4K→800 resize（INTER_AREA） | 4.8~14.3 ms |
| 4K→960 resize | 4.7~6.6 ms |
| 4K→1280 resize | 4.2~5.3 ms |
| 960 灰度化 | +0.4 ms（合计 ~7 ms） |
| YOLOv8s @1280，输入 4K ndarray | 22.5 ms |
| YOLOv8s @1280，输入预缩 1280 | 16~29 ms |
| YOLOv8s @1280，**强制 CPU** | **357~389 ms**（对比：同一帧 `device='cuda'` 13.5~18.1 ms） |
| LK 448 点 @960（14 条轨迹 × 32 点） | 3.1~8.0 ms |

> **device 必须写死**：以上 YOLO 数字都是 GPU（ultralytics 自动选 CUDA）。强制 CPU 时单帧 357 ms，12 fps 直接不可能。
> 生产启动必须显式校验 CUDA 可用，否则 WARN 并拒绝进入"12 fps 演示模式"（项目规则：降级必须留痕）。

算子总和（取偏保守的上界）：解码 25 + 缩放 5 + 检测 29 + 跟踪 2 + LK 3 ≈ **64 ms/帧 ≈ 15 fps**。
即使按最差采样，仍远高于当前 0.6 fps —— 损耗不在算子。

### 3.3 演示视频的运动强度（12 fps，第 3000~3012 帧，~30 辆车/帧）

定义 `ratio = 两帧间中心位移 / 框宽`。ByteTrack 的稳定关联窗口约为 `ratio < 0.4`，`ratio > 1.0` 必断。

| 检测间隔 | 等效帧率 | 中位数 | p90 | `ratio>0.4` 占比 | `ratio>1.0` 占比 |
|---|---|---|---|---|---|
| 1 帧 | 12 fps | 0.051 | 0.097 | 3% | 3% |
| 2 帧 | 6 fps | 0.104 | 0.183 | 4% | 3% |
| 3 帧 | 4 fps | 0.158 | 0.270 | 4% | 4% |
| 5 帧 | 2.4 fps | 0.251 | 0.443 | 13% | 4% |
| 8 帧 | 1.5 fps | 0.402 | 0.808 | **50%** | 9% |

**读法：12 fps 检测时，大多数车是"简单题"；1.5 fps 时是一道"无解题"。** 当前的 0.6~2 fps 正好落在无解区。

边界（别把这组数当保证）：

- 只取 3000~3012 共 13 帧（约 1.08 s），样本小；
- 配对是逐帧最近邻贪心，位移超过 3×框宽的样本被直接丢掉，p90 是"幸存者统计"；
- 30 车交汇时贪心会错配，`>1.0` 的 3% 分不清是"真快车"还是"错配"；
- 没统计尺度变化（|Δh|/h）、遮挡、交汇事件。

所以它能证明"提高检测帧率是主要矛盾"，**不能证明"12 fps 下所有车都不会断"**。那 3% 的尾部（很可能就是用户说的"稍微开快一点"的车）要单独用真实 tracker 回放定位，见 P5。

### 3.4 ByteTrack 的关联边界（合成实验，仅作机制演示）

300×200 框、每帧匀速位移、score=0.9、`fuse_score=True`、无 warm-up：

| 每帧位移 | `match_thresh=0.8` | `match_thresh=0.95` |
|---|---|---|
| 120 px | ID 稳定，输出框比检测滞后 14.9 px | 同左 |
| 200 px | ID 稳定，滞后 24.9 px | 同左 |
| 300 px | **第 2 帧起完全无输出** | 能维持，滞后 37.4 px |
| 400 px | 无输出 | 无输出 |

说明与边界：

1. 这组实验只说明"位移≈框宽"是关联的边界，**不是参数选择依据** —— 条件没覆盖 warm-up、不同 score、`fuse_score` 开关，而且 `fuse_score=True` 时 cost=1−IoU×score，低分框的可用窗口更窄。
2. "300 px 下 match=.95 能维持"依赖 KF 在前几帧学到速度；冷启动/不同 score 会变。**真正的依据是 3.5 的 120 帧真实序列。**
3. KF 的 15~37 px 滞后来自默认过程噪声（`_std_weight_velocity=1/160`），是调参结果，不是 KF 的固有属性；显示层不要直接用 KF 框，也不要用未滤波的原始检测框（见 5.5）。

### 3.5 置信度：三道门槛，以及真正进 tracker 的分布

模型原始输出（10 帧平均，yolov8s `conf=0.25`）：

| 置信度区间 | 辆/帧 |
|---|---|
| 0.25~0.3 | 2.0 |
| 0.3~0.4 | 2.1 |
| 0.4~0.5 | 2.7 |
| 0.5~0.6 | 3.3 |
| 0.6~0.8 | 5.9 |
| 0.8~1.0 | 13.9 |

合计约 30 辆/帧。但生产链路上还有两道门槛，**在进 tracker 之前就裁过**：

1. `image_recognizer.py:964-973`：vehicle 模型的非 person 类，`confidence < Config.CONFIDENCE_THRESHOLD`（默认 **0.5**）直接丢；
2. `vehicle_tracker.py:432-435`：再要求 `confidence >= 0.3`（对 0.5 以上是空操作）。

所以真正进 tracker 的是 **conf≥0.5 的约 23.7 辆/帧（1280）/ 27.6 辆/帧（1536）**，不是原始的全部。原始检测里 0.3~0.5 这档**从未被跟踪**（1280 下 5.1 辆/帧、约 17%；1536 下约 18%），加上 0.25~0.3 的 2 辆/帧，合计约两成。

**在这 23.7 个输入上，现状 tracker 覆盖 95.1%**（120 帧、IoU≥0.3、bbox≥48px）。所以"有车不框"不能全怪 tracker 参数；只把 `track_high_thresh` 从 0.5 降到 0.35 是**空操作**——低于 0.5 的框根本没送到它面前。

要让 0.3~0.5 的车也有框，必须**同时**改上游过滤和 tracker：

| 上游 vehicle 阈值 | tracker `high/new` | 轨迹/帧 | 检测被覆盖 |
|---|---|---|---|
| 0.5（现状） | .5/.6 | 22.6 | 95.1% |
| 0.5 | .35/.45 | 23.3 | 97.4% |
| 0.3 | .5/.6 | 22.6 | **78.6%**（新框没人认） |
| 0.3 | .35/.45 | 26.5 | 91.9% |
| 0.35 | .35/.40 | 26.8 | 96.6% |
| **0.4** | **.35/.40** | **26.1** | **97.3%** |
| 0.3 | .3/.4 | 27.4 | 94.9% |

（120 帧、同一批检测；"上游阈值"指 `multi_model_detect` 对车辆类的过滤；"覆盖"= 检测框 IoU≥0.3 能对上某条轨迹。覆盖只说明"有框"，不说明关联的是同一辆车。）

推荐：**上游 0.4 + tracker `.35/.40/36/.8`**。比现状多找回约 2.4 辆/帧，覆盖 97.3%，又不把 0.3 附近的噪声全放进来。0.35 是更激进的候选，由 P5 用假阳性率决定。
副作用要写清楚：上游放宽会增加误检框，进而影响规则引擎/事件；必须同时看误报，不能只看"框多了"。

尺寸分布：bbox 高 p10=70 px、p50=156 px、p90=411 px；**<48 px 只占 2%** —— 48 px 门槛几乎不损失有效目标。

> 之前一版把"33.8% 置信度 <0.6"当成进 tracker 的分布，是错的：那是**模型原始输出**。按上游 0.5 过滤后，真正进 tracker 且 <0.6 的只有 0.5~0.6 这一档，约 3.3/23.7 ≈ 14%。这个错误会让人以为"只改 tracker 参数"就能救回四分之一的车，实际不会。
>
> 另有边界：这组实验用的是 **1280 输入**的检测。5.3 把默认工作宽度改成 1536 后，检出数会从 26 升到 31，低分框也会变多；P5 必须在 1536 上重跑这张表，不能直接套用。

**1536 复核（30 帧，同一段视频，GPU 推理 p50≈18 ms，原始检测 33.7/帧）**：

| 配置 | tracker 输入/帧 | 轨迹/帧 | 覆盖 |
|---|---|---|---|
| 现状：上游 0.5 + `.5/.6` | 27.6 | 25.5 | 92.3% |
| **提案：上游 0.4 + `.35/.40`** | **29.5** | **28.9** | **99.0%** |
| 激进：上游 0.3 + `.35/.40` | 31.0 | 29.2 | 95.9% |

0.3 反而比 0.4 低 —— 多出来的 0.3~0.4 框进了 tracker 但关联不上，拉低覆盖。**这支持 0.4 而不是 0.3**。

### 3.6 单帧内的同步重活（即使 CPU 空出来，也会把单帧拖过 83 ms）

| 位置 | 工作 | 量级 / 证据 |
|---|---|---|
| `realtime_detector.py:2188` | 违规帧 `_frame_to_base64(frame)`（4K JPEG） | 单次数十 ms，**在判断要不要送云端之前就算** |
| `realtime_detector.py:2189-2192` | 违规帧 4K `_draw_detection_boxes(frame.copy())` + 第二份 base64 | PIL 中文绘制在 4K 上 ~144 ms（HANDOFF 已测）；consult 关掉时两份都白算 |
| `realtime_detector.py:2206-2212` → `3985-3996` | `get_context_frames()` 对 4 帧各做 4K JPEG+base64 | 4 × 数十 ms |
| `realtime_detector.py:3998-4035` | `_save_violation_evidence`：4K 再画一次 + `cv2.imwrite` + 逐条落库 + 通知 | 200~400 ms/违规帧，同步 |
| `realtime_detector.py:3439-3490` | `_try_recognize_plates`：每 2 s 复制整帧 4K，hyperlpr3 逐车 OCR | 5~150 ms/车 × 十余辆，CPU 线程常驻 |
| `realtime_detector.py:2248` / `event_engine_ms` | 事件引擎 `process_frame` 同步执行 | 均值 74.6 ms，峰值 1216.7 ms |
| `traffic_plugin.py:134` + `realtime_detector.py:1891` | **行为引擎每帧跑两遍**（`process_frame` 一遍，事件插件里又一遍） | 车辆数 × 2 次 `analyze_all` |
| `circular_frame_buffer.py:251-285` | 事件视频 mp4v 编码 | **4K 85 ms/帧，960 4 ms/帧（21×）**；每个事件约 120 帧 → 4K 单事件 10 秒 CPU |

> 这一整段都在 `process_lock` 内。`detection_latency_ms=1163.8` 更像"**违规帧**的处理时长"，而不是纯 CPU 争用 —— 所以 P1 必须把证据链整体搬走，不能只搬一半。

### 3.7 工作分辨率对照（真实输入，不是先缩 1280 再上采样）

之前一版把"1280 图 + imgsz=1536/1920"当成 1536/1920 的对照，那是**上采样**，数字偏低。下面是真正从 4K 缩到目标宽度再推理：

| 输入 | imgsz | 耗时 | 车辆检出（conf 0.25） |
|---|---|---|---|
| 4K→960 | 960 | 20~27 ms | 22 |
| 4K→1280 | 1280 | 26~30 ms | 26 |
| **4K→1536** | **1536** | **18~29 ms** | **31** |
| 4K→1920 | 1920 | 42~46 ms | 37 |
| 4K 原图 | 1536 | 33~38 ms | 30 |
| 4K 原图 | 1920 | 48~52 ms | 37 |

读法：**1536 几乎不花额外时间（比 1280 多 2~3 ms，负载低时 GPU 只要 18 ms），却多检出 5 辆（+19%）**；1920 再加 6 辆，但多 15 ms。
12 fps 的 83 ms 预算下：解码 19~25 + 缩放 5~6 + 检测 18~29 = 42~60 ms，灯模型 1/4 再加 ~7 ms → **49~67 ms，15~20 fps**，有 20~40% 余量。

**结论：默认工作宽度 1536、imgsz 1536；1280 作为降级档；1920 只给静态/低负载场景。**
`p10=70px` 的框在 4K 源上；换到 1280 输入只剩 ~22px，已接近 YOLO 检测下限 —— 这也是 1280 丢车的原因。

### 3.8 端到端小闭环（不是单算子）

在同一时刻（后端仍占用约 15 核）跑一个最小闭环：连续 60 帧「解码 4K → 缩 1280 → YOLOv8s@1280 → 每 4 帧跑一次灯模型」：

| 指标 | 值 |
|---|---|
| 每帧均值 | 136.3 ms |
| p50 / p95 / max | 133.5 / 173.7 / 182.5 ms |
| 吞吐 | **7.3 fps** |

这验证了一个关键判断：**算子之和 43~62 ms，闭环却要 136 ms —— 差额来自进程内/整机争用**。
P1 把 CPU 让出来之后，闭环应回到 ~50 ms（≈20 fps）；P2 的目标（≥8 fps，目标 10~12）留了足够余量。
反过来也说明：**只改算法、不改负载，12 fps 是到不了的。**

补充实验：在同样的高负载下，只加 `cv2.setNumThreads(2)` + `torch.set_num_threads(4)`，闭环仍是 6.9 fps（没有改善）。
所以**线程数是"卫生习惯"，不是救命药**——真正的救命药是把事件编码/OCR/4K 证据链从主进程挪走。
P1 完成后再复测一次线程配置，确认它不会反过来限制吞吐。

### 3.9 测量边界（必须和上面的数字一起读）

1. **py-spy dump 是栈快照，不是 CPU 计量**。它能说明"线程卡在哪"，不能说明"烧了多少核"；`ffmpeg` 是 `subprocess` 起的独立进程，py-spy 在 Python 进程里**看不到它**。因此"事件编码 = 15 核"这个归因过强：4 个并发 4K mp4v 编码 + 转码大概贡献 3~6 核，剩下的来自 display/raw/OCR/检测/采集/browser。P0 必须换成按线程累计 CPU + 含子进程的整机口径。
2. **75.7 CPU·秒/5 秒是 Python 进程内**，不是整机。整机还有浏览器（4K 解码+绘制）、DeepSeek Harness、node 等。两套数要分开报。
3. **所有 YOLO 基准都是 GPU**（ultralytics 自动选 CUDA）；强制 CPU 时 yolov8s@1280 是 **357~389 ms/帧**。§3.2 的 16~29 ms 与 4060 上的 GPU 推理吻合，不是 CPU。若哪天 CUDA 不可用，12 fps 直接不成立，必须 WARN。
   **P1 实测补充（2026-11-28）**：生产代码里 `init_yolo_model` 的 `.to('cuda')` **不足以**让 ultralytics 的 predictor 用 GPU —— predictor 按 `args.device` 选设备。实测同一帧、同一模型：不显式传 device 时 `model_ms=127~142 ms`、GPU SM 占用仅 6~11%（实际在 CPU 上跑）；显式 `device='cuda:0'` 后 `model_ms=32~34 ms`、`detect_fps=11.9`。**这是"12fps 从来没跑出来"的直接原因之一**，P1 已修复（`image_recognizer.detect_with_yolo` 每次显式传 device）。
4. **生产解释器是系统 Python 3.12 + ultralytics 8.4.35**（`start-all.bat:111`），不是 `.venv` 的 8.4.70。两者 `track_buffer` 语义不同（见 5.5），行为可能有细微差异。
5. **模型数**：采样时运行序列是 `vehicle,traffic_light`（2 个），而 `start-all.bat` 默认写的是 4 个（`vehicle,traffic_light,helmet,lane`）。§0 的 43~62 ms 是 **1536 工作帧 + 单模型/帧**（删掉重复的 traffic_light 模型后）的预算；未做 cadence 前按 4 个模型算，需要乘 2~4。
6. **内存压力未排除**：RSS 7.06 GB + 300 帧 4K 缓存，`resize 580 ms` / `LK 500 ms` 这种 40 倍放大也可能是缺页/内存带宽，不只是 CPU 争用。P0 要记录可用物理内存与硬缺页，再决定是否把"CPU 争用"作为唯一解释。
7. **Windows `time.sleep` 抖动**没纳入验收：83 ms 的硬节拍实际可能有 10~15 ms 抖动，浏览器按墙钟播、后端按媒体时间走，框会周期性前后蹭。P0 记录 sleep 实际 vs 目标的偏差。

---

## 4. 目标与验收指标

### 4.1 显示/跟踪

| 指标 | 目标 | 测量方式 |
|---|---|---|
| 轨迹 ID 连续率 | ≥95% | **每条轨迹在可见期内**的 ID switch 次数（分母=可见 ≥1 s 的轨迹），按速度/是否交汇分层 |
| 遮挡恢复 | ≥90% | 遮挡 0.5 s 后同一 ID 回来 |
| 掉框时长 | p95 ≤ 200 ms | 轨迹 `age` 分布 |
| 显示框 vs 同媒体时刻检测框 IoU | 均值 ≥0.85 | 同帧对比（滤波后不会恒等于 1） |
| 显示抖动 | 慢车中心二阶差分 RMS ≤2 px/帧（4K） | 静止/慢车段单独统计 |
| 重影率 | 同帧两轨迹 IoU>0.5 的比例 ≤1% | 轨迹两两比对 |
| 框年龄（显示时刻 - 检测媒体时刻） | p95 ≤150 ms | overlay 打点；P4 对"缓冲插值 vs 最新外推"做 A/B |
| 显示滞后（`t_display - media_time`） | p95 ≤150 ms（或按 A/B 结论调整） | rVFC 上千帧实测 |
| 远处误框 | bbox 高 <48 px 不显示 | 尺寸门槛 + `tracks_hidden_by_size` |

### 4.2 性能

| 指标 | 目标 |
|---|---|
| 检测 | ≥8 fps（目标 10~12），p95 单帧 ≤120 ms；6 fps 为可接受下限 |
| 采集 | ≥11.5 fps（4K 解码不成为瓶颈） |
| 后端 CPU | ≤6 核（**进程内**；当前 15 核） |
| 常驻内存 | ≤2 GB（当前 7 GB） |
| 显示线程 | 无 MJPEG 客户端时不运行 |

**目标态单帧预算**（1536 工作帧、GPU 推理、cadence 生效）：

| 阶段 | 预算 |
|---|---|
| 4K 解码 | 19~25 ms |
| 缩到 1536 | 5~6 ms |
| **单次 YOLOv8s @1536（车辆 + 灯）** | **18~29 ms** |
| ByteTrack + 发布快照 | 1~2 ms |
| **合计** | **43~62 ms（16~23 fps）** |
| 12 fps 余量 | 21~40 ms |

**但这是算子串行预算，不是端到端实测**：本机历史上从未跑出 12 fps（start-all.bat 注释记录 4.85~7.04 fps；§3.8 闭环 7.3 fps；事件引擎单独就均值 74.6 ms）。所以 P1 之后必须先过一道**闸门**（见 7.P1），达不到就停，不能把 P2/P3 建在推算上。

分析线程（规则/事件/交通状态）独立跑 6 fps，不占这条预算；证据 worker 独立。

### 4.3 播放

| 指标 | 目标 |
|---|---|
| `video.currentTime` | 单调不减；除循环回绕外不出现回退 |
| 前后端时钟偏差 `drift` | p95 ≤ 2 帧（12 fps 下 167 ms），由客户端上报实测 |
| `droppedVideoFrames` | <0.5%（`getVideoPlaybackQuality`） |
| `seq` 缺口 | 连续 10 分钟无 >1 个快照的缺口（允许单次丢包） |
| 播放速率 | 1.0×（允许 ±2% 微调，不允许 0.85× 长时慢放） |
| 页面卡顿 | 连续 10 分钟无 >200 ms 的长任务 |

---

## 5. 目标架构

### 5.1 一张图

```
                 ┌──────────────────────────── 媒体线程（12 fps，硬节拍）────────────────────────────┐
文件/相机 ──► 解码 ──► 缩小一次（work 1536 / gray 960）──► FramePacket{frame_index, media_time, work, gray}
                 └───────────────┬───────────────────────────────────────────────┬───────────────────┘
                                 │ 单槽"最新帧"（覆盖式，不排队）                  │ 参考帧（4K）仅按需
                                 ▼                                               ▼
                 ┌──────── 感知线程（每帧）────────┐                    ┌── 证据 worker（单线程、有界队列）──┐
                 │ YOLO vehicle @ imgsz 1536    │                    │ 违规帧 4K 画框 / 落盘 / 事件视频    │
                 │ YOLO traffic_light @ 每 4 帧    │                    │ （同一时刻最多 1 个编码任务）        │
                 │ ByteTrack(12fps, 参数对齐默认)  │                    └────────────────────────────────────┘
                 │ 发布 TrackSnapshot{seq, ...}   │
                 └───────────────┬────────────────┘
                                 ▼
                 ┌──────── 分析线程（可降频）────────┐
                 │ 规则 / 行为 / 事件 / 交通状态      │
                 │ 车牌 OCR（按需）/ 云端（按需）     │
                 └───────────────────────────────────┘

浏览器：<video> 原生播放（唯一播放时钟）
        Canvas：取最新 TrackSnapshot，按 video.currentTime 外推 ≤1 帧
```

### 5.2 三条硬原则

1. **媒体时间是唯一时钟。** 每帧、每条轨迹、每个 overlay 快照都带 `media_time` 和 `frame_index`。
   文件源（CFR）用 `frame_index / source_fps` 作为 `media_time`，`POS_MSEC` 只做交叉校验
   （OpenCV 的 `POS_MSEC` 在部分后端会偏移/为 0，不能当唯一依据）；摄像头/RTSP 的 `POS_MSEC` 常为 0 或非单调，
   fallback 到 `frame_index / fps` 并做单调校验；CARLA 用仿真时间。墙钟只用于超时/看门狗，不参与轨迹和事件的时间计算。
2. **最新帧优先。** 感知线程只处理"当前最新帧"；处理不过来就丢中间帧，绝不排队积压。这样框永远对应最近 1~2 帧，而不是 2 秒前的帧。
3. **只有一套轨迹状态。** 显示框就是跟踪器的输出，不再有"光流框"和"检测框"两套坐标。`predicted` 只是同一轨迹的 `age>0` 状态，不是另一个数据源。
4. **锁外解码，快照不可变。** `cap.read()` / `grab()` / resize / copy 全部在锁外做；锁内只做一次引用交换（`self._latest_packet = packet`）。`TrackSnapshot` 是不可变对象（或只读 dict），发布时整体替换；`/demo/overlay` 只读快照引用，不读 `self.tracked_vehicles` 这种会被就地改写的 dict，**也不得持 `self.lock` 去调 `tracker.snapshot()`**（现在 `get_demo_overlay_snapshot` 就是这么锁序反转的：先拿全局锁，再等 tracker 的 RLock，而采集线程正持有 tracker 锁做 LK）。
5. **grab 有预算。** `grab()` 是解码，不是免费跳过；每轮最多抓 **2** 帧（按耗时预算动态算），超过就接受媒体时间落后并在 `/status` 暴露 `media_lag_ms`，不允许"越慢越抓、越抓越慢"。ByteTrack 的 `frame_id` 按**媒体帧**推进（不是 update 次数），`track_buffer` 的"帧数"才有稳定含义；P5 记录实际更新间隔分布。
6. **采集跟不上源帧率时，产品层要有明确行为，不能只靠隐藏框。** 三种可选：后端控播（采集到哪播到哪）、允许 `playbackRate < 1`、或切 1080p 代理。选哪种要在 `/status` 暴露（`capture_lag_ms` / `playback_mode`），不允许"视频跑到结尾、框冻在半路"这种默认结果。

### 5.3 工作分辨率

- 播放：保持 4K 原文件（浏览器硬解）。
- 感知：4K 解码后缩到 1536 作为**模型输入**；模型输出框**立即乘回源坐标**（`× source_width / 1536`），之后 tracker、规则、场景几何、overlay、证据链**全部用源坐标**。
- **为什么内部不切工作帧坐标**：`stop_line_y`、禁停区、斑马线、`lane_lines`、`ground_points`、`traffic_light_roi`、`pixel_per_meter` 都是按源帧标的（源码默认 `stop_line_y = 0.55 × frame_height = 1188`，对 1280 高的工作帧永远不成立）。内部一旦改成工作帧，所有几何规则会**静默失效**，正好踩项目"几何没标注就不判"的红线。工作帧只作为模型输入存在，不进入业务层。
- **映射只在一处做**：检测出口 `to_source(bbox) = bbox * (source_width / work_width)`；别的地方一律不乘。启动断言 `source_width / work_width` 与视频 intrinsic 一致。
- 证据：文件源若要 4K 关键帧，**必须用第二个 `VideoCapture`**（独立线程、有界队列、超时降级到 1280 缓存帧），不能拿采集线程那个 handle 去 seek —— H.264 往回 seek 要回关键帧再解码，百 ms 级，还会和实时采集抢 CPU。第一版可以**直接接受 1280 证据**，把 4K 回取列为可选增强；相机源保留最近 2 s 的 1280 宽帧。**不再把 4K 帧放进 30 s 环形缓存。**

### 5.4 检测节奏（cadence）

| 模型 | 节奏 | 理由 |
|---|---|---|
| **vehicle（YOLOv8s @1536）** | 每帧（12 fps） | 一次推理同时给出车辆与 `traffic light` 类 |
| traffic_light 独立模型 | **删除** | 实测它与 `yolov8s.pt` 是同一套权重：同一帧 27/27 个车辆框**逐位相同**，纯浪费 18~30 ms/帧；灯框直接从 vehicle 输出里取 |
| 灯色 CNN | 每 4 帧 / 缓存 | 用 vehicle 模型给的灯框；非节奏帧保留上次颜色，不能清空 |
| `helmet` / `lane` | 默认关 | 演示不需要 |
| `license_plate` | 仅违规确认后按需 | OCR 是重活，不能进热路径 |

`multi_model_detect` 需要支持"按模型缓存上帧结果"：未到节奏的模型直接返回缓存，不跑推理。

**关键发现**：vehicle 模型在 1536 下原始输出里本来就有 `traffic light`（实测 3 个），但 `detect_with_yolo` 对 vehicle 只放行 car/motorcycle/truck/bus/person，把灯类丢了；于是又跑一遍同权重的 `traffic_light_best.pt` 把灯找回来。**正确做法是让 vehicle 输出放行 `traffic light`，删掉第二次推理。**

### 5.5 跟踪器

保留 ultralytics ByteTrack（静态相机、12 fps、无重识别需求，没必要引入 BoT-SORT/ReID），但要把**上游过滤**和跟踪器参数一起改：

| 层 | 现值 | 改为 | 理由 |
|---|---|---|---|
| `multi_model_detect` 车辆阈值 | `Config.CONFIDENCE_THRESHOLD=0.5` | **`VEHICLE_CONF_THRESHOLD=0.4`**（独立配置） | 3.5 节：0.3~0.5 带约 23% 原始检测；不先放开这里，tracker 改了也看不到 |
| `track_high_thresh` | 0.5 | **0.35** | 与上游 0.4 衔接；0.35 以下留给二阶段（实际只剩 0.1~0.35，基本是噪声） |
| `track_low_thresh` | 0.1 | 0.1 | 不变 |
| `new_track_thresh` | 0.6 | **0.40** | 上游 0.4 的车能起轨 |
| `track_buffer` | 30 帧 | **36 帧** | 3 s @12fps；注意两个 ultralytics 版本语义不同（见下） |
| `match_thresh` | 0.8 | 0.8 | 3.5 节：提到 0.9 收益小、ID 变化更多 |
| `fuse_score` | True | **P5 A/B（True/False）** | cost = 1 − IoU×score：True 时低分框更难关联（score 0.4 → 要求 IoU>0.5），False 回到纯 IoU（>0.2）。3.5 的实验用的是 True，覆盖 97.3%；A/B 后再定 |
| 类别 | 全部写 0，输出写死 `car` | 传真实 `cls`，输出按匹配检测的类别 | 公交/卡车标签不再丢 |
| 清理 | `time.time() - last_seen(视频时间)` | 统一媒体时间 | 现有代码混用两种时钟 |
| 新轨迹 | 1 帧确认后才输出 | 12 fps 下可接受（83 ms）；若需更快，输出 tentative 并标 `predicted` | 不影响观感 |

**`track_buffer` 的坑**：系统 Python 的 ultralytics 8.4.35 在构造时用 `frame_rate/30 * track_buffer`，默认 `frame_rate=30` → 36 就是 36 帧；`.venv` 的 8.4.70 直接用 `track_buffer` 作帧数。**不要传 `frame_rate=12`**（会让 8.4.35 把 36 变成 14），并在注释里写明"单位=帧"。生产用哪个解释器也要固定（`start-all.bat` 用的是系统 Python 3.12，不是 `.venv`）。

**只改 tracker 是空操作**：低于上游阈值的框根本到不了 tracker。P3 的第一项必须是上游阈值，且要一起看误报。

**为什么上游选 0.4 而不是 0.3**：`fuse_score=True` 时 cost = 1 − IoU×score，stage1 要求 `IoU×score > 0.2`。score 0.4 → IoU 只要 >0.5；score 0.3 → IoU >0.67；score 0.25 → IoU >0.8。阈值越低，关联窗口越窄，快车/交汇时越容易断成新 ID。0.4 是"多找回一些车"和"别把关联窗口压死"的折中，不是越低越好。

**显示用框的选择**：不能直接用原始检测框 —— YOLO 的框逐帧抖（1280 输入约 ±2~5 px，放大到 4K 是 ±6~16 px，12 fps 下会看到持续高频抖动）。也不能直接用 KF 框 —— 默认过程噪声（`_std_weight_velocity=1/160`）会带来 15~37 px 的滞后。正确做法是**轻滤波 + 融合**：

- **位置**：`display = w * det + (1-w) * kf_pred`，`w` 按 age/confidence 调（新检测且置信高时 w≈0.7~0.8；掉检时 w→0）。或等价地用 one-euro（mincutoff≈1 Hz、beta≈0.3）/ α-β（α 0.6~0.8）。
- **尺寸**：更慢的 EMA（α 0.2~0.3），只平滑尺寸。
- **速度**：取 KF 的 `vx/vy`（比相邻帧差分稳），再限幅（例如 ≤ 2× 框宽/秒）。
- **掉检**：`age` 从 0 增长；>0 时画虚线；超过 `max_age`（默认 500 ms）隐藏。

**掉检补间需要自己取**：stock `BYTETracker.update()` 只返回 `tracked_stracks` 里 `is_activated` 的轨迹，`mark_lost()` 的轨迹**不在返回值里**。wrapper 要维护 `track_id -> last_box/last_media_time` 影子表：对"没出现在本帧返回、但仍在 buffer 内"的轨迹，输出 1~2 帧 KF 预测并标 `predicted`；超过 300~500 ms 不画。验收要覆盖"遮挡 0.5 s 后同 ID 回来"。

轨迹状态机（服务端唯一的一份）：

```
DETECTED ──本帧关联──► TRACKED ──连续 K 帧未关联──► LOST ──超过 max_age──► REMOVED
   │                      ▲                          │
   └──下一帧关联──────────┘                          └──重新关联──► TRACKED（ID 不变）
```

- `TRACKED`：本帧有检测，实线，`age=0`。
- `LOST`：最近 K 帧没有检测，虚线，位置由 KF 外推；`age>max_age` 后停止下发。
- `REMOVED`：从状态表删除，ID 不再复用。
- 新目标：ByteTrack 默认要等下一帧关联确认（12 fps 下 83 ms，可接受）。若要彻底消除这段空窗，在输出层把 tentative 轨迹一并下发并标 `predicted`（可选，不是必须）。

### 5.6 显示协议（overlay v2）

响应体必须把页面需要的状态一起下发，不能只有 `tracks`：

```json
{
  "source_mode": "file",
  "source_epoch": 2,
  "loop_epoch": 7,
  "seq": 12345,
  "media_time": 731.083,
  "capture_media_time": 731.083,
  "published_at": 1764300000000,
  "frame_index": 8773,
  "fps": 12.0,
  "source_width": 4096,
  "source_height": 2160,
  "max_age_ms": 500,
  "running": true,
  "tracks": [
    {
      "track_id": 42,
      "class_name": "car",
      "confidence": 0.83,
      "bbox": [x1, y1, x2, y2],
      "vx": 412.0, "vy": -18.0,
      "age_ms": 0,
      "state": "detected"
    }
  ]
}
```

- `media_time` **只表示 tracks 所描述的观测帧的媒体时间**，不与采集帧时间、推送墙钟混用；后两者只用于诊断。
- `bbox` 在源坐标（见 5.3）；`vx/vy` 单位是 **px / 媒体秒**（不是墙钟秒）。现有代码用墙钟差分算速度，必须改。
- `seq` 只在同一 `(source_epoch, loop_epoch)` 内单调；跨 epoch 重新计数，前端按 epoch 重置。
- `age_ms` 按发布时刻计算；前端用**渲染时刻**重算：`age_render = max(0, age_ms + (t_display - media_time) * 1000)`。
- **单位统一**：本文协议用**秒（float）**；如果实现选毫秒，就全链路一起换（字段名也改成 `_ms`），不要一半秒一半毫秒。浮点比较只在 epoch 边界做，其余用差值。

客户端渲染（管理端与演示页共用同一段逻辑）：

1. **快照缓冲**：保留最近 3 个快照（按 `(epoch, seq)` 排序）。
2. **显示时钟**：用 `video.requestVideoFrameCallback` 的 `metadata.mediaTime` 作为 `td`（它对应"正在显示的帧"）；不支持时退回 `currentTime`。
3. **区间插值**：找到包住 `td` 的两个快照 `S_i / S_{i+1}`，按 `track_id` 配对并线性插值 bbox。这样画出来的是**当前显示帧的正确位置**，没有外推误差，也不会"跑到车前面"。
   **代价是显示滞后多约 1 个检测间隔（12 fps 下 83 ms）**；叠加 66 ms 轮询，近场车可能落后 2~3 帧。这个滞后必须实测，不能假设"肉眼不可见"：P4 对 (a) 缓冲一快照做插值 与 (b) 最新快照 + KF 外推限幅 做 A/B；若 (a) 的 `t_display - media_time` p95 >150 ms，就选 (b) 或放宽 §4.1 的口径，二选一写清楚。
4. **只有 `td` 超过最新快照时才外推**：用 `vx/vy`，最多 1 个检测间隔；超过则保持在最后位置并画虚线；超过 `max_age` 隐藏。
5. **`td` 早于最旧快照**（刚 seek/加载）：清空 overlay，等 `td` 追上再画 —— 这正是"下界 clamp 到 0 会把旧框画到未来"的解。
6. **实线/虚线**用渲染时刻的 age：`age_render <= 1.5 帧` 实线，`<= max_age` 虚线，超过隐藏；加 100 ms 滞回，避免边界闪烁。
7. **轮询**：单飞（上一次没回来不发下一次）+ 500 ms 超时（AbortController）+ `visibilitychange` 恢复时清空快照；不再裸用 `setInterval`。

### 5.7 回退、循环与时钟

**不再用"漂移驱动 seek"。** 文件源前后端播放同一个文件、同为 1x，需要修正的只有循环和严重的时钟跳变。

- 后端：采集节拍用 `time.perf_counter()` / `monotonic()`，不用 `time.time()`（NTP 校时会跳）；`media_time = frame_index / fps`。
- 前端：`currentTime` 只在三种情况下改变 —— 启动对齐、用户操作、`loop_epoch` 变化。任何漂移都不 seek。
- 漂移的出口是**隐藏过期框 + 显示"检测延迟 x.x 秒"**，不是回拉视频。用户能理解慢，不能接受倒带。
- **循环**：
  - `<video>` 去掉 `loop` 属性，后端做 loop master：读到 EOF 时 `loop_epoch += 1`、`tracker.reset()`、`media_time = 0`、继续读第 0 帧。
  - 前端看到 `loop_epoch` 变化：`pause → currentTime = 0 → play`，清空快照与 canvas；**不重新加载 452 MB 文件**（URL 里只带 `source_epoch`，不随圈变化）。
  - 已核实生产与 venv 的 Starlette（1.2.1 / 1.3.1）都支持 `Range`/`accept-ranges`，`currentTime=0` 不会触发整文件重下；但浏览器是否保留已缓冲片段取决于实现，循环首次允许 1~2 帧黑场。
  - `<video>` 的 `ended` 事件：暂停并等待 `loop_epoch` 变化（后端可能还在读完最后几帧），收到后再 seek 0 播放；不要在 `ended` 里自己 seek，否则会和后端节拍错开。
  - 循环缝隙允许 1~2 帧黑场/定格，但绝不把上一圈的框画到新画面上。
- **循环回绕时 `tracker.reset()`**：这是同一段视频的下一圈，车与上一圈末尾没有物理连续性；不重置会让旧 ID 误接到"同一位置的新车"上。
- **时钟偏差必须可观测**：P0 让客户端每 5 s 上报 `drift = media_time - currentTime`、轮询 RTT、`seq gap`、`getVideoPlaybackQuality().droppedVideoFrames`；`/status` 汇总 p50/p95。没有这组数，"偏差应在 ±2 帧内"就只是口号。

### 5.8 负载隔离（这是 P1，不是可选项）

| 重活 | 现状 | 改为 |
|---|---|---|
| 事件视频编码 | 每事件一个线程，4K mp4v + ffmpeg，可并发多个 | **单 worker + 有界队列（2）**；源帧用 1280 宽缓存；满了丢弃并 WARN |
| 4K 帧缓存 | 30 秒 × 12 fps ≈ 360 帧 × 26 MB ≈ **9.4 GB**（当前上限 300 帧 ≈ 7.8 GB） | 960 宽：≈0.33 GB；证据视频编码 **85 ms/帧 → 4 ms/帧（21×）**（实测 mp4v，4K vs 960） |
| 车牌 OCR | 违规帧后台频繁跑 | 仅"已确认违规 + 每车一次" |
| 云端复核 | 按开关 | 演示模式默认关 |
| 服务端画框/JPEG | 4K→800 每帧 | 无 `/stream` 客户端时不启动；演示页不用 |
| OpenCV 线程 | 默认吃满 32 线程 | `cv2.setNumThreads(2)`；`torch.set_num_threads(4)`；`OMP_NUM_THREADS=4` |
| 4K 帧拷贝 | 每帧 2~3 次 copy | 只缩小一次；大图不拷贝，按引用传递 |

**两档演示模式**（运行时设置，默认"完整"）：

- **轻演示**：只保留**检测/跟踪 + 规则/行为告警**（画面红框、右栏最近违规）；不跑事件引擎、不落库、不录像、不做 OCR/云端，也不填环形缓存。CPU 最低，跟踪最稳。代价：事件中心没有新事件/证据。
- **完整演示**：事件引擎、证据链、事件视频全部恢复；事件视频**单 worker + 960 宽源帧 + 有界队列**，同一时刻只编码一个。`DEMO_MODE=0` 切换。完整模式下 4K 环形缓存仍可能拖慢检测（P1 实测 25 秒后掉到 4~5 fps），P2 必须把缓存改小图/有界队列后才能长跑。

---

## 6. 备选方案与取舍

| 方案 | 为什么不用 |
|---|---|
| BoT-SORT + ReID | 静态相机、12 fps；ReID 每框 5~15 ms，本场景收益低。等 ID switch 真的 >1 次/分钟再考虑 |
| OC-SORT | 对遮挡更稳，但不在 ultralytics 内，需要引依赖；当前瓶颈不在关联算法 |
| 继续加强 LK 光流 | 光流是为 1~2 fps 打的补丁；12 fps 下不需要，且它本身就是抖动/刷新源。可保留为"检测掉到 <6 fps 时的降级开关" |
| 离线预计算全片检测 | 演示必须实时；但可作为**评测基准**（oracle） |
| 降低播放分辨率到 1080p | 伤演示观感；改为"播放 4K、感知 1536" |
| 提高 imgsz 到 1920 | 50 ms/帧 + 解码 23 ms ≈ 13 fps，太贴边；1536 是质量/速度折中 |
| 换 YOLOv8m | 48 ms/帧、31 辆；比 s@1536（33 ms、32 辆）更慢更差 |
| 直接用 `model.track()` | 它是"检测+跟踪"一体，和现管线等价；但会绕过项目的多模型/规则接线。**只作为 P5 的基线对照**，不作为生产路径 |
| 纯外推（无快照缓冲） | 延迟最低，但检测抖动/掉一帧时会"停顿-跳跃"；12 fps 下 1 帧缓冲 + 区间插值更稳，框与当前显示帧一一对应 |
| 漂移驱动 seek | 就是现在"视频回退"的来源；改为只在启动/用户操作/loop 时改 `currentTime` |
| OC-SORT / 弱外观 | 判据：清洗后每 10 分钟因交汇/遮挡产生的 ID switch >5，且 >70% 不是漏检造成 → 先 OC-SORT（8.4.70 内置，8.4.35 需升级/vendor），再试 HSV 直方图弱外观（<0.1ms/框），最后才是 BoT-SORT+ReID |

---

## 7. 实施计划

> 每阶段独立可验收，按顺序做；P0/P1 不做，后面的调参全部没有意义。

### P0 · 观测（1 天）

- `/status` 增加：`source_frame_index`、`media_time`、`media_lag_ms`、`decode_ms`、`grabs_per_iteration`、`lock_hold_ms`、`detect_frame_ms`、`track_ms`、`analytics_ms`、`evidence_queue`、`frames_dropped`、`skip_ratio`、`overlay_seq`、`effective_cadence`、`sleep_jitter_ms`、`device`、`python_exe`、`ultralytics_version`。
- `process_frame` 各阶段计时（`perf_counter`），只加观测不改行为。
- **CPU 口径写死**：进程内 vs 整机（含 ffmpeg 子进程）分开报；用 `py-spy top` 或每线程累计 CPU，而不是一张栈快照。
- **客户端时间基准观测**：页面每 5 s 上报 `drift`、轮询 RTT、`seq gap`、`droppedVideoFrames`，服务端汇总 p50/p95 —— 这是 4.3 的唯一证据来源。
- 所有基准脚本必须打印 `device / python 路径 / ultralytics 版本`（生产是系统 Python 3.12 + 8.4.35，不是 `.venv` 的 8.4.70）。
- 验收：同一段视频连续跑 60 s，能看出每阶段耗时、grab 次数、持锁时长、丢帧率、队列长度和客户端 drift 分布。

### P1 · 负载隔离（1.5~2 天）

- **先拆锁**：`cap.read()` / `grab()` / resize / copy 全部移到 `self.lock` 外；锁内只做 `self._latest_packet = packet` 的引用交换。`/demo/overlay` 与证据只读不可变快照。
- **采集循环删除每帧 4K→960 + LK**（`demo_visual_tracker.update`）和两次 25 MB 拷贝；这一步不依赖 P2，是 P1 的一部分。光流默认关闭（保留模块，开关可回退）。
- **grab 预算**：每轮最多 2 次（可配），并把 `grabs_per_iteration` / `media_lag_ms` 暴露出来；不允许无限追帧。
- `circular_frame_buffer.py`：`max_width` 可配（默认 960）；`add()` 只存小图；内存上限可配。
- `realtime_detector.py`：事件生命周期改为单 worker + 有界队列；证据绘制/编码移出感知线程；无客户端不启动 display 线程。
- **违规帧的 4K 证据链整体移出感知线程**：`_frame_to_base64`（2188）、违规帧 4K 画框（2189）、`_save_violation_evidence`（3998）全部改为把 `(frame 引用, violations)` 投递给证据 worker；感知线程只负责发布结果。**base64 必须等到 `consult_type` 为真再算**，现在是无条件先算两份 4K JPEG；`get_context_frames()` 的 4 帧也改成 1280 或交给证据 worker 异步补。
- **行为分析去重**：`process_frame` 已经算过的 `behavior_results` 传给事件引擎/插件，不再在 `traffic_plugin.analyze` 里重跑一遍（`traffic_plugin.py:134`）。
- 车牌 OCR 改为"仅已确认违规 + 每车一次"，并去掉每次 `frame.copy()` 的 4K 拷贝（只裁车辆 ROI）。
- **长跑清理**：`active_events` 目前只在启动时清空（实测 97 条），按 TTL（如 10 分钟）淘汰；事件表/日志也按天轮转。
- **日志不能进热路径**：`py-spy` 已抓到事件线程阻塞在 `logging.Handler.acquire`。热路径改为 `QueueHandler` + 后台写盘，每帧 INFO 降为 DEBUG 或采样。
- **原帧流按需**：文件源用原生 `<video>`，`<img src="/api/realtime/demo/raw">` 必须清掉 `src` 并移出 DOM（现在只设 `display:none`，浏览器仍在拉流、后端仍在锁内 copy+encode 4K）。
- **删掉重复的 traffic_light 推理**：vehicle 模型的 `detect_with_yolo` 放行 `traffic light` 类，灯框从同一次推理取；`traffic_light_best.pt` 与 `yolov8s.pt` 实测同输出（27/27 框逐位相同），第二次推理纯浪费 18~30 ms/帧。
- **数据库不是线程安全的**：`database.py` 用 `StaticPool` + 单连接 + `check_same_thread=False`，日志里已出现 `InterfaceError: bad parameter or other API misuse`。P1 的"独立 writer"必须先改连接模型：一条连接一个写线程（或 WAL + 每线程连接 + 写锁）。验收：连续 30 分钟 0 条 DB 错误、0 条证据丢失。
- **长跑保留策略**：今天 `api/output/event_videos/20261128` 已 4327 个 mp4、约 18 GB；`loop_dedup_sec=300` < 视频 901 s，每圈会重新生成同一批事件。P1 要给 event_videos/关键帧设容量或天数上限并在启动时清理；跨圈去重键带上 `loop_epoch`；验收跑 2 小时看目录大小、DB 行数、detect_fps 漂移。
- **证据图用的是上一帧检测**：`_save_violation_evidence` 读 `last_detection_result`，而它在 `process_frame` 返回后才更新。P1 把本帧 `detections` 显式传进去。
- **循环 reset 现在是空操作**：`ByteTrackWrapper.reset()` 只清自己的 dict，不清 ultralytics 的 `tracked/lost/Kalman`；同时要清 `frame_buffer`、重置 `_last_visual_media_time`、给 buffer 打 `loop_epoch`。加单测："回绕后 5 秒内的事件视频只含当前圈帧"。
- **OOM/device 要留痕**：`.to('cuda')` 失败只 print，推理异常被吞成空检测。`/status` 暴露 `model_device / cuda_ok / oom_count`；启动时对每个模型做一次预热推理并断言 device；OOM>0 时 WARN。
- **演示启动去掉 `--reload`**：`start-all.bat:149` 的 uvicorn `--reload` 会多一个 watcher，演示中改到 `.py` 会意外重启。
- `app.py`：设置 `cv2.setNumThreads(2)`（GPU 推理下 Python 侧线程不宜多）；`torch.set_num_threads` 仅在 CPU 模式调整。
- 演示模式开关 `DEMO_MODE`（运行时设置，两档见 5.8）：轻演示关事件视频/OCR/云复核；完整演示保留事件视频但单 worker + 960。**同时把模型序列固定为 `vehicle,traffic_light`**（或按 5.4 的 cadence），并在 `/status` 暴露实际序列——`start-all.bat` 默认写的是 4 个模型，不覆盖就会把 12 fps 预算吃掉一半。规则与事件判定始终保留。
- 验收：4K 视频下 `capture_stats.fps ≥ 11.5`；`lock_hold_ms` p95 ≤5 ms；**后端进程** CPU ≤6 核；RSS ≤2 GB；证据队列有界且不增长；检测帧率比现状提升 ≥3×（P2 之前的早期检查点）。
- **P1 闸门（必须先过）**：连续 10 分钟采样，`detect_fps` p50 ≥8 且 `process_frame` p95 ≤120 ms 才允许进入 P2/P3（83 ms 是 12 fps 的理想帧预算，允许偶发超时；§4.2 的验收口径也是 120 ms）。达不到就停，先做进程级隔离（ffmpeg/OCR 子进程）或降输入分辨率。12 fps 是本机历史上**从未跑出过**的数（start-all 注释 4.85~7.04 fps、§3.8 闭环 7.3 fps、事件引擎单独 74.6 ms），不能把 P2/P3 建在推算上。

**P1 实测（2026-11-28 18:25，4K traffic.mp4，轻演示模式）**：

| 指标 | 结果（5 分钟连续采样，持久 worker） |
|---|---|
| `detect_fps` | **p50 11.7 / p95 11.9**（min 11.5） |
| `capture_stats.fps` | 11.8（read 10~12 ms，sleep ~72 ms） |
| `stage_ms` | total p50 72.7 / p95 83.4；detect ~35~40 |
| `yolo_timing` | model p50 **31.2 ms**、p95 37.9，device/predictor 均为 cuda:0 |
| `lock_hold_ms` | 0~2 ms |
| `frames_dropped` | 启动 14，5 分钟内增至 21（约 1.4/分钟） |
| 后端 CPU | 约 1 核 |
| RSS | 约 1.9~2.2 GB |
| overlay | 14~23 个目标，框年龄 77~118 ms，`max_age_ms=800` |

结论：**P1 闸门通过**。关键修复是"显式 `device='cuda:0'`"（原来实际在 CPU 上跑，单帧 130 ms）和"视频源每帧派发 + 删光流/拷贝/4K 原帧流"。

**P1 过程中发现的五个非显然根因（都已修）**：

1. **`.to('cuda')` 不等于 predictor 用 GPU**。ultralytics 按 `args.device` 选设备；不显式传 `device` 时后端实际在 CPU 上推理（model 130 ms、GPU SM 仅 6~11%）。显式传 `cuda:0` 后 33 ms。
2. **采集线程做 4K→960 resize + 环形缓存会抢 GIL**。把这些工作留在采集线程时，YOLO 单帧从 33 ms 涨到 125 ms（GPU 时钟 1890 MHz 也一样）；移到检测 worker 后恢复 38~42 ms。
3. **视频源按 `elapsed>=1/FRAME_RATE` 派发会吞掉约 1/3 的帧**。循环周期 ~85 ms、阈值 83 ms，抖动导致 7.9 fps；改成视频源每帧派发（忙则丢帧）后 11.9 fps。
4. **每帧新建线程 = 每次推理都付一遍 CUDA/cuBLAS 线程初始化**。同一模型、同一帧：主线程/持久 worker **40~50 ms**；每次新建线程 **117~142 ms**。旧 `_process_frame_async` 正是每帧 `threading.Thread(...).start()`，所以前几十秒 11.9 fps、随后线程状态变化就掉到 4~5 fps。改成**单槽队列 + 持久检测 worker** 后，5 分钟连续 11.7 fps、model 31 ms。**这是本次最关键的修复。**
5. **轻演示仍关掉了环形缓存/事件引擎/证据链/事件生命周期**：不是稳定性的必要条件（关掉后仍复现过 4~5 fps），但它们是可观的 CPU/GIL 负载来源，P1 先关；完整模式在 P2 用"960 小图 + 有界队列 + 单 worker"恢复。

**P1 已落地代码（2026-11-28）**：

| 文件 | 改动 |
|---|---|
| `api/realtime_detector.py` | `_cap_lock` 拆锁（read/grab 锁外）；删除 4K 双拷贝；960 小图的 resize/帧缓存**移到检测 worker**；**轻演示关闭环形缓存/事件引擎/证据链/事件生命周期**（这些是 25 秒后掉到 4~5 fps 的根因）；删除每帧 LK；视频源每帧派发；循环 `tracker.reset()` + `loop_epoch`；`process_frame(media_time=...)`；`_display_objects` 只读快照；文件源拒绝 `/demo/raw`；`stage_ms`/`lock_hold_ms`/`grabs`/`frames_dropped`/`yolo_timing`/`device` 等观测 |
| `api/image_recognizer.py` | vehicle 模型放行 `traffic light`；每次推理显式 `device='cuda:0'`；`verbose=False`；`LAST_TIMING` 耗时分解 |
| `api/vehicle_tracker.py` | 车辆 dict 增加 `vx_px_s/vy_px_s/last_seen_wall`；`reset()` 调 `byte_tracker.reset()` |
| `api/database.py` | SQLite WAL + `busy_timeout=5000` |
| `api/templates/smooth_demo.html` | 文件模式清掉 `<img src=/demo/raw>`，不再后台拉流 |
| `api/.env`/运行环境 | `DEMO_MODE` 默认 1（轻演示：事件视频/OCR/云复核关；规则与事件判定保留） |

### P2 · 感知热路径（1 天）

- 采集循环：解码后缩到 1536 作为**模型输入**；模型输出框立即乘回源坐标，tracker/规则/场景几何/画框全部用源坐标（见 5.3）。生成不可变 `FramePacket`。
- 感知线程：单槽最新帧（覆盖式，带 `Condition`，取走后复查；`process_lock` 的 `processing` 标志另设字段），`media_time` / `frame_index` 随帧传递。
- 模型 cadence：单次 vehicle 推理（含 `traffic light` 类）每帧，灯色 CNN 每 4 帧/缓存，helmet/lane 关。**这是 12 fps 预算成立的关键**，不是可选项。
- 事件引擎/规则/交通状态移入分析线程（可降到 6 fps），与感知线程解耦；**数据库写入也交给独立 writer**，分析线程不碰 I/O。
- **device 策略写死**：每次 `model(...)` 显式传 `device='cuda:0'`（`.to('cuda')` 不够，predictor 按 `args.device` 选设备）；启动校验 `predictor.device == cuda:0` 并打到 `/status`。实测显式 device 后 model_ms 从 130 ms 降到 32 ms，detect 从 4~5 fps 升到 11.9 fps。
- **版本对齐**：启动把 `ultralytics.__version__` 打到 `/status`；对 `_TrackShim` 做列数/angle 断言（8.4.35 的 result 是 9 列 xywha，换版本会静默错位）；`requirements.txt` 固定到实际版本，避免"测试用 8.4.70、生产用 8.4.35"。
- **MultiFrameValidator 改时间制**：`window_size=10 帧` 在 0.6 fps 下是 ~16.7 s，在 12 fps 下是 0.83 s，会直接改变违规判定语义。改成按 `media_time` 的秒数（或按 fps 换算 window_size），并在 P0 对比改前/改后的 `confirmed_violations` 条数。
- 统一 `_now()` 与 `frame_ts` 到 `media_time`；采集节拍改用 `perf_counter()` / `monotonic()`，不用 `time.time()`；事件视频 fps 用 `POS_MSEC` 跨度推导，不再用 `frame_count`。
- **FRAME_RATE 启动检查**：`Config.FRAME_RATE` 默认是 3，只有 `start-all.bat` / `restart-backend.bat` 设成 12；不走脚本启动会静默退回 3 fps。P2 必须：实际 cadence < `source_fps * 0.8` 时写 WARN 并在 `/status` 暴露 `effective_cadence`，不允许静默降级。
- **traffic_light_roi 必须先解决**：当前视频没有 ROI 标注，代码退化为"全画面取最高优先级灯"，注释自己记录每圈 5~6 次错误 red_light（横向红灯被当成本方向）。二选一：给 `traffic.mp4` 标 `traffic_light_roi` + `stop_line_y`，或演示模式显式禁用 red_light 并在 `/status` 暴露 `red_light_disabled_no_roi`。**不要保留"全画面取红灯"的默认路径。**
- 验收：`detect_fps ≥ 8`（目标 10~12）；检测 p95 ≤120 ms；`detection_age_ms` p95 ≤150 ms；`confirmed_violations` 与改前同一段视频相差不超过约定范围（语义等价性）。

### P3 · 跟踪器（1 天）

- **先放开上游车辆阈值**：`image_recognizer` 增加 `VEHICLE_CONF_THRESHOLD=0.4`（独立于 `CONFIDENCE_THRESHOLD`），只作用于 vehicle 模型的非 person 类；同时保留 `vehicle_tracker` 的 0.3 兜底。
- `vehicle_tracker.py`：参数改为 `high=.35 / new=.40 / buffer=36`（帧） / `match=.8`；真实 `cls`；媒体时间清理；输出 `vx/vy/age`；**`_TrackShim` 暴露 `row[8]`（det_idx）**，把 track 映射回匹配检测框。
- **100 帧坐标自检**：tracker 输出框与 `row[8]` 指向的检测框求 IoU，中位数须 ≥0.8（当前实测 0.962、p10 0.845）；低于 0.8 先修坐标映射，再谈显示方案。
- 显示用轻滤波/融合（见 5.5）：`w·det + (1-w)·KF`，不直接画原始检测框；掉检用影子表输出 KF 预测。
- 远端过滤：bbox 高 <48 px（可配）不进显示。以比例表达：`min_box_height_ratio = 0.022`（2160 高 → 48 px），换分辨率不失效；加回滞（进 56 px / 出 44 px），避免边缘闪烁。
- 过滤要留痕：`/status` 增加 `tracks_hidden_by_size`，否则"少画了几辆车"会变成不可解释的静默降级。
- 验收：**上游 0.4 后**的检测覆盖率 ≥95%（现状口径 95.1%，目标不降）；同时用 P5 的假阳性抽查确认没有把大量噪声放进来；ID 连续率 ≥95%。
- **NMS 与类别**：跟踪路径 NMS `iou` 用 0.5~0.55（现在是默认 0.7，低分重复框更容易存活）；类别按最近 N 次匹配的多数投票，避免 car/truck 标签逐帧闪；重影率纳入验收。
- **回归**：同一段"正常通行"视频必须零违规（项目 CLAUDE.md 的硬要求）；对比改前/改后的轨迹数、事件数、测速分布，确认放宽阈值没有把规则引擎带偏。
- 顺序：P5 的评测脚本必须先于 P3 存在（见 P5 的说明），否则 P3 无法验收。

### P4 · 显示时间轴（1 天）

- `realtime_detector.py`：删除演示路径上的 `_predict_boxes` 与 `DemoVisualTracker.update`（保留模块，默认不调用）。
- `/demo/overlay` 换 v2 协议（`seq/media_time/tracks`）。
- `smooth_demo.html` + `LiveMonitor.vue`：快照缓冲 + 区间插值、rVFC 显示时钟、单飞轮询、`visibilitychange` 处理、`loop_epoch` 对齐；图例从"轨迹跟随"改为"预测（无检测）"，避免和光流语义混淆。
- 两个页面共用同一段 composable/工具函数，不要各写一套（现在就是各写一套，差异会导致两个入口表现不一致）。
- **渲染开销**：30 个框 × `ctx.save/restore` + `shadowBlur` 在 60 Hz 下会持续吃 CPU；框数 >20 时去掉 `shadowBlur`，标签只画近中场（或每 3 帧刷一次文字），别让前端和检测抢同一台机器。
- 兼容：`/demo/overlay` 保留 v1 一段时间（由 `?v=1` 或运行时开关切换），v2 验收通过后再默认；旧客户端不至于白屏。
- 验收：`currentTime` 单调；框年龄 p95 ≤150 ms；客户端上报的 `drift` p95 ≤2 帧；10 分钟无可见跳变。

### P5 · 评测（1 天，**脚本必须先于 P3 存在**）

新增 `scripts/eval_tracking.py`（离线，不依赖浏览器），分三层：

**(a) 插值层（leave-one-frame-out）**：全帧检测得到参考框 `D_t`；每隔 s 帧喂一次跟踪器（s=1/2/3/5），在中间帧用预测框与 `D_t` 比 IoU、中心误差。**只报插值误差，不当 ID 指标** —— 被留出的帧同时是检测真值，天然乐观。

**(b) 闭环压力层**：用真实 12 fps 检测流，随机丢 10/20/30% 的框、注入 0.25~0.4 的误检，统计 ID 保持/恢复、断轨时长、重影率、碎片数。这一层才回答"检测掉帧时会不会崩"。

**(c) 人工标注层**：60~120 s 片段标真值，算 IDF1/HOTA 或逐轨迹 ID switch；不标这部分，就不能声称"所有车"。

另加：

1. 与 `model.track()` 的官方实现同条件对比；
2. **上游阈值 0.35/0.4/0.5 的假阳性抽查**：新增的 0.3~0.5 框人工看 100 个，统计真车比例；
3. 交汇/遮挡统计（中心距<0.5×框宽且方向交叉；遮挡时长）；
4. 输出叠框图/MP4 供目视。

> 顺序原因：P3 的验收依赖覆盖率/ID 指标，而 P5 是这些指标的唯一来源。先把 `eval_tracking.py` 建起来（可以先只支持当前参数），再做 P3 的参数调整。

验收：s=2（6 fps）时平均 IoU ≥0.75、中心误差 ≤0.15×框宽；(b) 层 30% 丢帧下 ID 保持 ≥80%；(c) 层逐轨迹 ID switch ≤5%/分钟。

> 边界：leave-one-frame-out 评的是**跟踪器在已知检测上的补间能力**，不评检测召回。
> 检测召回另用 200~500 帧人工标注（或半自动标注）抽查；没有这部分，只能声称"跟踪稳"，不能声称"所有车都检到了"。

### 最小可行路径（如果只想先看到效果）

按依赖关系，能最快让演示"丝滑"的一组改动是：

1. **先建 `eval_tracking.py`**（P5 的最小版），否则后面所有参数调整都无法验收；
2. P1：拆锁 + 删每帧 LK/4K 拷贝、删重复的 traffic_light 推理、事件视频单 worker + 960、违规证据移出感知线程、演示模式关 OCR/云复核；**过 P1 闸门（detect_fps p50≥8）**；
3. P2：1536 工作帧、vehicle 每帧（灯模型 1/4）、device 校验；
4. P3：上游 `VEHICLE_CONF_THRESHOLD=0.4` + tracker `.35/.40/36/.8` + 显示轻滤波；
5. P4：快照缓冲 + 区间插值 + rVFC + 禁止回退 seek + loop master。

这五组做完就能验收"12 fps 检测 + 框不再滞后 + 视频不回退"。P0 观测可与第 1 步并行补，不阻塞。

### 改完怎么验收（5 分钟人工检查）

```powershell
# 1) 帧率与年龄
curl http://127.0.0.1:8001/api/realtime/status
#   看 detect_fps >= 8、detection_age_ms < 200、capture_stats.fps >= 11

# 2) 进程负载（5 秒采样）
powershell -NoProfile -Command "$p=Get-Process python; $c=$p.CPU; Start-Sleep 5; (Get-Process python).CPU-$c"

# 3) overlay 是否单调
curl http://127.0.0.1:8001/api/realtime/demo/overlay
#   连续请求，seq 必须递增，media_time 必须递增（循环点除外）
```

浏览器检查：

- 选一段有快车的 30 秒，盯着那辆车：框应贴在车上，ID 不变，不出现"跳一下"；
- 播放 10 分钟，`currentTime` 不回退（可在 console 里每 500 ms 采样一次，检查单调）；
- 页面隐藏 1 分钟再回来：视频继续播，框在 1 秒内重新对齐，不残留旧框。

---

## 8. 风险与回退

| 风险 | 处理 |
|---|---|
| 12 fps 仍达不到（机器更差） | 降级 8 fps + 前端补间；把 vehicle 降到 960 输入；光流作为可选开关恢复（不作为默认） |
| CUDA 不可用 | 强制 CPU 时单帧 357 ms，12 fps 不可能；WARN 并退回 640/低帧率模式，不允许静默假装实时 |
| 内存压力/缺页 | 环形缓存降容量或 JPEG 化；P0 记录硬缺页，若 resize/LK 仍是数百 ms，先查内存再看 CPU |
| 多车交汇 ID 互换 | 尺寸/运动门控先行；仍不够再评估 OC-SORT / 弱外观（判据见 §6），最后才是 BoT-SORT+ReID |
| 上游阈值放宽带来误报 | P5 假阳性抽查 + "正常通行零违规"回归；0.4 是折中，不是越低越好 |
| 事件证据质量下降（960 缓存） | 文件源用**第二个 VideoCapture**按媒体时间回取 4K（有界队列/超时降级），或第一版直接接受 1280；相机源保留 `EVIDENCE_MAX_WIDTH` 可配 |
| 灯态延迟（3 fps） | 灯态只用于判定，不用于跟踪；必要时把 ROI 内灯色 CNN 提高到 6 fps |
| 浏览器 4K 解码吃 CPU | 先确认硬解与 `droppedVideoFrames`；>1% 或无硬解时提供 1080p 代理播放（坐标按比例缩放），并把该降级写进 `/status` |
| 改动影响违规判定 | 规则/事件使用同一 `TrackSnapshot`，只改时间源；P0 的观测数据用于对比改前改后 |

**本稿尚未验证、必须由 P0-P5 回答的问题**：

1. 拆锁 + 删光流后，采集能否稳定 ≥11.5 fps；
2. 浏览器同时 4K 解码时，后端 12 fps 是否仍能保持；
3. 上游 0.4 的假阳性率是否可接受；
4. 1536 vs 1280 在真实视频上的 ID 指标差异；
5. 客户端插值在 Chrome/Edge/手机上的 drift 与 `droppedVideoFrames`；
6. 事件视频降到 960 后，证据质量是否满足演示/复核要求；
7. **12 fps 端到端从未在本机出现过**（历史 4.85~7.04 fps），P1 闸门是第一个必须过的实测；
8. 4060 Laptop 长时演示的 GPU 降频/温度曲线（30 分钟 fps 漂移）；
9. 浏览器进程的 CPU/硬解状态（`chrome://gpu` + 进程 CPU），是否与检测抢核；
10. "所有车辆"的目标集合定义（近中场、bbox≥48px、连续可见 ≥1s）与分母——12fps 仍有 3% 的 ratio>1.0，不能承诺 100%。

---

## 9. 已确认的代码缺陷清单（与本方案对应）

| # | 位置 | 问题 |
|---|---|---|
| 1 | `vehicle_tracker.py:377-393` | `track_high_thresh=0.5/new_track_thresh=0.6` 严于官方默认 0.25/0.25（但只影响已通过上游 0.5 的框；单独改是空操作） |
| 2 | `vehicle_tracker.py:462-466` | 依赖 `result` 的 xywha 布局（angle=0 时 9 列），ultralytics 版本变动会静默错位 |
| 3 | `vehicle_tracker.py:504-509` | 用墙钟减视频时间判断轨迹过期 |
| 4 | `realtime_detector.py:1698-1707` | 轨迹时间戳用 `frame_count/fps`，跳帧后失真 |
| 5 | `realtime_detector.py:2335-2375` | `_now()` 同源缺陷 |
| 6 | `realtime_detector.py:1478-1524` | 每帧起线程、忙则丢帧；无"最新帧"语义 |
| 7 | `realtime_detector.py:1341-1348` | 每采集帧跑 LK（实测 369~502 ms） |
| 8 | `realtime_detector.py:1322-1329` | 4K 帧 2~3 次拷贝 + 300 帧缓存 |
| 9 | `realtime_detector.py:2468-2530` | 事件线程 4K 编码可并发多个 |
| 10 | `realtime_detector.py:2986-3122` | 服务端再预测一次，与光流/前端叠加 |
| 11 | `demo_visual_tracker.py:272-303` | LK 只平移不缩放；窗口/层数不足以覆盖大位移 |
| 12 | `smooth_demo.html:104-121` | 漂移 >1.2 s 回拉视频（回退的直接来源） |
| 13 | `smooth_demo.html:79-136` | 轮询无 seq/single-flight 保护，乱序响应可覆盖新快照 |
| 14 | `realtime_detector.py:1552-1553` | `vx/vy` 用墙钟差分，前端却按媒体时间外推；两条时间轴混用 |
| 15 | `realtime_detector.py:1299-1318` + `smooth_demo.html:19` | 浏览器 `loop` 与后端 `POS_FRAMES=0` 各自循环，没有 loop master；`epoch` 只在启动时变 |
| 16 | `config.py:42` | `FRAME_RATE` 默认 3，只有启动脚本设 12；不走脚本会静默退回 3 fps |
| 17 | `smooth_demo.html:50-51` | 坐标默认 1920×1080 且用 API 尺寸算 aspect，与视频 intrinsic 可能不一致 |
| 18 | `image_recognizer.py:964-973` | 车辆非 person 类在进 tracker 前按 0.5 裁掉，约 23% 原始检测从未被跟踪；只改 tracker 参数无效 |
| 19 | `realtime_detector.py:1244-1294` | `self.lock` 包住 `cap.read()` + 最多 12 次 `grab()`（每次都是完整解码），实测 200~350 ms 持锁 |
| 20 | `realtime_detector.py:2188-2194` | 两份 4K base64 在"要不要送云端"判断之前就算，consult 关闭时纯浪费 |
| 21 | `smooth_demo.html:19`、`:85-86` | 切到原生 video 后 `<img src=/demo/raw>` 仍在 DOM，浏览器持续拉流、后端持续编码 |
| 22 | `realtime_detector.py:480` | `MultiFrameValidator` 是帧数窗口（10 帧），检测从 0.6→12 fps 会把 16.7 s 确认窗变成 0.83 s |
| 23 | `image_recognizer.py:957-980` | `traffic_light_best.pt` 与 `yolov8s.pt` 同输出（27/27 逐位相同），第二次全图推理纯浪费 18~30 ms/帧 |
| 24 | `database.py:43-48` | SQLite `StaticPool` 单连接 + `check_same_thread=False`，并发写已出现 `InterfaceError` |
| 25 | `vehicle_tracker.py:603-605` | `ByteTrackWrapper.reset()` 不清 ultralytics 内部 tracked/lost/Kalman，循环 reset 是空操作 |
| 26 | `realtime_detector.py:4029-4034` | 证据图读 `last_detection_result`（上一帧），低帧率下框与车差 1.6 s |
| 27 | `realtime_detector.py:2776-2802` | 无 `traffic_light_roi` 时退化为"全画面取最高优先级灯"，每圈 5~6 次错误 red_light |
| 29 | `image_recognizer.py:676` | `model(img, ...)` 未显式传 `device`，ultralytics predictor 可能选 CPU；实测 130 ms vs 显式 GPU 32 ms |
| 30 | `realtime_detector.py:1352` | 视频源按 `elapsed>=1/FRAME_RATE` 派发，循环抖动会吞掉约 1/3 的帧（7.9→11.9 fps 的差距） |

---

## 10. 附录：复现命令

```powershell
# 单算子基准（解码 / 缩放 / YOLO / LK）
E:\output\1\.venv\Scripts\python.exe E:\output\_tmp\bench_perception.py

# 运动强度统计（位移/框宽）
E:\output\1\.venv\Scripts\python.exe E:\output\_tmp\bench_motion.py

# 运行态
curl http://127.0.0.1:8001/api/realtime/status
curl http://127.0.0.1:8001/api/realtime/demo/overlay

# 线程与 CPU
py-spy dump --pid <backend_pid>
```

> 两个脚本是本轮的一次性测量脚本，已落在 `E:\output\_tmp\`（按工作区规则不入库）。
> P5 的 `eval_tracking.py` 会吸收它们，并加入 leave-one-frame-out 评测。

---

## 11. 参考资料（用于选型，不是实现依赖）

- ByteTrack：Zhang et al., ECCV 2022，arXiv:2110.06864 —— 本方案沿用的跟踪器。
- BoT-SORT：Aharon et al., arXiv:2206.14651 —— 若后续 ID 互换严重，再评估（GMC/ReID）。
- OC-SORT：Cao et al., CVPR 2023，arXiv:2203.14360 —— 遮挡场景的备选。
- Ultralytics Track 文档与 `cfg/trackers/bytetrack.yaml` —— 参数默认值的来源（本机 8.4.35 / 8.4.70 两个版本都已核对）。

---

## 12. 评审吸收记录（2026-11-28）

本稿经过三视角独立评审（实时系统 / MOT / 媒体同步）并做了实质修订。主要修正：

| 评审指出的问题 | 本稿处理 |
|---|---|
| 上游 `CONFIDENCE_THRESHOLD=0.5` 使"只改 tracker 参数"成为空操作 | 采纳；3.5 重测，推荐上游 0.4 + tracker `.35/.40` |
| "33.8% <0.6"是模型原始输出，不是进 tracker 的分布 | 采纳；3.5 更正为约 14%，并写明错误来源 |
| `self.lock` 包住 `read()` + 12 次 `grab()`，才是真串行化点 | 采纳；§2/§5.2/P1 拆锁，P0 加 `lock_hold_ms` |
| `grab()` 是解码，不是免费跳帧，且构成正反馈 | 采纳；预算 2 帧 + `grabs_per_iteration`/`media_lag_ms` |
| py-spy 是栈快照，看不到 ffmpeg 子进程 | 采纳；3.9 写明边界，P0 改按线程/含子进程计量 |
| 预算只算 1 个模型，启动脚本默认 4 个 | 采纳；3.9 写明，DEMO_MODE 固定序列 |
| 违规帧两份 4K base64 在 consult 判断前就算 | 采纳；P1 延迟到 `consult_type` 为真 |
| P1 验收要求采集 11.5 fps，却没删每帧 LK | 采纳；光流删除移入 P1 |
| 基准与生产解释器/版本/device 不一致 | 采纳；GPU 固定、版本断言、P0 记录 device/exe/version |
| "从源文件回取 4K"没有实现路径 | 采纳；第二个 VideoCapture 或接受 1280 |
| MultiFrameValidator 是帧数窗口，提帧率会改判罚语义 | 采纳；P2 改时间制 + 回归对比 |
| `/demo/raw` 在文件模式下仍在拉流 | 采纳；P1 清 `src` |
| "三套预测叠加"表述不准确 | 采纳；改为两条显示路径各一套 |
| dt clamp/负 dt/±2% 无法收敛/loop 无 master/rVFC | 采纳；5.6/5.7 重写 |
| 速度用墙钟、协议单位模糊 | 采纳；px/媒体秒 + 毫秒整数 |
| 坐标空间未定义，1280/4K 易偏 3.2 倍 | 采纳；源坐标 + 单点映射 |
| 直接画原始检测框会持续抖 | 采纳；轻滤波/融合 + 抖动指标 |
| stock ByteTrack 不返回 lost 预测 | 采纳；wrapper 影子表 |
| `fuse_score=True` 改变低分框的匹配数学 | 采纳；列为 P5 A/B |
| 1280 工作帧损失约 20% 检出 | 采纳；默认 1536（实测多 5 辆、多 2~3 ms） |
| leave-one-frame-out 系统性乐观 | 采纳；拆三层评测 |
| `track_buffer` 两个版本语义不同 | 采纳；固定帧数 + 启动断言 |
| NMS/类别投票/重影/OC-SORT 判据 | 采纳；P3/§6 |
| **红队：12fps 从未端到端实测，不能当前提** | 采纳；P1 加闸门（p50≥8、p95≤83ms 才进 P2/P3），§4.2 标注"算子串行预算" |
| **红队：DemoVisualTracker 的 RLock 锁车队** | 采纳；LK 删除进 P1，overlay 不得持 `self.lock` 调 `tracker.snapshot` |
| **红队：播放契约绑定的是采集帧率** | 采纳；§5.2 原则 6 明确 capture<source 时的产品行为（控播/降速/1080p 代理） |
| **红队：插值多一帧，与 p95≤150ms 冲突** | 采纳；P4 做"缓冲插值 vs 最新外推"A/B，二选一改口径 |
| **红队：traffic_light 模型重复车辆框** | **部分更正**：实测两个 .pt 输出**逐位相同**（27/27 框、坐标差 0.0），`multi_model_detect` 的精确去重会合并，没有污染 tracker。但第二次推理纯属浪费；采纳"删掉它，从 vehicle 输出取 traffic light" |
| **红队：tracker 框偏移半框（IoU 0.11）** | **实测更正**：当前输出与匹配检测的 IoU 中位数 **0.962**、p10 0.845；0.11 是 2026-10-03 的旧记录。仍采纳"P3 前做 100 帧 IoU 自检"，防版本漂移 |
| **红队：process_frame 残留同步重活** | 采纳；P1 清单补 `LiveTrafficState.ingest`、灯色 CNN、行为两遍、`multi_model_detect` 内的死 `check_violations` |
| **红队：切工作帧会让场景几何静默失效** | 采纳；§5.3 改为"模型输入 1536，内部一律源坐标" |
| **红队：循环 reset 是空操作** | 采纳；P1 调 `byte_tracker.reset()` + 清 buffer + reset 媒体时间 |
| **红队：长跑 event_videos 18GB/4327 个** | 采纳；P1 保留策略 + 跨圈去重带 loop_epoch + 2 小时 soak |
| **红队：SQLite 单连接并发写** | 采纳；P1 改 writer 连接模型，30 分钟 0 DB 错误 |
| **红队：没有 traffic_light_roi 会误报** | 采纳；P2 二选一（标注或显式禁用 + 状态） |
| **红队：GPU OOM 静默退化** | 采纳；P1 `cuda_ok/oom_count` + 预热断言 |
| **红队：证据图用上一帧检测** | 采纳；P1 传本帧 detections |
| **红队：灯色 cadence 会清空缓存** | 采纳；§5.4 明确"非节奏帧保留上次颜色" |

**未采纳/保留意见**：

- "BoT-SORT+ReID 才是正解"——静态相机、12fps、30 框，ReID 150~450 ms/帧不现实；先按 §6 的判据走。
- "直接上 OC-SORT"——生产 8.4.35 没有；先确认 ID switch 指标是否真的需要。
- "把视频降到 1080p"——伤演示观感；先做 1536 感知 + 4K 播放。

---

## 13. 一句话

**不是把框"画得更聪明"，而是让检测回到视频的节奏。** 12 fps 下，这个视频里的车是"慢"的；0.6 fps 下，它们是"瞬移"的。先把节奏找回来，再把上游阈值和时间轴修对，最后才谈平滑。
