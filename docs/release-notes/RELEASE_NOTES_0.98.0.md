# MCP_CREO_MechDog 0.98.0 发布说明

上一版本：0.97.0（`v0.97.0`，提交 `12df4fc9`）。

- **适用场景**：基于简易单级齿轮泵（TXT v5，11 种唯一零件 + 18 组件功能总装）在 `0.97.0` 上的端到端 TXT-only 实机建模反馈，修复内联计划偏移拉伸静默失效缺陷、补齐圆角相切边链自动传播与缺口预警，并同步更新 `creo-modeling` 调用手册。
- **缺陷修复与新能力（`BUG-331`、`FEAT-210`、`FEAT-211`）**：
  - **`BUG-331`（内联 `extrude.start_offset` 静默丢弃修复）**：修复 `schema.dump_plan_operations` 因 `ExtrudeOp.start_offset` 标注 `exclude=True` 在 `model_dump` 阶段提前丢弃该字段、导致内联 `creo_execute_plan(operations=[...])` 未进入 `adapt_start_offset_extrudes` 展开而静默从 `offset=0` 拉伸的问题；现在内联计划与 `plan_file` 在 `XY`/`YZ`/`XZ` 主平面及解析平面上均一致展开偏移草图。
  - **`FEAT-210`（`edge_filter.propagate_tangent_chain` 与 `round dry_run` `open_tangent_chain` 预警）**：新增 `native/edge_tangent_chain.h`，在 `edge_filter` 中支持 `propagate_tangent_chain: true`（从命中种子边沿共享面自动 BFS 扩展全部 G1 相切连续邻边，遵循 `on_face`/`convexity`/`exclude_tangent_edges` 范围，并在 compact `edge_filter_matches` 返回 `seed_matched_count`/`propagated_edge_count`/`propagated_edge_ids`）；同时在 `round` `dry_run` 预检中自动检测停在 G1 相切过渡处的未闭合边集，向 `radius_feasibility_warnings` 输出 `kind: "open_tangent_chain"` 与 `missing_tangent_neighbor_ids`。
  - **`FEAT-211`（`creo-modeling` Skill 文档同步）**：将 `.agents/skills/creo-modeling/SKILL.md` 与 `references/round.md` 基线同步至 `0.98.0`，补充 `propagate_tangent_chain` / `open_tangent_chain` 指导，并修正 `references/cut.md` 中解析平面字段名笔误（`u`/`v` → `u_axis`/`v_axis`）。
- **验证证据**：重编 `creo_worker.exe` 成功（详见[发布记录](../validation/RELEASE-0.98.0.md)）；`ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py`（风格基线 + 离线契约 + 全量单元测试）全绿；`check_doc_links` / `check_backlog_counts` / `check_doc_drift` / `check_native_layout` 0 问题；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v098_gearpump_feedback_live.py` 2/2 通过（`BUG-331` 内联 `start_offset=4.15, depth=20.0` 实测 `bbox_x=[0.000, 24.150]`；`FEAT-210` `dry_run` 检出 2 条 `open_tangent_chain` 预警，开启 `propagate_tangent_chain=true` 自动将 3 条种子边扩展为 5 边相切链并一次圆角成功，`saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：本次新增 `native/edge_tangent_chain.h` 并重编 `creo_worker.exe`（回调 DLL 与 `protk.dat` 无需变更），升级后需重启 MCP 服务并允许首次重编/复用 `creo_worker.exe`。公开工具仍为 130（默认 `compact` 暴露 20，向后兼容）。
- **未测范围**：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。
