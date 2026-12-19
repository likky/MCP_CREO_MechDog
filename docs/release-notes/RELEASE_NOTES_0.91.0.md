# MCP_CREO_MechDog 0.91.0 发布说明

上一版本：0.90.0（`v0.90.0`，提交 `4a1cf138`）。

- **适用场景**：汇总四旋翼无人机与 H-845 斯图尔特平台（74 顶层组件 / 170 叶子实例）在 0.90.0 上的实机复建反馈，修复倒角/圆角预检、零去料诊断、零匹配过滤器回滚与预览坐标系隐藏问题，并新增跨多面角度倒角自动参考面与统一边几何摘要。
- **缺陷修复**：
  - `BUG-313`：`extrude(mode="cut")` 零去料诊断补齐 `feature_extent_mm`、`extrude_tree_readback` 与活动零面特征重叠告警。
  - `BUG-314`：修复 `round(dry_run=true)` 预检超过 10 边静默截断、凹圆角估算 `-ΔV` 符号反、同面圆弧误报 `half_thickness_warning`、`round_failure_summary` 摘要缺项及 `sequential` 自动去重边对账。
  - `BUG-315`：修复 `chamfer` 内凹边预检 `+ΔV` 符号，新增同心环形台阶真实径向宽度 `radial_step_width_mm` 与 `concave_chamfer_exceeds_step_width` 警告（避免超宽内凹倒角静默失真）；倒角失败补齐 `propagate='chain'` 与 `revolve/extrude(mode='cut')` 引导；`on_reference_failure="skip_failed"` 现可跳过匹配 0 条边的 `edge_filter` 而不回滚整批计划。
  - `BUG-316`：清理 `creo_capabilities` 字段类型中泄露的 Pydantic `Annotated`/`BeforeValidator` 内存地址并精简 `transform_13` 描述使其在 140 字符预算内完整可读；`server.py` instructions 移除未在 `compact` 暴露的 `creo_check_update` 提示；`JpegOptions` 在指定 `view_matrix` 时省略默认 `"view":"isometric"` 回显；`summary_job` 直出 `preview_file` 与 `preview_status`。
- **功能增强**：
  - `FEAT-187`：`creo_inspect_model(detail="full", section=..., fields=[...])` 新增字段投影以显著压缩大边集载荷；`native/preview.h` 补齐 Creo 10 实际隐藏选项（`DISPLAY_COORD_SYS` 等）。
  - `FEAT-188`：升级 `.agents/skills/creo-modeling/` 至 `0.91.0`——修正 `visual_check.md` 中转置的 Y-up `view_matrix` 表，明确 `revolve.direction` 相对草图平面 `+normal` 的手性，补充内凹倒角超宽/多面角倒角/`skip_failed`/`dry_run` 回执路径与 H-845 实战经验。
  - `FEAT-189`：`chamfer(chamfer_type="distance_angle")` 支持 `reference_mode="sequential"` 下逐边 `angle_reference` 与 `angle_reference="auto_planar_neighbor"`（按每条边的邻接平面自动选择参考面，可选 `prefer` / `prefer_normal`）；`edges` 在原生与 Python 侧统一补充可读 `type_name` 与 `midpoint_mm`。
- **验证证据**：重编 `creo_worker.exe`（详见[发布记录](../validation/RELEASE-0.91.0.md)）；`ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过（116 C++ + 927 Python 文件，离线验收 3/3 通过）；全量单元测试 0 失败（报告绑定 `tools/package.py`）；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v091_h845_feedback_live.py` 5/5 通过（环形台阶 `approx_surface_width_mm=18.5` 告警、`+20,088.91 mm³` 正增量、6 边六角 25° 倒角 `ΔV=-229.715389 mm³` 与解析误差 `0.000000 mm³`、零匹配 `edge_filter` 跳过、36 条边 `type_name`/`midpoint_mm` 投影、Y-up 俯视图 `view_matrix_matches=true` 并目视确认）。
- **兼容性与升级说明**：含 C++ 原生变更，升级后须重新运行 `bridge.py build`（或安装脚本）更新 `creo_worker.exe` 并重启 MCP 服务；公开工具仍为 130（默认 `compact` 暴露 20），`creo_inspect_model` 与 `creo_export_model` compact 描述同步更新。
- **未测范围**：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照；实机验证覆盖本机 Creo 10.0.0.0。
