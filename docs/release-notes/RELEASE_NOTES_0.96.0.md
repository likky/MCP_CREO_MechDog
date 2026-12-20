# MCP_CREO_MechDog 0.96.0 发布说明

上一版本：0.95.0（`v0.95.0`，提交 `b5860b91`）。

- **适用场景**：基于 2026-12-20 火星车结构原型（TXT v1.5，17 零件 + 4 装配）在 `0.95.0` 上的完整端到端实机建模反馈，补齐螺旋扫掠随轴旋转帧模式、螺旋反向轴 `start_direction` 与局部基准回执、同计划 `helical_sweep` 与其 `axis_pattern` 的 `mirror` 自动展开、首特征 `sweep` 孤立空体自动清理，以及 `creo-modeling` 手册补全。
- **功能增强**：
  - `FEAT-205`：`helical_sweep` 新增 `frame_mode="constant_normal_follow_axis"` 与可选 `twist_segments`（1..32，默认按每 8° 分段），将螺旋拆分为多段相位连续的 `constant_normal` 子扫掠并按各段中点角绕螺旋轴旋转 `profile_frame`，在保持起止端面严格平齐（如 `Z=±12.5` / `Z=0`）的同时显著消除大跨度螺旋花纹/斜筋的径向外飘（火星车轮胎 45° 人字花纹径向外飘由 +0.94 mm 降至 +0.17 mm），且自动兼容下游 `axis_pattern` 与 `mirror`。
  - `FEAT-206`：`helical_sweep` 新增可选 `start_direction: [dx, dy, dz]` 参数（投影至垂直于 `axis` 的平面作为 0° 参考基，彻底消除 `axis=[0,0,-1]` 反向轴下 `v = axis × u = -Y` 的左手翻转歧义），并在所有 `helical_sweep` 回执中显式输出 `local_u_axis`、`local_v_axis`、`axis_unit`、`start_point_mm`、`end_point_mm`。
  - `FEAT-207`：同步更新 `.agents/skills/creo-modeling/`（基线升至 `0.96.0`）：在 `references/features.md` 补充 `revolve` 含圆弧/浅弧草图应首选草图内 `centerline`（避免 `sketch_points` 触发 `REVOLVE_SKETCH_POINTS_DISTORTED`）与 `mirror` 支持 `helical_sweep` 阵列说明；在 `references/sweep.md` 补充 `constant_normal_follow_axis` 与反向轴 `start_direction` 规则。
- **缺陷修复**：
  - `BUG-328`：修复同计划内 `mirror` 无法展开 `helical_sweep` 及以 `helical_sweep` 为 leader 的 `axis_pattern` 的缺陷——在 `generic_bridge.py` 中将 `expand_helical_sweep_ops` 提前至 `adapt_feature_mirrors` 之前运行（并自动映射多段 `helical_sweep` 的下游 `axis_pattern`/`mirror` 引用），同时更新 `plan_mirror.py` 过期报错文案以准确列出全部受支持操作。
  - `BUG-329`：修复空白零件以 `sweep(mode="add", new_body=false)` 作为首个实体特征时残留 1 个 `without_material` 孤立空体（`counts.bodies=2`）的缺陷——在 `native/mirror_draft_sweep.cpp` 中复用 `ProSolidBodyDelete` 安全清理空默认体并重再生，保持单实体 `counts.bodies=1`、`without_material=0`。
- **验证证据**：重编 `creo_worker.exe`（详见[发布记录](../validation/RELEASE-0.96.0.md)）；`ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 通过；全量单元测试 0 失败（报告绑定 `tools/package.py`）；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v096_rover_feedback_live.py` 2/2 通过（首特征 90° 弯头扫掠 `bodies=1, without_material=0, vol=13259.6612 mm³`；轮胎 `constant_normal_follow_axis(twist_segments=4)` + `start_direction=[-1,1,0]` + 10× `axis_pattern` + 同计划 `mirror` 一次通过，`max_xy=25.7398 mm`、`z=[-12.5, 12.5]`，全流程 `saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：含 C++ 原生变更，升级后须重新运行 `bridge.py build`（或安装脚本）更新 `creo_worker.exe` 并重启 MCP 服务；公开工具仍为 130（默认 `compact` 暴露 20，工具面与黄金快照零破坏）。
- **未测范围**：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照。
