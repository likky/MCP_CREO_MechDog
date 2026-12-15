# FEAT-168：creo_new_loft_part 支持 YZ/XZ 平行截面族（沿 X/Y 轴放样）与 Skill 同步

分类：**已有修复但待验收** · 优先级：P1 · 目标版本：0.79.0

来源：2026-12-14 简易护卫舰第三轮（Creo 10.0.0.0 / MCP 0.77.0）反馈 `2026-12-14-CREO10.0-MCP0.77.0-薄环带放样不重建与预览取景失真.md` N2 建议 #2 与 N7

## 交付内容

1. **平行主平面族放样（`XY` / `YZ` / `XZ`）**：
   - `src/creo_mechdog/generic_bridge.py`：`new_loft_part()` 放宽平面准入，允许所有截面同属 `XY`（沿 Z）、`YZ`（沿 X）或 `XZ`（沿 Y）任一主平面族且 `offset` 严格递增，并将 `section_plane` 写入 `loft_seed` 绑定；混合平面或非递增偏移仍在准入阶段拒绝。
   - `native/generic_verify.cpp`：`verify_seed_solid` 按 `section_plane` 映射到对应法向轴（`YZ`→X、`XZ`→Y、`XY`→Z）核对实体端面跨度，同时保留对原始种子 Z=[0, 30] 残留几何的检测，并在回执补充 `section_plane`、`section_axis`、`section_span_mm`（`XY` 场景继续兼容保留 `section_z_mm`）。
2. **工具说明与 `creo-modeling` Skill 同步**：
   - 更新 `src/creo_mechdog/server_parts/tools_model.py`、`src/creo_mechdog/server_parts/tools_server.py`、`src/creo_mechdog/capabilities_parts/families_surface.py`；
   - 更新 `.agents/skills/creo-modeling/SKILL.md`、`references/sweep.md`、`references/round.md`（同步基线与 `half_thickness_warning` 说明）与 `references/lessons.md`。

## 验证证据

- 离线单测：`tests/unit/test_bug291_feat168.py` 4/4 通过。
- Creo 10.0.0.0（release 42）实机（全部 `saved_file_reloaded_and_verified=true`、`blend_rebuild_status="regenerated"`、`seed_residual_geometry=false`）：
  - `YZ` 2 截面直纹放样（job `a9ac0d219cc94152aeac8f3f24fe4bd6`）：X=[0, 100]、体积 `23333.3333 mm³`（精确吻合解析棱台 `100/3×(400+100+200)`）。
  - `XZ` 2 截面直纹放样（job `0eb95d3be0c94bb9ab16d7fe54e0e5ea`）：Y=[0, 80]、体积 `18666.6667 mm³`（精确吻合解析棱台 `80/3×700`）。
  - `YZ` 3 截面平滑放样（job `ff3102ed053542b1a22bc6f7f0b52099`）：X=[0, 100]、体积 `65287.1831 mm³`。
- 未测范围：Creo 9/12.4 与 WorkBuddy 黑盒验收。
