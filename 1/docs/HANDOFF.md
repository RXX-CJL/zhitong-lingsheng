# 智瞳灵声 · 当前工程状态与历史记录（2026-11-27）

> **唯一有效的交接文件。** 新对话请先读 `docs/START_HERE.md`，再读本文件；不要把下方旧日期记录当作当前状态。
> 最近更新：2026-11-28（跟踪 P1 闸门已实测通过；设计与评审见 `docs/tasks/TRACKING_SMOOTHNESS_DESIGN_2026-11-28.md`）。产品方向以 `docs/DIRECTION.md` 为准。

## 2026-11-28 晚：跟踪 P1（已实测，未提交）

**结果**：4K `traffic.mp4`、轻演示模式（`DEMO_MODE=1`），连续 5 分钟采样：
`detect_fps p50 11.7 / p95 11.9`（min 11.5）、`model p50 31 ms`、`stage total p50 72.7 / p95 83.4`、`capture 11.8`、`lock 0~2 ms`。此前历史最好 4.85~7.04 fps。

**五个根因（都已修）**：
1. `init_yolo_model` 的 `.to('cuda')` 不够，ultralytics predictor 按 `args.device` 选设备——实际在 CPU 推理（130 ms）。`image_recognizer.detect_with_yolo` 现在每次显式传 `device='cuda:0'`，并 `verbose=False`。
2. 采集线程做 4K→960 resize + 环形缓存会抢 GIL，把 YOLO 从 33 ms 拖到 125 ms；小图/帧缓存移到检测 worker。
3. 视频源按 `elapsed>=1/FRAME_RATE` 派发会吞掉约 1/3 帧（7.9 fps）；改为视频源每帧派发（忙则丢帧）。
4. **每帧新建线程是"跑几分钟后掉到 4~5 fps"的真根因**：同一模型/同一帧，持久线程 40~50 ms，新线程 117~142 ms（CUDA/cuBLAS 线程初始化）。`_process_frame_async` 改为**单槽队列 + 持久 detect-worker** 后稳定 11.7 fps。
5. 轻演示关闭环形缓存/事件引擎/证据链/事件生命周期：不是稳定性的必要条件，但能显著降低 CPU/GIL 负载；完整模式在 P2 用 960 小图 + 有界队列恢复。

**行为变化**：轻演示只保留检测/跟踪 + 规则/行为告警（红框、右栏最近违规）；**事件引擎、事件视频、证据落库、车牌 OCR、云端复核、环形缓存都关闭**。`DEMO_MODE=0` 恢复完整链路（4K 下仍可能 25 秒后掉帧，P2 待做）。

**未做**：P2（1536 工作帧、分析线程、事件/证据恢复）、P3（上游 `VEHICLE_CONF_THRESHOLD=0.4`、tracker `.35/.40`、影子轨迹）、P4（overlay v2/seq/loop master/rVFC）、P5（评测脚本）；前端画面尚需目视验收；未提交 git。


## 实时识别框异常：已定位并修复（2026-11-28）

### 用户反馈

**“有车不框，框不住车，滞后严重，常常出现大框框空气”**。

### 根因（四处叠加，均有运行证据）

1. **展示光流只在检测完成时推进。** 上一版为了修复帧序倒退，删掉了采集线程里的 `DemoVisualTracker.update`，只剩检测 worker 每 2~3 秒调用一次。LK 要跨 2~3 秒算位移，8~15 条轨迹基本全部丢失，速度恒为 0、`state=lost`，展示框既跟不上也留不住。
2. **浏览器原生播放与后端媒体时间越差越远。** 采集循环把 `sleep(1/src_fps)` 叠加在每帧处理耗时之上，4K 下实际只有 5~9fps，媒体时间只跑墙钟的 0.5~0.8 倍；浏览器按 1x 播放，实测偏移达到 **20.6 秒**。Canvas 又用 `visual_media_time` 插值（≈0），框就停在旧位置，形成“框空气”。
3. **显示线程在 4K 原图上画框。** 实测 `draw 143.9ms + resize 76.8ms`，5Hz 就吃满一个核，检测被 GIL 拖到 **0.32~0.85 FPS**，进一步放大前两条问题。
4. **标准预测框只夹位移、不夹最终坐标。** 曾出现 bbox 左边界 **−56.8px** 的越界结果。

### 已改代码（未提交）

- `api/demo_visual_tracker.py`
  - 恢复**采集线程逐帧**推进光流；检测结果改由 `ingest_detections()` 排队，worker 不再推进参考帧，帧序不会倒退。
  - 下一次 `update` 消费排队检测：用检测时刻的历史框算偏差，**只修正当前框**，不会把框拉回 1~3 秒前的位置。
  - 每条轨迹保留 4 秒历史样本；新轨迹按检测间速度外推到当前帧；速度来自逐帧 LK；框统一夹回画面内。
  - 光流分辨率降到 960（`DEMO_FLOW_WIDTH` 可调），先缩彩色再转灰度。
  - 最长保留时间由 `DEMO_TRACK_MAX_AGE_S` 控制，默认 3.2 秒（检测慢时不再每 1.8 秒清空一次）。
- `api/realtime_detector.py`
  - 采集循环每帧调用 `update`，worker 只调用 `ingest_detections`。
  - 采集节拍改为“帧间隔 − 本帧实际耗时”；落后时按**目标帧号**精确 `grab()` 跳帧，把媒体时间拉回墙钟。
  - 显示先缩到 800 宽再画框（坐标同步缩放），`draw_ms` 143.9→2.3。
  - `_predict_boxes` 外推后的最终坐标夹在画面内，完全出画的框不返回。
  - `/status` 新增 `capture_stats`（read/flow/dispatch/sleep/total/fps）；`/demo/overlay` 新增 `max_age_ms`。
- `web-admin/src/views/LiveMonitor.vue`、`api/templates/smooth_demo.html`
  - 按 `max_age_ms` 过期。
  - 原生播放与后端 `visual_media_time` 偏差 >1.2 秒时直接对齐一次；小偏差用 0.85~1.15x `playbackRate` 缓慢拉回。

### 验证（2026-11-28，8002 端口实测）

