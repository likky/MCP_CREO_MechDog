# FEAT-161：圆弧劣弧策略、按几何平面选边、单侧半板厚预检、均匀 B 样条与分页首页摘要

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.73.0

## 目标与范围

1. **P1-1 `Arc.arc_policy`（`"minor"` / `"major"`）**：
   - 在 `src/creo_mechdog/schemas/entities.py` 为 `Arc` 新增 `arc_policy: "minor" | "major"`：配合 `center + start + end` 或 `start_angle + end_angle` 自动选出劣弧（`<180°`）或优弧（`>180°`），并在 180° 半圆歧义或与 `dir` / `three_points` 冲突时拒绝。
2. **P1-2 `edge_filter.on_face` 几何平面选择器**：
   - `src/creo_mechdog/geometry_selectors.py` 与 `native/edge_filter_plane.h` / `native/geometry_selectors.cpp` 扩展 `on_face` 支持 `{kind: "plane", normal: [nx, ny, nz], offset: mm, tolerance_mm?: 0.01}`，直接按法向与偏距匹配平面上的全部边界棱边，不再受特征增删引起的面 ID 重排影响。
3. **P1-4 `round(dry_run=true)` 单侧薄板边 `half_thickness_warning`**：
   - `native/round_per_edge.h` 在 `build_round_precheck_metrics` 中补充邻面跨度检测（`approx_width_mm <= 2 * R * 1.05`）：即使调用方已提前将薄板边拆成单侧集合（集合内无上下孪生对），依然输出 `half_thickness_warning=true`、`half_thickness_warning_source="adjacent_wall_span"`、`thin_wall_edge_ids` 与 `min_adjacent_wall_width_mm`。
4. **P2-4 `detail="full"` 分页首页置顶 `operations_summary`**：
   - `src/creo_mechdog/job_pages.py` 在 `detail="full"` 超过 32 KiB 触发分页时，于第 1 页置顶轻量 `operations_summary`（每步 `op`/`label`/`execution_status`/`effect_status`/`material_delta_mm3`/`per_edge_counts`），避免为了看逐算子摘要再多一次 `creo_get_job` 翻页。
5. **P2-5 `b_spline.through_points` 均匀参数化与美式拼写别名**：
   - `src/creo_mechdog/sketch_primitives.py` 与 `schemas/entities.py` 支持 `parametrization="uniform"`（与 `"centripetal"` / `"chord"` 并列），并接受 `"parameterization"` 别名。

## 验证证据

- **单元测试**：`tests/unit/test_v0730_sketch_edge_round_ux.py` 11/11 通过；`tests/unit/test_native_layout_gate.py` 9/9 通过（`geometry_selectors.cpp` 保持 ≤ 2,000 行）。
- **Creo 10.0.0.0（release 42）实机复测**（4/4 全绿）：
  - `Arc.arc_policy="minor"` + `endpoint_policy="weld"` 默认容差（job `d8cfab69…`）：`20×10×1.0 mm` R2 圆角薄板体积 `199.1415925 mm³`（解析值 `199.1415927 mm³`），`saved_file_reloaded_and_verified=true`。
  - `edge_filter.on_face: {kind:"plane", normal:[0,0,1], offset:1.0}` + `round(dry_run=True, size=0.5)`（job `b0ad95d9…`）：零面 ID 精准命中 5 条顶面周界边，`half_thickness_warning=true`、`half_thickness_warning_source="adjacent_wall_span"`、`min_adjacent_wall_width_mm=1.0`。
  - 同几何平面选择器执行真实 `round(size=0.5)`（job `a341381f…`）：体积 `199.1416 → 196.0131 mm³`（`ΔV = -3.1285 mm³`），`saved_file_reloaded_and_verified=true`。
  - `b_spline.through_points` + `parameterization="uniform"`（job `fe64b66d…`）：体积 `425.9735 mm³`，`saved_file_reloaded_and_verified=true`。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s18_edge_filter_on_face_plane`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
