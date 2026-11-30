# EVENT_EXPLAINER_SCHEMA — R2 事件解释器输出契约

> 模块：`api/event_explainer.py` ｜ 类：`EventExplainer` ｜ 入口：`explain(event_record, frames) -> dict`
> 版本：R2 ｜ 2026-11-08 ｜ 只新增文件，**不接 app.py**

---

## 0. 为什么需要这个模块

诊断（`handoff/A-explain-quality.md`）实测出旧解释链路的三个硬伤：

| 旧链路问题 | 实测数字 | 本模块的应对 |
|---|---|---|
| 四步外壳高度统一，读者拿不到人话 | 1416/1441 = 98.3% 都是「---分析结果---/第一步…第四步」 | 输出 2-3 句连续叙述，无标题无编号 |
| 无视多帧时序，把可判定的说成不确定 | 288 条诉诸「单帧无法判断」，176 条连"有三帧"都不知道 | **强制吃 `frames`，逐帧比对位移并写进解释** |
| 从不交代"什么情况下会判错" | 0 条 | **必填 `alternative` 字段** |

---

## 1. 输出 schema

```jsonc
{
  "explanation":  "string，2-3 句连续中文，能脱离图片看懂",
  "alternative":  "string，什么情况下这个判定会错（必填，不得为空）",
  "key_frames":   ["string", "..."],       // 帧路径或标识，顺序即时间序
  "severity":     "低" | "中" | "高",

  // ---- 以下为附加字段，便于排查，不要求前端展示 ----
  "behavior_type":    "string",   // 8 类之一，见 §2
  "behavior_type_cn": "string",   // 对应中文名
  "confidence":        0.0,       // float，0-1；取不到时为 0.0
  "evidence_used":    {},         // 用到哪些结构化字段（原样回传，便于对账）
  "warnings":         ["string"]  // 缺字段/字段自相矛盾时的自陈
}
```

### 字段级要求

#### `explanation`（必填，2-3 句）

必须同时满足三条：

1. **能脱离图片看懂**：读者不点开帧，也能知道「什么车、在哪、做了什么、依据是什么」。
2. **含时序信息**（当 `frames` ≥ 2 时）：形如「逐帧比对：共 3 帧，第2帧下移约 42 像素，第3帧下移约 39 像素」。
3. **不出现四步外壳**：不得含 `---分析结果---`、`第一步`、`第二步`、`第三步`、`第四步`。

结构上由三句拼成（缺数据时该句退化为说明缺什么）：
- 第 1 句：主体 + 场景 + 行为名（含帧数）
- 第 2 句：结构化证据（灯态 / 速度与限速 / 静止时长 / 方向）
- 第 3 句：逐帧时序（仅在 ≥2 帧观测时出现）

#### `alternative`（必填）

**不得为空，不得写"无"**。必须是可检验的反证条件，例如：

> 闯红灯 → 「若车辆越过停止线时该方向信号灯实际为绿灯或黄灯（例如信号灯故障、或画面里看到的是对向车道灯），则不构成闯红灯。」

这是本模块与旧链路最大的差别：**旧解释 0 条给出反证条件**。

#### `key_frames`（必填，可为空数组）

顺序即时间序。空数组时 `warnings` 里必有 `没有任何关键帧...`。

#### `severity`（必填）

只能取 `低` / `中` / `高` 三者之一。

> ⚠️ **出处声明（2026-11-08 实测，读完再引用）**
>
> **本项目没有既有的严重度口径。** 查证过程：
> - `grep -rn "severity" api/` → **零命中**（除本模块自身）
> - `docs/BEHAVIOR_RULES.md`（api.3 产出的 8 类判据全表，243 行）→ 只有交规条款、
>   误判风险、置信度分级（如「都在 → 0.95；只在禁停区但时间不够 → 0.35」），**没有严重度分级**
> - `api/models.py` → 只有 `confidence` / `plate_confidence` / `local_confidence` /
>   `final_confidence` / `ai_confidence`，**没有 severity**
>
> 所以下面这张表是**本模块自定的映射**，不是交规条款推导，也不是项目既有约定。
> 自定的排序逻辑（可被推翻）：**是否直接威胁他人人身 > 是否可能造成冲突 > 仅秩序问题**。
> **如果后端或前端将来定出正式口径，以他们为准，这里必须让位。**

