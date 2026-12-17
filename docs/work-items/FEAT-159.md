# FEAT-159：建模性能与 Token 消耗深度优化（分级校验 `verify_mode`、RAII 显示冻结、`compact` 工具集与曲面配方懒加载）

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.71.0

## 目标与范围

1. **Phase 1 — 分级校验机制（`verify_mode`）**：
   - 在 `schema.py`、`generic_bridge.py`、`creo_execute_plan` / `creo_execute_ir` 及单步写工具（`creo_extrude`、`creo_set_dimensions`、`creo_set_sketch_dimensions`）新增 `verify_mode` 参数（`"memory"` | `"final_reload"` | `"every_step_reload"`，默认 `"final_reload"`）。
   - `final_reload` 模式下，批内前 $N-1$ 个特征仅在内存执行 `ProSolidRegenerate()` 与轻量体积/曲面数校验，跳过中间磁盘写与重载；仅最后一步触发完整保存重载校验（`saved_file_reloaded_and_verified=true`）。
   - `memory` 模式下全程仅内存再生校验、不落盘，结果标记 `verify_mode="memory"` 与 `saved_file_reloaded_and_verified=false`，保留单通道锁、revision 递增及已有 checkpoint 失败回滚。
2. **Phase 2 — RAII 显示冻结（`ScopedDisplayFreeze`）**：
   - 新增 `native/display_freeze.h`，在批量特征循环期间通过 Creo TOOLKIT `PRO_FEAT_CR_DO_NOT_DISPLAY` 抑制图形窗口与模型树实时重绘；作用域正常结束或异常回滚退出时自动恢复并执行 `ProTreetoolRefresh` + `ProWindowRepaint`；批内中间步骤不截预览图。
3. **Phase 3 — `compact` 精简工具集暴露（`tool_profile`）**：
   - 新增 `src/creo_mechdog/config.py` 与 `config.example.json` 的 `tool_profile` 配置（`"compact"` | `"full"`，默认 `"compact"`，支持 `CREO_MCP_TOOL_PROFILE` 覆盖）。
   - `compact` 模式下 MCP `tools/list` 仅暴露 14 个核心工具并折叠 `creo_execute_plan` 握手期 `$defs`，将握手 Schema 字节从 491,525 降至 33,046（估算 Token 削减 **93.28%**）；内部 130 工具与 `creo_execute_plan` 全部操作保持完整可用，`creo_capabilities(category=...)` 支持按需查询操作语法与配方。
4. **Phase 4 — 复杂自由曲面配方懒加载与真机测速门禁**：
   - 在 `templates/recipes/` 建立 `boundary_blend.md`、`variable_section_sweep.md`、`surface_merge_solidify.md`（含 `creo-ir/1.0` JSON 与 `semantic_ref` 示例），同步精简 `AGENTS.md` 与 `server.py` 默认指令。
   - 升级 `tools/mcp_gate.py` 集成 8 特征复合零件测速（`every_step_reload` vs `final_reload` vs `memory`）与 Token 对比，新增 `tests/unit/test_v068_perf_and_compact.py`。

## 验证证据

- **Creo 10.0.0.0（release 42）实机测速**（`tools/mcp_gate.py --live --confirm-session-usable`，7/7 全绿）：
  - 8 特征复合零件（验证体积 `57575.1326 mm³`，18 特征 / 11 面 / 27 边 / 2 曲面片）：`every_step_reload` `7,452 ms`（原生 `5,828 ms`）→ `final_reload` + 显示冻结 `4,793 ms`（原生 `3,172 ms`，端到端提速 **35.68%** / 原生提速 **45.57%**，`saved_file_reloaded_and_verified=true`）→ `memory` `4,575 ms`（原生 `2,969 ms`，端到端提速 **38.61%** / 原生提速 **49.06%**）。
  - 工具列表握手 Token：`full` 130 工具 / 491,525 bytes / ~122,869 tokens → `compact` 14 工具 / 33,046 bytes / ~8,261 tokens（削减 **93.28%**）。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s01_protocol_server_and_compact_surface`、`s11_revolve_and_shell`、`s13_verify_mode_memory_and_replace_if_exists`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
