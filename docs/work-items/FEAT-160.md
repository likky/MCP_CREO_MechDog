# FEAT-160：草图双面积交叉校验、圆角预检与孪生边分组、同名覆盖 `replace_if_exists` 及按需跳过预览/紧致取景

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.72.0

## 目标与范围

1. **N1 草图解析面积与内核面积交叉校验（`section_area_agreement`）**：
   - 在 `src/creo_mechdog/results/annotations.py` 自动比对 `profile.material_area_mm2` 与 `native_section.solved_section_area_mm2`，输出 `section_area_agreement: {analytic_mm2, kernel_mm2, delta_mm2, delta_pct, threshold_pct, status}`。
   - 当 `|delta_pct| > 0.5%` 时自动向操作与顶层 `warnings` 追加 `SKETCH_AREA_MISMATCH` 告警，并在含插值 `spline` 的草图上标注 `contains_interpolating_spline=true` 与 `area_fidelity_note`。
2. **N5 `round` 干跑预检块（`precheck`）**：
   - 在 `native/round_per_edge.h` / `native/generic_round.cpp` 为 `dry_run=true` 增加 `precheck`：输出 `tangent_edge_ids`（建议剔除的 G1 相切链）、`estimated_material_delta_mm3` 与 `suggested_expected_material_delta_mm3` 区间、`half_thickness_warning`、`twin_pair_count` 及无冲突两分组建议 `suggested_groups`（`group_a`/`group_b`）。
3. **N6 同名模型覆写（`replace_if_exists`）与按需跳过预览（`skip_preview`）**：
   - `creo_execute_plan`、`creo_execute_ir` 与 `generic_bridge.submit` 新增 `replace_if_exists: bool = False`（新建模型同名占用时擦除会话旧副本后重建）与 `skip_preview: bool = False`（跳过中间/默认 `preview.jpg` 渲染，省去 25%–45% 原生耗时，并在 `preview.py` 正确投影为 `preview_status="skipped"`）。
4. **A9 JPEG 导出紧致取景与缩放（`fit="tight"` / `zoom`）**：
   - `JpegOptions` 新增 `fit: "default" | "tight"` 与 `zoom: 0.1..20.0`；`native/preview.h` 在 `ProWindowRefit` 后通过 `ProWindowCurrentMatrixGet` + `ProWindowPanZoomMatrixSet` 施加居中缩放并回传 `pan_zoom` 与 `effective_zoom`。

## 验证证据

- **单元测试**：`tests/unit/test_v072_accuracy_speed.py` 7/7 通过。
- **Creo 10.0.0.0（release 42）实机复测**（4/4 全绿）：
  - N1 + `skip_preview=True`（job `c66acba8…`）：`section_area_agreement` 精准捕获样条面积差 `281.5788` vs `269.6897`（`delta_pct=-4.2223%`，`status="mismatch"`，`SKETCH_AREA_MISMATCH` 告警），`preview_ms=0`，`saved_file_reloaded_and_verified=true`。
  - N6 `replace_if_exists=True`（job `8a3531a9…`）：同名模型覆写重建成功（重载 true）。
  - N5 `round(dry_run=True)`（job `abe88de2…`）：1.0 mm 薄板 R0.5 准确输出 `estimated_material_delta_mm3=-8.5841`、`half_thickness_warning=true`、`twin_pair_count=2` 及 `suggested_groups`（`[54,56]` / `[59,61]`）。
  - A9 JPEG 导出（job `4dd00505…`）：`fit="tight", zoom=2.0` 返回 `pan_zoom=0`、`effective_zoom=3.6`、`raster=0` 且文件落盘。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s13_verify_mode_memory_and_replace_if_exists`、`s14_export_preview_tight_fit`、`s15_round_dry_run_and_derived_closest`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
