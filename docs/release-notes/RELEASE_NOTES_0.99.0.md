# MCP_CREO_MechDog 0.99.0 发布说明

上一版本：0.98.0（`v0.98.0`，提交 `4113ce67`）。

- **适用场景**：基于火星车结构原型（TXT v1.5，17 零件 + 4 装配）在 `0.98.0` 上的端到端 TXT-only 实机建模反馈，彻底修复等径双圆柱相贯圆角（T PIPE R3）选边与相切传播缺陷、补齐装配跨 CAD 包络对账口径与权威位姿共存的非求解配合记录语义，并同步更新 `creo-modeling` 调用手册。
- **缺陷修复与新能力（`BUG-332`、`FEAT-212`、`FEAT-213`、`FEAT-214`）**：
  - **`BUG-332`（T PIPE 等径双圆柱相贯圆角 R3 与 `edge_filter`/`round` 链式修复）**：
    - `edge_filter.adjacent_surface_types` 改为**多重集/不同面严格匹配**，`["cylinder", "cylinder"]` 不再误命中 `plane+cylinder` 管口端缘；
    - `edge_filter.near_point_mm` 补齐样条/自由曲线边测距（不再为 `+inf`），新增 `curve_type: "spline"`；
    - 修复 `expected_count_mode="closest"` 与 `propagate_tangent_chain=true` 合用时先传播后截断导致扩链丢失的顺序缺陷（改为先选最近种子边再 BFS 扩链），并扩展 `edge_tangent_chain.h` 支持 `ProEdgeXyzdataEval` 样条端点求导与双圆柱接缝 G1 传播；
    - `round` 新增 `propagate: "single" | "chain"`，并在圆角失败回执 `round_failure_summary` 透出 `open_tangent_chain_detected` 与 `missing_tangent_neighbor_ids`。
  - **`FEAT-212`（装配 `obb_corners_bounding_box_mm` 跨 CAD 包络对账口径）**：保持 `bounding_box_mm` 为精确紧致三角化顶点 AABB（经 Creo 10 旋转 45° 方块与 5.11° 圆柱实测验证零误差），同时在 `native/solid_bounds.h` 为装配新增 `obb_corners_bounding_box_mm`（组件 8 局部 AABB 角点世界变换并集，兼容 SolidWorks `GetBox` 旋转扩张口径）并透出至 `inspection_summary`。
  - **`FEAT-213`（权威固定位姿与非求解配合记录共存）**：新增 `assemble_component(placement="fixed_with_constraints")` 与 `component_constraints(preserve_fixed_pose=true)`，通过 `PRO_ASM_FIX` + `PRO_ASM_CONSTR_ATTR_INACTIVE` 在锁死权威 `transform_13` 零漂移的同时将配合持久化写入 Creo 装配树，并在组件检测中返回 `attributes` 与 `inactive`。
  - **`FEAT-214`（`creo-modeling` Skill 文档同步）**：将 `SKILL.md`、`round.md`、`assembly.md`、`lessons.md` 基线同步至 `0.99.0`，补齐 `edge_filter.near_point_mm` 准入规则、T PIPE 双圆柱相贯圆角配方、装配 OBB 对账口径、权威位姿配合记录、重名组件无需 ALIAS 复制及轮胎螺旋花纹参数（`points_per_turn=32` + `twist_segments=6`）。
- **验证证据**：重编 `creo_worker.exe` 成功（详见[发布记录](../validation/RELEASE-0.99.0.md)）；`ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py`（风格基线 + 离线契约 + 全量单元测试）全绿；`check_doc_links` / `check_backlog_counts` / `check_doc_drift` / `check_native_layout` 0 问题；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v099_rover_feedback_live.py` 3/3 通过（T PIPE R3 相贯圆角一次成功 `ΔV=+29.453 mm³`，旋转圆柱紧致/OBB 包络双口径精确闭合，`fixed_with_constraints` 与 `preserve_fixed_pose=true` 零位姿漂移保留 2 条非求解配合，`saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：本次更新 `native/` 多个文件并重编 `creo_worker.exe`（回调 DLL 与 `protk.dat` 无需变更），升级后需重启 MCP 服务并允许首次重编/复用 `creo_worker.exe`。公开工具仍为 130（默认 `compact` 暴露 20，向后兼容）。
- **未测范围**：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。
