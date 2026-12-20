# MCP_CREO_MechDog 0.94.0 发布说明

上一版本：0.93.0（`v0.93.0`，提交 `8bd65d39`）。

- **适用场景**：基于 2026-12-20 火星车结构原型（TXT v1.5，特别是 P17 轮胎）0.93.0 全链路实机验收反馈，打通 `sweep` / `axis_pattern` 的特征级镜像回放、显式化扫掠截面坐标映射、统一 `helical_sweep` 与 `sweep` schema、修复删除特征后孤立空体累积、改善 `force_new_session` 多会话恢复诊断、自动清理草图近零长度退化线段，并完善 `loft`/`surface_loft` 不可用说明与 `creo-modeling` 手册。
- **功能增强**：
  - `FEAT-195`：`mirror` 特征级镜像回放扩展支持 `sweep`（沿 `curve_from_points` 或草图轨迹，自动反射 3D 轨迹、`profile_frame` 与 2D 截面实体）与 `axis_pattern`（递归镜像源特征 + 反射阵列轴/手性方向），同计划展开（`plan_mirror.py`）与跨计划持久回放（`native/mirror_draft_sweep.cpp`、`native/spatial_curve.cpp`、`native/placement.cpp`）均已打通；P17 `n13` 可直接镜像 `n12`（10× 螺旋花纹阵列），不再需要手工重写 `n9m`/`n11m`/`n12m`。
  - `FEAT-196`：`sweep` 回执 `sweep_geometry` 显式输出 `section_frame.origin_mm`、`u_world`、`v_world`、`normal_world` 与 `profile_point_to_world_mapping`（含公式 `P_world = origin_mm + u * effective_u_world + v * effective_v_world`、`frame_rotation_along_path` 明确说明 `PRO_FRAME_CONST_Z_DIR + PRO_FRAME_MIN` 为平行平移不绕法向旋转，以及前 3 个轮廓顶点的世界坐标 `sample_points_world_mm`）。
  - `FEAT-197`：草图 preflight（`endpoint_welding.py`、`static_preflight.py`、`schemas/sketch.py`）新增 `repair_degenerate_segments` 与默认自动微段清理，自动剔除近零长度退化直线段（如 TXT P17 `n5` 的 `0.000175 mm` 线段 `l7`）并桥接相邻端点（优先对齐圆弧端点，不破坏圆弧几何），同时发出 `DEGENERATE_SEGMENT_REMOVED` 告警；`endpoint_policy="reject"` 保持原样拒绝语义。
  - `FEAT-198`：`capabilities._attach_usable_now` 对 `usable_now=false` 的能力族（如 `loft`/`surface_loft`）自动补充可读 `unusable_reason` 说明原因与替代路线，并同步更新 `.agents/skills/creo-modeling/` 手册至 `0.94.0`。
- **缺陷修复**：
  - `BUG-323`：统一 `helical_sweep` 与 `sweep` 参数 schema，`HelicalSweepOp` 正式接受 `constant_normal_direction`、`pivot_direction`、`profile_frame`（含互斥校验）并在 `expand_helical_sweep` 中正确透传。
  - `BUG-324`：`feature_state(action="delete")` 新增 `clean_orphan_bodies: bool = True`（默认开启），删除特征并再生后自动调用 `ProSolidBodyDelete` 清理残留的 `PRO_BODY_STATE_NO_CONTR_FEAT` / `PRO_BODY_STATE_NO_GEOMETRY` 孤立空体（至少保留 1 个实体 body，若默认体为空则先切换默认体），回执返回 `cleaned_orphan_body_count` / `cleaned_orphan_body_ids`。
  - `BUG-325`：修复 `creo_startup.py` 中 `force_new_session=true` 在 Windows 上因单个 Creo 实例同时产生 `parametric.exe` + `xtop.exe` 两个进程导致 `launched_process` 丢失（原仅识别 `len(fresh) == 1`）的问题，并在 `_stale_session_diagnosis` 中明确提示旧进程仍在 `nmsd` 注册时可能触发 `-36` 多会话歧义的恢复路径。
- **验证证据**：重编 `creo_worker.exe`（详见[发布记录](../validation/RELEASE-0.94.0.md)）；`ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过；全量单元测试 0 失败（报告绑定 `tools/package.py`）；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v094_rover_p17_live.py` 3/3 通过（① 完整 P17 轮胎保留原始 `l7` 退化段、采用统一 `helical_sweep` 并跨计划直接 `mirror` `n12`，实测 `volume_mm3=22274.8764` 对比目标 `22268.8824` 误差 `+0.027%`，`body_counts={objects:2, with_material:2, without_material:0}`，`z_range=[-12.5, 12.5]`，`sample_points_world_mm` 与 TXT n10 精确吻合，`saved_file_reloaded_and_verified=true`；② 同计划 `sweep` + `axis_pattern` 镜像一次成功；③ 连续 3 轮 `feature_state(delete)` + `new_body` 重建每轮精确清理 1 个孤立空体，最终保持 `objects=2, without_material=0`）。
- **兼容性与升级说明**：含 C++ 原生变更，升级后须重新运行 `bridge.py build`（或安装脚本）更新 `creo_worker.exe` 并重启 MCP 服务；公开工具仍为 130（默认 `compact` 暴露 20）。
- **未测范围**：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照；实机验证覆盖本机 Creo 10.0.0.0。
