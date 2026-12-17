# FEAT-164：`chamfer` 支持 `reference_mode`、圆角/倒角同圆重复弧自动去重、`max_feasible_size_mm` 上限建议与 `category="solid"` 暴露 `loft`/`sweep`

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.76.0

## 目标与范围

整合 2026-12-14 四旋翼无人机第二轮全机重建反馈（`20261214_CREO10.0.0.0_MCP_CREO_MechDog0.74.0_特征阵列圆角与实体布尔链受限.md`）：

1. **`ChamferOp` 与原生 `chamfer` 对齐 `reference_mode`（§2.4）**：
   - `src/creo_mechdog/schemas/solid.py` 为 `ChamferOp` 补齐 `reference_mode: Literal["single_feature", "sequential"] | None`（兼容 `"batch"` 别名）。
   - `native/generic_round.cpp` 解除 `chamfer` 对 `reference_mode` 的忽略，使 `chamfer` 与 `round` 共用同一套多引用执行路径。
2. **圆角/倒角同圆重复弧自动去重并回执 `deduplicated_same_circle_refs`（§2.3 & §2.1）**：
   - `native/round_preview.h` 与 `native/generic_round.cpp` 对同一连续圆上的重复弧段自动保留最小边 ID 并记录 `deduplicated_same_circle_refs`（仍支持显式 `deduplicate_same_circle=false` 保持严格拒绝），同时保留被打断圆边（存在断口）的多段弧以兼容 `circle_policy="all_arcs"`。
3. **`radius_too_large` 失败与 `dry_run` 预检返回 `max_feasible_size_mm`（§2.2）**：
   - `native/generic_round.cpp` 与 `native/round_preview.h` 在 `min_adjacent_edge_mm` 与相邻面有效宽度超限时输出 `limiting_geometry_mm` 与保守可行上限 `max_feasible_size_mm`（并在 `compact_sections.py`/`results/limits.py` 保留透出）。
4. **`creo_capabilities(category="solid")` 暴露 `loft` / `sweep` 字段表（§3-M3）**：
   - `src/creo_mechdog/server_parts/tools_server.py` 在 `_CATEGORY_ALIASES["solid"]` 补充 `"loft"` 与 `"sweep"`。
5. **调用端 `creo-modeling` Skill 同步更新**：
   - 更新 `.agents/skills/creo-modeling/references/round.md`、`sketch.md` 与 `lessons.md`，沉淀本轮 11 件 24 实例实建经验与新能力。

## 验证证据

- **单元测试与离线门禁**：`tests/unit/test_feat164_bug286_drone_round2_fixes.py` 7/7、`tests/unit/test_native_layout_gate.py` 9/9、`tests/unit/test_v068_perf_and_compact.py` 14/14、`tools/check_backlog_counts.py`、`tools/check_doc_links.py` 与 `tools/dev_check.py --skip-unit --work-item FEAT-164` 通过。
- **Creo 10.0.0.0（release 42）实机验收**（全部 `saved_file_reloaded_and_verified=true` / 失败项 `rollback_succeeded=true`）：
  - 同圆双弧自动去重圆角：`[55, 56]` 自动保留 `55`、去重 `[56]`，`material_delta_mm3=-105.4612 mm³`，重载 `true`。
  - `chamfer(reference_mode="sequential")`：双直边顺序生成 `[78, 115]`，`material_delta_mm3=-120.0 mm³`，重载 `true`。
  - `dry_run` + `radius_too_large` 上限建议（job `01ae265c…`）：`limiting_geometry_mm=10.0`、`max_feasible_size_mm=9.5`，失败回滚 `true`。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s16_chamfer_per_set_reference_surface`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
