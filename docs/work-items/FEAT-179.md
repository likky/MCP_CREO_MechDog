# FEAT-179：check_interference 干涉对象直出业务身份

分类：**开发者黑盒已过，WorkBuddy 待抽检**（2026-12-17）。类型：功能。优先级：P1。目标版本：0.87.0。登记日期：2026-12-17。

来源与关联：2026-12-17 gripper 反馈 §二.3（6 对干涉仅见 `C_CDDABB2A10624613_1` 等 Creo 内部拷贝名）；关联 FEAT-023/T09A（`component_identity` 业务身份投影）、BUG-276（`CHECK_INTERFERENCE_KEYS` compact 保留）。

## 问题或目标

已证实现象：`check_interference`（`pro_fit_exact`）在总装 `grp_asm_gripper` 上准确检出 6 对干涉（总体积 185.7306 mm³），但 `interferences[]` 的 `part_1`/`part_2` 只带 `component_path` 与内部临时拷贝名 `model_name`，调用方必须再全量翻 `creo_inspect_model(section="component_bounds")` 手动按 `feature_id == component_path[0]` 反查，才能知道是 `i002 ↔ i003`（45.055 mm³）等哪两个业务实例在干涉。

预期行为：复用 `component_identity` 的严格绑定规则（model_identity+feature_id，绝不跨模型误绑），每对干涉项直接携带 `label`、`source_model_id`、`source_revision`、`label_state`；嵌套子装配路径只出顶层归属且 `label=None`，保留原 `component_path` 与 `model_name`。

## 范围

- **包含**：`component_identity.py` 新增干涉对象装饰函数；`generic_bridge.py` 作业结果注释链接入，使 `creo_check_interference` 与 `creo_execute_plan(operations=[{"op":"check_interference"}])` 两入口同时生效；核对 `job_projection.py` `CHECK_INTERFERENCE_KEYS` 在 compact 下完整保留新增字段。
- **不包含**：`aabb_overlaps`（AABB 回退对）的身份装饰；native 输出格式改动（纯 Python 查询时装饰）。

## 验收标准

| 环境 / 用例 | 命令或操作 | 可判断的预期结果 |
| --- | --- | --- |
| Windows / Python 回归单测 | 单绑定 / 无绑定 / 多绑定 / 嵌套子装配路径 / compact 透出 | 顶层对出 `label`/`source_model_id`/`label_state`；多绑定 `label=None` 且 `label_state="multi"`；嵌套仅出顶层归属；compact 不丢字段 |
| 本机 Creo 10 | 总装 `check_interference` | 干涉对直出 `i002`/`i003` 等业务 label 与 `source_model_id`，与 component_bounds 反查一致 |

## 实现与证据

- 实现（提交 `61f1fb79`）：`component_identity.py` 新增 `decorate_interference_parts`（与组件投影共用 `_bindings_by_feature_id` 严格绑定：model_identity+`component_path[0]`；顶层对出 `label`/`source_model_id`/`source_revision`/`label_state`，多绑定/未绑定 `label=None`；嵌套路径仅出 `top_component_label`/`top_source_model_id` 且 `label_state="nested_path"`；原 `component_path`/`model_name` 原样保留、输入不被就地改写）；`generic_bridge.py` 作业结果注释链接入，`creo_check_interference` 与 `creo_execute_plan` 两入口同源；`compact_operation` 对 `interferences` 整块保留（无需改 `CHECK_INTERFERENCE_KEYS`）。
- 单测：`tests/unit/test_feat179_interference_identity.py` 6 例（单绑定/未绑定/多绑定/嵌套/模型内联别名解析/compact 透出）。
- 门禁：`tools/dev_check.py --skip-unit` 全绿；全量单测见批次收尾提交。
- 实机（Creo 10，本批实机脚本 case 2）：总装 3 实例（i001/i002 重叠、i003 分离）`check_interference` 直出 `pair ['i001','i002']`（`label_state="single"`、`source_model_id`/`source_revision` 齐全、`component_path`/`model_name` 保留），干涉体积 1000.000 mm³ 与解析 5×20×10 一致（job `518a2598…`）。
- 未测：`aabb_overlaps` 身份装饰（明确不在范围）；WorkBuddy 黑盒。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s22_assembly_interference_identity_and_paging_cursor`），WorkBuddy 人工抽检待做（互不替代）。
