# 智瞳灵声 CityGuardian

**基于既有路口摄像头的交通运行感知与信号配时优化辅助系统**

使用路口已有摄像头采集车辆、行人、流量、排队与停车状态，形成可解释的信号配时优化建议，并用 CARLA 进行可复现的仿真对照。原有违规识别、事件证据链与云端二次复核作为辅助能力保留。
---

| 能力 | 状态 | 说明 |
|---|---|---|
| 实时目标检测与跟踪 | ✅ | YOLO + VehicleTracker，作为流量统计输入 |
| 实时交通状态 | ✅ | 单摄像头 60 秒流量窗口、队列与停车时间样本；受人工几何标注和标定约束 |
| Webster 配时建议 | ⚠️ | 已有离线规划器；需显式车道/相位/饱和流率，不能把建议当作控制指令 |
| CARLA 感知评测 | ✅ | Town10HD_Opt 已完成真实 Camera Sensor → YOLO → Tracker → 独立 GT 评测；仅单场景验证 |
| CARLA 相机位姿与接地点研究 | ✅ | 已有离线对照脚本和多组实测；参数尚未进入生产默认 |
| 信号配时 A/B 仿真 | ⏳ | 尚未完成通用多相位控制器和固定配时/优化配时对照 |
| 违规识别与事件证据 | ✅ | 保留为辅助能力，不作为项目主定位 |
| 车牌识别与云端复核 | ⚠️ | 有实现，依赖模型/服务配置和运行环境 |
| 管理端 | ✅ | Vue 3，五个工作空间；运行中心复用现有检测和交通状态接口 |
| 微信小程序 | ⚠️ | 有代码，未做端到端验收 |
| Twin2D / SinD | ⚠️ | 分别用于历史事件轨迹复核与数据集真值回放，不是实时 YOLO 孪生 |

---

## 快速开始

```bat
start-all.bat
```

- 管理端 http://localhost:5173
- API 文档 http://localhost:8001/docs
- 健康检查 http://localhost:8001/health

需要手机等局域网设备访问时：

```bat
start-all.bat --lan
```

**默认绑定 127.0.0.1 是刻意的**，加 `--lan` 才会监听局域网。

---

## 架构

```
视频源（文件 / USB 摄像头 / RTSP / CARLA）
    │
    ▼
检测器（YOLO 多模型 + 跟踪）
    │
    ├──► 行为判定引擎（规则）
    ├──► 车牌识别（后台限流）
    ├──► 云端裁决（异步）
    │
    ▼
事件状态机 ──► SQLite ──► 管理端 / 小程序
    │
    └──► 循环帧缓存 ──► 事件视频（mp4v → H.264）
```

推流走 MJPEG（`/api/realtime/stream`），管理端、演示大屏、手机页共用这一路。

---

## 目录

```
api/            后端（FastAPI）
web-admin/      管理端（Vue 3）
wechat-miniprogram/  小程序
zhitong/        旧版单机程序（历史遗留，新代码不要往这里加）
tests/          测试
docs/           技术文档
presentation/   答辩材料
```

---

## 文档

**新对话 / 新协作者唯一入口：** [docs/START_HERE.md](docs/START_HERE.md)。先从这里进入，再按需阅读当前交接。

**接手先读这三份：**

- [docs/DIRECTION.md](docs/DIRECTION.md) —— **最优先**：项目方向、被否掉的三条路、差异化在哪
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) —— 架构地图、数据流、配置、已知的坑
- [docs/HANDOFF.md](docs/HANDOFF.md) —— 当前状态、待办、上一个版本做了什么

细节文档：

- [docs/BEHAVIOR_RULES.md](docs/BEHAVIOR_RULES.md) —— 违规判定规则与阈值
- [docs/MOBILE_DEMO.md](docs/MOBILE_DEMO.md) —— 手机扫码演示的操作与排查
- [docs/EVENT_EXPLAINER_SCHEMA.md](docs/EVENT_EXPLAINER_SCHEMA.md) —— 事件解释器字段

---

## 环境要求

- Python 3.12（CARLA 只提供 cp312 轮子）
- Node.js（管理端构建）
- NVIDIA GPU + CUDA 版 PyTorch（CPU 也能跑，慢约 4 倍）
- ffmpeg（事件视频转 H.264，缺失时回退 mp4v）

---

## 团队

宁夏理工学院 · 电气信息工程学院
陈俊龙、母书祯、苗博文、余林峰、王泽轩
指导教师：赵智雯、汪永奇
