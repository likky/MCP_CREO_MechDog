# 发布记录 v0.85.0

2026-12-16 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.84.1（`v0.84.1`，提交 `7fb2c8bb4c63bf45080ab4c7df640d6d31109628`）。

## 验收范围

基于 `main` 发布提交（见 `v0.85.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0。本版交付 9 张工作卡：[BUG-302](../work-items/BUG-302.md)、[BUG-303](../work-items/BUG-303.md)、[BUG-304](../work-items/BUG-304.md)、[BUG-305](../work-items/BUG-305.md)、[FEAT-177](../work-items/FEAT-177.md)、[FEAT-178](../work-items/FEAT-178.md)、[DEV-130](../work-items/DEV-130.md)、[DEV-131](../work-items/DEV-131.md)、[DEV-132](../work-items/DEV-132.md)。来源：2026-12-16 两份用户反馈（compact golden 快照官方包单测失败；360 圈螺纹验收的圆弧闭合/倒角多参考/包络少报/选边约束）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.85.0`、`tools/dev_check.py`（风格 + 离线验收 + 全量单测汇总）与全量单元测试 `tools/test_unit.py`；打包绑定的全量单测报告在发布提交（见 `v0.85.0` 标签）上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），DEV-130 解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 生产代码 | `compact_tool_schema.py`（20/20 静态描述）、`static_preflight.py`/`endpoint_welding.py`/`arc_reseat.py`（闭合判定镜像 auto-weld）、`schemas/solid.py`+`native/generic_round.cpp`（chamfer per-set 参考面）、`model_queries.py`（包络降级提示）、`geometry_selectors.py`+`native/geometry_selectors.cpp`（near_point 自动 closest）、`failed_model_cleanup.py`+`bridge_parts/jobs_view.py`（失败回执补偿语义） |
| Creo 10 实机（`tools/live_tests/test_bug303_feat177_feat178_bug304_live.py`） | 4/4 CASE_PASS：默认缝隙建模（端点形+角度形）V=27479.835340 三次恒等、`saved_file_reloaded_and_verified=true`；单 op 两端 per-set 倒角 V=15470.118003/A=4923.954174 与拆两 op 逐位一致；`near_point_mm` 自动 closest 建圆角重载过；Ø7 管 `native_outline_mm` X=6.82449538 复现少报并输出 `recommended_envelope_key=bounding_box_extremes` |
| 失败回执语义（BUG-305） | 实机失败 job 经归一化读出通道输出 `result.cleanup_compensated=true` + `cleanup_compensation_note`（`rollback_status='not_attempted'`、`failed_model_cleanup status='erased'`），`failed_stage` 保留 |
| 离线回归 | 新增 `test_bug303_arc_closure_autoweld`/`test_feat177_chamfer_per_set_reference`/`test_feat178_bug304`/`test_bug305_rollback_cleanup_consistency` 共 42 例；三处旧契约用例按新语义更新（近容差缝隙默认自动焊 / 钉住 `max_endpoint_move_mm` 保留原拒绝）；native 布局门禁 ≤2000 行过；`bridge.py build` 编译成功 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |
| 发布冒烟（DEV-130） | source ZIP 解压后 4 个 golden 快照套件通过；篡改 golden 负例红并点名失败用例 |

未测范围：WorkBuddy 黑盒；Creo 9/12.4 对照；非 sequential 倒角多参考面（设计上拒绝）；gripper P07 全图逐弧复演；native 模板 `rollback_succeeded` 默认值源头修正（以 Python 投影层补偿表达替代）。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.85.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-302](../work-items/BUG-302.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | 20/20 静态描述 + golden 重生成 + 禁止回落回归；剩反馈方干净树复测（DEV-130 已自证）。 |
| [BUG-303](../work-items/BUG-303.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | 判定镜像执行链 auto-weld，端点形/角度形默认通过、>1e-3 仍拒；实机 3 次 V 恒等。 |
| [BUG-304](../work-items/BUG-304.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | mismatch 出 `recommended_envelope_key` + 降级提示；实机 Ø7 管复现 6.824 少报。 |
| [BUG-305](../work-items/BUG-305.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | `cleanup_compensated`/note 投影层归一化，实机失败 job 读出确认；剩 360 圈失败场景复刻。 |
| [FEAT-177](../work-items/FEAT-177.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | per-set `reference_surface`（sequential）单 op 多组倒角，实机与拆两 op V/A 逐位一致。 |
| [FEAT-178](../work-items/FEAT-178.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | `near_point_mm` 自动 closest（Python+native），实机圆角建成重载过。 |
| [DEV-130](../work-items/DEV-130.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | 打包冒烟正例过、篡改 golden 负例红；随 v0.85.0 打包实跑。 |
| [DEV-131](../work-items/DEV-131.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | Arc `dir` 转换规则 + cut_tip-V/A 偏差说明入 REFERENCE_SYNTAX/creo-modeling 指南。 |
| [DEV-132](../work-items/DEV-132.md) | 已有修复但待验收 | 0.85.0 | v0.85.0 | 已有修复但待验收 | 已有修复但待验收 | `work/` 草稿纳入 Ruff 排除 + 配置指纹审核回填，dev_check 风格回归归零。 |

## 附件

- `MCP_CREO_MechDog-0.85.0-source.zip`
- `MCP_CREO_MechDog-0.85.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.85.0-seed-library.zip`
- `MCP_CREO_MechDog-0.85.0-seed-library.zip.sha256`

种子包 SHA256 为 `eaea5eb52eac09416a294d2e3f5051926d57f4fea554bfc2591bd0b540c6af35`（种子库内容未变更，仅种子清单版本随 0.85.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.85.0)

## 相对上一正式包核对（上一版本：0.84.1）

| 项目 | 本机核对值 | 对 0.84.1 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.84.1 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.84.1 一致 | 无变化，直接复用 |
| callback DLL | 与 0.84.1 一致 | 无变化，直接复用 |
| worker EXE | **重新编译**（FEAT-177 `generic_round.cpp`、FEAT-178 `geometry_selectors.cpp` 原生改动） | 需随包替换 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.84.1 一致 | 直接沿用 |
