# FEAT-165：`creo_execute_plan` / `creo_new_loft_part` 内联终态支持 `response_detail="summary"|"poll"` 与 `creo-modeling` Skill 实战同步

分类：**已有修复但待验收** · 优先级：P2 · 目标版本：0.77.0

## 目标与范围

整合 2026-12-14 简易护卫舰全舰实机建模反馈（`2026-12-14_CREO_v0.76.0_放样回调漂移与B样条切除及诊断字段问题.md`）：

1. **内联完成态极简回执（`response_detail="summary"|"poll"`）**：
   - `src/creo_mechdog/server_parts/tools_model.py` 与 `src/creo_mechdog/server.py` 将 `creo_execute_plan` 与 `creo_new_loft_part` 的 `response_detail` 扩展为 `full | compact | poll | summary`，提交层保持 `full | compact` 兼容，内联完成时按 `_inline_detail` 透传给 `inline_wait.await_terminal_if_requested`（同时修复 `creo_new_loft_part` 原先位置参数未命中 `kwargs.get("response_detail")` 的问题）。
2. **`creo-modeling` Skill 实战同步**：
   - 更新 `.agents/skills/creo-modeling/references/sketch.md`、`cut.md`、`lessons.md`，补齐 `extrude.draft_angle` 正负号约定、闭合 `b_spline` 切除 `approximation_segments` 避坑、回调不可用时多零件 `creo_new_loft_part` + 装配绕行与薄壁双截面放样技巧。

## 验证证据

- **单元测试与离线门禁**：`tests/unit/test_feat165_bug287_frigate_fixes.py` 7/7、`tools/check_backlog_counts.py`、`tools/check_doc_links.py` 与 `tools/dev_check.py --skip-unit --work-item FEAT-165` 通过。
- **Creo 10.0.0.0（release 42）实机验收**：`creo_execute_plan(..., response_detail="summary", wait_seconds=25)`（job `e60b36d4b85c429781cc35de0663a474`）内联返回 `detail="summary"`、`inline_completed=true`、`saved_file_reloaded_and_verified=true`。
- **未测范围**：WorkBuddy 黑盒复测与未发版。
