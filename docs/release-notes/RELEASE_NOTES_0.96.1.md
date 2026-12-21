# MCP_CREO_MechDog 0.96.1 发布说明

上一版本：0.96.0（`v0.96.0`，提交 `e2af9dfb`）。

- **适用场景**：基于 2026-12-21 火星车结构原型（TXT v1.5，17 零件 + 4 装配）在 `0.96.0` 上的端到端 TXT-only 实机建模反馈，修复 `helical_sweep(frame_mode="constant_normal_follow_axis")` 多段共面接缝布尔再生失败并补齐截面基回执，在 `creo_capabilities` 补充高频嵌套字段最小合法示例，并同步更新 `creo-modeling` 手册。
- **缺陷修复**：
  - `BUG-330`：修复 `helical_sweep(frame_mode="constant_normal_follow_axis")` 在实体/切除模式下多段相邻子扫掠因内部接缝精确共面（零重叠）导致的布尔合并再生失败（如带 R0.2 倒角截面的 6 段扫掠在第 2 段 `HS_TREAD_C1` 报 `protrusion: unregenerated`）——在 `src/creo_mechdog/sketch_primitives.py` 中对 `c > 0` 内部接缝自动引入 `<=0.02 mm` 轴向微小重叠（首段起点与末段终点保持绝对零超界）；同时在 `constant_normal` 与 `constant_normal_follow_axis` 回执中显式输出 `profile_frame_base_u_axis`、`profile_frame_base_v_axis`、`profile_frame_source`（`explicit` / `world_xy_default` / `local_uv_default`）与 `segment_overlap_mm`。
- **功能增强**：
  - `FEAT-208`：在 `creo_capabilities`（通过 Pydantic 字段描述）补齐 `revolve.axis`（首选草图 `centerline` 与 `sketch_points` 的 `start_mm`/`end_mm`）、`mirror.plane`（dict 格式示例）、`datum_axis.references`（两平面交线示例）与 `helical_sweep.profile_frame`（Z 平行轴省略时默认世界 XY 而非 `local_u/v`）的精炼合法示例（≤135 字符，compact 截断下完整可见）。
  - `FEAT-209`：同步更新 `.agents/skills/creo-modeling/`（基线升至 `0.96.1`）：在 `references/sweep.md` 补齐 `constant_normal_follow_axis` 默认世界 XY 截面基与内部微重叠机制；在 `references/sketch.md` 强调新建回转草图优先直接写 `centerline`；在 `references/assembly.md` 明示 `P_root = A·P_local + T` 行主序 9 元矩阵对应 `rotation_convention="column"`；在 `references/lessons.md` 追加本次实测经验。
- **验证证据**：纯 Python / Schema / Skill 变更，原生 `creo_worker.exe` 与 DLL 零改动（详见[发布记录](../validation/RELEASE-0.96.1.md)）；`ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 通过；全量单元测试 5827 项 0 失败（报告绑定 `tools/package.py`）；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_bug330_helical_profile_frame_live.py` 1/1 通过（显式 `profile_frame` + `twist_segments=6` + 10× `axis_pattern` + 同计划 `mirror` 一次通过，`z=[-12.5, 12.5]`、`max_xy=25.6752 mm`、`saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：纯 Python 与文档更新，无需重新编译 `creo_worker.exe` 或重注册 Creo 插件；升级代码后重启 MCP 服务即可生效。公开工具仍为 130（默认 `compact` 暴露 20，工具面与黄金快照零破坏）。
- **未测范围**：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照。