**基础映射**（按行为类型）：

| 行为 | 基础严重度 | 归属理由 |
|---|---|---|
| red_light 闯红灯 | 高 | 直接威胁横向交通人身 |
| wrong_way 逆行 | 高 | 直接威胁对向交通人身 |
| speeding 超速 | 高 | 直接威胁人身（随速度放大） |
| pedestrian_crossing 未礼让行人 | 高 | 直接威胁行人（弱势参与者） |
| running_yellow 抢黄灯 | 中 | 可能造成冲突，未必然 |
| lane_departure 压线行驶 | 中 | 可能造成冲突，未必然 |
| illegal_turn 违规掉头 | 中 | 可能造成冲突，未必然 |
| illegal_parking 违规停车 | 低 | 秩序问题，通常不直接伤人 |

**上调规则**（只升不降，最多到「高」）：
- 超速幅度 ≥ 限速 × 1.5 → +1 档　← **1.5 这个阈值是自定的，不是交规值**
- `evidence.pedestrian_in_lane == True` → +1 档

---

## 2. 行为类型对齐（8 类，与 `behavior_engine.BEHAVIOR_TYPE_CN` 完全一致）

| key | 中文 | 关键证据字段（`evidence_used` 会用到） |
|---|---|---|
| `red_light` | 闯红灯 | `light_state`, `crossed_stop_line`, `speed_at_crossing` |
| `wrong_way` | 逆行 | `is_wrong_way`, `vehicle_direction`, `road_direction` |
| `illegal_parking` | 违规停车 | `is_stationary`, `duration`, `max_duration`, `in_no_parking_zone` |
| `lane_departure` | 压线行驶 | `has_wrong_way`, `lane_line_count` |
| `speeding` | 超速 | `avg_speed`, `speed_limit` |
| `running_yellow` | 抢黄灯 | `light_state`, `crossed_stop_line`, `speed_at_crossing` |
| `illegal_turn` | 违规掉头 | `turn_direction`, `allowed` |
| `pedestrian_crossing` | 未礼让行人 | `pedestrian_in_lane`, `min_distance` |

**不做增删。** 加第九类会让 `behavior_engine.py` 与本模块失去一一对应，那需要同步改引擎，超出本模块职责。

**历史别名兼容**：`illegal_park` → 映射到 `illegal_parking`（DB 里确实存在这 1 条脏数据）。

---

## 3. 入参

### `event_record: dict`

| 键 | 类型 | 必需 | 缺省行为 |
|---|---|---|---|
| `event_type` / `violation_type` | str | 建议 | 取不到 → `behavior_type=''`，解释写「未知行为」，`warnings` 记一条 |
| `vehicle_info` | dict / JSON str | 建议 | 无 → 主体退化为「一辆车」+ warning |
| `scene_context` | dict / JSON str | 可选 | 无 → 不写方位/限速 |
| `rule_judgment` | dict（内含 `evidence`） | 建议 | 无 → 第 2 句写「具体证据字段缺失」+ warning |
| `key_frames` | list | 建议 | 无且 `frames` 也没有 → `key_frames=[]` + warning |
| `confidence` | float | 可选 | 依次回退到 `final_confidence` / `ai_confidence` / `evidence.vehicle_confidence`，都没有 → `0.0` |

**也接受**：`additional_info` 里挂 `evidence`（`violation_evidences` 表就是这么存的）。

### `frames`

两种形态，**推荐第二种**：

| 形态 | 传什么 | 效果 |
|---|---|---|
| 简单 | `list[str]`（帧路径 / base64） | 只能说「共 N 帧」，时序描述退化，`warnings` 记一条 |
| **推荐** | `list[FrameObservation]` | 能算逐帧位移、能发现灯色变化，生成真正的时序句 |

