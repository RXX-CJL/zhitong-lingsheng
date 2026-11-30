# CARLA 统一会话协调器：阶段 2 实施记录

> 整理者：ChatGPT（基于本轮源码核对、实现与离线测试整理；不是用户本人撰写）。
> 日期：2026-11-26
> 范围：后端最小会话协调、项目内互斥和检测器 tick 所有权；不包含前端改造或 CARLA 实机联调。

## 1. 本阶段目标

把实时检测 API、CARLA 数据源和独立 benchmark 入口纳入同一套项目级资源所有权约束，避免多个代码入口各自创建 `CarlaSource`、同时连接同一 CARLA world 或争抢同步 tick。

本阶段不实现交通信号控制器、不暂停/恢复真实仿真、不启动 CARLA Server，也不把 CARLA actor 真值送入视觉感知主链路。

## 2. 新增核心模块

文件：`api/carla_session.py`

### 2.1 CarlaSessionCoordinator

进程内唯一协调器由 `get_carla_session_coordinator()` 返回，负责：

- 懒创建并唯一持有一个 `CarlaSource`。
- 管理连接状态、session_id、host/port、感知活动状态和 tick owner。
- 连接时取得 CARLA world 跨进程租约；断开时释放租约。
- 仅允许实时检测循环在同步模式下调用协调器 tick。
- 感知活动或 tick 所有权尚未释放时拒绝 disconnect。

当前状态：

DISCONNECTED
    -> CONNECTING
    -> CONNECTED
    -> PERCEPTION_RUNNING
    -> CONNECTED
    -> DISCONNECTING
       -> DISCONNECTED  (cleanup succeeded; lease released)
       -> ERROR         (cleanup failed; lease retained)

连接失败会释放刚取得的租约并回到 DISCONNECTED，同时保留 last_error。session_id 在成功连接时生成，disconnect 成功后清空。

若 disconnect 清理抛出异常，协调器进入 ERROR 并保留 source、session_id 和 world lease；connect/ensure_connected/start_perception/tick 均拒绝继续，必须先重试 disconnect。这样避免资源可能尚未清理时放行 benchmark。

### 2.2 CarlaWorldLease

- 使用系统临时目录中的 endpoint-hash 锁文件。
- Windows 使用 `msvcrt.locking`；POSIX 使用 `fcntl.flock`。
- API 会话和 benchmark runner 使用相同 host/port 锁键。
- 锁从成功 connect 持有到 disconnect/finally；进程异常退出时由操作系统释放文件锁，残留文件本身不会形成永久占用。
- `localhost`、`::1` 规范化为 `127.0.0.1`，避免常见 loopback 别名绕开同一把锁。

这是项目内协作锁，不是 CARLA Server 自带的全局锁。未接入该模块的外部 CARLA 客户端仍可能直接操作同一个 world；不同主机别名或网络文件系统也不在当前验证范围内。

## 3. 真实调用链

### 实时检测

```
POST /api/realtime/carla/connect
    -> CarlaSessionCoordinator.connect()
    -> acquire CarlaWorldLease
    -> coordinator-owned CarlaSource.connect()

POST /api/realtime/source {source_type: carla}
    -> RealtimeViolationDetector.set_source()
    -> coordinator.ensure_connected()
    -> reuse same CarlaSource
    -> attach one road-side camera
    -> load existing scene annotation / prepare traffic

POST /api/realtime/start
    -> coordinator.start_perception()
    -> claim realtime_detector tick owner (sync mode only)
    -> detection thread

detection loop
    -> get_frame_with_meta()
    -> reject already-processed CARLA frame IDs
    -> _process_frame_async()
    -> synchronous mode only: coordinator.tick("realtime_detector")

POST /api/realtime/stop
    -> stop perception loop
    -> loop wrapper exits
    -> coordinator.stop_perception()
    -> keep CARLA session and world lease connected

POST /api/realtime/carla/disconnect
    -> coordinator.disconnect()
    -> CarlaSource.disconnect()
    -> release world lease
```

### Benchmark

```
scripts/run_carla_benchmark.py
    -> acquire CarlaWorldLease(host, port, owner=carla-benchmark)
    -> create/connect its own CarlaSource
    -> run benchmark
    -> finally: source.disconnect()
    -> finally: lease.release()
```

benchmark 仍在独立进程中运行，不会复用 API 进程里的 Python 对象；双方通过相同 OS 文件锁互斥。锁冲突时 benchmark 返回退出码 4，不会继续加载地图、生成 actor 或 tick。

## 4. Tick 推进规则

- 异步 CARLA 模式由 CARLA Server/传感器回调推进；检测器不调用手动 `world.tick()`。
- 同步模式由实时检测循环作为唯一 tick owner。
- 无首帧时允许先 tick 一次以触发传感器帧。
- 有帧后读取 `get_frame_with_meta()` 的 frame ID，避免反复处理同一缓存帧；每次处理一个新帧后再推进下一 tick。
- `CarlaSessionCoordinator.tick()` 在异步模式拒绝手动 tick；非 `realtime_detector` 的进程内 tick owner 也会被拒绝。
- benchmark 由独立进程持有 world lease，因此不能与 API 会话同时运行。

