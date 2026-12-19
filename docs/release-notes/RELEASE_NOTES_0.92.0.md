# MCP_CREO_MechDog 0.92.0 发布说明

上一版本：0.91.0（`v0.91.0`，提交 `48a74665`）。

- **适用场景**：汇总 2026-12-19 火星车结构原型（17 零件 + 4 装配）与简易单级齿轮泵（11 零件 + 18 组件装配）两份实机测试反馈，彻底解决常量法向螺旋扫掠（`PRO_FRAME_CONST_Z_DIR`）、`Arc` 二次校验误报与旋转角丢失、`hole point_on_face` 反向法向诊断、会话能力可调用性统计、`startup_status` 瞬态检查提示与跨计划 `revolve` 镜像回放问题。
- **缺陷修复**：
  - `BUG-317`：修复 `Arc` 在 `sweep` / `helical_sweep` / `airfoil_sketch` 中因转发 `self.profile` 至 `SketchOp` 触发的 Pydantic 二次校验互斥误报（`center+start+end+dir` 与 `three_points` 不再误报冲突）；同步修复原生 `transform_entity_2d` 与 `reflect_entity_v` 中漏旋转 `start_angle`/`end_angle`（原仅查 `start_deg`/`end_deg`）及 `det < 0` 双重翻转补弧缺陷。
  - `BUG-318`：`native/generic_refs.cpp` 的 `point_on_face` 匹配失败时按距离输出最近 5 个候选平面（含 `id`、`dist_mm`、`in_box`、`normal`、`dot`），并在命中同平面但外法向相反（`dot <= -0.99`）时直接给出 `OPPOSITE outward normal` 反转提示。
  - `BUG-319`：`capability_pages._compact()` 将本会话实测通过的 `verified_in_session` family 从 `unverified` 提升为 `callable` 并计入 `callable_family_count`，同时新增 `submittable_family_count`（`callable + unverified`），消除冷启动/运行中 `callable_family_count=0` 对自动化客户端的误导。
  - `BUG-320`：`creo_startup.status()` 在 `checking` 阶段且底层 Toolkit 探测已连通（`recent_connected_probe.available=true`）时显式返回 `admission_open=true`、`recommended_action="proceed_or_wait"`、`estimated_remaining_seconds` 与无需 `retry=true` 的清晰引导。
- **功能增强**：
  - `FEAT-190`：`sweep` 新增 `constant_normal_direction`（映射 Creo 原生 `PRO_FRAME_CONST_Z_DIR` + `PRO_E_FRM_CONST_Z` + `PRO_FRAME_MIN`，与 `pivot_direction` 互斥），使截面法向恒定垂直于指定轴（如沿 Z 螺旋轨迹始终保持截面平行于 FRONT/XY 平面）；`helical_sweep` 新增 `frame_mode="constant_normal"` 与可选外部 `trajectory` 曲线直通，并在 `profile_frame_alignment` 不共面时给出可操作轴向诊断；同步更新 `helical_spring_and_fastener.md` 配方与 `creo-modeling` 手册。
  - `FEAT-191`：`Rectangle` 兼容 `center` + `width` + `height` 输入（自动归一化为 `min`/`max`）；`profile_diagnostics._arc_seat_advice` 为半径不一致圆弧直接给出可复制的 `suggested three_points` 推荐中点坐标；`edge_filter` 在 `merge_same_circle` 生效时额外报告 `merged_same_circle_count`。
  - `FEAT-192`：`native/generic_solid.cpp` 为 `revolve` 持久保存 `revolve_spec`，`native/mirror_draft_sweep.cpp` 优先解析 `extrude_spec`/`revolve_spec`（不再被 `revolve` 内部草图曲线抢先拦截），支持跨计划镜像已保存的 `revolve` 特征，并改善不可直接镜像特征（`sweep`/`pattern`）的等价替代指引。
- **验证证据**：重编 `creo_worker.exe`（详见[发布记录](../validation/RELEASE-0.92.0.md)）；`ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过；全量单元测试 0 失败（报告绑定 `tools/package.py`）；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v092_rover_gearpump_feedback_live.py` 3/3 通过（① `constant_normal` 螺旋扫掠 + `Arc(center+start+end+dir)` & `Arc(three_points)`：`frame_mode=constant_normal_dir`、`profile_frame_applied=true`、`section_normal=[0,0,1]`、`z_range_mm=[0.0, 12.5]` 零 Z 向超差；② `Rectangle(center/width/height)` + `hole point_on_face` 反向法向诊断出 `OPPOSITE outward normal` 及候选面、改外法向后钻孔成功；③ 跨计划 `revolve` 镜像体积精确翻倍 `2356.1945 -> 4712.3890 mm³`；均满足 `saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：含 C++ 原生变更，升级后须重新运行 `bridge.py build`（或安装脚本）更新 `creo_worker.exe` 并重启 MCP 服务；公开工具仍为 130（默认 `compact` 暴露 20）。
- **未测范围**：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照；实机验证覆盖本机 Creo 10.0.0.0。
