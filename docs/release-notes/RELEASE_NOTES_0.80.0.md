# MCP_CREO_MechDog 0.80.0 发布说明

发布日期：2026-12-15（MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。上一版本：0.79.0（`v0.79.0`，提交 `06f935ba0ac8cd0fa349198f04845b2a537b80d0`）。
交付条目：[BUG-293](../work-items/BUG-293.md)、[FEAT-169](../work-items/FEAT-169.md)

## 主要更新

### 1. 修复 `round`/`chamfer` `dry_run` 在 `compact` 下被清空及 32 KiB 预算截断核心字段（BUG-293）
- `src/creo_mechdog/results/limits.py` / `job_projection.py` / `results/status.py`：新增 `compact_precheck(block, op=...)` 与 `compact_edge_filter_matches(...)`，不再误将圆角/倒角的 `precheck` 送入放样专用白名单 `compact_loft_precheck` 清空为 `{}`；`OPERATION_KEYS`、`OUTCOME_OPERATION_KEYS` 及 32 KiB 保底裁剪同步保留 `dry_run`、`resolved_count`、`precheck` 摘要（`non_tangent_edge_count`/`tangent_edge_count`/`estimated_material_delta_mm3`/`half_thickness_warning`/`min_adjacent_wall_width_mm`）、`edge_filter_matches[].matched_count`、`degenerate_full_round`、`section_area_agreement` 与 `material_removed_mm3`。
- `src/creo_mechdog/results/annotations.py`：修正 `SKETCH_AREA_MISMATCH` 建议文案，明确引导使用 `b_spline.through_points`（`<4` 点省略 `degree` 或传 `start_tangent`/`end_tangent`）并保持 `dimensioning="auto"` 或 `"coordinates"`（切勿传 `"autodim"`）。

### 2. `b_spline.through_points` 端点切矢插值、解析面积对账、`surface_filter.normal` 有向匹配与 `circle.diameter` 别名（FEAT-169）
- `src/creo_mechdog/sketch_primitives.py` / `schemas/entities.py` / `schema.py`：`BSpline` 在 `through_points` 模式下新增可选 2D 端点切矢 `start_tangent`/`end_tangent`（Piegl & Tiller §9.2.2，3 点 + 双切矢可精确构造 5 控制点 `degree=3` clamped B-spline），补全超阶引导文案并修复 `parametrization="uniform"` 拟合残差计算；`overshoot_warning` 与 `BSPLINE_FAIRNESS_WARNING` 改为按实际采样曲线 `curve_overshoot_mm` 判定，消除带端点切矢合法曲线的误报噪声。
- `src/creo_mechdog/profile_diagnostics.py`：非有理 `b_spline`（提供 `control_points` 且不含 `weights`）纳入解析轮廓采样，使 `b_spline`/`b_spline.through_points` 闭合草图直接产出 `profile.analysis="complete"`、`area_status="complete"` 与 `section_area_agreement`。
- `src/creo_mechdog/model_queries.py` / `server_parts/tools_inspection.py`：`surface_filter.normal` 默认改为有向匹配（`normal_directed=true`，仅命中 `+normal`），新增 `normal_directed: false` 恢复双向平行匹配，`axis` 保持无向。
- `src/creo_mechdog/schemas/entities.py`：`Circle` 接受 `diameter` 别名（自动折算为 `radius = diameter / 2`，与 `radius` 互斥），缺字段报错直接列出 `Required: name, center, radius (or diameter)`；`Arc` 误传 `diameter` 时给出 `radius` 提示。
- `.agents/skills/creo-modeling/`：同步基线至 `0.80.0`，统一 `round.md` 示例为 `size`，补充 `compact precheck`、`normal_directed`、`b_spline.through_points` 与满板厚退化圆角验收口径。

## 验证摘要

- **离线门禁**：`tools/check_backlog_counts.py`（`consistent: true`）、`tools/check_doc_links.py`（0 断链）、`tools/check_release_records.py --version 0.80.0`、`ruff check`/`ruff format --check`（改动文件 0 告警/0 格式问题）与全量单元测试 `tools/test_unit.py` 通过（`tests/unit/test_bug293_feat169.py` 12/12）；本版纯 Python + Skill + 文档改动，无 C++ 原生源码变更。
- **Creo 10.0.0.0（release 42）实机与 WorkBuddy 黑盒验收**（均 `saved_file_reloaded_and_verified=true`）：
  - `b_spline.through_points` + `start_tangent`/`end_tangent`（job `45a5d717…`）：刚体求解 `geometry_deviation=1.22e-18 mm`，`section_area_agreement` 输出 `analytic_mm2=671.291934` vs `kernel_mm2=671.287939`（`delta_pct=-0.0006%`, `status="ok"`），无 `BSPLINE_FAIRNESS_WARNING` 误报。
  - WorkBuddy 黑盒复测 P04 上夹全件（job `947b9685…`）：体积 `1156.155`（−0.123%）、面积 `2226.890`（−0.006%）、质心偏差 `0.059 mm`（≤0.1 mm），三项同时达标。
  - `round(dry_run=true)` compact 预检（job `326c89c3…` 与旧 job `8a7bfef0…` 回读）：直接透出 `precheck` 摘要与 `edge_filter_matches[].matched_count`；`surface_filter.normal` 有向/无向与 `circle.diameter`（14 位精确）实测全部通过。
- **未测范围**：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）。
