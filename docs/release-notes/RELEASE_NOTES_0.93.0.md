# MCP_CREO_MechDog 0.93.0 发布说明

上一版本：0.92.0（`v0.92.0`，提交 `4d7555ea`）。

- **适用场景**：基于 2026-12-20 简易单级齿轮泵（11 零件 + 18 组件功能总装）全链路实机复建反馈，解决圆角预检对断开同圆弧段误报重复半圆、凸圆弧等径圆角零预警退化、`edge_filter` 无法按凹凸性选边及 `creo-modeling` 手册若干细节偏差。
- **缺陷修复**：
  - `BUG-321`：修复 `native/round_preview.h::detect_duplicate_circle_pairs()` 未校验两段圆弧是否共享端点（`arcs_share_endpoint`）的问题；被凸耳/脚垫/槽口隔开的断开同圆弧段在 `round(dry_run=true)` 中不再被误报为 `duplicate_circle_pairs`。
  - `BUG-322`：`native/round_preview.h` 在圆角预检中为圆弧边标注 `arc_radius_mm`，并在 `collect_feasibility_warnings()` 检测“凸圆弧且请求圆角半径 `size >= arc_radius_mm`”（Creo 滚球命中零半径球极退化），发出 `kind="round_size_reaches_arc_radius"` 警告并给出 `limiting_geometry_mm` 与保守可用上限 `max_feasible_size_mm`。
- **功能增强**：
  - `FEAT-193`：`edge_filter` 新增 `convexity: "convex" | "concave"` 过滤条件（原生 `native/edge_dihedral.h` 复用 `ProEdgeDirGet` + `n1 × t1 · n2` 分类，可在同一平面上直接区分外轮廓凸边与内凸台根部凹边），同时允许 `exclude_tangent_edges=true` 与 `exclude_coplanar_edges=true` 单独作为合法过滤条件，无需强行补写冗余空间包围盒。
  - `FEAT-194`：升级 `.agents/skills/creo-modeling/` 至 `0.93.0`：在 `visual_check.md` 明确补注 `compact` 模式下干涉检查需走 `creo_execute_plan(operations=[{"op":"check_interference"}])`，在 `features.md` 标明 `revolve.axis` `sketch_points` 字段名为 `start_mm`/`end_mm`，在 `round.md` 与 `SKILL.md` 补充 `convexity` 过滤、`round_size_reaches_arc_radius`、`duplicate_circle_pairs` 核对及运行服务低于 `0.91.0` 时的降级提示。
- **验证证据**：重编 `creo_worker.exe`（详见[发布记录](../validation/RELEASE-0.93.0.md)）；`ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过；全量单元测试 0 失败（报告绑定 `tools/package.py`）；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v093_round_edgefilter_live.py` 4/4 通过（① 4 处凸 R3 外角弧做 R3 `dry_run` 准确报出 4 条 `round_size_reaches_arc_radius` 警告；② 同一 `Z=10` 平面上 `convexity="convex"` 8 边 + `convexity="concave"` 2 边双圆角一次成功且 `saved_file_reloaded_and_verified=true`；③ 槽口隔开的 2 段断开同圆 R20 弧 `dry_run` 报告 `duplicate_circle_pairs=[]`；④ 独立 `exclude_tangent_edges=true` 8 边倒角一次成功且重载通过）。
- **兼容性与升级说明**：含 C++ 原生变更，升级后须重新运行 `bridge.py build`（或安装脚本）更新 `creo_worker.exe` 并重启 MCP 服务；公开工具仍为 130（默认 `compact` 暴露 20）。
- **未测范围**：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照；实机验证覆盖本机 Creo 10.0.0.0。