- 4K `traffic.mp4`：12 秒采样 **media/wall = 1.05**；采集 6.7~11.8fps（按负载跳帧）；检测 **2.75~4.9 FPS**，单帧 273~1058ms（随整机负载波动）。
- 显示线程：`display_fps 11.82`，`draw 2.3ms / resize 21.0ms / encode 1.2ms`（改前 draw 143.9ms + resize 76.8ms，5.27 FPS）。
- 浏览器 `/api/realtime/demo`：video 4096×2160，**drift −0.15s**，canvas 非透明像素 12189，16 个目标；等价帧+框目视图 `_tmp/verify_boxes.jpg` 显示框落在车上。
- `api/tests` 全量 **251 passed**（含新增 2 个跟踪器测试）；管理端 `npm run build` 通过。
- **8001 已重启并短验**：2026-11-28 通过 `restart-backend.bat --lan` 重启，`/status` 已带 `capture_stats`；10 秒短验 media/wall **1.09**、检测最高 **5.03 FPS**，验证后检测已停止。
- 同帧（4K 第 330 帧）离线对比：`imgsz=640` 检出 2 辆、960 检出 7 辆、1280 检出 10 辆；单次推理 6.1 / 10.2 / 15.9ms。已按负责人决定调到 1280 并重启：`/status` 确认 `yolo_imgsz=1280`，短测 20 个目标（640 时约 11~13），检测 2.2~2.6 FPS。

### 启动脚本修复（2026-11-28 晚）

- 症状：双击 `start-all.bat` 报 `'s' 不是内部或外部命令`、`'~dp0' 不是内部或外部命令` 等碎片错误，8001/5173/5174 全部没起；`restart-backend.bat` 报 `timeout: invalid time interval '/t'`。
- 根因：两个 `.bat` 是 **LF 行尾**，cmd.exe 解析括号块/长行时把内容拆碎；`start-all.bat` 还被写入了 UTF-8 中文注释（脚本头明确要求 ASCII-only）；`timeout /t` 在 PATH 含 Git `usr\bin` 时会解析成 GNU timeout。
- 修法：两个脚本转 **CRLF**、注释改英文；`timeout /t` 全部换成 `ping -n`；`start-all.bat` 增加最多 90 秒的 `/health` 等待再打开浏览器；仓库根新增 `.gitattributes` 强制 `*.bat text eol=crlf`。
- 验证：`start-all.bat` 复跑，8001/5173/5174 全部监听，`/health` 返回 `healthy`，`yolo_imgsz=1280`；官网与 Web Admin 均返回 200。

### 仍未解决 / 边界

- `imgsz` 已按负责人决定调到 **1280**（`start-all.bat` / `restart-backend.bat` 的 `TUNE_IMGSZ`）。若换回 1080p/1200 宽源，640~960 更合适；4K 源不要退回 640。
- 本机 `CarlaUE4-Win64-Shipping` 常驻，实测占用约 **410% CPU**；做检测演示时应关闭。另有 DSH/WorkBuddy 等进程占用。
- 高负载下检测仍会掉到 0.5~1 FPS（事件引擎 + 4K 解码 + 光流 + 浏览器二次解码叠加）；2~5 FPS 是当前机器的现实区间。
- 未提交 git。工作区保护照旧：禁止 reset/checkout/clean/stash/批量覆盖。

### 相关入口

- 工作规则：`AGENTS.md` → `docs/START_HERE.md` → 本文件。
- 运行检测与 worker：`api/realtime_detector.py`（采集循环、`_process_frame_async`、`get_demo_overlay_snapshot`、`_predict_boxes`、`_render_display_jpeg`）。
- 展示光流：`api/demo_visual_tracker.py`。
- Canvas 主工作台：`web-admin/src/views/LiveMonitor.vue`；独立演示页：`api/templates/smooth_demo.html`。
- overlay/raw/source API：`api/routers/realtime.py`。
- 本轮方案记录：`docs/tasks/SMOOTH_BOX_DEMO_DESIGN_2026-11-28.md`、`docs/tasks/SMOOTH_BOX_DEMO_PLAN_2026-11-28.md`。

## 当前状态补充（2026-11-28：低负载识别框演示）

- 新增独立演示页 `GET /api/realtime/demo`：展示原帧 MJPEG 和浏览器 Canvas 识别框；原帧与 overlay 数据分别来自 `/api/realtime/demo/raw`、`/api/realtime/demo/overlay`。现有 `/stream` 保留，服务端标注渲染改为有客户端请求时才启动。
- 管理端 `/live` 继续作为主工作台：视频使用共享原帧流和浏览器 Canvas；保留数据源选择、启停、事件/交通面板。二维码和“手机识别窗口”入口共同指向 `/api/realtime/demo?entry=qr`；旧 `/demo` 大屏入口重定向到该识别页。
- 修复 CARLA 状态卡片的响应解包：现在管理端能从状态接口显示未连接/已连接，连接和生成车流操作不再因误读响应而给出假状态。浏览器实测管理端连接成功，随后断开并清理本次 CARLA 会话。
- 实线框是最新 YOLO 跟踪观测，虚线框是展示专用 LK 光流跟随；最多保留 1.8 秒，过期隐藏。光流框不进入违规、事件或交通统计。未调 YOLO 参数、事件规则或业务跟踪阈值。
- CARLA 排查确认当时 Town10HD_Opt 有 41 辆车，但全都低于 0.5m/s，车辆静止是场景车流状态，不是识别框刷新问题。经 CARLA Traffic Manager 生成 12 辆车后，多辆速度升至约 5–10m/s；随机生成位置大多不在当前相机视野内，因此不把它记为已通过的动态框目视验收。
- 4K 道路视频 Pexels 3405803 的浏览器目视检查通过：管理端可看到移动车辆与识别框，手机宽度 390px 的新窗口也能显示视频和对齐的框；管理端二维码加载为 370×370，URL 指向新窗口。该次手机窄屏采样约 5.7 原帧 FPS、2.3 YOLO FPS；另一管理端采样约 4.1 原帧 FPS、1.9 YOLO FPS。4K 在当前机器上仍偏重，帧率会随负载变化。
- 前端叠层按图片实际 `object-fit: contain` 内容区定位；浏览器取样确认管理端 Canvas 有非透明框像素、画布和图像纵向留白对齐，无页面错误。
- 验证：`api/tests/test_demo_visual_tracker.py` 为 **2 passed**；Python `py_compile`、生产 `npm run build` 和 `git diff --check` 通过。构建保留既有 Sass/Rollup 注释和大 chunk 警告。
- 原速文件播放（2026-11-28 后续）：管理端和二维码识别页在本地文件源下改用原生 `<video>` 播放 `/api/realtime/demo/source`，摄像头/CARLA/网络流仍走 MJPEG。检测快照携带检测帧与当前视觉帧的媒体时间；打开播放器时对齐到当前媒体位置，浏览器按媒体时间外推显示框。当前用户视频 `F:\阿里云盘\下载\traffic.mp4` 的 Chromium 实测：4096×2160；3 秒墙钟内管理端 `currentTime` 从 12.712 到 15.723 秒，手机页从 26.130 到 29.149 秒；两端 Canvas 均有非透明识别框像素，页面无 JS 错误。此证明视频播放原速；YOLO 框刷新仍受后端检测 FPS 限制，跟踪外推只改善框连续性。
- 识别框问题排查的最新采样、根因边界、未验证代码改动与接手步骤见本文件顶部“紧急交接：实时识别框严重异常”。早先一次采样曾见 **0.83 FPS** 和约 **−1005 px/s**，但后续运行态已变，不能当作当前指标。
- 方案与实现记录：`docs/tasks/SMOOTH_BOX_DEMO_DESIGN_2026-11-28.md`、`docs/tasks/SMOOTH_BOX_DEMO_PLAN_2026-11-28.md`。

