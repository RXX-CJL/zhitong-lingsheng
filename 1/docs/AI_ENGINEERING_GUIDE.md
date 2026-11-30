# 智瞳灵声 · AI 工程知识索引使用说明

## 目标

Graphify 在这里承担工程结构索引，而不是替代代码阅读或测试。它让 Agent 先定位模块、符号和结构关系，再按需读取源码，降低每次重新扫描整个仓库的成本。

## 产物位置

| 文件 | 用途 |
|---|---|
| graphify-out/graph.json | Graphify 原始节点与关系图，供 CLI 查询 |
| graphify-out/ENGINEERING_MAP.json | 按智瞳模块聚合的结构化数据 |
| graphify-out/ENGINEERING_MAP.html | 人类查看的离线交互地图 |
| docs/AI_ENGINEERING_INDEX.md | Agent 首先阅读的轻量工程目录 |
| engineering-map.yaml | 人工维护的模块职责和状态标签 |

## 查询工作流

1. 先阅读 docs/AI_ENGINEERING_INDEX.md，定位所属模块和候选文件。
2. 优先用精确符号名查询，避免宽泛自然语言把大量无关节点拉进上下文：

       graphify explain "VehicleTracker" --graph graphify-out/graph.json
       graphify query "VehicleTracker" --context calls --graph graphify-out/graph.json --budget 800

   query 的关键词匹配可能返回很多候选；结果出现截断时，应缩小关键词、指定 --context，或直接 explain 精确符号。
3. 需要检查两个符号是否结构关联时：

       graphify path "VehicleTracker" "TrafficEventEngine" --undirected --graph graphify-out/graph.json

4. 根据查询结果读取源文件、路由注册、配置和测试；确认真实运行时行为后再提出修改。
5. 改动较大时，重新抽取图谱并更新索引，检查候选受影响模块。
## 更新方式

在项目根目录运行：

       graphify update .
       graphify-engineering-map --graph graphify-out/graph.json --config engineering-map.yaml --output graphify-out/ENGINEERING_MAP.html
       Copy-Item graphify-out/AI_ENGINEERING_INDEX.md docs/AI_ENGINEERING_INDEX.md -Force

如果 Graphify 的抽取结果因大规模删除而异常减少，先检查差异，不要未经核实直接使用 --force 覆盖旧图谱。

## 改动后的最小维护流程（2026-11-26 补充）

代码改动完成后，按下面四步更新，不要只改文档不改图：

1. 先跑与改动相关的最小测试（见各模块测试命令）。
2. 重建图谱（纯 AST，不调用 LLM）：

       graphify update .

3. 重新生成工程地图与索引：

       graphify-engineering-map --graph graphify-out/graph.json --config engineering-map.yaml --output graphify-out/ENGINEERING_MAP.html
       cp graphify-out/AI_ENGINEERING_INDEX.md docs/AI_ENGINEERING_INDEX.md

4. 检查生成的 `Modules:` 数量。若出现 `unclassified` 模块，先在 `engineering-map.yaml`
   的对应模块 `path_prefixes` 里归类，再重跑第 3 步。

**验证状态怎么写**：图谱只能证明“文件/符号存在及结构关系”，不能证明功能可用。
每次做实的链路，在交付记录或交接文档里至少写清：

- 入口文件与 UI 位置
- 真实调用链（前端 → API → 业务 → 数据）
- 测试命令与实际结果（不是“应该通过”）
- 尚未验证的风险与下一项建议

本次（2026-11-26）已验证的链路：

    web-admin/src/views/Settings.vue（用户管理）
      → web-admin/src/api/index.js（getUsers/createUser/updateUser/removeUser）
      → api/routers/auth.py（/api/auth/users、/api/auth/register）
      → users 表（SQLAlchemy）

    测试：cd api && ..\.venv\Scripts\python.exe -m pytest tests/test_auth_users.py -q

## 证据边界

- AST 提取的 import/reference 关系说明代码结构，不等于运行时一定执行。
- INFERRED 关系是推断，不应作为确定事实。
- 当前图谱 directed=false，边没有可用于推断调用方向的权威方向信息。
- engineering-map.yaml 的模块职责和状态由人维护，不能证明功能已经完成。
- 索引快照可能落后于最新代码；涉及行为、接口和安全的结论必须核对源码和测试。
- 不要将 Graphify 的节点数、边数或社区数当作项目质量指标。
