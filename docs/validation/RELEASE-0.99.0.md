# 发布记录 v0.99.0

2026-12-21 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.98.0（`v0.98.0`，提交 `4113ce67cd385918ae66cbf37f3cf57f50ffbf6b`）。

## 验收范围

基于 `main` 发布提交（见 `v0.99.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 4 项：`BUG-332`、`FEAT-212`、`FEAT-213`、`FEAT-214`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_doc_drift.py`、`tools/check_native_layout.py`、`tools/check_release_records.py --version 0.99.0`、`tools/dev_check.py`（风格基线 + 离线验收 + 全量单元测试）；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`creo_worker.exe`） | 更新 `edge_filter_plane.h`、`edge_tangent_chain.h`、`geometry_selectors_filter.cpp`、`generic_round.cpp`、`solid_bounds.h`、`assembly_constraints.cpp`、`generic_verify.cpp` 后重编 `creo_worker.exe` 成功（SHA256 `a251ed10ae894b3536d5134a554d8ebb06bed64bbf79860a3e24f1e4f9fa50b2`，14,593,024 bytes）；`check_native_layout` 0 问题 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py` 通过 |
| 台账、文档链接、漂移与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_doc_drift` / `check_release_records` 0 问题 |
| Creo 10 实机回归（`test_v099_rover_feedback_live.py`） | 3/3 通过：`BUG-332`（`job_id=d4ba4ec2f0264788bd3782def474146e`，半链检出 `open_tangent_chain_detected=true` 缺边 `[92, 93]`，开启 `propagate_tangent_chain=true` 一次打通 T PIPE R3 相贯圆角 `ΔV=+29.453 mm³`，`saved_file_reloaded_and_verified=true`）；`FEAT-212`（旋转 5.11° 圆柱实测紧致 `bounding_box_mm X=[-30.950, 20.350]` 与 `obb_corners_bounding_box_mm X=[-33.133, 22.533]`）；`FEAT-213`（`job_id=2e6ddc1f2851437781568fee3d2726f7` 与 `80e507cd1fc64731a51eaa5e48e448e1`，`translation=[35.0, 12.5, 4.0]` 零漂移保留 `["fix", "mate", "align"]` 共 2 条 `inactive=true` 配合，`saved_file_reloaded_and_verified=true`） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.99.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-332 | 已实现并经单元测试与 Creo 10 实机验证 | 0.99.0 | v0.99.0 | 已完成（0.99.0 交付） | 修复 `edge_filter` 多重集邻面类型、样条 `near_point_mm`、`closest`+`propagate_tangent_chain` 顺序与双圆柱接缝 G1 传播，新增 `curve_type="spline"`、`round.propagate="chain"` 与失败摘要 `open_tangent_chain_detected`，一次打通 T PIPE R3 相贯圆角。 |
| FEAT-212 | 已实现并经单元测试与 Creo 10 实机验证 | 0.99.0 | v0.99.0 | 已完成（0.99.0 交付） | 保持装配 `bounding_box_mm` 为精确紧致三角化顶点 AABB，同时新增 `obb_corners_bounding_box_mm` 兼容 SolidWorks `GetBox` 跨 CAD 包络对账。 |
| FEAT-213 | 已实现并经单元测试与 Creo 10 实机验证 | 0.99.0 | v0.99.0 | 已完成（0.99.0 交付） | 新增 `placement="fixed_with_constraints"` 与 `component_constraints(preserve_fixed_pose=true)`，通过 `PRO_ASM_FIX` + `PRO_ASM_CONSTR_ATTR_INACTIVE` 实现权威位姿零漂移与非求解配合记录共存。 |
| FEAT-214 | 已实现并经单元测试与文档门禁验证 | 0.99.0 | v0.99.0 | 已完成（0.99.0 交付） | 同步 `creo-modeling` 手册至 `0.99.0`，补充 `near_point_mm` 准入规则、T PIPE 相贯圆角、装配 OBB 包络对账、权威位姿配合记录及火星车实战参数。 |

## 附件

- `MCP_CREO_MechDog-0.99.0-source.zip`
- `MCP_CREO_MechDog-0.99.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.99.0-seed-library.zip`
- `MCP_CREO_MechDog-0.99.0-seed-library.zip.sha256`

种子包 SHA256 为 `6c51ece8acaee4b60b26d70c0ef2fdb4e5e06e387a8fd47487619b81fb2cc67b`（种子库内容未变更，仅种子清单版本随 0.99.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。已通过 `tools/check_release_assets.py --tag v0.99.0` 远端逐个下载核对并自证通过（详见 `docs/development/RELEASE-POSTCHECK-2026-11-07.md`）。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.99.0)

## 相对上一正式包核对（上一版本：0.98.0）

| 项目 | 本机核对值 | 对 0.98.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.98.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `a251ed10ae894b3536d5134a554d8ebb06bed64bbf79860a3e24f1e4f9fa50b2`（14,593,024 bytes，更新 `edge_filter_plane.h`/`edge_tangent_chain.h`/`geometry_selectors_filter.cpp`/`generic_round.cpp`/`solid_bounds.h`/`assembly_constraints.cpp`/`generic_verify.cpp` 重编） | 升级后重启 MCP 服务并允许首次重编 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.98.0 一致 | 直接沿用 |