### 主线与已落地能力

- 产品主线：使用路口已有摄像头采集交通流量、排队与延误数据，形成信号配时优化建议，并用 CARLA 做可复现 A/B 验证；违规识别与事件证据链保留为辅助能力。
- 管理端已收敛为五个工作空间；`/live` 已接入 CARLA 数据源选择器，并复用既有 session coordinator、YOLO、VehicleTracker，不另建推理器或 tick 循环。
- `api/traffic/live_state.py` 与 `GET /api/realtime/traffic/state` 已把现有跟踪结果接入 FlowCounter / QueueEstimator；60 秒流量窗口、队列和停车时间样本可显示，缺少停止线/车道/标定时明确返回不可计算或降级原因。
- **WorldState v1 已接入现有实时链路**：`api/traffic/world_state.py` 将同帧 TrackObservation 包装为单摄像头空间状态；明确 camera/source-local ID、时间基准、像素/局部地面坐标和质量边界。未标定不输出米制位置；未知航向、协方差、统一路口坐标和信号相位不伪造。
- 管理端 `/live` 已新增实时空间态势面板，与实时视频在中央区域左右并列，便于同屏观察与录制；2 秒轮询同一交通状态 API。CARLA 时间标记为 simulation，普通视频源按媒体时间/服务端到达时间区分。当前是单摄像头局部坐标，不是跨摄像头数字孪生，也不是 Twin2D 历史回放。
- 2026-11-27 当时检查时本机 8001 与 5173 端口均未监听；代码级验收完成，尚未启动 CARLA 实时源做端到端动态验证。此状态已由上方 2026-11-28 补充记录更新。

### 2026-11-27 CARLA / WorldState 实测

- 本机 CARLA 0.9.16 / Town10HD_Opt 已真实运行：CARLA Camera Sensor 图像 → 项目 YOLO → VehicleTracker；CARLA actor ground truth 独立保存，只用于评测。
- 七组场景已完成投影、接地点偏移评估；该阶段 `api/tests` 全量 **240 passed，58 warnings**。后续扫描器与补充测试完成后，最新全量验证为 **244 passed，58 warnings**（见下方近期验证证据）。新增 projected 3D bbox IoU、contact offset、camera pose comparison 评估与测试脚本。
- 相机位姿对照中，同一安装点只改变 yaw（179.54° → 202.3°），最远卡车召回由 3% 升至 100%，车辆 F1 达 99.8%；斜侧位姿车辆 F1 为 96.5%，但接地点候选中位误差优于正对 yaw202。单场景结果，不代表跨路口泛化。
- 50% scaled YOLO-class ray-offset 候选在七组场景中将 actor-origin 中位误差降至 0.106–0.613m；P90 最高约 0.941m，参数随相机和类别变化。**尚未修改生产 SpeedCalibrator，不能将 0.5 设为默认。**
- 新增第二种误差参考：CARLA 3D bbox 最低面四角的 XY 均值，转换为 camera-local 后作为 footprint center。七组共 1,681 个样本，raw 中位误差 1.535m / P90 1.778m；50% scaled 候选中位误差 0.474m / P90 0.737m。该参考是 GT oracle，只用于离线评测；细节见 `docs/CARLA_CONTACT_OFFSET_EXPERIMENT_2026-11-27.md`。
- 新增 BEV footprint polygon IoU 初始基线：七组 1,681 个样本，CARLA heading oracle 下 raw center + YOLO 尺寸中位 IoU 0.423，50% scaled offset 提升至 0.689；使用 CARLA bbox 实际尺寸 oracle 时为 0.752。后续已完成无 oracle heading 的 VehicleTracker 轨迹评测，见下一条和专项报告。
- **P0 已完成：VehicleTracker 轨迹 heading + 无 oracle heading 的 BEV 评测。** 朝向估计输入来自所有 perception 帧的 tracked_vehicles，按 track_id 聚合 tracker bbox 底边中点反投影；轨迹构建不依赖 CARLA GT 匹配，估计器不读取 actor yaw/velocity。七组共 1,681 个 GT 匹配评测样本，移动样本（GT 速度 ≥0.8 m/s）覆盖 287/329 = 87.2%；角度误差中位数 0.774° / P90 2.341°。同一批移动样本上，50% offset + YOLO 尺寸的估计 heading BEV IoU 中位数 0.6733，CARLA yaw oracle 为 0.6740。细节见 `docs/CARLA_TRACKER_HEADING_EXPERIMENT_2026-11-27.md`。
- CARLA benchmark 支持 scene config 中的真实 Camera Sensor 位姿；管理端 `/live` 仍未提供机位参数编辑/扫描入口。
- **P1 已完成：Camera Pose Grid Sweep。** 新增 `scripts/run_carla_camera_pose_sweep.py`，支持全因子网格和自定义候选，自动调用真实 CARLA Camera Sensor + YOLO + VehicleTracker，运行三套派生评测并输出 JSON/CSV/Markdown/Pareto。16 点网格（seed 20261127）+ 7 点候选复测（seed 20261128），23/23 run 成功；随后补充 6 个低位候选筛查（seed 20261130、240 帧/机位），6/6 成功。补充组中六个候选 Vehicle/Far recall 均为 100%，但接地点误差为 0.232–0.552m、BEV IoU 为 0.647–0.676，进一步说明检测、定位和俯视投影存在取舍。扫描器现支持断点续跑前的基础场景/机位配置 SHA256 校验，并在每个机位完成后增量写入 JSON/CSV/Markdown 指标快照。详见 `docs/CARLA_CAMERA_POSE_GRID_SWEEP_2026-11-27.md`。
- 本轮 CARLA Server 已关闭；不需要时不要常驻占用显存。
- CARLA 交通灯灯壳贴图曾做过 mip 修改；当前资产 SHA256 与原始备份和 grey_allmips 备份均不同。详见 `docs/CARLA_ASSET_MODIFICATIONS.md`，禁止直接覆盖或盲目恢复。

### 近期验证证据

