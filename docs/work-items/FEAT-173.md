# FEAT-173：axis_pattern 自动前置独立 datum_axis 与无回调回转/种子放样实战配方同步

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.82.0

来源：2026-12-15 四旋翼无人机复建反馈 `2026-12-15_CREO10.0.0.0_MCP_CREO_MechDog_0.81.0_放样回调未加载与种子放样路线受限.md`（P0-1、P0-2、P1-2）

## 需求与方案

1. **`axis_pattern` 自动前置位于 `leader` 之后的独立基准轴（P1-2）**：在种子放样等“先有主体特征、后续才建基准轴再阵列”的场景中，Creo 要求阵列参考轴在特征树中排在 `leader` 之前。`native/placement.cpp::generic_axis_pattern` 自动检测 `PRO_FEAT_DATUM_AXIS` 及其依赖的纯基准祖先特征（`PRO_FEAT_DATUM`/`PRO_FEAT_DATUM_AXIS`/`PRO_FEAT_DATUM_POINT`/`PRO_FEAT_CSYS`）；若不依赖 `leader` 且不依赖 `leader` 之后的非基准特征，则在创建阵列前按拓扑序自动重排到 `leader`（或组首成员）之前，并在 `native/generic_dispatch.cpp`、`src/creo_mechdog/results/limits.py` 与 `compact_sections.py` 中透出 `axis_auto_reordered` 与 `auto_reordered_feature_ids`。若轴归属于非独立特征或依赖 `leader` / 后序非基准特征而无法前移，则显式拒绝并回滚，返回 `AXIS_PATTERN_AXIS_AFTER_LEADER` 可操作诊断。
2. **无回调放样替代与 Skill/配方同步（P0-1、P0-2）**：
   - 在 `creo_capabilities(category="surface")`、`creo_callback_status` 指引、`recipes/solid_blend_and_seeds.md`、`tools_model.py`、`tools_feature.py` 及 `.agents/skills/creo-modeling/` 补全：
     - 轴对称/正交纺锤与臂端锥优先使用三点圆弧 `revolve(mode="add")` 等价替代（无回调依赖且无平滑外凸）；
     - 确认普通 Solid Blend（`creo_new_loft_part`）受 Creo 原生特征限制不暴露端点相切/切线因子控制，存在中段外凸时可补充中间过渡截面抑制外鼓，或待回调就绪后使用 `creo_loft` / `creo_surface_loft`；
     - 同步四旋翼无人机实测避坑经验至 `.agents/skills/creo-modeling/`（`SKILL.md`、`references/sweep.md`、`references/job_results.md`、`references/lessons.md`）。

## 验证证据

- 基线：分支 `codex/bug297-feat173-loft-axis-skill`（基点 commit `333f859b2960d7c56acede8da44a2eb1d6b6492a`，dirty，受测源码指纹 `build/source.sha256` `9286352acc8f1743584b72bdb640834383a214eb620fc77c98ef61009ffe1703`）。
- 离线单测与门禁：`tests/unit/test_bug297_feat173_loft_axis_fixes.py`、`tools/test_mcp.py --offline`、`tools/check_doc_links.py`、`tools/check_backlog_counts.py` 全部通过。
- Creo 10 实机验证（2026-12-16，新编 `build/creo_worker.exe`）：
  - **正向（种子放样件追加特征 + 免手工重排轴阵列）**：在 `creo_new_loft_part` 产物（job `929c194e56cb4cbd9db82dc4e0f69377`）上通过 `creo_execute_plan` 直接追加 `extrude` 轮毂 + `datum_axis` + `axis_pattern(leader="p03_wing", count=2, increment_deg=180)`（**不传 `reorder_features`**），job `74a2a60cbdeb47f3903b7e0a7125205d`（rev2）一次成功：`axis_auto_reordered=true`、`auto_reordered_feature_ids=[185]`、`body_counts.with_material=1`、`bounding_box_mm.z=[-158.7500, 158.7500]`、`saved_file_reloaded_and_verified=true`（`compact` 回执同步保留 `axis_auto_reordered`）。
  - **负向（依赖后序非基准特征的轴不可前移）**：在两段拉伸零件上对 `ext1` 发起依赖后序 `ext2` 圆柱面的 `datum_axis` 轴阵列（job `37ae9651267f4dccb93cbfd27b22e51f`），正确拒绝返回 `AXIS_PATTERN_AXIS_AFTER_LEADER` 并完成回滚（`rollback_succeeded=true`）。
- 未测范围：Creo 9/12.4、WorkBuddy 黑盒验收、合入 `main` 与 Release 发版。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s19_axis_pattern_auto_reorder_and_mirror`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
