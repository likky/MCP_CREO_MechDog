# MCP_CREO_MechDog 0.82.1 发布说明

发布日期：2026-12-16（PATCH，公开工具 130 / 默认 compact 20，内置种子 12 枚）。上一版本：0.82.0（`v0.82.0`，提交 `9a24a5db7fd9599705736e11197396d8956019e3`）。
交付条目：[BUG-299](../work-items/BUG-299.md)、[DEV-126](../work-items/DEV-126.md)

## 主要更新

### 1. 修复 compact 精简链路提前丢弃受保护字段（BUG-299）
- `src/creo_mechdog/compact_sections.py`：`OPERATION_KEYS` 补齐 `volume_mm3`、`length_mm`、`warnings`、`zero_material_delta_note`、`arc_input_audit`、`arc_reseat_receipt`、`resolved_references`、`duplicate_circle_pairs`、`material_area_basis`，使 `OUTCOME_OPERATION_KEYS` 中的 9 项字段不再在 `compact_operation` / `compact_job` 阶段提前丢失。
- `src/creo_mechdog/job_projection.py`：新增 `SHEETMETAL_PLANAR_WALL_KEYS` 并接入 `_OPERATION_CRITERIA["sheetmetal_planar_wall"]`，保留平面钣金墙操作摘要的 `length`/`width`/`thickness`/`direction`/`volume_mm3` 等字段。
- `src/creo_mechdog/results/limits.py`：`OUTCOME_OPERATION_KEYS` 去除重复的 `feature_level_mirror`；`compact_edge_filter_matches()` 保留 native `geometry_selectors.cpp` 实际产出的 `kind`、`scanned_edges`、`merge_same_circle`、`exclude_tangent_edges`、`selected_count` 及有界 `matched_edge_ids`/`dropped_same_circle_ids`/`selected_edge_ids`（`SAMPLE_LIMIT=20`），并将冗长的 `matched_edge_summaries` 裁剪为 `matched_edge_summaries_count`。

### 2. 离线契约快照与 32 KiB 预算裁剪回归防线（DEV-126）
- 新增 `tests/unit/golden_support.py` 与 `tests/unit/golden/`：16 份输入/输出 golden JSON 快照，覆盖 IR 编译后的 native 提交参数、`generic_bridge.submit` 适配链、full / compact 结果投影。
- 新增 `tests/unit/test_ir_contract_golden.py`、`tests/unit/test_result_projection_golden.py`、`tests/unit/test_budget_trimming_regression.py`：29 项离线测试，包含严格对照 `native/*.cpp` / `.h` 与 `native_planar_wall.annotate_result` 真实字段重建的 5 类结果夹具、跨文件诊断结构检查、受保护键冻结集合双向校验，以及 `compact_job` 全链路超 32 KiB 回归。
- `tools/package.py`：`source_files()` 补充 `tests/unit/golden/**/*.json` 白名单，确保官方源码包解压后离线单测全通。

## 验证摘要

- **原生构建**：本版不涉及 `native/` 与 C++ 变更，沿用 0.82.0 的 `creo_worker.exe`；无需重新编译执行器。
- **离线门禁**：`tools/check_backlog_counts.py`（`consistent: true`）、`tools/check_doc_links.py`（0 断链）、`tools/check_release_records.py --version 0.82.1`、`ruff check`/`ruff format --check` 与全量单元测试 `tools/test_unit.py` 通过（`tools/package.py` 绑定本轮报告校验，0 失败）。
- **关键回归**：新增 29 项离线测试连续 3 次确定性复测一致；针对 `resolved_references` 与 `warnings` 的 2 项变异拦截均被测试捕获并已还原；`tests/unit/test_compact_sections.py`、`test_bug293_feat169.py`、`test_native_planar_wall.py` 等既有 100 项回归通过。
- **未测范围**：本版未启动 Creo 实机，也未对真实 `native_result.json` 做逐字段实机对照；Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与本版 WorkBuddy 黑盒复测保留为后续范围。
