# FEAT-166：`creo_new_loft_part` 对齐 `replace_if_exists`/`plan_file`/`wait_seconds`、`compact` 暴露会话擦除工具及 `creo-modeling` Skill 同步

分类：**已有修复但待验收** · 优先级：P2 · 目标版本：0.77.0

## 目标与范围

整合 2026-12-14 护卫舰复建反馈（`2026-12-14_CREO_v0.76.0_放样回调受限与总装位姿静默失效及组件诊断缺口.md`）：

1. **`creo_new_loft_part` 体验与参数一致性补齐**：
   - 在 `server_parts/tools_model.py` 与 `generic_bridge.py` 为 `creo_new_loft_part` 新增 `replace_if_exists: bool = False`、`plan_file: str | None = None`（允许从本地 JSON 数组文件加载 2–20 个截面，与 `sections` 互斥）和 `wait_seconds: float | None = None`（透传内联等待时间），消除报错提示 `pass replace_if_exists=true` 但 schema 无此参数的矛盾，以及大模型截面必须内联提交和无法等待的问题。
2. **`compact` 工具集暴露最小化会话模型擦除入口**：
   - 在 `config.py` 的 `COMPACT_TOOL_WHITELIST` 中加入 `creo_erase_session_models`（19 → 20 工具），使 `compact` 调用端可清理失败或残留的会话模型而不必反复换名。
3. **`creo-modeling` Skill 同步**：
   - 更新 `.agents/skills/creo-modeling/SKILL.md` 及 `references/planes.md`、`sketch.md`、`cut.md`、`job_results.md`、`lessons.md`：
     - 主流程补充放样回调决策入口与 `plan_file` 大模型推荐提交路径；
     - 明确装配位姿 `placement="fixed"` 规则与 `placement="default"` 拒收位姿的约束；
     - 补充同草图相切/相交闭环须先并集、解析平面禁用 `"kind"` 字段、`thin` 开放折线拉伸与 `sweep` 圆杆实战经验，以及 `creo_inspect_model(detail="full", section="component_bounds")` 读取 `data.component_bounds` 的方式。

## 验证证据

- **单元测试与离线门禁**：`tests/unit/test_feat166_bug288_frigate_round2_fixes.py` 7/7、`tests/unit/test_feat163_bug285_drone_petal_fixes.py` 8/8、`tests/unit/test_v068_perf_and_compact.py` 14/14（含 compact 20 工具 schema 削减 >80% 校验）、`tools/check_backlog_counts.py`、`tools/check_doc_links.py` 与 `tools/dev_check.py --skip-unit --work-item FEAT-166` 全通过。
- **Creo 10.0.0.0（release 42）实机验收**：
  - `creo_new_loft_part(plan_file=..., model_name="bug288_loft_probe", interpolation="straight", replace_if_exists=True, wait_seconds=25, response_detail="summary")` 首建（job `0be563eb46074d79a9fe1c995a7fe003`，8.22 s）与同名覆盖重建（job `18469cee918e4c2292b239d989d31d1c`，3.52 s）均内联完成（`inline_completed=true`、`detail="summary"`、`saved_file_reloaded_and_verified=true`、`volume_mm3=7000.0`、`plan_file.sha256` 落盘回显）。
- **未测范围**：Creo 9 / 11 / 12.4 实机、发版与 WorkBuddy 黑盒复测。
