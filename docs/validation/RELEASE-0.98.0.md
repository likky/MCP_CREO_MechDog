# 发布记录 v0.98.0

2026-12-21 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.97.0（`v0.97.0`，提交 `12df4fc9595b2b865a85a2dade5003e4a3e29118`）。

## 验收范围

基于 `main` 发布提交（见 `v0.98.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 3 项：`BUG-331`、`FEAT-210`、`FEAT-211`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_doc_drift.py`、`tools/check_native_layout.py`、`tools/check_release_records.py --version 0.98.0`、`tools/dev_check.py`（风格基线 + 离线验收 + 全量单元测试）；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 新增 `native/edge_tangent_chain.h` 并更新 `geometry_selectors_filter.cpp`、`round_per_edge.h` 后重编 `creo_worker.exe` 成功（SHA256 `76c31204da99466961ebe9b48cc620d3dabe0ab3824fcec1f12fec2962b3a032`，14,569,472 bytes）；`check_native_layout` 0 问题 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py` 通过 |
| 台账、文档链接、漂移与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_doc_drift` / `check_release_records` 0 问题 |
| Creo 10 实机回归（`test_v098_gearpump_feedback_live.py`） | 2/2 通过：`BUG-331`（`job_id=ee0c4ad6cca24f2eae0bf2137e8a722a`，`bbox_x=[0.0, 24.15]`，`volume_mm3=908.429`，`saved_file_reloaded_and_verified=true`）；`FEAT-210`（`dry_job_id=8739b1e644e64afd9f77d3d304753971` 检出 2 条 `open_tangent_chain` 预警；`apply_job_id=b5feff0dcc2d498680fbed0574b64405` `seed=3 + propagated=2 = 5` 边一次成功，`volume_mm3=3864.347`，`saved_file_reloaded_and_verified=true`） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.98.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-331 | 已实现并经单元测试与 Creo 10 实机验证 | 0.98.0 | v0.98.0 | 已完成（0.98.0 交付） | `schema.dump_plan_operations` 保留 `ExtrudeOp.start_offset`，使内联 `creo_execute_plan` 与 `plan_file` 一致展开偏移拉伸。 |
| FEAT-210 | 已实现并经单元测试与 Creo 10 实机验证 | 0.98.0 | v0.98.0 | 已完成（0.98.0 交付） | 新增 `edge_filter.propagate_tangent_chain` 与 `round dry_run` `open_tangent_chain` 缺口预警并在 compact 回执中透出传播统计。 |
| FEAT-211 | 已实现并经单元测试与文档门禁验证 | 0.98.0 | v0.98.0 | 已完成（0.98.0 交付） | 同步 `creo-modeling` 手册基线至 `0.98.0`，修正 `references/cut.md` 解析平面字段名 `u_axis`/`v_axis` 并补充相切链圆角规则。 |

## 附件

- `MCP_CREO_MechDog-0.98.0-source.zip`
- `MCP_CREO_MechDog-0.98.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.98.0-seed-library.zip`
- `MCP_CREO_MechDog-0.98.0-seed-library.zip.sha256`

种子包 SHA256 为 `22f9fb406f0b4f819fd4d1e651120ba3c9928524e744adb0c650ab2cf09ede53`（种子库内容未变更，仅种子清单版本随 0.98.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。已通过 `tools/check_release_assets.py --tag v0.98.0` 远端逐个下载核对并自证通过（详见 `docs/development/RELEASE-POSTCHECK-2026-11-07.md`）。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.98.0)

## 相对上一正式包核对（上一版本：0.97.0）

| 项目 | 本机核对值 | 对 0.97.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.97.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `76c31204da99466961ebe9b48cc620d3dabe0ab3824fcec1f12fec2962b3a032`（14,569,472 bytes，新增 `edge_tangent_chain.h` 重编） | 升级后重启 MCP 服务并允许首次重编 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.97.0 一致 | 直接沿用 |