该改动针对旧代码“只有 get_frame() 返回 None 才 tick”的推进缺口做了结构性修正，但仍需在实际同步 CARLA 场景中验证 camera callback、world frame 和检测帧之间的时序。

## 5. API 与生命周期语义

| 操作 | 当前语义 | 是否释放 CARLA world lease |
|---|---|---|
| `POST /api/realtime/start` | 启动感知循环；同步模式声明 tick owner | 否 |
| `POST /api/realtime/stop` | 停止感知；循环退出后释放 tick owner | 否 |
| `GET /api/realtime/carla/status` | 返回 connected/state/session_id/simulation_mode/lease_held/tick_owner/perception_active | 否 |
| `POST /api/realtime/carla/connect` | 建立会话并取得 world lease；冲突返回 409，连接失败返回 503 | 取得 |
| `POST /api/realtime/carla/disconnect` | 感知停止且 tick owner 已释放后清理本实例资源；清理异常返回 503 并保留租约 | 成功时释放 |
disconnect 成功后，路由会清空检测器缓存的旧 `CarlaSource` 引用和最后处理 frame ID。重新连接后应再次调用 `POST /api/realtime/source {source_type: carla}`，让检测器重新挂载相机，再启动感知。

### “停止仿真”与“断开会话”不是一回事

本阶段不提供独立的 `stop simulation` API：

- 异步模式下，停止感知不会暂停 CARLA Server 的世界推进；world 可能继续运行。
- 同步模式下，停止唯一 tick owner 后 world 不再被本检测器推进，但这不是完整的仿真暂停/恢复协议。
- disconnect 会调用现有 `CarlaSource.disconnect()`，清理本实例登记的 camera/sensor/actor，并释放租约；它不承诺销毁 world 中所有外部创建的 actor。

若后续需要真正的 Pause/Resume，应先定义 world settings 的原值保存、修改权、恢复策略和外部客户端冲突检测，再增加接口。

## 6. 安全与兼容边界

1. `/api/realtime/stop` 继续保持“停止感知而不自动断开 CARLA”的兼容语义。
2. 运行期间禁止通过 `/api/realtime/source` 替换数据源，避免检测线程使用中的 camera/source 被切换。
3. disconnect 在感知活动或 tick owner 未释放时返回 409，不强行销毁仍在使用的资源。
4. `CarlaSource.get_actors_state()` 仍只表示本实例 actor pool；本阶段没有把它改成 world 全量 actor 列表。
5. 当前仍是单个 CARLA camera；没有四方向 camera registry，也没有 signal group/approach/phase 映射。
6. 不启动 CARLA Server，不加载地图，不生成交通，不更改交通灯相位。
7. 外部 CARLA Python 客户端、CARLA GUI/工坊以及不使用 `CarlaWorldLease` 的其他脚本不受项目锁约束。

## 7. 验证记录

本轮执行：

- Python 编译检查：`api/carla_session.py`、`api/realtime_detector.py`、`api/routers/realtime.py`、`scripts/run_carla_benchmark.py`、`api/tests/test_carla_session.py` 均通过。
- 离线测试：`cd api && ..\\.venv\\Scripts\\python.exe -m pytest tests/test_carla_session.py tests/test_carla_benchmark.py -q --basetemp=..\\_tmp_stage2_pytest`。
- 最近一次结果：40 passed，1 warning（现有 anyio/pytest CallSpec2 弃用警告）。
- 未启动 CARLA Server，因此没有宣称同步/异步仿真端到端通过。
- WebCodex 结构化验证器使用系统 Python，未形成干净的验证事件：从 `api` 运行时被既有 `api/test_integration.py` 的 `list_violation_types` 导入错误阻断；从 `api/tests` 运行时 40 项均执行，但 pytest 会话清理因 `F:\\Temp\\pytest-of-ROG\\pytest-current` 权限错误以退出码 1 结束。因此本阶段以项目 `.venv` + 显式 `--basetemp` 的 40 passed 结果为测试证据，结构化验证状态仍标记 unknown。
## 8. 尚未完成与下一阶段入口

- 实际 CARLA 同步模式下的 camera frame/tick 对齐验证。
- CARLA 实机连接中断、真实 `source.disconnect()` 异常恢复演练；模拟清理异常与保留租约已有离线测试。
- API 路由级集成测试（HTTP 状态码、并发 connect/disconnect）。
- 明确 CARLA 工坊和其他本机脚本是否全部接入同一把锁；当前只覆盖 realtime API 与 `run_carla_benchmark.py`。
- 如需暂停/恢复仿真，先设计 world settings ownership 与恢复协议。
- 后续再接管理端状态展示；本阶段未改前端。
