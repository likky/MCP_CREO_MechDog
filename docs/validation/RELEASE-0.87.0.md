# 发布记录 v0.87.0

2026-12-17 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.86.0（`v0.86.0`，提交 `dc986c12212d593b691cbce0583a15db614fcc83`）。

## 验收范围

基于 `main` 发布提交（见 `v0.87.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0 / MSVC x64 与匹配 Toolkit SDK。本版交付 5 张工作卡：[BUG-306](../work-items/BUG-306.md)、[BUG-307](../work-items/BUG-307.md)、[FEAT-179](../work-items/FEAT-179.md)、[FEAT-180](../work-items/FEAT-180.md)、[DEV-135](../work-items/DEV-135.md)。来源：2026-12-17 机械爪（gripper v1.8）16 零件 + 44 实例总装复建反馈（只读游标失效、干涉身份缺失、倒角共面分离面被拒、compact 冗余与字段命名、Skill 版本漂移）；另登记 [FEAT-181](../work-items/FEAT-181.md)（原生 `PRO_E_HELICAL_SWEEP` 评估卡，待规划，不属本版交付）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.87.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report <本轮回填路径>`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），DEV-130 解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 生产代码 | `model_queries.model_snapshot_fingerprint`（快照本体指纹 + `inspection`/`aliases` ref/内联归一）与列表簿记键剔除；`component_identity.decorate_interference_parts` + `generic_bridge` 结果注释链；`native/generic_refs.cpp` 共享平面匹配谓词 + `resolve_chamfer_reference_surface`/`resolve_plane_reference_within`（`ProEdgeNeighborsGet` 邻接消歧）、`native/generic_round.cpp` 倒角参考面写入点接入；`tools_server` 能力检索 `matching_boundary_highlights`/字段 `description` 与 32 KiB 裁剪阶梯；`bridge_parts/job_compact.py` compact 单摘要块；`model_queries` `center_of_gravity_mm`/`radius_mm` 别名 |
| 原生构建 | `bridge.py build` 成功生成 `build/creo_worker.exe`（MSVC + 本机 Toolkit SDK）；clang-format 23.1.3 无外溢；`generic_round.cpp` 1967 行 ≤2000 行门禁 |
| 离线单测 | 新增 `tests/unit/test_bug306_readonly_cursor_stability.py`（5）、`test_bug307_field_aliases_and_compact_dedup.py`（7）、`test_feat179_interference_identity.py`（6）、`test_feat180_chamfer_coplanar_and_capabilities.py`（7）；既有 `test_feedback0470`/`test_feedback0490` 的「fallback inspection 块」断言按 compact 单块新契约更新；DEV-126 golden `test_result_projection_golden` 7/7 免重生成；全量单测 0 失败（报告绑定至 `tools/package.py` 校验通过） |
| 实机（本机 Creo 10.0.0.0） | `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` **3/3 组对照通过**：① FEAT-180 C 型槽共面分离面单 op（`sequential` per-set）对照拆两 op **V=4432.500000 / A=1956.623059 / cg=[20.0, 6.3807106599, 5.0685279188] 逐位一致（dV=0、dA=0）**，`single_feature` 多 set 同几何（支持边界：两模式均可），0 命中拒绝带相邻面 id/法向诊断，三者 `saved_file_reloaded_and_verified=true`（jobs `62f34001…`、`33142085…`、`43e48220…`）；② BUG-306+FEAT-179 总装 `component_bounds` 翻页游标穿越只读 `check_interference` 后完整翻完 3 组件（`[40,43,46]` 不重不漏），干涉对直出 `i001`/`i002`（`label_state="single"`、`source_model_id`/`source_revision` 齐全）且体积 1000.000 mm³ 与解析 5×20×10 一致（job `518a2598…`）；③ BUG-307 4-op 小零件 compact 单摘要块 18,242 字节、`center_of_gravity_mm=[15.0,15.0,4.0]`、`surfaces[] radius_mm=[5.0]`（job `c947220b…`） |
| 门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题；`dev_check.py` 风格 0 回归、离线验收 3/3；`bridge.py build` 编译过 |

未测范围：WorkBuddy 黑盒；Creo 9/12.4 独立对照；非轴对齐面上的 D1/D2 落面方向（FEAT-177 遗留）；`aabb_overlaps` 干涉对身份装饰（明确不在范围）；`creo_list_models` 被 `mtime` 重排时的续页（按设计拒绝，未做稳定排序改造）；真实 MCP 客户端对 compact 回执去重的读回适配（反馈方读 `result.inspection_summary` 不受影响）。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.87.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-306](../work-items/BUG-306.md) | 已有修复但待验收 | 0.87.0 | v0.87.0 | 已有修复但待验收 | 已有修复但待验收 | 快照指纹隔离只读簿记键；单测 5 例 + 实机翻页链过；余 WorkBuddy 黑盒。 |
| [BUG-307](../work-items/BUG-307.md) | 已有修复但待验收 | 0.87.0 | v0.87.0 | 已有修复但待验收 | 已有修复但待验收 | 字段别名只增不删 + compact 单摘要块；单测 7 例 + 实机 18,242 字节过；余 WorkBuddy 黑盒。 |
| [FEAT-179](../work-items/FEAT-179.md) | 已有修复但待验收 | 0.87.0 | v0.87.0 | 已有修复但待验收 | 已有修复但待验收 | 干涉对直出业务身份；单测 6 例 + 实机 i001/i002 过；余 WorkBuddy 黑盒。 |
| [FEAT-180](../work-items/FEAT-180.md) | 已有修复但待验收 | 0.87.0 | v0.87.0 | 已有修复但待验收 | 已有修复但待验收 | 倒角共面分离面按边消歧 + 能力检索高亮/字段描述；单测 7 例 + 实机单 op 对照拆两 op dV=0/dA=0 过；余 WorkBuddy 黑盒、非轴对齐面 D1/D2。 |
| [DEV-135](../work-items/DEV-135.md) | 已有修复但待验收 | 0.87.0 | v0.87.0 | 已有修复但待验收 | 已有修复但待验收 | `creo-modeling` Skill 同步 0.87.0；文档链接门禁过；余调用端实读验证。 |

## 附件

- `MCP_CREO_MechDog-0.87.0-source.zip`
- `MCP_CREO_MechDog-0.87.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.87.0-seed-library.zip`
- `MCP_CREO_MechDog-0.87.0-seed-library.zip.sha256`

种子包 SHA256 为 `8407784a29698f55ef1252831073e4f25e8bcffaef0cf6f4e8315eee8d73e351`（种子库内容未变更，仅种子清单版本随 0.87.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.87.0)

## 相对上一正式包核对（上一版本：0.86.0）

| 项目 | 本机核对值 | 对 0.86.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.86.0 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.86.0 一致 | 无变化，直接复用 |
| callback DLL | 与 0.86.0 一致 | 无变化，直接复用 |
| worker EXE | **重新编译**（FEAT-180 倒角参考面解析涉及 `generic_refs.cpp`/`generic_round.cpp`/`generic_internal.h`） | 需随包替换 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.86.0 一致 | 直接沿用 |