- CARLA / WorldState：本轮最终全量 `api/tests` **247 passed，58 warnings**；WorldState + LiveTrafficState 专项 **6 passed，1 warning**；涉及文件 `py_compile` 通过。
- 管理端：`npm run build` 最新通过（Vite 5.4.21，524 modules transformed，6.43s）。保留既有 VueUse/Rollup 注释、Sass legacy API 与大 chunk 警告；不是构建失败。- Graphify 本轮更新：7487 nodes、13678 edges、392 communities；工程地图归并为 14 modules，索引是结构导航，不是功能验收。`docs/AI_ENGINEERING_INDEX.md` 已同步更新。
- 以上是各自记录时点的验证证据；修改相关代码后仍需重新运行受影响测试。

### 研究归档位置

- 研究总目录：`F:/AI/项目路线规划/`
- 实验记录：`智瞳灵声_CARLA_WorldState实测记录_2026-11-27.md`、`智瞳灵声_CARLA接地点偏移修正实验_2026-11-27.md`、`智瞳灵声_CARLA摄像头位姿对照实验_2026-11-27.md`、`智瞳灵声_开源技术落地评估_2026-11-27.md`
- 新增朝向估计专项：`docs/CARLA_TRACKER_HEADING_EXPERIMENT_2026-11-27.md`；F 盘同步报告与脚本/测试/七组新评测结果。
- 新增机位网格扫描专项：`docs/CARLA_CAMERA_POSE_GRID_SWEEP_2026-11-27.md`；F 盘同步两轮扫描配置、日志、报告、CSV/JSON、23 个 CARLA run 与 SHA256 清单。
- 完整实验副本、脚本、测试和场景配置：`F:/AI/项目路线规划/实验成果/`；SHA256 清单：`MANIFEST_2026-11-27.txt`
- 开源仓库：`F:/AI/项目路线规划/third_party/JunctionPerception`、`BEVHeight_Plus`；仅隔离研究，未安装其旧依赖或合并进生产代码。

### 工作区保护

- 仓库根目录 `E:/output`，项目目录 `E:/output/1`；当前分支 `main`，基线 HEAD `a39562d`。本轮开始前观察到 103 个变更路径（34 个 tracked modifications、69 个 untracked）；当前仍有大量未提交修改。
- 这些修改不全属于本轮。**禁止 reset、checkout、clean、stash、批量覆盖或擅自 commit。** 修改文件前先读取目标；归档只处理明确已被新入口替代的交接文件和明确的临时产物。
- 本轮已将 7 份过期交接文件（2026-11-07 至 11-10 CARLA 灯壳、2026-11-26 统一整合、2026-11-27 管理端工作空间、2026-11-27 WorldState 冲刺）及 `_tmp_stage2_pytest` 临时测试目录发送到 Windows 回收站；F 盘重复的 WorldState 冲刺交接也已发送到回收站。唯一当前交接保留在本文件；CARLA 资产实验事实已合并到 `docs/CARLA_ASSET_MODIFICATIONS.md`，研究原始数据与实验副本未清理。

### 下一项实施任务（从这里直接开始）

1. **P2：扩展 CARLA 动态交通场景**：多辆同时运动、弯道/转向、横穿、遮挡后重识别和多车道方向；对当前前 2–3 个机位候选做更多随机种子复测，并补 IDF1/HOTA 等序列级身份指标。
2. **P2 并行：完善 WorldState v1 的真实运行验证**：用 CARLA 实时相机源启动现有后端，确认 `/api/realtime/traffic/state` 的 world_state 连续更新、标定米制坐标有效且管理端点位随视频运动；再调整 /live 的演示布局，录制同步视频与态势的 GIF。
3. P3：真实路口视频人工标注少量接地点/车道/运动方向真值，校验 CARLA 中发现的系统偏差；未验证前不将机位写入生产默认。
4. P4：推进多摄像头同步、global ID 和 CARLA 固定配时 vs 优化配时 A/B。
**当前原则：每一轮优先交付可运行代码和实测结果；调查只解决实施中遇到的具体问题。**

---

## 历史过程记录（供追溯，不作为当前状态）
> 旧日期交接文件已统一清理；唯一当前状态以本文件顶部为准。
> 本文件保留历史过程记录，顶部“当前状态”是唯一有效快照。

---

## 一句话现状

检测主链路、管理端、车牌识别、事件落库都跑得通；**方向已定**（红绿灯配时优化 + CARLA 验证，
见 `docs/DIRECTION.md`，三条被否掉的路不要再回头）；中期审查材料还没做；
测试套件大部分红，但红的原因不是产品坏了（见第六节）。

---

## 零、2026-11-26：CARLA 第二阶段（感知 → 流量 → Webster 建议）

> 本节比下面的 11-18 快照新，状态以本节为准。

**新增**：

| 文件 | 作用 |
|---|---|
| `api/traffic/benchmark_planner.py` | 只读 run.json + perception.jsonl；TrackObservation → FlowCounter → Webster；ground_truth 永不读取 |
| `scripts/plan_carla_signals.py` | 输出 `signal_plan.json`；无几何时 `geometry_required` + 可编辑模板 |
| `api/tests/test_benchmark_planner.py` | 25 个离线测试，无 CARLA/YOLO |
| `docs/CARLA_SIGNAL_PLANNING.md` | 数据边界、几何 schema、输出字段、状态语义 |

**已验证**：

- `api/tests/test_benchmark_planner.py`：25 passed。
- traffic + benchmark 相关套件：131 passed。
- `api/tests` 全量：198 passed。
- `py_compile`、`git diff --check` 通过。
- 关键拒绝路径：无几何/无计数线 → `geometry_required`；无有效车道 →
  `uncomputable`；缺饱和流率 → `uncomputable`；短窗口 → `trial/degraded`；
  图像空间无标定 → 可计数但 `degraded`。

**未验证 / 未做**：

- 本机 CARLA Server 不在线，本轮**没有新的真实 perception.jsonl**；
  测试全部是 Fake run 数据。
- 未控制 CARLA 信号灯，未做多相位互斥/切换，未做固定配时 A/B 仿真。
- Webster 单元/离线测试通过 ≠ 交通优化实验通过。

**下一步**：CARLA 在线跑第一阶段 benchmark → 填显式几何/相位/饱和流率 →
生成并人工审查 `signal_plan.json` → 再单独授权做 CARLA 信号控制与 A/B。

---

## 一、这一轮（11-17 ~ 11-18）改了什么

全部已重启生效，未提交 git。

