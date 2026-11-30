# 智瞳·灵声 — AI Engineering Index

> Generated from Graphify AST/relationship extraction and engineering-map.yaml.
> Module descriptions/status labels are human-maintained configuration; they are not automatic verification.
> Graphify's current graph is undirected: do not interpret source/target as caller/callee direction.

## Snapshot

- Modules: 14
- Source files represented: 381
- Graph nodes: 7487
- Raw relationships: 13678
- Cross-module relationship groups: 16
- Extracted / inferred edges: 12703 / 975

## Module directory

| Module ID | Name | Status | Files | Symbols | Responsibility |
|---|---|---:|---:|---:|---|
| `api` | 后端服务与算法 | core | 90 | 1450 | API 服务、实时视觉感知与跟踪、事件辅助能力、交通状态契约/流量/排队/Webster、CARLA 会话协调与感知评测、离线规划桥接；实时交通接线和多相位控制按阶段实施 |
| `web-admin` | Web 管理端 | core | 39 | 1004 | Vue 管理端，含五个工作空间导航、实时检测监控、CARLA 会话状态入口、事件处置、Twin2D 历史事件复核、SinD 真值回放；实时交通指标与实时俯视态势尚未接入 |
| `tests` | 自动化测试 | support | 41 | 587 | 项目测试、接口契约与算法回归验证 |
| `zhitong` | AI 数据与模型 | support | 48 | 425 | 数据集、模型训练与识别相关资源；与在线推理链路的实际耦合需继续核实 |
| `wechat-miniprogram` | 微信小程序 | review | 31 | 269 | 小程序端代码；与当前 Web 主流程的职责边界需要梳理 |
| `presentation` | 演示与汇报材料 | support | 15 | 182 | 项目展示、答辩与演示资产 |
| `miniprogram` | 旧版小程序目录 | review | 18 | 163 | 独立小程序目录；需核对是否仍被维护或引用 |
| `digital-twin` | 数字孪生与仿真 | review | 3 | 114 | 数字孪生、场景表达与交通仿真相关代码 |
| `scripts` | 自动化脚本 | support | 9 | 88 | 启动、维护、数据处理与辅助脚本 |
| `site` | 独立站点 | review | 10 | 85 | 静态站点或独立页面；与主 Web 管理端的关系待核实 |
| `tools` | 开发工具 | support | 1 | 20 | 工程辅助工具与本地开发工具 |
| `reports` | 项目报告与过程记录 | support | 2 | 0 | 调查报告、阶段记录与工程分析产物 |
| `docs` | 项目文档 | support | 69 | 0 | 产品方向、统一系统整合设计、架构、交接、验证证据与使用文档 |
| `project-meta` | 项目说明与配置 | support | 5 | 0 | 项目入口、部署说明、基线与工程元信息 |

## High-signal cross-module relationships

- **后端服务与算法 ↔ 自动化测试**: 721 relationships (calls×453, imports×116, uses×99, imports_from×47, references×4; extracted 460, inferred 261)
- **后端服务与算法 ↔ 项目文档**: 280 relationships (references×280; extracted 0, inferred 280)
- **后端服务与算法 ↔ 自动化脚本**: 42 relationships (calls×29, imports_from×7, imports×2, references×2, uses×2; extracted 15, inferred 27)
- **后端服务与算法 ↔ AI 数据与模型**: 27 relationships (calls×15, imports_from×6, imports×4, uses×2; extracted 18, inferred 9)
- **项目文档 ↔ Web 管理端**: 23 relationships (references×23; extracted 0, inferred 23)
- **项目文档 ↔ 自动化测试**: 12 relationships (references×12; extracted 0, inferred 12)
- **自动化测试 ↔ AI 数据与模型**: 8 relationships (imports×3, uses×3, calls×2; extracted 5, inferred 3)
- **项目文档 ↔ 项目说明与配置**: 7 relationships (references×7; extracted 7, inferred 0)
- **自动化脚本 ↔ 自动化测试**: 5 relationships (imports×5; extracted 5, inferred 0)
- **自动化脚本 ↔ AI 数据与模型**: 5 relationships (imports×2, calls×1, imports_from×1, indirect_call×1; extracted 4, inferred 1)
- **项目文档 ↔ 自动化脚本**: 4 relationships (references×4; extracted 0, inferred 4)
- **项目文档 ↔ 微信小程序**: 3 relationships (references×3; extracted 0, inferred 3)
- **项目文档 ↔ AI 数据与模型**: 3 relationships (references×3; extracted 0, inferred 3)
- **后端服务与算法 ↔ 项目报告与过程记录**: 2 relationships (references×2; extracted 0, inferred 2)
- **后端服务与算法 ↔ 项目说明与配置**: 1 relationships (references×1; extracted 0, inferred 1)
- **项目报告与过程记录 ↔ 自动化测试**: 1 relationships (references×1; extracted 0, inferred 1)

