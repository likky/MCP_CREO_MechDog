# FEAT-175：compact 工具面瘦身与 `creo_capabilities(keyword=...)` 按需检索路由

分类：**已有修复但待验收** · 优先级：P2 · 目标版本：0.83.0

来源与关联：关联 [DEV-127](DEV-127.md)、[FEAT-171](FEAT-171.md)、[FEAT-166](FEAT-166.md)。

## 问题或目标

v0.82.1 默认 `compact` 工具集已收窄至 20 个核心工具，但 `tools/list` 仍约 70 KiB（其中 `creo_new_loft_part` 单工具即占约 24 KiB 的 `$defs`，`creo_execute_plan`/`creo_inspect_model`/`creo_get_job` 描述偏长）；同时调用方在 `compact` 模式下检索钣金、工程图、翼型、曲面等低频工具时，缺少跨类别关键词搜索及“隐藏独立工具 → `creo_execute_plan` 计划 op”的明确路由。本次在不减少 compact 20 工具集、不引入 `tools/list_changed` 破坏 Prompt Cache 的前提下，瘦身 compact 工具 schema，并在 `creo_capabilities` 新增 `keyword` 参数与隐藏工具路由。

## 范围

- **包含**：
  - `src/creo_mechdog/compact_tool_schema.py` 与 `src/creo_mechdog/validation_errors.py`：仅在 `tool_profile="compact"` 的 `tools/list` 响应中剥离 `$defs` 并精简头部大工具描述（保持所有参数名、enum、default、数值约束与 `call_tool` 完整 Pydantic 校验不变），总大小控制 ≤ 40 KiB（实测约 23.4 KiB）。
  - `src/creo_mechdog/server.py`：`_SOURCE_FILES` 登记 `compact_tool_schema.py`。
  - `src/creo_mechdog/server_parts/tools_server.py`：`creo_capabilities` 新增 `keyword` 参数（可与 `category` 组合），输出 `matching_operations`（含 `category`、`required_fields`、`summary`、`fields`）、`matching_tools`（标注 `exposed_in_compact` 与 `route`：`compact_tool` / `plan_op` / `requires_full_profile`）、`suggestions`（`difflib` 零命中建议）并受 32 KiB 预算约束。
  - `tests/unit/test_compact_tool_surface.py`、`tests/unit/golden/compact_tool_surface.json`、`tests/unit/test_capabilities_keyword.py`：锁定 compact 20 工具顺序、SHA256、≤ 40 KiB 上限及关键词路由覆盖。
  - `.agents/skills/creo-modeling/SKILL.md`：更新基线版本 `0.83.0` 与 `creo_capabilities(category=..., keyword=...)` 按需检索路由红线。
- **不包含**：
  - 不削减 `COMPACT_TOOL_WHITELIST` 20 工具名单，不新增独立 `creo_search_tools` 工具，不依赖 `tools/list_changed`。
  - 不修改 `tool_profile="full"` 下的 130 个工具描述与完整 `$defs` schema。

## 验收标准

| 环境 / 用例 | 命令或操作 | 可判断的预期结果 |
| --- | --- | --- |
| Windows / Python 离线门禁 | `.venv\Scripts\python.exe tools\dev_check.py --work-item DEV-127` | 退出码 0，无新增风格基线诊断，全量单测与离线 MCP 契约通过 |
| compact schema 体积与缓存稳定性 | `.venv\Scripts\python.exe -m unittest tests/unit/test_compact_tool_surface.py` | 20 工具顺序/SHA256 匹配快照，总字节 ≤ 40 KiB，compact 校验与 full 模式不变 |
| 关键词检索与路由 | `.venv\Scripts\python.exe -m unittest tests/unit/test_capabilities_keyword.py` | `flange`/`drawing`/`airfoil`/`boundary`/`adopt`/组合筛选/建议/32 KiB 预算全通过 |
| WorkBuddy 黑盒验收 | compact 模式下检索钣金法兰与工程图并经 `creo_execute_plan` 建模 | 待后续 WorkBuddy 黑盒独立验收 |

## 实现与证据

- **开发分支与受测代码基线**：`codex/DEV-127-FEAT-175-phase2`，代码提交 `fe110f8184c10aeeb876bd66f5c5e4c87d599285`（前序提交：`569602e3` B1 schema 瘦身与快照门禁、`08af1841` B2 `creo_capabilities(keyword=...)` 与隐藏工具路由、`fe110f81` capabilities 32 KiB 预算下保留 `fields`），`dirty=true`（受测时含未提交 Skill/文档改动及工作区原有未追踪 `2026-*.md`/`work/`），`source_fingerprint=27310b63f25a73fbc7fba39e549d039a4e0b40a2dbf8aeeeba2d3738b02373f7`（`source_file_count=1008`）。
- **改动文件**：
  - `src/creo_mechdog/compact_tool_schema.py`、`src/creo_mechdog/validation_errors.py`、`src/creo_mechdog/server.py`：`compact` 模式 `tools/list` 20 工具序列化体积实测 **23,368 字节**（`≤ 40 KiB`，较 `71,471` 字节再降约 67.3%，较全量 130 工具 `506,677` 字节降约 95.4%）。
  - `src/creo_mechdog/server_parts/tools_server.py`：`creo_capabilities(keyword=...)` 关键词检索、`_TOOL_TO_PLAN_ROUTE` + `plan_op` / `requires_full_profile` 路由、`difflib` 建议与 32 KiB 预算控制。
  - `tests/unit/test_compact_tool_surface.py`、`tests/unit/golden/compact_tool_surface.json`、`tests/unit/test_capabilities_keyword.py`。
  - `.agents/skills/creo-modeling/SKILL.md`、`docs/BACKLOG.md`、`docs/work-items/FEAT-175.md`。
- **验证记录（2026-12-16，Windows / Python 3.12.10）**：
  - `ruff check` 与 `ruff format --check`（覆盖全部新增/修改 Python 文件）：全部通过（`All checks passed!`、`already formatted`）。
  - 独立离线验收脚本：`tools\test_mcp.py --offline`（`{"tool_count": 130, "capability_contract_verified": true, "capability_pages": 3}`）、`tools\test_update_check.py --network-failure`、`tools\test_model_reconciliation.py --offline` 全部 exit 0。
  - 全量单元测试（`.venv\Scripts\python.exe tools\test_unit.py`）：`Ran 5578 tests in 380.673s`、`OK (skipped=14)`（`failures=0, errors=0`，含 `test_compact_tool_surface.py` 与 `test_capabilities_keyword.py`）。
  - 文档与台账门禁：`tools\check_backlog_counts.py`（`"consistent": true`，总计 475）、`tools\check_doc_links.py`（495 文件 / 1700 链接 `"consistent": true`）与 `test_doc_links.py`、`test_backlog_counts.py`、`test_bug290_package_allowlist.py`（19 项 `OK`）。
- **未测范围**：
  - 未执行 WorkBuddy 黑盒验收（在 `compact` 20 工具下通过 `creo_capabilities(keyword=...)` 查钣金法兰与工程图并经 `creo_execute_plan` 建模）。
  - 未启动 Creo 实机；本卡随 v0.83.0 发布流程交付，上述实机与 WorkBuddy 黑盒验收仍保留为后续验收项。
