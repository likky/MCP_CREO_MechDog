# FEAT-169：b_spline.through_points 端点切矢插值、surface_filter.normal 默认有向匹配、circle.diameter 别名与 creo-modeling Skill 同步

分类：**观察中** · 优先级：P1 · 目标版本：0.80.0

来源：2026-12-15 指甲刀全件 0.79.0 复建反馈 `2026-12-15_CREO_0.79.0_核心问题.md`（P1-1、P2-1、P2-2、P3-1、P3-3）

## 问题与目标

1. `b_spline.through_points` 缺少端点切矢约束，3 点段显式写 `degree=3` 直接报错且错误信息未引导省略 `degree` 或降阶；`bspline_fit_and_fairness` 对 `parametrization="uniform"` 存在参数步长偏差。
2. `creo_inspect_model(detail="full", section="surfaces", surface_filter={"type":"plane","normal":...})` 使用 `abs(dot)` 不区分法向正负，同时返回反向平行面，圆角按面选 id 易误选。
3. `circle` 草图实体仅接受 `radius`，传 `diameter` 被准入拒绝且缺字段报错未列全必填项。
4. `creo-modeling` Skill 基线版本与 `round.md` 示例字段（`radius` vs `size`）及满板厚退化圆角验收口径需同步。

## 实现

1. `src/creo_mechdog/sketch_primitives.py` / `schemas/entities.py` / `schema.py`：`BSpline` 新增可选 `start_tangent`/`end_tangent`（Piegl & Tiller §9.2.2 端点一阶导数约束，3 点 + 双切矢可精确构造 5 控制点 `degree=3` clamped B-spline），补全超阶引导文案并修复 `bspline_fit_and_fairness` 的 `uniform` 步长计算；`overshoot_warning` 与 `BSPLINE_FAIRNESS_WARNING` 改为按实际采样曲线 `curve_overshoot_mm` 判定（保留 `bbox_overshoot_mm`），消除带端点切矢的合法曲线误报。
2. `src/creo_mechdog/profile_diagnostics.py`：非有理 `b_spline`（提供 `control_points` 且无 `weights`）纳入解析轮廓采样，使 `b_spline`/`b_spline.through_points` 闭合草图同样输出 `profile.analysis="complete"`、`area_status="complete"` 与 `section_area_agreement`。
3. `src/creo_mechdog/model_queries.py` / `server_parts/tools_inspection.py`：`surface_filter.normal` 默认改为有向匹配（`normal_directed=true`），新增可选 `normal_directed: bool`（传 `false` 恢复双向平行匹配），`axis` 保持无向。
4. `src/creo_mechdog/schemas/entities.py`：`Circle` 新增 `diameter` 别名（与 `radius` 互斥，自动折算 `radius = diameter / 2`），缺必填项时明确提示 `Required: name, center, radius (or diameter)`；`Arc` 误传 `diameter` 时给出 `radius` 提示。
5. `.agents/skills/creo-modeling/`：同步更新 `SKILL.md`、`references/round.md`（示例统一 `size`、更新 `compact precheck`、`normal_directed` 与满板厚退化圆角验收口径）、`references/sketch.md`、`references/job_results.md` 与 `references/lessons.md`。

## 验证证据

- 离线单测：`tests/unit/test_bug293_feat169.py`（12/12 通过），联合 `test_t06_multi_contours.py`、`test_feedback0355_p0.py`、`test_feedback0390_fixes.py`、`test_bug278_feat156_nailclipper_fixes.py` 共 64/64 通过；`ruff check` / `ruff format --check` 全部 0 告警。
- Creo 10 实机验证（2026-12-15）：
  - job `5f570db7057b4fd3a7f6abbb780a4902` & `45a5d71797d948f78357e62d8f608b91`（`saved_file_reloaded_and_verified=true`）：3 点三次 `b_spline(through_points, start_tangent, end_tangent)` 在 `dimensioning="auto"` 下刚体求解 `geometry_deviation.max_deviation_mm = 1.22e-18 mm`，`section_area_agreement` 输出 `analytic_mm2=671.291934` vs `kernel_mm2=671.287939`（`delta_pct=-0.0006%`, `status="ok"`），且无 `BSPLINE_FAIRNESS_WARNING` 误报；`circle(diameter=6.0)` 贯穿切除 `material_delta_mm3 = -282.7433 mm³`（14 位一致）。
  - `creo_inspect_model(detail="full", section="surfaces", surface_filter={"type":"plane","normal":[1,0,0]})` 仅命中 `+X` 面 `[67]`，`normal=[-1,0,0]` 仅命中 `-X` 面 `[63]`，`normal_directed=false` 命中双面 `[63, 67]`。
- WorkBuddy 黑盒验收（2026-12-15，`2026-12-15_CREO_0.79.0_修复验收.md`）：P04 上夹按 TXT 型值点用 `b_spline` 重建（job `947b9685…`），体积 1156.155（−0.123%）、面积 2226.890（−0.006%）、质心偏差 0.059 mm（≤0.1 mm）三项同时达标。
- 未测范围：Creo 9/12.4、Git 提交与 Release 发版（当前保留在工作树待用户确认）。

- 2026-12-17 DEV-138 收敛：目标版本 v0.80.0 已交付；剩余缺口仅剩其他 Creo 版本实机对照（无未实现子功能、无缺失外部原件/夹具、无本机未验证项）；按项目规则“不要求双版本验收，收到反馈再跟进”转**观察中**；触发条件=收到 Creo 9/11/12.4 实际反馈时再跟进。
