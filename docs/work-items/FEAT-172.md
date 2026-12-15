# FEAT-172：toolkit_busy 预分配 blocking_job_id 与同进程并行识别、feature extent 口径标注与 Skill 同步

分类：**已有修复但待验收** · 优先级：P2 · 目标版本：0.81.0

来源：2026-12-15 简易护卫舰复建反馈 `2026-12-15_CREO10.0.0.0_MCP_CREO_MechDog_0.80.0_放样回调缺失与多截面种子诊断偏差.md`（问题 5、问题 7 及 Skill 侧建议 1–5）

## 改动内容

1. **`toolkit_busy` 同进程并行诊断（问题 7）**：`src/creo_mechdog/generic_bridge.py::submit` 在进入 `toolkit_lock` 前预分配 `job_id` 并写入锁元数据，消除并行提交碰撞时 `blocking_job_id=null`；`src/creo_mechdog/bridge_parts/channel.py::ToolkitBusy` 新增 `same_client_process` 字段（比对 `pid`），同进程并行时明确提示不要在同一回合内并行调用多个 MCP 工具。
2. **`include_extent` 口径保护与说明（问题 5）**：核实 `add_roofwall_neg` Y 上限 +5025 系后续 `add_roofwall_pos` 共面合并 Z=4500 顶面（surface 2021）所致；在 `src/creo_mechdog/model_queries.py::_feature_extents_mm` 补充 `item.get("type") in (None, 5)` 过滤非面几何并输出 `extent_basis="current_owned_surfaces"`。
3. **Skill 同步**：更新 `.agents/skills/creo-modeling/{SKILL.md,references/sweep.md,references/sketch.md,references/job_results.md}`，补全禁止并行调用红线、无回调球鼻艏与单舷薄带环配方、圆角矩形环写法、诊断字段口径及 compact plan op 实测能力清单。

## 验证证据

- 离线单测：`tests/unit/test_bug294_feat170_feedback_fixes.py`（13/13 通过，覆盖 `ToolkitBusy.same_client_process` 同进程并行识别、`_feature_extents_mm` 非面过滤与 `extent_basis="current_owned_surfaces"`）；`ruff check`/`ruff format` 0 告警；`tools/check_doc_links.py` 与 `tools/check_backlog_counts.py` 通过。
- 未测范围：Creo 9/12.4、WorkBuddy 黑盒验收、合入 `main` 与 Release 发版（当前位于开发分支 `codex/bug294-feat170-feedback-fixes` 未提交）。
