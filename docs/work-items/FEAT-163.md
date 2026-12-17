# FEAT-163：`compact` 自救放样三工具、盲切实切区间 `cut_interval_mm`、`circle_policy="all_arcs"` 与统一边端点 `endpoints_mm`

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.75.0

## 目标与范围

整合 2026-12-14 四旋翼无人机（0.74.0）与 2026-12-13 五花开合机构（0.70.0）两份跨软件实建反馈：

1. **P0-1 / P0-3 `tool_profile="compact"` 补齐回调自救与种子放样三工具（16 → 19 工具）**：
   - `src/creo_mechdog/config.py` 将 `creo_callback_status`、`creo_new_loft_part`、`creo_list_seeds` 加入 `COMPACT_TOOL_WHITELIST`，彻底消除 `compact` 模式下“放样报错指向 `creo_callback_status`/`creo_new_loft_part`，但工具未暴露”的闭环死锁。
   - `src/creo_mechdog/capabilities.py` 在 Creo 10 `surface_loft(creation_route="element_tree")` 拒收报错中直接附带 Creo 10 无回调实体替代路线（`creo_new_loft_part`、`extrude + draft_angle` 或 `revolve`/`extrude` + `boolean_bodies(intersect)`）。
2. **B1（五花机构）成功盲切回执发布实切区间 `cut_interval_mm`**：
   - `native/generic_solid.cpp` 在成功执行的 blind/symmetric 拉伸切除回执中发布 `cut_interval_mm`（`start_offset_mm`、`end_offset_mm`、`start_point_mm`、`end_point_mm`、`normal`、`direction`），并在 `compact_sections.py` / `results/limits.py` 保留透出，解决叠层零件双侧等体积切除无法判层的问题。
3. **B-3（无人机）被打断圆缘支持 `circle_policy="all_arcs"`**：
   - `src/creo_mechdog/geometry_selectors.py`、`native/geometry_selectors.cpp` 与 `native/generic_round.cpp` 为 `geometry_selector(full_circle=true)` 新增 `circle_policy="all_arcs"`，当整圆被相切特征打断成多段弧时展开为同圆全部弧段参与圆角/倒角。
4. **B-8（无人机）`creo_inspect_model(section="edges")` 统一输出 `endpoints_mm`**：
   - `native/generic_inspection.cpp` 为直线、圆弧与样条/相交曲线边统一补充 `endpoints_mm: [[x0,y0,z0],[x1,y1,z1]]`（原 `start`/`end`/`curve_start`/`arc` 保持向后兼容）。
5. **调用端建模 Skill 同步更新**：
   - 更新 `.agents/skills/creo-modeling/SKILL.md`（基线 0.75.0）与 `references/lessons.md`，补充批量圆角 `edge_filter`、`check_interference`（≥0.68.0 已修）、`revolve` `centerline`、`cut_interval_mm`、`circle_policy="all_arcs"`、`volume_tolerance` 绝对 mm³ 与 `wait_seconds` 25 s 上限等实战指引。

## 验证证据

- **单元测试与离线门禁**：`tests/unit/test_feat163_bug285_drone_petal_fixes.py` 8/8、`tests/unit/test_native_layout_gate.py` 9/9、`tests/unit/test_v068_perf_and_compact.py` 14/14 及全量 `tools/dev_check.py --work-item FEAT-163` 通过。
- **Creo 10.0.0.0（release 42）实机验收**（2/2 全绿）：
  - 同心 4 散热槽单草图切除 + `cut_interval_mm` + `endpoints_mm`（job `412bd882…`）：`cut_interval_mm` 精确回报 `[0,0,10]→[0,0,7]`、`edges_with_endpoints_mm=34/34`、`saved_file_reloaded_and_verified=true`。
  - 被打断 Ø25.4 圆盘缘 `circle_policy="all_arcs"` 圆角（job `adcf7d26…`）：`material_delta_mm3=-15.5226 mm³`、`saved_file_reloaded_and_verified=true`。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s01_protocol_server_and_compact_surface`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
