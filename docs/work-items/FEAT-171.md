# FEAT-171：creo_execute_plan response_detail 语义对齐、compact 计划 op 说明与护卫舰实战 Skill 同步

分类：**开发者黑盒已过，WorkBuddy 待抽检** · 优先级：P1 · 目标版本：0.81.0

来源：2026-12-15 简易护卫舰复建反馈 `2026-12-15_CREO10.0.0.0_MCP_CREO_MechDog0.80.0_核心问题.md`（问题 4、问题 5、问题 8 及 Skill 建议 1–4）

## 改动内容

1. **`response_detail` 语义一致（问题 8）**：`src/creo_mechdog/inline_wait.py` 与 `src/creo_mechdog/server_parts/tools_model.py` 在内联完成时显式回填 `response_detail` 为请求粒度（`summary`/`poll`/`compact`/`full`）；若超过 `wait_seconds` 返回排队回执且请求为 `summary`/`poll`，显式附带 `requested_response_detail` 与 `response_detail_note`。
2. **compact 能力说明与共享通道引导（问题 4、问题 5）**：在 `creo_execute_plan` docstring 顶部明示 compact 20 工具集下 `round`/`chamfer`/`shell`/`draft`/`hole`/`mirror`/`pattern`/`extrude(thin=...)` 均直接作为 `operations[]` 执行；在 `src/creo_mechdog/bridge_parts/channel.py::ToolkitBusy` 引导语中补充多客户端共享 Creo 时的等待建议。
3. **Skill 同步**：更新 `.agents/skills/creo-modeling/references/{planes,job_results,lessons}.md`，增补倾斜解析平面求解规则、`recheck_required` 恢复 SOP、共享 Creo `toolkit_busy` 协作约定、compact op 说明及护卫舰组合近似配方。

## 验证证据

- 离线单测：`tests/unit/test_bug294_feat170_feedback_fixes.py`（12/12 通过）、`tests/unit/test_inline_wait.py`（5/5 通过）、`tests/unit/test_compact_sections.py`（14/14 通过）；`ruff check`/`ruff format` 0 告警；`tools/check_doc_links.py` 与 `tools/check_backlog_counts.py` 通过。
- 未测范围：Creo 9/12.4、WorkBuddy 黑盒验收、合入 `main` 与 Release 发版（当前位于开发分支 `codex/bug294-feat170-feedback-fixes` 未提交）。

- 2026-12-17 DEV-138 收敛：开发者公开 MCP 黑盒已通过（DEV-136 `9a0af9` + `s05_plate_hole_summary_and_compact_dedup`、`s11_revolve_and_shell`），WorkBuddy 人工抽检待做（互不替代）。其他 Creo 版本（9/11/12.4）按项目规则不要求双版本验收，收到反馈再跟进。
