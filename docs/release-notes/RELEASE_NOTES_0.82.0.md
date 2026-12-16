# MCP_CREO_MechDog 0.82.0 发布说明

发布日期：2026-12-16（MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。上一版本：0.81.0（`v0.81.0`，提交 `89bbf931667185b0fcc14a0f190a7c695fc1cfea`）。
交付条目：[BUG-297](../work-items/BUG-297.md)、[BUG-298](../work-items/BUG-298.md)、[FEAT-173](../work-items/FEAT-173.md)、[FEAT-174](../work-items/FEAT-174.md)

## 主要更新

### 1. 扫掠与螺旋螺纹的零扭转框架、确定性截面轴与自动分块（BUG-298 / FEAT-174）
- `native/mirror_draft_sweep.cpp`：`generic_sweep` 支持 `pivot_direction`（Creo 原生 `PRO_FRAME_PIVOT_DIR` + `PRO_E_FRM_PIVOT_DIR` + `PRO_FRAME_CONSTANT`）消除多圈 3D 螺旋沿挠率累计扭转；支持 `profile_frame` 在写草图前按 `ProSectionLocationGet` 对 2D 轮廓做精确 2×2 正交基变换（回执 `profile_frame_alignment`），消除 `u_axis` 反号导致牙型翻入圆柱内部的问题；`sweep_geometry` 回执新增 `frame_mode`。
- `src/creo_mechdog/schemas/solid.py` / `sketch_primitives.py`：`HelicalSweepOp` 默认 `frame_mode="constant_axis"`（主轴自动绑定对应主基准面法向，斜轴自动建辅助点+基准面），`profile_frame` 固定 `u=+radial_outward`、`v=+axis`；默认 `auto_chunk=True` 对超过 2047 段的长螺旋按相位连续自动分块，回传 `requested_points_per_turn`/`effective_points_per_turn`/`effective_segments`/`chunk_count`/`truncated`/`estimated_max_chord_error_mm`，`turns` 上限放宽至 2000；`SweepOp` 暴露 `pivot_direction`/`profile_frame`/`helical_sweep`。
- `src/creo_mechdog/compact_sections.py` / `results/limits.py`：`sweep_geometry` 与 `helical_sweep` 纳入 `OUTCOME_OPERATION_KEYS`，`compact` 裁剪下强制保留 `section_frame` 与采样回执。
- `src/creo_mechdog/bridge_parts/job_compact.py`：`detail="summary"` 顶层 `result` 新增 `center_of_gravity_mm`（取自 `inspection_summary.center_of_gravity`，缺失时不伪造）。
- `src/creo_mechdog/capabilities_parts/families_surface.py` 与 `.agents/skills/creo-modeling/`：同步真实 3D 螺纹配方（外缘越过圆柱表皮 +0.02～0.05 mm、外圆柱残面积验收红线、自动分块回执）及机械爪 v1.8 实战经验。

### 2. 种子放样包围盒口径、轴阵列自动重排与单件续建澄清（BUG-297 / FEAT-173）
- `native/generic_verify.cpp`：`measured_bbox_mm` 优先读取 `solid_face_tessellation` 产出的 `bounding_box_mm`（附 `source="solid_face_tessellation"`），缺失时回退 `bodies[*].bbox`（`source="native_body_outline"`），使 `before_save_geometry.bbox_mm`、`reloaded_geometry.bbox_mm`、`inspection.bounding_box_mm` 与 `assertions.bbox_mm` 口径一致，消除约 0.12 mm 差异。
- `native/placement.cpp` / `generic_dispatch.cpp`：`axis_pattern` 自动检测位于 `leader` 之后、不依赖 `leader` 及后序非基准特征的独立 `datum_axis`（及其纯基准祖先），按拓扑序前移至 `leader`（或组首成员）之前并回执 `axis_auto_reordered`/`auto_reordered_feature_ids`；无法前移时拒绝并回滚，返回 `AXIS_PATTERN_AXIS_AFTER_LEADER` 可操作诊断。Python 侧 `results/limits.py` 与 `compact_sections.py` 同步保留这些字段。
- `src/creo_mechdog/`（`server_parts/tools_model.py`、`seeds.py`、`generic_parts/preflight.py`、`blend_callback.py`、`capabilities_parts/families_surface.py`、`server_parts/tools_server.py`、`recipes/solid_blend_and_seeds.md`）与 `.agents/skills/creo-modeling/`：明确区分 `creo_new_loft_part` 不能向既有零件插入放样，但产物仍可通过 `creo_execute_plan` 继续追加 `sketch`/`extrude`/`revolve`/`hole`/`datum_axis`/`axis_pattern`/`round` 等非放样特征保持单件单实体；补充三点圆弧 `revolve(mode="add")` 无回调替代、3 截面 `smooth` 中段外鼓应对与轴阵列自动重排说明。

## 验证摘要

- **原生构建与离线门禁**：`bridge.py build` 编译通过；`tools/check_backlog_counts.py`（`consistent: true`）、`tools/check_doc_links.py`（0 断链）、`tools/check_release_records.py --version 0.82.0`、`ruff check`/`ruff format --check`（改动文件 0 告警/0 格式问题）与全量单元测试 `tools/test_unit.py` 通过（`tests/unit/test_bug297_feat173_loft_axis_fixes.py`、`tests/unit/test_bug298_feat174_helical_sweep_summary.py`）。
- **Creo 10.0.0.0（release 42）实机验收**（均 `saved_file_reloaded_and_verified=true`）：
  - 3 截面光滑 `creo_new_loft_part`（job `929c194e56cb4cbd9db82dc4e0f69377`）：`before_save_geometry.bbox_mm.source="solid_face_tessellation"`、`max[2]=158.7500`，与重载巡检逐位一致。
  - 种子放样件续建 + 免手工重排轴阵列（job `74a2a60cbdeb47f3903b7e0a7125205d`，rev2）：`axis_auto_reordered=true`、`auto_reordered_feature_ids=[185]`、`body_counts.with_material=1`、`bounding_box_mm.z=[-158.7500, 158.7500]`；负向不可前移轴（job `37ae9651267f4dccb93cbfd27b22e51f`）正确返回 `AXIS_PATTERN_AXIS_AFTER_LEADER` 且 `rollback_succeeded=true`。
  - M6×0.25 外螺纹 60 圈（job `fc5911bf…`）与 150 圈自动分 2 段（job `0cb1794c…`）：外圆柱面真切穿、径向包络 ±3.000 mm、`truncated=false`、重载通过；独立复测 `p01_screw_v4`（job `4974fc8c…`，360 圈自动 6 段）与 `gripper_asm`（job `54e47639…`，44 实例）体积/面积/质心达标且重载通过。
- **未测范围**：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与本版发布后的 WorkBuddy 黑盒复测。