## Representative source files

### 后端服务与算法 (`api`)
- `api/DEVELOPMENT_GUIDE.md`
- `api/annotation_renderer.py`
- `api/app.py`
- `api/behavior_engine.py`
- `api/behavior_extensions.py`
- `api/carla_benchmark.py`
- `api/carla_session.py`
- `api/carla_source.py`
- `api/circular_frame_buffer.py`
- `api/cloud_collaborator.py`

### Web 管理端 (`web-admin`)
- `web-admin/clean-vite-temp.cjs`
- `web-admin/package.json`
- `web-admin/scripts/verify-icons.cjs`
- `web-admin/src/App.vue`
- `web-admin/src/api/index.js`
- `web-admin/src/components/ConfidenceBar.vue`
- `web-admin/src/components/StatusBadge.vue`
- `web-admin/src/components/TrafficAssistant.vue`
- `web-admin/src/components/TypeTag.vue`
- `web-admin/src/main.js`

### 自动化测试 (`tests`)
- `api/tests/test_auth_users.py`
- `api/tests/test_behavior_turn_pedestrian.py`
- `api/tests/test_benchmark_planner.py`
- `api/tests/test_carla_benchmark.py`
- `api/tests/test_carla_camera_pose_comparison.py`
- `api/tests/test_carla_camera_pose_sweep.py`
- `api/tests/test_carla_contact_offset.py`
- `api/tests/test_carla_projected_bbox_iou.py`
- `api/tests/test_carla_session.py`
- `api/tests/test_carla_world_projection_tracker_history.py`

### AI 数据与模型 (`zhitong`)
- `zhitong/API_INTEGRATION_REPORT.md`
- `zhitong/INTEGRATION_CHECKLIST.md`
- `zhitong/README.md`
- `zhitong/__init__.py`
- `zhitong/api_client.py`
- `zhitong/blind_yun.py`
- `zhitong/cloud.py`
- `zhitong/cloud_manager.py`
- `zhitong/collect_videos.py`
- `zhitong/config.py`

### 微信小程序 (`wechat-miniprogram`)
- `wechat-miniprogram/app.js`
- `wechat-miniprogram/app.json`
- `wechat-miniprogram/miniprogram/app.json`
- `wechat-miniprogram/miniprogram/app.ts`
- `wechat-miniprogram/miniprogram/components/navigation-bar/navigation-bar.ts`
- `wechat-miniprogram/miniprogram/pages/index/index.ts`
- `wechat-miniprogram/miniprogram/pages/logs/logs.ts`
- `wechat-miniprogram/miniprogram/utils/util.ts`
- `wechat-miniprogram/package.json`
- `wechat-miniprogram/pages/detail/detail.js`

### 演示与汇报材料 (`presentation`)
- `presentation/assets/pptxgenjs_helpers/code.js`
- `presentation/assets/pptxgenjs_helpers/image.js`
- `presentation/assets/pptxgenjs_helpers/index.js`
- `presentation/assets/pptxgenjs_helpers/latex.js`
- `presentation/assets/pptxgenjs_helpers/layout.js`
- `presentation/assets/pptxgenjs_helpers/layout_builders.js`
- `presentation/assets/pptxgenjs_helpers/svg.js`
- `presentation/assets/pptxgenjs_helpers/text.js`
- `presentation/assets/pptxgenjs_helpers/util.js`
- `presentation/create_ppt.js`

