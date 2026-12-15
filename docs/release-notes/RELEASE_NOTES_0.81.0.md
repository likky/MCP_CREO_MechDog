# MCP_CREO_MechDog 0.81.0 发布说明

发布日期：2026-12-15（MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。上一版本：0.80.0（`v0.80.0`，提交 `f07585a7db5ed35e0246b2c133470453e73cb995`）。
交付条目：[BUG-294](../work-items/BUG-294.md)、[BUG-295](../work-items/BUG-295.md)、[BUG-296](../work-items/BUG-296.md)、[FEAT-170](../work-items/FEAT-170.md)、[FEAT-171](../work-items/FEAT-171.md)、[FEAT-172](../work-items/FEAT-172.md)

## 主要更新

### 1. 倾斜解析平面零漂移刚体求解、AutodimensionSketch 诊断与通道健康自愈（BUG-295）
- `native/generic_sketch.cpp` / `native/sketch_solver.cpp`：所有倾斜解析平面（`!orientation_exact`）无约束草图统一纳入 `ProSectionSolveRigid` 刚体求解（并在米级大草图 `1e-9 mm` 下溢时自动以 `1e-4 mm` 重试）；普通坐标求解重试时自动拒绝用户顶点到参考/CSYS 的冗余 `SAME_POINT`/`PNT_ON_ENT`（保留闭环用户重合与参考线约束）；`AutodimensionSketch` 失败时透出 `solver`/`section_references` 与切回 `coordinates`/`auto` 指引。护卫舰艏部倾斜板 `sk_bwcurv_p7` 实机偏差由 **58.27 mm 降至 `2.274e-13 mm`**。
- `src/creo_mechdog/bridge_parts/observations.py`：作业干净成功（`status="succeeded"`、`connected=true`、`toolkit_code=0`）后自动刷新 `build/toolkit_health.json` 为 `connected=true`，消除历史失败残留 `recheck_required` 反复阻断后续提交的问题。

### 2. 解析平面复用回执、180° 半圆弧精准告警、`before_save_geometry.bbox_mm` 与米级 B 样条自适应容差（BUG-294 / BUG-296）
- `native/sketch_analytic_plane.h` / `native/generic_sketch.cpp`：解析平面草图新增 `plane_reused`、`reused_principal_plane`、`origin_normal_offset_mm`；当非零 `origin` 法向偏距为 0 复用主平面时发出 `plane_reuse_warning`（`ANALYTIC_PLANE_REUSED_PRINCIPAL`）并透出顶层 `warnings` 与 `compact` 白名单。
- `src/creo_mechdog/schema.py`：新增 `ARC_SEMICIRCLE_DIRECTION_AMBIGUOUS` 高危告警，仅对未传 `dir` 也非 `three_points`（静默默认 `dir=+1`）的 180° 半圆弧触发；显式非共线三点弧不误报。
- `native/generic_verify.cpp`：修复 `measured_bbox_mm` 共用 `any` 标志导致全负 Y/Z 实体 `before_save_geometry.bbox_mm` 上限被钳为 `0.0` 的缺陷（球鼻艏实机由 `0.0` 恢复为 `-4593.522`，与保存重载逐位一致）。
- `native/sketch_coordinates.cpp`：未显式指定 `geometry_tolerance_mm` 且含米级坐标（`>1000 mm`）的 `b_spline` 草图自动按 `min(0.05, max_abs_coord * 1e-6)` 放宽容差下限（`bspline_scale_default`），毫米级零件保持 `0.0005 mm` 不变。

### 3. 镜像展开回执、同名冲突溯源、墓碑建议名、圆柱面轴向跨度与并发/回执一致性（FEAT-170 / FEAT-171 / FEAT-172）
- **镜像展开回执**：plan 内 `mirror` 展开的每条 op 标注 `mirror_expanded=true`、`mirror_source_label`、`mirror_label`、`feature_level_mirror=false`，作业顶层输出 `mirror_expanded_count` 与 `mirror_expansion_note`（全量纳入 `compact`/`summary` 白名单）。
- **同名冲突与墓碑建议名**：`native/generic_run.cpp` 与 `generic_bridge.py` 区分 `session_model` 与 MCP 台账记录（`name_conflict` / `replaced_existing` 附 `registry_record_exists`/`registry_matches`）；`feature_state.py` 删除墓碑拒绝附 `suggested_label`。
- **零件圆柱面轴向跨度**：`native/generic_inspection.cpp` 对 `PRO_SRF_CYL` 输出 `axis_origin_kind="surface_frame"` 与精确 `axis_start_mm`/`axis_end_mm`/`axis_midpoint_mm`/`axis_span_mm`。
- **并发与 `response_detail` 一致性**：`submit()` 锁前预分配 `job_id` 消除并行 `blocking_job_id=null`，`ToolkitBusy` 增 `same_client_process` 识别同客户端并行；`creo_execute_plan`/`creo_new_loft_part` 对齐 `response_detail="summary"|"poll"` 内联与排队回执；`model_queries._feature_extents_mm` 仅聚合 `PRO_SURFACE` 并输出 `extent_basis="current_owned_surfaces"`。
- **Skill 同步**：更新 `.agents/skills/creo-modeling/` 全部相关手册（基线升级至 `0.81.0`）。

## 验证摘要

- **原生构建与离线门禁**：`bridge.py build` 编译通过；`tools/check_backlog_counts.py`（`consistent: true`）、`tools/check_doc_links.py`（0 断链）、`tools/check_release_records.py --version 0.81.0`、`ruff check`/`ruff format --check`（改动文件 0 告警/0 格式问题）与全量单元测试 `tools/test_unit.py` 通过（`tests/unit/test_bug294_feat170_feedback_fixes.py` 13/13）。
- **Creo 10.0.0.0（release 42）实机验收**（均 `saved_file_reloaded_and_verified=true`）：
  - 解析平面正偏置/面内复用对照、180° 半圆弧告警、镜像展开 `compact` 回执、零件圆柱面 `axis_midpoint_mm`/`axis_span_mm`（job `e4c4347d…`），同名冲突与 `replace_if_exists`（jobs `30b7b682…`、`40b22c2c…`）。
  - 护卫舰原失败倾斜板 `sk_bwcurv_p7` 零漂移复测（job `0d0660ed…`）：`max_deviation_mm = 2.274e-13 mm`（由 58.27 mm 降至机器精度）。
  - 护卫舰原失败球鼻艏 8 截面 B 样条无手动容差一次通过（job `e234b97f…`）：`before_save_geometry.bbox_mm.max[2] = -4593.522`（原错报 `0.0`），与重载逐位一致。
- **未测范围**：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与本版发布后的 WorkBuddy 黑盒复测。