| # | 文件 | 改了什么 | 为什么 |
|---|---|---|---|
| 1 | `api/routers/mobile_demo.py` | **新增**扫码演示页 `/m`、大屏页 `/demo`、二维码、拍照上传 | 期中演示用 |
| 2 | `api/realtime_detector.py` | 新增 `class_filter_mode`（traffic/all）+ `set_class_filter_mode()` | 演示时能切"全量识别" |
| 3 | `api/routers/realtime.py` | 新增 `GET/POST /api/realtime/class-mode` | 同上 |
| 4 | `api/realtime_detector.py` | 默认禁停区 `画面下半部分` → `[]` | **修违停误报**：等红灯的车全被判违停 |
| 5 | `api/schemas.py` | `track_id: int` → `Optional[int]` | **修分页 500**：库里 null 记录让整个请求崩 |
| 6 | `api/circular_frame_buffer.py` | ffmpeg 定位改为逐个试跑 `-version` | **修事件视频**：PATH 上的 shim 指向已删除路径 |
| 7 | `api/circular_frame_buffer.py` | 兼容裸 ndarray 帧输入 | **修 sidecar 崩溃**：`meta or {}` 对数组做布尔判断 |
| 8 | `start-all.bat` / `restart-backend.bat` | 加 `--lan` 参数 | 默认只绑 127.0.0.1，手机连不上 |
| 9 | `docs/ARCHITECTURE.md`、`docs/MOBILE_DEMO.md` | 新增 | 接手文档 |
| 10 | `docs/DIRECTION.md` | **新增** | 项目方向定稿：红绿灯配时优化 + CARLA 验证 |

依赖变更：
- 装了 `hyperlpr3`（车牌识别，之前缺这个包导致车牌永远为空）
- 装了 `qrcode`（二维码生成）
- PyTorch 从 `2.13.0+cpu` 换成 `2.13.0+cu130`（GPU 终于用上了）
- 装了 `ffmpeg 9.0.2`（winget）

---

## 二、性能现状（实测）

| 配置 | 单帧识别 | 实时帧率 |
|---|---|---|
| CPU / 1280 | 828 ms | 1.08 FPS |
| CPU / 640 | — | 2.91 FPS |
| GPU / 960（现行） | 174 ms | 4.6 FPS |
| GPU / 960 + 缓存优化后（无客户端） | — | **4.85 FPS** |
| GPU / 960 + 缓存优化后（2 个 MJPEG 客户端） | — | **3.6 FPS** |

`start-all.bat` 里的调优参数：`YOLO_IMGSZ=960`、`FRAME_RATE=6`、
模型序列 `vehicle,traffic_light,helmet,lane`（去掉 license_plate，
它的 .pt 不存在会静默回退 COCO 吐垃圾框）。

**2026-11-18 的优化**：`/api/realtime/stream` 原先对每个客户端、每一轮都
重画一次框再各自编码，画框还持 `self.lock` 和检测线程抢锁。
实测端到端 2.43 FPS，而四个模型本身只要 67 ms —— 瓶颈根本不在模型。
改成 `get_annotated_jpeg()` 按 `frame_count` 缓存同一帧的 JPEG 后，
无客户端 4.85 FPS，两个客户端 3.6 FPS。

仍可优化的点：画框目前仍在锁内；`asyncio.sleep(0.05)` 对 4 FPS 的源是空转。
再往下压需要把渲染和检测彻底解耦（生产者-消费者），收益递减。

---

## 三、方向已定（2026-11-18）

**主线：路口流量采集 → 信号配时优化建议 → CARLA 仿真验证。**

详细论证见 `docs/DIRECTION.md`。**三条被否掉的路不要再回头**：

- 执法/电子警察（政策壁垒）
- 市民举报端（伪需求）
- 校园共享单车治理（价值长在运营，学生项目做不了）

定位一句话：不做执法，做执法管不到的数据分析；不比谁算法新，比谁成本低——
用已有摄像头完成专用检测器的工作。

---

## 四、已知未修的问题

| 优先级 | 问题 | 现象 | 线索 |
|---|---|---|---|
| 中 | 事件 ID 撞车 | `UNIQUE constraint failed: traffic_events.event_id`，该条事件丢失 | `traffic_event_engine.py:386` 用 `uuid4().hex[:6]`，高频下有碰撞可能 |
| 中 | 数据库 InterfaceError | 偶发 `bad parameter or other API misuse` | 疑似多线程共用 session |
| 低 | FPS 显示 0.0 | 画面上 `FPS: 0.0`，但 `/status` 的 avg_fps 是 4.x | 瞬时值滑动窗口没攒够样本就除了 |
| 低 | 历史事件缺媒体 | 管理端打开旧事件看不到图/视频 | 早期代码没存，不是功能退化 |

---

## 五、演示相关（期中审查）

**现状**：能演示，但材料没做。

- 实时检测画面 ✅
- 类别切换（交通/全量）✅
- 车牌识别（近景才行，车牌小于约 30px 识别不出）✅
- 扫码演示页 ✅（HTTP 环境下是"只读看画面"模式）
- **PPT ❌ 完全没做**。现有 `presentation/make_ppt_v4.js` 是国赛路演版，
  内容与实际进度严重不符（详见对话记录：TensorRT 66FPS 那页零实现支撑）
- 云台硬件：已列采购清单，未下单

**手机接入摄像头**：技术上行不通。浏览器调 `getUserMedia` 必须 HTTPS，
局域网自签证书点"继续前往"也不算安全上下文。**不要再在这条路上花时间**，
除非有公网 HTTPS 域名。

替代方案：递一台提前装好 IP Webcam 的设备给评委操作，效果等价。

---

## 六、测试为什么是红的

```
1047 failed, 115 passed, 8714 subtests passed
```

拆开：
- **1030 个是子测试**：`test_event_media_contract` 遍历**历史事件**逐条断言
  "视频是 H.264"，历史数据是旧代码产生的，改代码不会让它们变好
- **17 个独立失败**：多数是测试自身问题（路径敏感、期待的接口不存在）

**不要用这个数字判断代码质量。** 验证功能用新数据。

---

## 七、下一个接手的人该先做什么

1. 读 `docs/ARCHITECTURE.md` 前三节（15 分钟）
2. 跑 `start-all.bat`，打开 `http://localhost:5173` 看能不能出画面
3. 看 `git status`——当前有大量未提交改动，先确认哪些要入库
4. 中期审查结束后，优先补 PPT 和提交代码

**代码修改原则**（这一轮总结出来的）：
- 任何"找不到依赖就降级"的路径，必须留日志或状态字段，否则就是埋雷
- 场景几何（停止线/禁停区/车道）没标注就不判，别用默认值兜底
- 改完先跑一遍真实视频，别看测试

---

## 八、2026-11-19：显示链路重构（最新）

### 改了什么

