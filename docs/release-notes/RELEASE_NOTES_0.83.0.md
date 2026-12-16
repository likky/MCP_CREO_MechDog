# MCP_CREO_MechDog 0.83.0 发布说明

发布日期：2026-12-16（MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。上一版本：0.82.1（`v0.82.1`，提交 `8dd97ea120aff409fa8283184ae48169b73f53df`）。
交付条目：[DEV-127](../work-items/DEV-127.md)、[FEAT-175](../work-items/FEAT-175.md)

## 主要更新

### 1. 声明式响应字段分级注册表与 `verbose → diagnostic` 阶梯裁剪（DEV-127）
- `src/creo_mechdog/results/field_tiers.py`：新增单一数据源 `FieldRule` 注册表（`essential` / `diagnostic` / `verbose`，含 `source_ref`、`op_tiers`、`on_failure_tier` 与 `MODEL_SUMMARY_FIELD_TIERS`）；旧兼容键元组由 `derive_keys(...)` 派生，不再逐条手写维护。
- `src/creo_mechdog/results/status.py`：`enforce_compact_budget` 按 `verbose → diagnostic` 阶梯裁剪并输出 `truncated_tiers`/`truncated_fields`；`essential` 字段与失败记录提级证据永不截断，仅剩 `essential` 超限时诚实标记 `result_budget.exceeded=true`。
- `src/creo_mechdog/model_queries.py`：新增 `enforce_model_summary_budget`，`creo_inspect_model(detail="compact")` 超过 32 KiB 时按级降级而非直接 `ValueError` 拒绝。
- 新增 `tests/unit/test_field_tiers.py` 与 `tests/unit/golden/unregistered_native_fields.json`，锁定未登记字段为 `[]`。

### 2. compact 工具面瘦身与 `creo_capabilities(keyword=...)` 按需检索路由（FEAT-175）
- `src/creo_mechdog/compact_tool_schema.py`、`src/creo_mechdog/validation_errors.py`：仅在 `tool_profile="compact"` 的 `tools/list` 中剥离 `$defs` 并精简头部大工具描述，20 工具序列化体积实测 **23,368 字节**（≤ 40 KiB，较 71,471 字节降约 67.3%；全量 130 工具 506,677 字节），所有参数名、enum、default 与 `call_tool` 完整 Pydantic 校验不变。
- `src/creo_mechdog/server_parts/tools_server.py`：`creo_capabilities` 新增 `keyword` 参数（可与 `category` 组合），返回 `matching_operations`（`category`/`required_fields`/`summary`/`fields`）、`matching_tools`（`exposed_in_compact` 与 `route`: `compact_tool`/`plan_op`/`requires_full_profile`）、`suggestions`，并受 32 KiB 预算约束。
- 新增 `tests/unit/test_compact_tool_surface.py`、`tests/unit/golden/compact_tool_surface.json`、`tests/unit/test_capabilities_keyword.py`；同步 `.agents/skills/creo-modeling/SKILL.md` 与 `references/job_results.md` 基线至 0.83.0。

## 验证摘要

- **原生构建**：本版不涉及 `native/` 与 C++ 变更，沿用 0.82.0 的 `creo_worker.exe`；无需重新编译执行器。
- **离线门禁**：Windows x64 / Python 3.12.10；`tools/test_mcp.py --offline`（`tool_count=130`, `capability_contract_verified=true`）、`tools/test_update_check.py --network-failure`、`tools/test_model_reconciliation.py --offline`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`ruff check` / `ruff format --check` 与全量单元测试 `tools/test_unit.py` 通过（0 失败、0 错误）。
- **未测范围**：本版未启动 Creo 10 / 12.4 / 9 实机，未跑实机大截面放样与 ≥20 组件装配 compact 回执；未执行 WorkBuddy 黑盒验收（compact 20 工具下按需检索钣金法兰与工程图并经 `creo_execute_plan` 建模）。
