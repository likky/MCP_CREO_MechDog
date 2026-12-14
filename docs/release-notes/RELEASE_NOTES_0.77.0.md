# MCP_CREO_MechDog 0.77.0 发布说明

发布日期：2026-12-14（MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。上一版本：0.76.0（`v0.76.0`，提交 `454e671234f7d7ff23b223d0f6f5230ea0478d0d`）。
交付条目：[BUG-287](../work-items/BUG-287.md)、[BUG-288](../work-items/BUG-288.md)、[FEAT-165](../work-items/FEAT-165.md)、[FEAT-166](../work-items/FEAT-166.md)

## 主要更新

### 1. 法向跨度、闭合样条切除与 JPEG 取景修复（BUG-287）
- **法向实体跨度矩阵转置**：`native/generic_solid.cpp` 传给 `ProSolidOutlineCompute` 的 `(u, v, n)` 由写入矩阵行改为写入列，修复 XZ/YZ 平面 `material_interval_along_normal` 轴向错位（此前报 `Existing solid spans [-81500, 0]`），同时修正 `cut_geometry_context.material_interval_mm` 与所有非 XY 平面的 `into_material=true`。
- **闭合 `b_spline` 切除提示**：`native/cut_diagnostics.h` 的 `cut_no_material_failure` 改为独立分支，再生失败时仍明确提示设置 `b_spline.approximation_segments` 或 `extrude.b_spline_cut_approximation_segments`。
- **JPEG 非原点居中**：`native/preview.h` 按 PTC `UgGraphZoomAtPoint.c` 规范，在 `fit="tight"|"bbox"` 缩放时补偿包围盒中心平移，修复远离原点的长细模型（如 `X=[0, 85600] mm` 舰体）被甩到视口角落。
- **种子能力元数据**：`creo_capabilities` 的 `loft_seed` 恢复为全部 12 枚内置种子组合（`missing_bundled_combinations=[]`），`boundary_highlights` 补充 `extrude_draft_sign` 与 `closed_bspline_cut` 提示。

### 2. 装配位姿、组件诊断与回调透明度（BUG-288）
- **`placement="default"` 位姿拒收**：`AssembleOp` / `ReplaceComponentOp` 在 `placement="default"` 下传入非零 `translation`、非单位 `rotation` 或 `rotation_matrix` 时于准入阶段直接拒绝，并指引改用 `placement="fixed"`（或 `"packaged"`）；同步补全四种 `placement` 语义说明。
- **组件分区直读与业务标签**：`creo_inspect_model(detail="full", section=...)` 将 `section`/`returned_count`/`total_count`/`complete`/`next_cursor`/`data` 顶置到响应最前，并为 `component_bounds`/`component_cylindrical_axes` 每条记录附带组件 `label` 与 `source_model_id`。
- **源码漂移时的回调真话**：`creo_callback_status` 保留 `probe_readiness`/`probe_reason`/`loft_admittable_now`，说明实时原生探针已就绪时可直接尝试放样或再重启服务；`creo_capabilities(category="surface")` 顶层置顶 `callback_free_alternatives` 无回调替代路线。
- **三点弧报错指引**：`three_points` 互斥校验报错补充“无需 `center`/`radius`，且不能与 `start`/`end`/角度字段同时出现”。

### 3. 内联终态精简回执（FEAT-165）
- `creo_execute_plan` 与 `creo_new_loft_part` 的 `response_detail` 扩展为 `full | compact | poll | summary`，内联完成时按请求降级返回精简终态；同时修复 `creo_new_loft_part` 内联细节位参丢失（`kwargs.get("response_detail")` 未命中位置参数）。
- `.agents/skills/creo-modeling` 补齐 `extrude.draft_angle` 正负号约定、闭合 `b_spline` 切除分段避坑、无回调多零件放样与薄壁双截面技巧。

### 4. 放样零件入口与 compact 工具集（FEAT-166）
- `creo_new_loft_part` 新增 `replace_if_exists`、`plan_file`（本地 JSON 数组加载 2–20 截面，与 `sections` 互斥）与 `wait_seconds`，消除“报错提示传参但 schema 无此参数”的矛盾。
- `COMPACT_TOOL_WHITELIST` 加入 `creo_erase_session_models`（19→20 工具），compact 调用端可直接清理失败或残留会话模型。
- `.agents/skills/creo-modeling` 同步放样回调决策入口、`plan_file` 大模型推荐路径、`placement="fixed"` 规则、同草图闭环先并集、`inspect_model(section="component_bounds")` 读法及薄壁/扫掠实战经验。

## 验证摘要

- **离线门禁**：`tools/dev_check.py --work-item BUG-287` 全量通过（代码风格 0 告警、离线 MCP 验收全绿、全部单元测试通过）；`tests/unit/test_feat165_bug287_frigate_fixes.py` 7/7、`tests/unit/test_feat166_bug288_frigate_round2_fixes.py` 7/7、`tests/unit/test_native_layout_gate.py` 9/9、`tests/unit/test_v068_perf_and_compact.py` 14/14。
- **原生编译**：`python bridge.py build` 增量编译成功（含 `native/generic_solid.cpp`、`native/cut_diagnostics.h`、`native/preview.h`）。
- **Creo 10.0.0.0（release 42）实机验证**（工作卡记录，均 `saved_file_reloaded_and_verified=true`）：
  - BUG-287：`frigate_asm`（`X=[0, 85600] mm`）JPEG tight 等轴测整舰居中（job `8afc4fd3ed604ef499621af4373cdf5a`）；XZ 平面法向跨度 `[-30, -10] mm` 方向正确（job `3142cfacf38b4acd99737f9e732233e8`），`into_material=true` 一次切通并重载 true（job `13ce723df4414b07b470ac6af6eb79cc`）。
  - FEAT-165：`creo_execute_plan(response_detail="summary", wait_seconds=25)` 内联 `detail="summary"`、`inline_completed=true`、重载 true（job `e60b36d4b85c429781cc35de0663a474`）。
  - FEAT-166：`creo_new_loft_part(plan_file=..., replace_if_exists=true, wait_seconds=25, response_detail="summary")` 首建 8.22 s（job `0be563eb46074d79a9fe1c995a7fe003`）与同名覆盖 3.52 s（job `18469cee918e4c2292b239d989d31d1c`）均内联完成、体积 `7000.0 mm³`、重载 true。
  - BUG-288：`frigate_asm3` 上 `inspect_model(detail="full", section="component_bounds")` 顶层首键为 `section`/`data`，四个组件均带 `label`/`source_model_id` 与 3D 包围盒。
- **未测范围**：闭合 `b_spline` 切除 `ProFeatStatus=6` 再生失败分支的实机复现（源码合同单测覆盖）、Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。