### 旧版小程序目录 (`miniprogram`)
- `miniprogram/USER_GUIDE.md`
- `miniprogram/babel.config.js`
- `miniprogram/config/dev.ts`
- `miniprogram/config/index.ts`
- `miniprogram/config/prod.ts`
- `miniprogram/package.json`
- `miniprogram/src/api/index.ts`
- `miniprogram/src/app.config.ts`
- `miniprogram/src/app.tsx`
- `miniprogram/src/pages/appeal/index.tsx`

### 数字孪生与仿真 (`digital-twin`)
- `digital_twin/app.py`
- `digital_twin/scripts/data_simulator.py`
- `digital_twin/static/js/main.js`

### 自动化脚本 (`scripts`)
- `scripts/compare_carla_camera_poses.py`
- `scripts/evaluate_carla_contact_offset.py`
- `scripts/evaluate_carla_projected_bbox_iou.py`
- `scripts/evaluate_carla_world_projection.py`
- `scripts/plan_carla_signals.py`
- `scripts/render_carla_bev_evidence.py`
- `scripts/run_carla_benchmark.py`
- `scripts/run_carla_camera_pose_sweep.py`
- `scripts/run_carla_demo.py`

### 独立站点 (`site`)
- `site/.oxlintrc.json`
- `site/README.md`
- `site/package.json`
- `site/src/App.tsx`
- `site/src/components/SignalField.tsx`
- `site/src/main.tsx`
- `site/tsconfig.app.json`
- `site/tsconfig.json`
- `site/tsconfig.node.json`
- `site/vite.config.ts`

### 开发工具 (`tools`)
- `tools/evidence_cleanup_center.py`

### 项目报告与过程记录 (`reports`)
- `reports/traffic_sim/20261121-adaptive-3seeds-v8/README.md`
- `reports/traffic_sim/20261121-full-3seeds-v5/README.md`

### 项目文档 (`docs`)
- `docs/AI_COORDINATION_PROTOCOL.md`
- `docs/AI_EVENT_REVIEW_AUDIT.md`
- `docs/ARCHITECTURE.md`
- `docs/BEHAVIOR_RULES.md`
- `docs/CAMERA_INTEGRATION.md`
- `docs/CARLA_ASSET_MODIFICATIONS.md`
- `docs/CARLA_CAMERA_POSE_EXPERIMENT_2026-11-27.md`
- `docs/CARLA_CAMERA_POSE_GRID_SWEEP_2026-11-27.md`
- `docs/CARLA_CONTACT_OFFSET_EXPERIMENT_2026-11-27.md`
- `docs/CARLA_PERCEPTION_BENCHMARK.md`

### 项目说明与配置 (`project-meta`)
- `CLAUDE.md`
- `DEPLOYMENT.md`
- `GRAPHIFY-INDEX-ACCEPTANCE.md`
- `PROJECT_BASELINE.md`
- `README.md`

## Agent query protocol

1. Read this index first to identify the likely module and candidate files.
2. Use the raw Graphify graph for symbol-level exploration; this summary is not a substitute for source inspection.
3. Run `graphify query "<question>" --graph <path-to-graph.json>` for neighborhood exploration.
4. Run `graphify explain "<symbol-or-file>" --graph <path-to-graph.json>` for a node and its neighbors.
5. Run `graphify path "<node-A>" "<node-B>" --undirected --graph <path-to-graph.json>` for structural connectivity.
6. Verify runtime behavior, routes, and caller/callee direction in source code and tests before editing.

## Interpretation limits

- AST-extracted imports/references are structural evidence, not proof of runtime execution.
- Inferred relationships are hypotheses; verify them in source.
- A file's presence in the graph does not prove that its feature is complete or active.
- Status values (`core`, `support`, `review`) are maintenance labels from engineering-map.yaml.
- Rebuild the graph after code changes before relying on this index for impact analysis.
