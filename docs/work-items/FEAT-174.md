# FEAT-174：`sweep` 枢轴方向与框架对齐、`helical_sweep` 自动分块回执、`summary` 顶层质心及 `creo-modeling` 螺纹指南

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.82.0

## 变更内容

1. `SweepOp` / `native/mirror_draft_sweep.cpp`：暴露 `pivot_direction`（原生 `PRO_FRAME_PIVOT_DIR` + `PRO_FRAME_CONSTANT` 零扭转框架）与 `profile_frame`（世界轴向 2D 截面确定性正交对齐）。
2. `HelicalSweepOp` / `sketch_primitives.py`：支持 `frame_mode="constant_axis"|"normal_to_trajectory"`（默认 `constant_axis`）与 `auto_chunk=True` 相位连续分块，每个扫掠 op 附带 `helical_sweep` 采样/弦高误差元数据。
3. `bridge_parts/job_compact.py`：`detail="summary"` 顶层 `result` 新增 `center_of_gravity_mm`（取自 `inspection_summary.center_of_gravity`，缺失时不伪造）。
4. `capabilities_parts/families_surface.py` 与 `.agents/skills/creo-modeling/`（`SKILL.md`、`references/sweep.md`、`references/lessons.md`）：同步 `sweep` 框架纠正、`helical_sweep` 真实 3D 螺纹配方（外缘越过表皮 +0.02～0.05 mm、外圆柱残面积验收红线、自动分块回执）及 gripper v1.8 正面多闭环/圆角/锯齿阵列经验。

## 验证证据

- 单测：`tests/unit/test_bug298_feat174_helical_sweep_summary.py` 覆盖 `constant_axis`、360 圈自动分块、斜轴辅助基准面、截断回执、`compact` 保护键与 `summary` 顶层质心。
- Creo 10 实机：见 `BUG-298`（jobs `fc5911bf…` / `0cb1794c…` 及独立复测 `p01_screw_v4` `4974fc8c…` / `gripper_asm` `54e47639…`，`summary` 均直出 `center_of_gravity_mm`、`compact` 保留 `sweep_geometry.section_frame` 与 `helical_sweep`）。
- 剩余未测：Creo 9/12.4、WorkBuddy 黑盒验收。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s05_plate_hole_summary_and_compact_dedup`、`s21_helical_sweep_constant_axis_thread`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
