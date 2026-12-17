# FEAT-162：`usable_now` 单一可用判定、切/增料双侧材料探测、单 op 子树直出与 JPEG 聚焦参数

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.74.0

## 目标与范围

针对 2026-12-13 护卫舰全船建模反馈（`2026-12-13+Creo10.0.0.0+MCP_CREO_MechDog-0.73.0+放样不可用与方向判定陷阱.md`）：

1. **P0-1 `creo_capabilities` 单一 `usable_now` 判定与同零件无回调替代路线**：
   - `src/creo_mechdog/capabilities.py`、`capability_pages.py`、`mcp_contract.py` 与 `server_parts/capabilities.py` 在所有能力家族与 `direct_blend_callback` 上统一发布 `usable_now: bool`（综合 `enabled` 与 `runtime_ready`/回调状态），调用方不再需要自行拼接多个布尔值。
   - `src/creo_mechdog/generic_parts/preflight.py` 扩展 `BLEND_CALLBACK_SETUP_REQUIRED` 报错指引，除 `creo_new_loft_part` 外直接给出同零件无回调替代路线（`extrude + draft_angle`、`revolve(new_body=true) + extrude(new_body=true) + boolean_bodies(method="intersect")` 配合 body `label` 引用、分段拉伸/旋转）。
2. **P1-1 零去料切割双侧材料区间诊断与 `into_material=true` 建议**：
   - 拆出 `native/cut_diagnostics.h`（保持 `generic_solid.cpp` ≤ 2,000 行），在零去料报错时调用 `material_interval_along_normal` 实测草图法线正/负两侧材料区间写入 `cut_geometry_context.material_interval_mm`。
   - `native/cut_diagnostics.h` 与 `src/creo_mechdog/cut_geometry_context.py` 在错误文案、`summary` 与 `suggestions` 中直接区分“方向反了（并点名反方向与 `into_material=true`）”与“确实切在空气里”。
3. **P1-2 `ExtrudeOp.into_material=true` 扩展支持 `mode="add"` 与背向悬空增料告警**：
   - `src/creo_mechdog/schemas/solid.py`、`native/generic_solid.cpp`、`compact_sections.py` 与 `results/limits.py` 放开 `into_material=true` 用于 `mode="add"`（向已有实体方向长料，回执发布 `extrude_direction`；`mode="surface"` 仍拒绝）。
   - `mode="add"` 未指定 `into_material`/`new_body` 且现有实体严格位于草图平面反侧（存在 `> 1e-3 mm` 间隙）时，输出非阻断 `direction_may_be_flipped=true` 与 `material_side_warning`（不误报正常贴面凸台）。
4. **P2-1 `creo_get_job(detail="full", section="operations_result[i]")` 单 op 子树直出**：
   - `src/creo_mechdog/job_pages.py` 对单条 `operations_result[i]` / `operations_input[i]` 请求，在整条对象不超过 32 KiB 预算时一次性原样返回（`complete=true`、`subtree_inline=true`、`total=1`），仅在超限时回退叶子分页。
5. **P2-2 JPEG 预览 `fit="bbox"`、`target_mm` 聚焦与工具文档补全**：
   - `src/creo_mechdog/schemas/export_import.py`、`server_parts/tools_model_io.py`、`native/preview.h` 与 `native/generic_dispatch.cpp` 支持 `fit="bbox"`（与 `"tight"` 同为 1.8× 紧致缩放）及可选 `target_mm: [x, y, z]` 视口平移聚焦，并在 `creo_export_model` 工具参数说明中补齐 `fit`/`zoom`/`target_mm`。

## 验证证据

- **单元测试与离线门禁**：`tests/unit/test_feat162_bug284_frigate_fixes.py` 8/8、`tests/unit/test_native_layout_gate.py` 9/9 及全量 `tools/dev_check.py` 通过。
- **Creo 10.0.0.0（release 42）实机验收**（5/5 全绿）：
  - `revolve(new_body=true)` ∩ `extrude(new_body=true)`（job `6b5e909b…`，仅用 body `label`）：体积 `30611.567 mm³`、Z `[-10, 10]`、`bodies=1`、`saved_file_reloaded_and_verified=true`。
  - `operations_result[1]` 单 op 子树直出：`complete=true`、`subtree_inline=true`、`total=1`。
  - JPEG `fit="bbox"` + `zoom=2.0` + `target_mm=[20, 0, 0]`（job `9566db17…`）：`file_bytes=8227`、`pan_zoom_code=0`。
  - 零去料切割双侧区间诊断（job `099cc9fd…`，`rollback_succeeded=true`、`material_interval_mm=[-10, 0]`、`summary` 含 `direction="negative"` 与 `into_material=true`）+ `into_material=true` 重提成功（job `8cc3b5aa…`，体积 `7500.0 mm³`、`applied_direction="negative"`、`saved_file_reloaded_and_verified=true`）。
  - `mode="add", into_material=true` 向内增料 + 悬空背向增料告警（job `83b76d42…`：`applied_direction="negative"`、`direction_may_be_flipped=true`、`reason="add_extruded_away_from_existing_solid"`、`saved_file_reloaded_and_verified=true`）。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s08_cut_side_outside_and_into_material`、`s14_export_preview_tight_fit`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
