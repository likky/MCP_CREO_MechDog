# 发布记录 v0.90.0

2026-12-19 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.89.1（`v0.89.1`，提交 `b947a8f5c92effc389e85fa05f5fcada4a3805ac`）。

## 验收范围

基于 `main` 发布提交（见 `v0.90.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 5 项：`BUG-312`、`FEAT-183`、`FEAT-184`、`FEAT-185`、`FEAT-186`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.90.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report <本轮回填路径>`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生代码 | 无 C++ 原生源码变更，沿用 `v0.89.0`/`v0.89.1` `creo_worker.exe` 与回调 DLL |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 风格 0 回归（116 C++ + 925 Python 文件 0 违规）、离线验收 3/3 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 专项单测与黄金快照 | `test_v090_spec_gaps`、`test_recipes_v089`、`test_result_projection_golden`、`test_ir_contract_golden`、`test_feat113_query_index`、`test_capability_pages`、`test_capabilities_layout` 全通过（61 tests OK） |
| Creo 10 实机零件验证（`v090_part_live`） | job `efb1ff27d522481b8975713acded5c24`，model `32819f577a1f44d28144b566caca47fc`，`saved_file_reloaded_and_verified=true`：`arc_slot` 通槽切除 `-1676.2142 mm³`、`boss_xy`（`start_offset=8`）`Z=[8,20]`、`boss_xz`（`start_offset=40`）`Y=[-45,-40]`、`hole_ring`（`full_circle=true`, `count=4`）`-628.3185 mm³`、`rev_nub` + `mirror` 分别 `X=[0,40]/Y=[-5,0]` 与 `X=[-40,0]/Y=[0,5]`；总体积 `78987.9457 mm³` vs 解析 `78987.94 mm³`（差 `0.0010 mm³`）；`surface_type_summary` 输出 `cylinder=18/2137.679268`、`plane=12/21943.866814`（合计 `24081.546082 mm²`，与 `total_surface_area_mm2` 误差 `0.000000 mm²`） |
| Creo 10 实机装配验证（`v090_asm_live`） | job `c42578cc339e4b539fa9447bebc22bdf`，model `4baf0ffb3ff246eaa786a2609fa19f55`，`saved_file_reloaded_and_verified=true`：4 实例落位正确——`t13_comp`（6 位小数 `transform_13` 米单位 + `orthonormalize` → 精确 45° + `[50,0,0]` mm）、`ring_p_1`/`ring_p_3`/`ring_p_4`（`full_circle=true`, `count=4`, `skip_instances=[2]` + `rotation_matrix` SO(3) 合成，精准落位 `0°`/`180°`/`270°`） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：本轮未改动原生 C++ 执行器，未重跑 `tools/blackbox` 全量 56 场景或 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.90.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-312 | 已实现并经单测与 Creo 10 实机验证 | 0.90.0 | v0.90.0 | 已完成（0.90.0 交付） | `assembly_pattern` SO(3) Rodrigues/Euler 行矩阵合成、`rotation_matrix` 保留、`full_circle`/`total_angle_deg`/`skip_instances`。 |
| FEAT-183 | 已实现并经单测与 Creo 10 实机验证 | 0.90.0 | v0.90.0 | 已完成（0.90.0 交付） | `AssemblyPose.transform_13`/`transform_13_length_unit` 与 `CHIRAL_MIRROR_TRANSFORM`（`det ≈ -1`）诊断指引。 |
| FEAT-184 | 已实现并经单测与 Creo 10 实机验证 | 0.90.0 | v0.90.0 | 已完成（0.90.0 交付） | `arc_slot` 图元、`extrude.start_offset`、`axis_pattern.full_circle`/`total_angle_deg` 与同计划 `revolve` 镜像展开。 |
| FEAT-185 | 已实现并经单测与 Creo 10 实机验证 | 0.90.0 | v0.90.0 | 已完成（0.90.0 交付） | `creo_inspect_model` 新增 `surface_type_summary`（`ProSrftype` 枚举解码 + 字符串兼容，不改 golden 快照）。 |
| FEAT-186 | 已实现并经离线 schema/链接校验 | 0.90.0 | v0.90.0 | 已完成（0.90.0 交付） | 新增 3 篇配方（总数 11→14，镜像至 `templates/recipes/`）及 `creo-modeling` 三篇参考手册并升级 `SKILL.md` 至 0.90.0。 |

## 附件

- `MCP_CREO_MechDog-0.90.0-source.zip`
- `MCP_CREO_MechDog-0.90.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.90.0-seed-library.zip`
- `MCP_CREO_MechDog-0.90.0-seed-library.zip.sha256`

种子包 SHA256 为 `237420947420ce36185d6a5cb7c7e21ce8c233dc802c21e02e5ccf7f86034729`（种子库内容未变更，仅种子清单版本随 0.90.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.90.0)

## 相对上一正式包核对（上一版本：0.89.1）

| 项目 | 本机核对值 | 对 0.89.1 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.89.1 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.89.1 一致 | 无变化，直接复用 |
| callback DLL | 与 0.89.1 一致 | 无变化，直接复用 |
| worker EXE | 与 0.89.1 一致（未修改 C++，未重编） | 无变化，直接复用 |
| `protk.dat` 与注册路径 | 与 0.89.1 一致 | 直接沿用 |