| 文件 | 改动 |
|---|---|
| `api/realtime_detector.py` | 新增**显示渲染线程**：帧号变化才画一次、编一次，发布成 JPEG；`/stream` 只读不画。画框移出 `self.lock` |
| `api/realtime_detector.py` | 发布前按 `DISPLAY_WIDTH`（默认 960）等比缩小 |
| `api/realtime_detector.py` | `_yolo_detect` 直接传 ndarray，去掉 JPEG→base64→解码往返（每帧省约 23ms） |
| `api/realtime_detector.py` | `/status` 新增 `display_fps` / `detect_fps` / `display_stats`（draw / resize / encode 分段耗时） |
| `api/routers/realtime.py` | MJPEG 生成器改为按 seq 发缓存字节，不再 `to_thread` 现画 |
| `web-admin/src/views/LiveMonitor.vue` | 视频图为独立合成层；中间面板去掉 `translateZ(36px)`；顶栏「视频接入」入口；视频右上角「手机」二维码 |
| `restart-backend.bat` | taskkill 失败不再静默（自动提权重试）；关掉旧 `cmd` 窗口；`timeout` 换 `ping` |
| 依赖 | 补装 `qrcode[pil]`（二维码之前一直 503） |

### 实测（1200×1100 路口视频，vehicle 模型）

| 指标 | 改前 | 改后 |
|---|---|---|
| 显示帧率 | 10 fps | **17-20 fps**（目标 25，未达到） |
| 单帧体积 | 280 KB | 185-196 KB（960 宽） |
| 带宽 | 5.6 MB/s | 3.1-3.5 MB/s |
| 推理帧率 | 4.8-5.6 | 5.4-7.9（imgsz 640 生效） |

单帧成本（空载实测）：draw 7.9ms + resize 1.0ms + encode 9.9ms = 18.8ms。
**线上同一段 resize 要 6.5-8.3ms**，说明瓶颈是渲染线程与推理线程抢 GIL，不是算法。

### 还没解决的

- 25fps 目标没达到。三个候选：显示降到 800 宽 / 上 canvas（服务端不画框，前端叠框）/ 提线程优先级
- 手机端 `/m` 与管理端看同一条流，手机顺、管理端卡，差别在页面渲染（perspective + transition-group），已去掉中间面板的 3D 抬升，待用户确认观感

### 行人识别：2026-11-19 已接通

三个断点，逐个修掉了：

1. **模型层丢了 person**：`image_recognizer.detect_with_yolo` 里 vehicle 模型
   硬裁成 `['car','motorcycle','truck','bus']`，person 在离开模型时就被丢掉。
   实测 40 段斑马线视频、每段 3 帧，person 检出数**全部为 0**，而画面里明明有人。
   → 改成放行 `person`。
2. **阈值把小目标滤光**：线上 `CONFIDENCE_THRESHOLD=0.5`，同一帧 13 个行人
   置信度最低 0.26，滤完只剩 1~3 个。→ vehicle 模型改用 0.25 推理，
   推理完再按类别把门槛加回去（person 留 0.25+，其余仍 0.5），车辆判定不变。
3. **行为引擎收不到数据**：`scene_config` 从来没有 `pedestrians` 字段，
   `pedestrian_crossing` 永远 `skipped: no_pedestrians`。
   → `process_frame` 里把逐帧 person 检测转成 `{center,bbox,confidence}`
   写进 `result['pedestrians']` 和 `scene_config['pedestrians']`。

配套改动：
- `vehicle_tracker` 支持自定义类别；行人用**独立 tracker 实例**（`classes={'person'}`），
  不混进 `VEHICLE_CLASSES`（否则行人会污染车辆列表、测速、流量统计）
- 顺手修了 `VehicleTracker.update` 丢掉 `frame_ts` 的 bug（测速会退回墙钟）
- `/status` 新增 `pedestrian_count`（当前帧检出数）和 `pedestrian_tracked_count`
- 管理端顶栏加「行人 N」

实测（video_001）：每帧检出 2~10 人，画面能看到行人框，`class_filter_stats.dropped=0`。
规则引擎单测：不减速车辆 + 冲突行人 → `is_violation=True, conf=0.83`。
**行人违规上报仍受「检测项开关」控制**，开关没开就不会进违规列表。

已知限制：ByteTrack 在 3~7fps 下匹配不稳（`new_track_thresh=0.6` 会丢掉 0.5~0.6 的行人），
所以 `pedestrians` 用的是**逐帧检测**而不是 tracker 输出；tracker 留给以后做行人流量统计。

### 行人配色与闯红灯（2026-11-19 同日）

- **配色**：行人框 绿=正常 / 红=闯红灯，**永不显示 ID**（人多时一人一个 ID 会糊成一片）。
  改之前行人不在 tracked_vehicles 里，走的是"尚未追踪"灰框分支。
- **规则** `_judge_pedestrian_red_light`：行人中心在 `crosswalk_zones` 内，
  且受控方向机动车灯为绿/黄 → 闯红灯。红框每帧都画，违规上报 5 秒节流一次。
- **两道门**（项目铁律：几何没标注就不判）：
  - `crosswalk_zones` 为空 → `disabled_no_crosswalk`
  - 灯态为空 → `disabled_no_light`
  两个状态都在 `/status.pedestrian_rule_status` 暴露，前端控制台直接显示原因。
- **开关**：`pedestrian_display`（运行时设置，持久化）。它**不是检测项**，
  不占额外模型；只控制画面画不画行人框。验证闭环：开 9 人 / 关 0 人 / 恢复 5 人。

要真正判闯红灯，必须先在管理端标注两样：**斑马线多边形**（标注面板已有"斑马线"类型）
和**受控方向红绿灯 ROI**（否则灯态恒为空）。没标注时规则禁用，这是设计而不是 bug。

### 视频接入（2026-11-20 修复）

症状：管理端「视频接入」二维码/链接指向 `http://{局域网IP}:8001/m`，手机打不开。
根因不是 IP 不同步，而是 **后端只绑定了 127.0.0.1**（`start-all`/`restart-backend`
默认如此），二维码照样生成，于是看起来像"功能坏了"。

修法：
- `/api/demo/url` 增加 `reachable`：用一次本机自连判断后端是否真在局域网上；
- 前端每次点击「视频接入」都重新取地址（换网络后 IP 会变，挂载时缓存会失效）；
- 不可达时按钮标灰、点击弹提示，二维码弹层里写红字原因，而不是给一个死链。

**注意**：`restart-backend.bat` 不带 `--lan` 就会回到 127.0.0.1。要做手机演示，
必须 `restart-backend.bat --lan`。

### 待办想法（来自 2026-11-20 讨论，未实施）

- SinD 的轨迹 CSV schema（`track_id, frame_id, timestamp_ms, x, y, vx, vy, yaw, ...`）
  可以套到俯视数字孪生 Twin2D 的导出/回放上；drone-dataset-tools 的
  `recordingMeta`（utm_x/utm_y + fps + 局部米制坐标）可以作为现有像素→米坐标系
  结构的优化参考。
