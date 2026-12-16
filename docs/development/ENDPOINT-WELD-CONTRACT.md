# 端点焊接契约（FEAT-039/W01）

## 范围

本契约冻结"端点焊接"的**策略层**：Python 负责端点配对、拒绝判定与回执，不模拟原生求解。
几何落地有两条路径：`endpoint_policy="weld"` 把配对计划（`weld_plan`）交给原生侧做坐标
规整，是否生效由原生回报；`snap_endpoints=true` 是 Python 侧的替代路线，在派发前按同一
配对改写请求端点。本文件于 2026-12-16 按当前实现同步，取代最初"`weld` 被明确拒绝、
`applied` 恒为 `false`"的口径；配对规则未变。

## 请求字段（草图创建与草图更新共用同一份定义）

| 字段 | 取值 | 含义 |
| --- | --- | --- |
| `endpoint_policy` | `report` / `reject` / `weld` | 默认 `report`：只报告配对证据，并自动改写不超过 `AUTO_MICRO_GAP_SNAP_MM`（1e-3 mm）的微缝；`reject`：存在可焊接配对时在排队前拒绝；`weld`：让原生侧闭合亚容差间隙 |
| `max_endpoint_move_mm` | 正数，可选 | 每端对称移动的上限（每端所需移动为 `gap/2`）。`weld` 省略时按保守默认 0.01 mm 处理，显式传入非正数、布尔或非有限值仍拒绝（BUG-283） |
| `snap_endpoints` | 布尔，可选 | Python 侧改写端点对，不能与 `endpoint_policy="reject"` 同用；移动量受 `max_endpoint_move_mm` 约束 |

省略 `closure_tolerance_mm` 时，`snap_endpoints` 或带 `max_endpoint_move_mm` 的 `weld` 会把候选搜索范围放宽到 `max(1e-4 mm, 2 × max_endpoint_move_mm)`，其余情况沿用 1e-4 mm 的聚类容差。

## 配对规则（按顺序）

1. 候选对：两条**不同**曲线端点间距落在聚类容差 `1e-4 mm`（闭合诊断尺度）内，且间距不为 0
   （完全重合的点本来就是一个点，不是候选）；
2. 唯一性：一个端点最多参与一个被接受的配对；同距并列时判为 `ambiguous_pair` 并拒绝，
   不做任意挑选；
3. 不跨环搭桥：按严格容差（`1e-9 mm`）把曲线连成链，只有**同一条链**的两端可以焊接，
   两条不同的链（两个环）之间一律拒绝（`separate_loops`）；
4. 圆弧守卫：两条圆弧必须同圆（圆心、半径一致）且扫角非零；在聚类容差下这一条已由端点
   接近蕴含，属于防止几何被改写的兜底检查；
5. 位移上限：每端所需对称移动为 `gap/2`，超过 `max_endpoint_move_mm` 的配对拒绝
   （`max_move_exceeded`）。

## 回执字段（`endpoint_weld`，随作业结果发布）

`policy`、`applied`、`applied_by`（`native` / `python_request_rewrite` / `python_request_rewrite_and_native`）、
`native_applied`、`threshold_mm`、`threshold_source`、`kernel_weld_bound_mm`、
`kernel_weld_bound_source`、`observed_kernel_weld_mm`、`candidate_pairs`、`accepted_pairs`、
`welded_pairs`、`refused_pairs`、`max_move_mm`、`max_residual_mm`、`failure_reason`、
`pairs`（≤20 条样本）、`refused`（≤20 条样本）、`weld_plan`（≤200 条，交原生侧的配对计划）、
`snap`（显式改写记录）、`native`（原生坐标规整回报：`applied_pairs`、`epsilon_mm`、
`max_residual_mm` 等）、`arc_endpoint_normalization` / `cocircular` / `arc_reseat` /
`arc_input_audit` / `max_geometry_move_mm`（BUG-241/242 的输入订正证据）、
`requested_geometry`（请求实体数与曲线数）、`actual_geometry`（改写后的几何摘要；无改写时为 `null`）。

`applied` 只在几何确实落地时为 `true`：原生回报 `applied_pairs>0`，或 Python 侧完成显式改写。
`weld` 未生效时 `failure_reason` 为 `native_pairs_skipped` 或 `no_native_pairs_applied`。

两个尺度必须分开读：`threshold_mm=1e-4` 是闭合诊断的聚类尺度，`kernel_weld_bound_mm=1e-9`
是已发布的原生草图 epsilon；2026-10-31 的反馈里内核实际焊接过 `8.215e-7 mm` 的间隙，
因此 `1e-9` 只是风险界，不是保证。**待标定**：可接受输入间隙与最大移动量。

## 当前边界

- 已交付：策略层与回执、创建与更新共用的策略、`reject` 的排队前拒绝、`weld` 的准入
  （策略层证明无法焊接的配对在建作业前拒绝）与原生坐标规整回报、显式 `snap_endpoints`
  的 Python 侧改写。
- 仍未标定：可接受输入间隙与最大移动量的校准阈值。`threshold_mm` 与
  `kernel_weld_bound_mm` 是诊断尺度，不是某一配对的焊接判据。
- 原案 gear10 的体积基准对比与“原默认调用路径”是否达标的判定，状态以
  [FEAT-039 工作卡](../work-items/FEAT-039.md) 为准。
