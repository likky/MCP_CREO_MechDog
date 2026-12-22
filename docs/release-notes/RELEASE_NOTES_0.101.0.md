# MCP_CREO_MechDog 0.101.0 发布说明

上一版本：0.100.0（`v0.100.0`，提交 `0af14616`）。

- **适用场景**：基于履带（节距 86 mm / 63 节 / 30 站 90 块胎面凸台）在 `0.100.0` 上的端到端 TXT-only 实机建模反馈，重点增强 `curve_array_extrude`（放宽路径点上限至 2000、不重叠切除默认单草图批处理、新增径向法向平面阵列与周期多站型 `station_profiles`）、补齐 `probe_points` 世界坐标区间与口径说明、精简 `creo_capabilities` 精确 op 匹配输出并澄清 `execute_plan` 25 s 排队回执层级，同步更新 `creo-modeling` 调用手册。
- **缺陷修复与新能力（`FEAT-217`、`BUG-336`、`FEAT-218`、`FEAT-219`）**：
  - **`FEAT-217`（`curve_array_extrude` 上限提升、单草图批处理与径向法向平面阵列）**：
    - `path_points` 上限由 500 提升至 **2000**（`2..2000`），并在 schema 与 `creo_capabilities` 显式写明折线弧长等分语义、局部坐标系约定（`+x` 切向、`+y` 左法向 `(-t_y, t_x)`）及超限重采样提示；同步修复 `_transform_2d_entity` 对三点弧的支持；
    - 新增 `batch_mode: "auto" | "single_sketch" | "per_instance"`（默认 `"auto"`）：平面模式下对不重叠的 `mode="cut"` 自动合并为 **1 张多轮廓草图 + 1 次 `extrude`**（2 个 op，不再把 63 站展开为 126 个独立 op 导致特征树与耗时线性膨胀）；传 `"single_sketch"` 可强制单草图，`"per_instance"` 保留逐站独立特征；
    - 新增 `plane_mode: "planar" | "radial"`（默认 `"planar"`）、`radial_side: "outer" | "inner" | "left" | "right"`、`radial_offset` 与 `station_profiles`（周期交替多组站型，如 `[甲型, 乙型]`）：自动在每站路径切向/法向/带宽三轴坐标系构造右手解析平面 `{origin, normal, u_axis, v_axis}` 并生成带 `draft_angle` 拔模的径向凸台阵列，履带胎面凸台无需再手算 30 组坐标系。
  - **`BUG-336`（`probe_points` 射线区间口径澄清与世界坐标直出）**：
    - `native/point_probe.cpp` 在保留向后兼容的 `material_intervals_mm`（沿单位射线相对探点的有符号偏移 `t`）与 `ray_hits_mm` 同时，顶层新增 `interval_basis="signed_offset_along_unit_direction_from_point_mm"` 与 `inside_solid_method="three_non_axis_ray_majority_vote"`，每个探点结果新增 `interval_origin_mm` 与 `material_intervals_world_mm`（`{start_mm, end_mm, offset_mm, length_mm}`），消除把偏移量误读为全局坐标的歧义。
  - **`FEAT-218`（`creo_capabilities` 精确 op 匹配精简回执与 `execute_plan` 排队指引）**：
    - `creo_capabilities` 新增 `verbose: bool = False`：当 `keyword` 精确命中 op 名（如 `keyword="sweep"`、`keyword="extrude"`、`keyword="curve_array_extrude"`）且未显式开启 `verbose=true` / `detail="full"` / 分页参数时，默认仅返回该精确 op 的完整 `fields` + `summary`、`matching_boundary_highlights` 与按名列出的 `related_operations`/`related_families`（单次回执体积从 ~14 KB 降至 ~2 KB），不再混入大段模糊家族散文；
    - `creo_execute_plan` / `creo_new_loft_part` 排队回执 `response_detail_note` 明确说明 `wait_seconds` 上限 25 s，运行中回执不含 `volume_mm3`/`bounding_box_mm`，终态通过 `creo_get_job(job_id=..., detail="summary")` 在 `result` 顶层读取。
  - **`FEAT-219`（`creo-modeling` Skill 手册同步）**：
    - 将 `SKILL.md`、`features.md`、`sweep.md`、`spec_parsing.md`、`visual_check.md`、`job_results.md` 基线同步至 `0.101.0`，补齐 `curve_array_extrude` 完整口径、`sweep` 闭环截面 `v` 基准换算 + `det=-1` 对齐 + `sample_points_world_mm` 验算、`probe_points` 偏移/世界坐标判读与无图探点组合矩阵，以及 `execute_plan` 25 s 上限与 `summary` 字段层级说明。
- **验证证据**：重编 `creo_worker.exe` 成功（详见[发布记录](../validation/RELEASE-0.101.0.md)）；`ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py`（风格基线 + 离线契约 + 全量单元测试）全绿；`check_doc_links` / `check_backlog_counts` / `check_doc_drift` / `check_native_layout` 0 问题；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v0101_track_feedback_live.py` 全项通过（621 点闭环路径 24 站窗口切除自动合并为 2 op，体积降幅 `-92160.00 mm³` 与理论值误差 `0.000 mm³`；8 站甲/乙交错 `plane_mode="radial"` + 15° 拔模凸台净增 `+13053.27 mm³` 单实体并合；`probe_points` 返回 `interval_basis`、`interval_origin_mm` 与精确的 `material_intervals_world_mm` `[-30, +30]`，全部 `saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：本次更新 `native/point_probe.cpp` 并重编 `creo_worker.exe`（回调 DLL 与 `protk.dat` 无需变更），升级后需重启 MCP 服务并允许首次重编/复用 `creo_worker.exe`。公开工具仍为 130（默认 `compact` 暴露 20，向后兼容）。
- **未测范围**：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。