- SinD 数据已在 `F:\AI\SinD\SinD-main\SinD-main`，4 个路口含车辆/行人轨迹、
  8 路灯时序、闯红灯真值，可用于信号配时的离线验证。

---

## 九、2026-11-21：交通状态主线第一轮（新增，未提交）

### 新增模块

`api/traffic/`（纯标准库 + 按需懒加载 cv2/numpy）：

| 文件 | 作用 |
|---|---|
| `contracts.py` | 数据契约：Validity / 标定 / 车道 / 计数线 / 观测 / 流量 / 排队 / 延误 / 配时 / 实验 |
| `geometry.py` | 点线多边形、有向穿越、单应投影、相似变换 |
| `flow_counter.py` | 有向计数线、去重、轨迹 ID 接力、分窗口 JSON/CSV |
| `queue.py` | 排队车辆数、队列长度、停车时间 |
| `webster.py` | Webster 单点配时（含最小/最大绿、周期约束、低需求抬周期） |
| `adapter.py` | 现有 tracker / scene_annotation → 新契约 |
| `sim/` | 确定性四岔路口仿真、固定/感应/修正控制器、感知误差注入、实验运行器、CLI |

新增测试：`api/tests/test_traffic_*.py`，实测 **108 passed**（第一轮 97 + 第二轮 11）。

### 实验

输出：`1/reports/traffic_sim/20261121-full-3seeds-v5/`
（5 场景 × 10 个有意义组合 × 3 种子，共 150 次运行）

关键结果：
- 稳定未饱和需求下，感应控制相对固定配时降低平均延误 **31%–37%**；
  Webster 降低 **24%–32%**；high 场景 Webster 反而 +6.3%。
- 严重感知（漏检 60% / 误检 10 次/分 / 延迟 10s）让感应控制延误
  在 balanced 上升 **25.1%**、high 上升 **13.7%**。
- 均值去偏修正不稳定：balanced −0.9%、high −8.1%、burst **+11.4%**。
- 下界修正看起来好（balanced −19.0%），但诊断显示 95% 的控制周期
  目标绿灯等于最小绿，实际退化成最小绿循环，不能宣称方法有效。

### 边界

- 全部是仿真；感知误差率是“已知校准参数”，不是从真实视频估计的。
- 未使用 SinD（负责人对许可/内容不确定）。
- 未修改 `realtime_detector.py` / `behavior_engine.py` 主流程，未接线。
- 未 commit、未 push、未清理工作区。
- 详细报告：`_reports/20261121-智瞳交通主线第一轮实现与实验.md`
- 设计文档：`docs/TRAFFIC_MAINLINE_DESIGN.md`

### 第二轮（同日）：延迟感知 + 共享/自适应周期

新增：
- `LatencyAwareEstimator`：去偏 + 最近窗口线性趋势 + 前向预测 + 区间。
- `SharedCycleController`：固定/自适应周期，按需求比例分绿灯。
- 新方法 `shared*`、`shared_adaptive*`；仿真补 `arrivals` / `dropped_count`。
- 测试 **108 passed**（第一轮 97 + 第二轮 11）。

结果（v8，6 场景 × 8 组合 × 3 种子）：
- 欠饱和：原始少计 → 短周期 → 延误更低；均值修正拉长周期 → 延误 +9%~+15%。
- 过饱和：方向反转；自适应均值修正延误 **56.25s**、通行 **4092.5 vph**、
  丢弃 **5.9%**，优于原始自适应 63.89s / 3972.5 / 7.1%，
  也优于固定配时 65.82s / 3960.0 / 7.7%。
- `shared_adaptive_mean` 与 `shared_adaptive_latency` 完全相同：周期边界样本太少，
  延迟估计退化为均值。
- 结论：感知修正的效果取决于饱和状态；“加置信度权重”不是方法，
  下一步是状态感知的周期决策 + 控制间隔级估计。
- 详细报告：`_reports/20261121-智瞳交通主线第二轮-延迟感知与自适应周期.md`
- 实验输出：`1/reports/traffic_sim/20261121-adaptive-3seeds-v8/`

### 下一步

1. P0：估计当前饱和状态，决定周期往长/短调；只在决策边界使用修正值。
2. P0：把延迟感知从“周期边界取一次”改为“每 1s 更新”，预测绿灯结束时的排队。
3. P1：用真实视频 + 人工标注估计漏检/误检/延迟；不要用仿真的 60% 当真实值。
4. P1：经负责人确认后，再给 `process_frame` 加只读流量 hook。
5. P2：最后再接 CARLA。

已向 Trae CN 队列提交只读独立审查请求
`trae-f88b7599-6ef9-4bba-a34d-0f5b41c4225f`（未消耗模型配额；Trae 主动打开会话后才会读取）。
WorkBuddy / Qoder 会消耗积分，未获负责人明确同意前不动。

---

## 十、2026-11-21：SinD 真实路口孪生接入

### 新增

| 文件 | 作用 |
|---|---|
| `api/sind_data.py` | 读 SinD 轨迹/信号/地图，构建时间窗、统计、规则建议 |
| `api/routers/sind_twin.py` | `GET /api/twin/sind/recordings`、`GET /api/twin/sind/tracks` |
| `api/tests/test_sind_twin.py` | 8 个测试（合成数据 + 路由） |
| `web-admin/src/views/SindTwin.vue` | 真实路口孪生页面 |
| `router/index.js` + `App.vue` | `/sind-twin` 路由与菜单入口 |

测试：`test_sind_twin.py` 8 + `test_traffic_*.py` 108 = **116 passed**。

### 页面

- 地址：`http://localhost:5173/sind-twin`
- 登录：`admin / admin123`
- 后端：`http://127.0.0.1:8001`
- 入口：左侧「运行工作台 → 真实路口孪生」

页面内容：SinD 记录选择、30/60/120s 时间窗、2/5/10fps 回放、路口地图、车辆（按速度着色）、信号相位组、右栏排队/均速/流量/规则建议/边界说明。

### 数据

- SinD 公开样本（长春/重庆/天津/西安），轨迹真值 10Hz + 8 路灯时序 + 地面地图。
- 公开仓库**没有视频文件**；完整视频需向清华 SOTIF 申请。
- 许可：非商业用途（LICENSE 明确 not permitted for commercial purposes）；需引用 arXiv:2209.02297 / arXiv:2607.16943。
- 页面一直显示“轨迹真值，不是 YOLO 检测结果”。

### 实测

- 长春记录：全程 1362 辆、60s 窗口 86 辆；信号 A 红 / B 黄。
- 播放 1.6s 后帧号走到 1.6s；下一窗切到 60–120s；无 console error。
- 详细报告：`_reports/20261121-SinD真实路口孪生接入.md`

