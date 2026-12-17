# FEAT-170：镜像展开逐操作标记与作业汇总、新建同名冲突溯源、墓碑标签建议名、圆柱面轴向跨度与 Skill 同步

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P2 · 目标版本：0.81.0

来源：2026-12-15 指甲刀 v2.8 复建反馈 `2026-12-15_CREO10_MCP0.80.0_解析平面偏移被丢弃与半圆定向无校验.md`（P2-1、P2-2、P2-3、P3-1 及 Skill 侧 5 条建议）

## 改动内容

1. **P2-1 镜像展开回执**：`src/creo_mechdog/results/annotations.py::annotate_mirror_expansion` 与 `generic_bridge.py` 将 `request["mirror_adaptation"]` 映射回填至展开生成的每条 op（`mirror_expanded=true`、`mirror_source_label`、`mirror_label`、`feature_level_mirror=false`），并在作业顶层输出 `mirror_expanded_count`、`feature_level_mirror=false` 与 `mirror_expansion_note`（明确特征树未生成独立镜向特征）；同步加入 `compact`/`summary` 白名单。
2. **P2-2 新建模型同名冲突溯源**：`native/generic_run.cpp` 在拒绝同名会话模型时写入 `report["name_conflict"]` 并在报错文案保留原前缀的同时附 `model_name` 与 `conflict_source='session_model'`；`replace_if_exists=true` 擦除时写入 `report["replaced_existing"]`。Python 侧 `annotate_name_conflict_registry` 同步查询 MCP 模型台账，补全 `registry_record_exists` 与 `registry_matches`。
3. **P2-3 墓碑标签建议名**：`src/creo_mechdog/feature_state.py::reject_tombstoned_labels` 新增 `_suggest_available_label`，报错信息附带 `suggested_label='<label>_2'`（避开墓碑、活跃别名、抑制项与当前计划已用标签，严格遵守 28 字符上限）。
4. **P3-1 零件圆柱面轴向跨度**：`native/generic_inspection.cpp` 对 `PRO_SRF_CYL` 补充 `axis_origin_kind="surface_frame"`，并通过 UV 角点 `ProSurfaceXyzdataEval`（失败时回退 bbox 8 角点投影）计算精确 `axis_start_mm`、`axis_end_mm`、`axis_midpoint_mm` 与 `axis_span_mm`。
5. **Skill 同步**：更新 `.agents/skills/creo-modeling/references/{planes,sketch,job_results,lessons}.md`，修正解析平面误归因并补充 180° 半圆规则、`section_area_agreement` 盲区与新增字段说明。

## 验证证据

- 离线单测：`tests/unit/test_bug294_feat170_feedback_fixes.py`（9/9 通过，覆盖镜像展开回执/compact 保留、同名冲突台账归属、墓碑标签建议名与 28 字符截断）；全量 `tools/test_unit.py`（5513/5513 通过，skipped=14）；`ruff check`/`ruff format` 对改动 Python 文件 0 告警；`tools/check_doc_links.py` 与 `tools/check_backlog_counts.py` 通过。
- Creo 10 实机验证（2026-12-15，新编 `build/creo_worker.exe`）：
  - job `e4c4347d54c549ae85088a465dbf0acd`（`saved_file_reloaded_and_verified=true`）：`mirror` 展开 2 条 op 均带 `mirror_expanded=true`、`mirror_source_label`、`feature_level_mirror=false`，顶层带 `mirror_expanded_count=2` 且在 `compact` 下保留；`creo_inspect_model(detail="full", section="surfaces")` 6 个圆柱面均带 `axis_origin_kind="surface_frame"` 与精确 `axis_start_mm`/`axis_end_mm`/`axis_midpoint_mm`/`axis_span_mm`（R4 凸台 `|axis_midpoint_mm.y|=1.9`、`axis_span_mm=1.2`）；
  - job `30b7b68247674fb6992877b6146f4aa5`（同名冲突，`replace_if_exists=false`）：报错含 `conflict_source='session_model'`，回执含 `name_conflict.source="session_model"` 与 `registry_record_exists=true`；
  - job `40b22c2ca72940f88cf80af96561142f`（同名覆写，`replace_if_exists=true`，`saved_file_reloaded_and_verified=true`）：回执含 `replaced_existing.source="session_model"`、`erased=true` 与 `registry_record_exists=true`。
- 未测范围：Creo 9/12.4、WorkBuddy 黑盒验收、合入 `main` 与 Release 发版（当前位于开发分支 `codex/bug294-feat170-feedback-fixes` 未提交）。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s13_verify_mode_memory_and_replace_if_exists`、`s19_axis_pattern_auto_reorder_and_mirror`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