```python
FrameObservation(
    index=0,                       # 帧序号（按此排序）
    bbox=[606.7, 302.5, 734.6, 400.5],   # [x1,y1,x2,y2]，可选
    vehicle_count=3,               # 可选
    light_state='red',             # red / yellow / green / unknown，可选
    note=''                        # 可选
)
```

**本模块不跑检测**。`FrameObservation` 由调用方（检测链路）填。这是有意的边界：
本模块只做「把已有观测组织成人话」，不做感知。

---

## 4. 不变量（单测强制检查）

| # | 不变量 |
|---|---|
| 1 | `explanation` 非空，且长度 ≥ 15 字符 |
| 2 | `explanation` 不含 `---分析结果---` / `第一步` / `第二步` / `第三步` / `第四步` |
| 3 | `alternative` 非空，且 ≥ 10 字符 |
| 4 | `severity ∈ {低, 中, 高}` |
| 5 | `isinstance(key_frames, list)` |
| 6 | `warnings` 必须是 list（可为空） |
| 7 | 缺任一输入字段都不抛异常（全容错） |
| 8 | 同一输入两次调用结果完全相同（无随机、无时间戳） |

---

## 5. 与旧链路的关系（明确边界）

| 项 | 状态 |
|---|---|
| 新增 `api/event_explainer.py` | ✅ 已完成 |
| 新增 `api/tests/test_event_explainer.py` | ✅ 已完成 |
| 新增本文档 | ✅ 已完成 |
| 改 `app.py` 加端点 | ❌ **不做**（留给后续，避免与 api.3 抢后端） |
| 改 `behavior_engine.py` | ❌ **不做**（任务明令禁止） |
| 改 `database.py` | ❌ **不做**（任务明令禁止） |
| 改 `image_recognizer.py` | ❌ **不做**（任务明令禁止） |
| 写数据库 | ❌ **不做**（本模块纯函数，无 IO） |

**本模块零副作用**：不读文件、不连数据库、不发网络请求。

---

## 6. 用法示例

```python
from event_explainer import EventExplainer, FrameObservation

event = {
    'event_type': 'red_light',
    'vehicle_info': {'class_name': 'car', 'color': '红色', 'speed': 36.7},
    'scene_context': {'traffic_light_state': 'red', 'speed_limit': 60,
                      'road_direction': 'south'},
    'rule_judgment': {'evidence': {'light_state': 'red',
                                   'crossed_stop_line': True,
                                   'speed_at_crossing': 36.7}},
    'key_frames': ['a.jpg', 'b.jpg', 'c.jpg'],
    'confidence': 0.92,
}

obs = [
    FrameObservation(0, bbox=[800, 500, 880, 560], light_state='red'),
    FrameObservation(1, bbox=[800, 545, 880, 605], light_state='red'),
    FrameObservation(2, bbox=[800, 590, 880, 650], light_state='red'),
]

out = EventExplainer().explain(event, obs)
print(out['explanation'])
# 一辆红色轿车在南北向路口被连续 3 帧记录到疑似「闯红灯」。
# 通过停止线时本方向为红灯；车辆已越过停止线。
# 逐帧比对：共 3 帧，第2帧下移约 45 像素，第3帧下移约 45 像素。
print(out['severity'])      # 高
print(out['alternative'])   # 若车辆越过停止线时该方向信号灯实际为绿灯或黄灯…
```

---

## 7. 已知局限（诚实交代）

1. **不自己做感知**：`bbox` / `light_state` 要靠调用方填。只传路径时拿不到真时序。
2. **颜色取不到**：`vehicle_info` 里没有 `color` 字段（实测 DB 的 `vehicle_info` 只有
   `class_name` / `speed` / `direction` / `bbox` / `plate_number`），所以主体常退化为「一辆轿车」。
   **这是上游数据缺口，不是本模块能补的。**
3. **`illegal_turn` / `pedestrian_crossing` 两类在 DB 里 0 条样本**，
   这两类的解释模板只在单测里用构造数据验证过，**没有真实数据验证**。
4. **不做事实校验**：本模块不会去质疑 `evidence` 里的值是否正确，
   只在字段自相矛盾时（如 `is_stationary=False` 却判违规停车）记 `warnings`。
