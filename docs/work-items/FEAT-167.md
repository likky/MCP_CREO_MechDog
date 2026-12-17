# FEAT-167：edge_filter 相邻面类型筛选（adjacent_surface_types）与 creo-modeling Skill 扫掠/薄壁放样手册补齐

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P2 · 目标版本：0.78.0

来源：2026-12-14 简易护卫舰第三轮反馈 `2026-12-14-CREO10.0-MCP0.77.0-薄环带放样不重建与预览取景失真.md` N7/N8

## 交付内容

1. **N8 `edge_filter.adjacent_surface_types`**：在 `src/creo_mechdog/geometry_selectors.py` 白名单校验与 `native/geometry_selectors.cpp` 原生选择器中新增 `adjacent_surface_types`（支持 `plane`/`non_planar`/`cylinder`/`cone`/`torus`/`ruled`/`revolved`/`spline`/`b_spline`/`freeform`/`any`），支持无手工 edge id 批量筛选放样体下缘等“平面+曲面交线”，并同步 `tools_sketch_solid.py` 工具说明。
2. **N7 `creo-modeling` Skill 补全**：
   - 新增 `.agents/skills/creo-modeling/references/sweep.md`（详解 `sweep` section frame 的 `origin`/`u_axis`/`v = n × u` 规则、折线轨迹、U 形薄环带拆单舷与非 XY 截面装配旋转）；
   - 更新 `references/round.md`（新增放样体/大弧 `edge_filter` + `adjacent_surface_types` 示例）、`SKILL.md`（按需读取表与基线同步）与 `references/lessons.md`（本轮 3 条并入对应 reference）。

## 验证证据

- 离线单测：`tests/unit/test_bug289_feat167.py` 6/6 通过（含 `validate_edge_filter` 合法/非法校验与 Skill 文件断言）。
- Creo 10.0.0.0（release 42）实机：job `40144a5d8e2b41f0a06bc7001c98ab94` 仅通过 `z_range_mm: [-1, 1]` + `adjacent_surface_types: ["plane", "non_planar"]` 批量命中大弧放样体底面过渡边并完成 R5 圆角（`-1371.0248 mm³`，`saved_file_reloaded_and_verified=true`）。
- 未测范围：Creo 9/12.4 与 WorkBuddy 黑盒验收。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s18_edge_filter_on_face_plane`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
