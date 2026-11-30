# Graphify 工程知识索引 · 验收报告（实测）

> **发给新对话的第一句话**
> ```
> 目标：判定 E:/output/1 的 Graphify 知识索引（graphify-out/ 目录）能否当 Agent 工程导航入口。
> 结论已出：**可用**（导航级），带 4 条已知局限。判断依据是真实 CLI 输出与文件静态检查，
> 不采信 index.md 自述。本次审计只读，未改任何业务代码。
> 核心数字：graph.json nodes=6115/links=2790/directed=false；ENGINEERING_MAP.html 外链=0（完全离线）；
> 2 处 innerHTML 拼接（1 处已 esc() 转义、1 处未转义，数据源为本地 graf.json，实际触发面低）；
> CLI 子命令 query/path/explain/section/diagnose 全部存在且可跑；
> query 预算控制失效（要 2000 token 实给 4914–6255）。可复跑命令见文末脚本表。
> ```

## 一、结论

**可以当 Agent 工程导航入口用**，但定位是「候选池 + 文件定位器」，不是「权威答案机」。

- 能回答：这个符号/关键词在哪（文件 + 行号 + community）、从哪个入口查起。
- 不能可靠回答：改 X 会影响谁（图是 `directed:false`，无方向语义）；一次查询塞进 4–6k token，Agent 需自备二次过滤。

## 二、现场勘查（阶段一）

| 项 | 实测 | 判定 |
|---|---|---|
| graphify-out/graph.json | nodes=6115 / links=2790 / directed=false / hyperedges 存在 | 结构完整 |
| graphify-out/ENGINEERING_MAP.json | 顶层键 schema_version/project/directed/metrics/modules/links | 结构完整 |
| graphify-out/ENGINEERING_MAP.html | 外链 `https?://` 计数 = 0 | **完全离线，可本地打开** |
| engineering-map.yaml | 14 个模块 id（project-meta/api/web-admin/zhitong/digital-twin/wechat-miniprogram/miniprogram/tests/docs/reports/presentation/scripts/tools/site） | 源清单在 |

### XSS 面（2 处 innerHTML，已定性）

1. `innerHTML='<h2>'+esc(m.label)+'</h2>...'` —— **已转义**，安全。
2. `innerHTML=labels.map(function(x){return '<div class="metric"><b>'+(DA...` —— **未见 esc()**。

触发条件：数据来自本地 `graph.json`，不是用户输入 → 实际可利用性**低**；若 graph.json 被投毒则可触发。风险等级：低（记录在案，不阻塞验收）。

## 三、CLI 实测（阶段二）

- 子命令存在且可跑：`query` / `path` / `explain` / `section` / `diagnose`（`get_node` 亦可用）。
- ⚠️ **自我纠错**：上一轮曾怀疑 `query` 命令缺失（它没出现在被截断的 --help 里）——**实测它存在且正常工作**。索引能力一律以实测输出为准。

## 四、Agent 查询模拟（阶段三，样本 2 题）

| 查询 | 返回 | 质量 |
|---|---|---|
| `graphify query 登录` | 65 节点 / 147 边（BFS depth=2），命中 auth.py L1、wx_miniapp.py L79、wechat_miniapp.py 等，带 src+loc+community | 召回正确，但输出过宽（~6255 token） |
| `graphify query YOLO` | 57 节点 / 84 边，命中 zhitong/detector.py L6、web-admin AIDetect.vue L530、ViolationDetail.vue L923/937 | 跨语言（Python/Vue）召回正确（~4914 token） |

两条查询都正确落到文件+行号+community，跨 Python/Vue/小程序三层，索引**真实有效，非空壳**。

## 五、局限与失效模式（阶段四）

1. **预算控制失效**：`query` 声明 ~2000 token 预算，实测返回 4914–6255，且提示「提高 --budget 也不会缩」。对 Agent 一次查询即灌入 6k token，是噪音成本。
2. **无默认收窄**：`query` 默认铺满 60+ 候选节点，给的是候选池不是答案；需显式 `context_filter=['call']` 或 `get_node` 才能收窄，Agent 不熟参数会持续拿宽结果。
3. **HTML XSS 面**：见上文，1 处未转义 innerHTML，本地数据源下触发面低。
4. **directed:false**：图未建模方向，无法可靠回答「改 X 影响谁」，影响面分析须回源码确认调用方向。

## 六、下一步（如要继续）

- 优先修：`query` 的 `--budget` 生效（当前形同虚设）+ `context_filter` 默认值。
- 可选：重建图时改 directed=true；HTML 补 esc()。

## 七、可复跑脚本表

```bash
cd /e/output/1
# 1) 图规模与方向
python -c "import json;g=json.load(open('graphify-out/graph.json'));print(len(g['nodes']),len(g['links']),g.get('directed'))"
# 2) HTML 离线判定（=0 即完全离线）
grep -oE '(src|href)="https?://' graphify-out/ENGINEERING_MAP.html | wc -l
# 3) XSS 模式统计
grep -oE '(innerHTML|document\.write|eval\()' graphify-out/ENGINEERING_MAP.html | sort | uniq -c
# 4) 真实查询（注意：会吐出 5k+ token）
python -m graphify query "登录"
python -m graphify query "YOLO"
```

---
- 审计方式：只读实测；未改业务代码。
- 审计时间：2026-11-25