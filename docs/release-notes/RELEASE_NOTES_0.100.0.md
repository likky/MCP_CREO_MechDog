# MCP_CREO_MechDog 0.100.0 发布说明

上一版本：0.99.0（`v0.99.0`，提交 `62a33168`）。

- **适用场景**：基于四旋翼无人机（TXT v1.4，11 零件 + 24 实例总装）在 `0.99.0` 上的端到端 TXT-only 实机建模反馈，重点修复大半径凹圆角退化重叠拦截与连锁诊断、`body_pattern` 多实例 `flex_move` 指数翻倍失败、薄板孪生边 `degenerate_full_round` 误判，补齐 `edge_filter` 长度容差回执、报错格式示例与 `creo_capabilities` 关键字分页，并同步更新 `creo-modeling` 调用手册。
- **缺陷修复与新能力（`BUG-333`、`BUG-334`、`BUG-335`、`FEAT-215`、`FEAT-216`）**：
  - **`BUG-333`（大半径凹圆角退化重叠拦截与连锁诊断修复）**：
    - `round dry_run` 新增对向凹谷与超宽凹圆角重叠检测 `detect_concave_fillet_overlap_risks`，在 `radius_feasibility_warnings` 输出高严重度 `kind="concave_fillet_overlap_risk"`（`severity="error"`、`limiting_geometry_mm`、`max_feasible_size_mm`），并在 `precheck` 透出 `concave_overlap_risk=true`；
    - `generic_round.cpp` 在单特征与逐边圆角创建后增加实体质量属性与新建面求值完整性自检，若圆角导致退化几何直接回滚并报 `degenerate_round_geometry`；
    - `generic_solid.cpp` 与 `cut_diagnostics.h` 在切除前后校验 `ProSolidMassPropertyWithDensityGet`，失败时明确报实体几何退化而非误导为“零去料”，活动切除与实体包络重叠但体积未变时标注 `possible_geometry_degeneracy=true`；
    - `stl_export_io.h` 在 `stitch: cannot form a boundary cycle` 失败时附带未闭合边界边数 `open_boundary_edges`、卡死顶点锚点坐标 `anchor_mm` 及大半径圆角排查提示。
  - **`BUG-334`（`body_pattern` 多实例 `flex_move` 原面快照修复）**：
    - 修复 `body_pattern`（`count >= 3`）展开为多条 `geometry_transform(keep_original=true)` 时因 `PRO_FEAT_FLEXMOVE` 累加到同一实体导致后续步骤面数指数翻倍（`10 → 20 → 40`）并触发 `BP_DISC_B3 unregenerated` 的缺陷；改为按 `surface_snapshot_group` 一次性快照原实体面 ID 列表，圆周 4×90° 与线性 3× 阵列均精确按 1× 原面复制；若极复杂实体仍失败则提示改用特征级 `axis_pattern`/`linear_pattern`。
  - **`BUG-335`（薄板孪生边 `degenerate_full_round` 容差收紧与 `full_round` 引导）**：
    - 将 `find_all_degenerate_full_round_pairs` 间隙判据收紧至 `gap <= 0.005 mm`（5 µm），消除 2.54 mm 厚板加 R1.26（留 0.02 mm 平边）误判 `degenerate_full_round`，同时保持 R1.27 准确命中并将开放端面等半径边对 `surface_type="full_round"` 建议置顶。
  - **`FEAT-215`（`edge_filter` 长度容差回执、报错示例与 `creo_capabilities` 关键字分页）**：
    - `edge_filter_matches` 新增 `tolerance_mm`、`effective_length_window_mm`（`length_range_mm` 双向扩窗区间）与 `matched_length_range_mm`，开启 `propagate_tangent_chain` 且 `expected_count` 不符时在报错中标明 `seed_matched_count`；
    - `creo_erase_session_models` 的 `targets` 校验报错附最小元素示例 `[{"name": "part_name", "model_type": "part"}]`；`feature_state` 依赖不足报错明确提示可直接复制 `suggested_targets` 一次提交；
    - `creo_capabilities(category=..., keyword=..., limit=..., cursor=...)` 支持分页返回 `pagination.next_cursor` 并把精确 op 名匹配排在首位（如 `keyword="round", limit=1` 返回单 op 完整字段不截断）。
  - **`FEAT-216`（`creo-modeling` Skill 手册同步）**：
    - 将 `SKILL.md`、`round.md`、`assembly.md`、`visual_check.md`、`lessons.md` 基线同步至 `0.100.0`，补齐大半径凹圆角退化预警、`transform_13` 行向量约定与不对称判别点验算、无图环境下 `component_bounds` 紧 AABB + 判别点替代闭环、`body_pattern` 修复说明与 `edge_filter` 长度容差语义。
- **验证证据**：重编 `creo_worker.exe` 成功（详见[发布记录](../validation/RELEASE-0.100.0.md)）；`ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py`（风格基线 + 离线契约 + 全量单元测试）全绿；`check_doc_links` / `check_backlog_counts` / `check_doc_drift` / `check_native_layout` 0 问题；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v0100_drone_feedback_live.py` 3/3 通过（正交圆柱 R80 凹圆角 `dry_run` 检出 `concave_overlap_risk=true` 与 12 条 `concave_fillet_overlap_risk` 告警并回执 `effective_length_window_mm`/`matched_length_range_mm`；`body_pattern` 圆周 4× 体积 `8000.000 mm³`、线性 3× 体积 `3000.000 mm³`；2.54 mm 厚板 R1.26 不再误报、R1.27 准确告警、`full_round` 边对一次成功 `2018.154755 mm³` 解析零误差，全部 `saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：本次更新 `native/` 多个文件并重编 `creo_worker.exe`（回调 DLL 与 `protk.dat` 无需变更），升级后需重启 MCP 服务并允许首次重编/复用 `creo_worker.exe`。公开工具仍为 130（默认 `compact` 暴露 20，向后兼容）。免常驻回调已有零件直接放样与 `creo_new_loft_part` 端相切控制受 PTC C TOOLKIT API 边界限制，继续在 `FEAT-094`/`FEAT-101` 追踪。
- **未测范围**：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。
