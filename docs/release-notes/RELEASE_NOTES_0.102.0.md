# MCP_CREO_MechDog 0.102.0 发布说明

上一版本：0.101.0（`v0.101.0`，提交 `8dfc9206`）。

- **适用场景**：基于简易机械爪夹具（11 零件 + 25 实例总装）在 `0.101.0` 上的端到端 TXT-only 实机建模反馈，重点修复 `sweep` 起扫端反转导致 `profile_frame` 静默不对齐错位的高危缺陷、补齐零件替换后的装配原地刷新与同名装配覆盖能力、修复 `probe_points` compact 回执丢失并扩展至装配体根坐标系跨组件探点、增强 `full_round` 支持 `edge_filter`/对称孪生边自动配对与多组 `references[]`，同步更新 `creo-modeling` 调用手册。
- **缺陷修复与新能力（`BUG-337`、`FEAT-220`、`BUG-338`、`FEAT-221`、`FEAT-222`、`FEAT-223`）**：
  - **`BUG-337`（`sweep` `profile_frame` 不在实际截面平面内时快速失败回滚 + `trajectory_reversed` 回执）**：
    - 当显式传入 `profile_frame` 但不在 Creo 实际起扫端截面平面内（`reason="requested_frame_not_in_section_plane"`，常见于 Creo 从草图链另一端起扫）时，不再静默按默认帧生成错位 90° 的合法实体；执行器直接失败回滚，并在报错与 `sweep_geometry` 中输出实际 `section_frame`（`origin_mm`/`normal`/`u_axis`/`v_axis`）与 `trajectory_reversed`，便于调用端一步对齐重试；
    - 正常完成回执亦输出 `trajectory_reversed`、`trajectory_start_point_mm` 与 `trajectory_end_point_mm`。
  - **`FEAT-220`（同名装配覆盖创建与零件替换后装配原地重绑刷新）**：
    - `creo_new_assembly` 新增 `replace_if_exists: bool = False`，支持覆盖同名会话装配；
    - `creo_regenerate` / `SimpleOp` 新增 `rebind_by_name: bool = False` 与 `component_source_overrides: dict[str, str] | None`（自动启用 `reload_components=true`），当子零件经 `replace_if_exists=true` 重建产生新 `model_id` 时，可在已有装配上原地重绑并刷新所有实例快照（同步更新 `aliases.source_model_id`），完整保留全部位姿与配合约束。
  - **`BUG-338`（`probe_points` compact 回执直出）**：
    - 将 `probe_points` 纳入 `results/field_tiers.py`（`essential`）与 `compact_sections.py`（`OPERATION_KEYS`），`compact` 回执直接保留 `probe_points` 结果与世界坐标区间，不再静默丢弃。
  - **`FEAT-221`（`probe_points` 支持装配体根坐标系跨组件只读探点）**：
    - 放开装配模型只读 `probe_points` 准入，`native/point_probe.cpp` 在 `PRO_MDL_ASSEMBLY` 上递归遍历所有活跃叶零件并通过 `ProAsmcomppathTrfGet(..., PRO_B_FALSE)` 将查询点与射线逆变换到各组件局部系求交，返回 `inside_solid`、`on_boundary`、`hit_components` 与跨组件合并后的 `material_intervals_mm`/`material_intervals_world_mm`。
  - **`FEAT-222`（`full_round` 支持 `edge_filter`、对称孪生边自动配对与多组 `references[]`）**：
    - `round(surface_type="full_round")` 支持在 `edges` 内使用 `edge_filter`（匹配 2 条边构成一组，或匹配 `2k` 条对称端面孪生边时按共享平面最近边对自动配对展开为 `k` 组），并允许 `references[]` 传入多组边对/三面组与 `reference_mode="sequential"`。
  - **`FEAT-223`（`creo-modeling` Skill 手册同步）**：
    - 将 `SKILL.md`、`sweep.md`、`spec_parsing.md`、`visual_check.md`、`round.md`、`assembly.md`、`lessons.md` 基线同步至 `0.102.0`，补齐 `sweep` 起扫端反转检查、贴面凸台先精确试建防装配干涉、`obb_corners_bounding_box_mm` 对账案例、装配 `probe_points`、`full_round` 选边与装配重绑指南。
- **验证证据**：重编 `creo_worker.exe` 成功（详见[发布记录](../validation/RELEASE-0.102.0.md)）；`ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py`（风格基线 + 离线契约 + 全量单元测试）全绿；`check_doc_links` / `check_backlog_counts` / `check_doc_drift` / `check_native_layout` 0 问题；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v0102_claw_feedback_live.py` 3/3 全项通过（全部 `saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：本次更新 `native/mirror_draft_sweep.cpp`、`native/assembly_constraints.cpp`、`native/point_probe.cpp`、`native/generic_round.cpp` 并重编 `creo_worker.exe`（回调 DLL 与 `protk.dat` 无需变更），升级后需重启 MCP 服务并允许首次重编/复用 `creo_worker.exe`。公开工具仍为 130（默认 `compact` 暴露 20，向后兼容）。
- **未测范围**：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。
