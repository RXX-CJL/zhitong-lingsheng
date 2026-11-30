# 智瞳灵声 · Agent 工程索引规则

开始处理跨模块任务前，先阅读：

1. docs/DIRECTION.md：产品方向与已排除路线。
2. docs/ARCHITECTURE.md：系统架构、数据流、配置和已知问题。
3. docs/HANDOFF.md：当前工程状态。
4. docs/AI_ENGINEERING_INDEX.md：Graphify 生成的模块目录、文件规模和结构关系。
5. docs/AI_ENGINEERING_GUIDE.md：如何查询图谱及解释证据边界。

## Graphify 查询约定

- 原始图谱：graphify-out/graph.json。
- 工程地图：graphify-out/ENGINEERING_MAP.html（给人查看，不是 AI 的主要输入）。
- 机器可读摘要：graphify-out/ENGINEERING_MAP.json。
- 图谱更新后应同步更新 docs/AI_ENGINEERING_INDEX.md。
- 先查模块和候选符号，再读取源码与测试；图谱不能替代源码核验。
- 当前 Graphify 图谱为无向图。不得把边的 source/target 解释为调用者/被调用者方向。
- EXTRACTED 是结构提取证据；INFERRED 是推断关系，必须回到源码验证。
- 模块状态来自人工维护的 engineering-map.yaml，不是自动验收结论。

常用命令（在项目根目录执行）：

    graphify query "<问题或关键字>" --graph graphify-out/graph.json
    graphify explain "<符号名或文件路径>" --graph graphify-out/graph.json
    graphify path "<节点A>" "<节点B>" --undirected --graph graphify-out/graph.json

改动代码后，如果需要做影响分析，先更新图谱，再检查候选文件、测试和运行时入口。不要仅凭图谱关系直接批量修改。