### 边界

1. 当前是真实记录**回放**，不是实时视频流。
2. 信号灯只按同步变化聚类为相位组，未映射到具体进口。
3. 右栏建议是离线规则，不控制真实信号机。
4. 区域按 SinD 坐标轴（+x/-x/+y/-y），不是罗盘方向。
5. 未使用 YOLO 检测结果驱动该页面。

### 下一步

1. 把 `api/traffic` 的 `FlowCounter` / `QueueEstimator` / `Webster` 接进右栏。
2. 拿到 SinD 灯位图后，把相位组映射到具体进口。
3. 申请 SinD 完整视频，或在现有真实视频上跑 YOLO + tracker，驱动实时孪生。
4. 实时化：现有 `realtime_detector` → SSE/WebSocket → 前端增量帧；先做 5–10 FPS。

---

## 十一、2026-11-26：CARLA 感知评测纵向切片

### 目标

把 CARLA 演示从“用仿真器 actor 状态直接判违规”改成
**智瞳真实视觉检测 + CARLA 真值独立评测**，为下一阶段信号配时优化
建立可信的感知/流量数据基础。不重写 `api/traffic` 模块，不动
`realtime_detector.process_frame` 的 CARLA 分支。

### 新增

| 文件 | 作用 |
|---|---|
| `scripts/run_carla_benchmark.py` | 可复现实验入口：连 CARLA、加载地图/工坊场景、固定 seed、挂路侧相机、跑感知会话 |
| `api/carla_benchmark.py` | 数据契约、投影匹配、TP/FP/FN、seed/参数/场景哈希、分区落盘 |
| `api/tests/test_carla_benchmark.py` | 31 个离线测试（无 CARLA / 无 YOLO） |
| `docs/CARLA_PERCEPTION_BENCHMARK.md` | 字段、匹配规则、边界与下一阶段接线说明 |

### 对 `api/carla_source.py` 的最小扩展

- 记录摄像头 `image.frame` / `timestamp`，新增 `get_frame_with_meta()`、
  `get_world_frame()`、`wait_for_frame()`，用于同步模式 tick 对齐。
- 新增 `get_all_actors_state()`：评测覆盖世界全部车辆/行人，
  不只本实例 spawn 的 actor。
- 新增 `set_traffic_manager_seed()`、`apply_weather()`、
  `spawn_vehicle_from_config()`、`get_camera_geom()`、`get_server_info()`。
- `load_town()` 后重置 TrafficManager；`disconnect()` 清理帧元信息。

### 输出

`api/output/carla_experiments/<run>/` 下四份文件：
`run.json` / `perception.jsonl` / `ground_truth.jsonl` / `evaluation.json`。
感知与真值字段完全分离；没有相机几何或 tick 对齐时评测返回
`uncomputable`，不给假指标。

### 验证状态

- `api/tests/test_carla_benchmark.py`：**31 passed**。
- `api/tests/` 全量：**173 passed**。
- 无 CARLA 服务时 `--preflight`：10 秒超时后退出码 3，
  只写 `run.json`（`status=unavailable`），不生成感知/真值文件。
- 生产感知管线用空白 1280×720 图跑通一帧：0 检测、ByteTrack 初始化成功；
  这只证明接线，不证明检测效果。
- **仿真端到端未验证**：本机没有运行中的 CarlaUE4 / 2000 端口监听。

### 下一步

1. 启动 CARLA，跑 `scripts/run_carla_benchmark.py --scene-config ... --camera-from-scene`，
   核对 `evaluation.json` 的 `frames_matched` 与 TP/FP/FN。
2. 用评测结果估计漏检/误检/匹配率；不要拿仿真“已知误差率”当真实值。
3. 把 `perception.jsonl` 的 `TrackObservation` 流接进
   `FlowCounter` / `QueueEstimator`，再按进口聚合给 `Webster`。
4. 第二阶段再做同场景同 seed 的固定配时 vs 优化配时对照；
   Webster 单元测试通过不等于 CARLA 配时实验通过。

---

## 十二、2026-11-26：统一系统整合设计与新对话交接

本轮只做了源码调查和架构/交接文档整理，没有新增运行中心页面或控制代码。

- 完整设计：`docs/UNIFIED_SYSTEM_INTEGRATION_DESIGN.md`
- 当时的独立新对话交接文件已合并到本文件顶部的当前状态区；当前只维护这一份有效交接。
- 架构地图已补充第 13 节；本文件为历史实现与验证记录的持续交接。

### 已确认设计决定

1. 新增“路口智能运行中心”，实时视频与俯视数字孪生并排。
2. 先完成 CARLA 控制，再适配真实控制器；真实设备先只读。
3. 高峰、平峰、深夜人工模式 + 自动识别/自适应模式。
4. 四个真实路口摄像头视角由负责人现场选择。
5. 最高原则：先复用现有模块，禁止重复建设和功能孤岛。

### 本轮源码核实的重要发现

- 已有 CARLA 路由：`/api/realtime/carla/status`、`connect`、`spawn`、`next-scene`、`actors`。
- 已有页面：`LiveMonitor.vue`（实时监控）、`Twin2D.vue`（事件轨迹复核）、`SindTwin.vue`（SinD 真值回放）；语义不同，不能混用。
- 已有交通契约、FlowCounter、QueueEstimator、Webster 和 CARLA 离线规划器，但实时主链路尚未接通。
- CARLA 目前单相机；工坊 `last_session.json` 保存一个机位，`traffic_lights.group_actor_ids` 为空。
- CARLA 通用多相位控制器尚不存在；专用闯红灯演示中的单灯 set_state 不能作为通用控制。
- `get_traffic_lights()` 读取世界灯态；`get_actors_state()` 只读当前 CarlaSource 管理的 actor 池；`get_all_actors_state()` 才读取世界全部车辆/行人。
- CARLA 实时检测与 benchmark 必须协调 tick 所有权，不能同时争抢同一 world。

### 下一步

新对话先做“路口智能运行中心阶段 1：现有接口映射与缺口清单”，不再做泛泛全项目审查。先把每个 UI 区块映射到已有 API/组件，确认 CARLA 会话唯一所有者，再决定最小实施顺序。

### 工程地图同步

- Graphify：6,496 nodes、12,291 relationships、14 modules、349 source files represented。
- 已生成 `graphify-out/ENGINEERING_MAP.json` 与 `graphify-out/ENGINEERING_MAP.html`，并同步 `docs/AI_ENGINEERING_INDEX.md`。
- 本轮仅做文档/索引改动，未运行代码测试；`git diff --check` 最终通过。
