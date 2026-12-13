# MCP_CREO_MechDog 0.73.0 发布说明

发布日期：2026-12-13（MINOR，公开工具 130 / 默认 compact 16，内置种子 12 枚）。上一版本：0.72.0（`v0.72.0`，提交 `0a1d0b4224845407c3214287a614463aad75ff5f`）。
交付条目：[FEAT-161](../work-items/FEAT-161.md)、[BUG-283](../work-items/BUG-283.md)

## 主要更新

### 1. 草图圆弧与样条体验升级（P1-1、P2-2、P2-5）
- **`Arc.arc_policy`（`"minor"` / `"major"`）**：配合 `center + start + end` 或起止角自动选择劣弧（`<180°`）或优弧（`>180°`），配合 `three_points` 时充当防翻转守卫，避免端点反写导致优弧自交。
- **自交诊断优弧点名**：草图触发 `[self_intersecting]` 时自动列出所有扫角 `>180°` 的圆弧名称、实际扫角与 `dir`，不再误导调用方去追查假断口。
- **`endpoint_policy="weld"` 保守默认容差**：省略 `max_endpoint_move_mm` 时自动采用 `0.01 mm`（仍拒绝显式 `<= 0` 或非法值），不再整单拒批。
- **`b_spline.through_points` 支持均匀参数化**：新增 `parametrization="uniform"`（与 `"centripetal"` / `"chord"` 并列），并兼容美式拼写 `parameterization`。

### 2. 按几何平面选边与单侧半板厚预检（P1-2、P1-3、P1-4）
- **`edge_filter.on_face` 支持几何平面**：新增 `{kind: "plane", normal: [nx, ny, nz], offset: mm, tolerance_mm?: 0.01}`，直接靠几何平面定位一圈边界棱边，不再受特征增删引起的面 ID 重排影响。
- **单侧薄板边 `half_thickness_warning`**：`round(dry_run=true)` 的 `precheck` 在未出现上下孪生边对时，额外检查相邻侧壁 `approx_width_mm <= 2 * R`，提前给出 `half_thickness_warning=true`（`half_thickness_warning_source="adjacent_wall_span"`）。

### 3. 回执分页与文档一致性收口（P2-1、P2-4、P2-6）
- **`detail="full"` 分页首页置顶 `operations_summary`**：超大作业触发 32 KiB 分页时，第 1 页固定带回各算子轻量摘要（`op`/`label`/`status`/`material_delta_mm3`/`per_edge_counts`），减少额外翻页。
- **能力文档同步清理**：同步 `_EDGE_FILTER_KEYS` 全部字段，移除过时示例 `edge_types`/`min_length_mm`/`circular_edge`（改为 `geometry_selector` 并澄清 `full_circle` 语义），对齐 `rotation_matrix` 与 `rotation_input="orthonormalize"` 说明。

## 验证摘要

- **离线门禁**：`tools/dev_check.py` 全量通过（代码风格 0 告警、离线 MCP 验收全绿、全部单元测试通过）。
- **Creo 10.0.0.0（release 42）实机验证**（4/4 全通过，全部 `saved_file_reloaded_and_verified=true`）：
  - `Arc.arc_policy="minor"` + `endpoint_policy="weld"` 默认容差（job `d8cfab69…`）：`20×10×1.0 mm` R2 薄板体积 `199.1415925 mm³`。
  - `edge_filter.on_face` 几何平面 + 单侧 `round(dry_run=True, size=0.5)`（job `b0ad95d9…`）：命中 5 条边，`half_thickness_warning=true`（`adjacent_wall_span`，`min_adjacent_wall_width_mm=1.0`）。
  - 同几何平面实圆角（job `a341381f…`）：体积 `199.1416 → 196.0131 mm³`。
  - `b_spline.through_points` `parameterization="uniform"`（job `fe64b66d…`）：体积 `425.9735 mm³`。
