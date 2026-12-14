# 发布记录 v0.78.0

2026-12-14 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.77.0（`v0.77.0`，提交 `aea267f4e26b5d0aa06c7c2df828305dd2a9041a`）。

## 验收范围

基于 `codex/bug289-feat167-loft-preview-callback-skill` 合入 `main` 后的工作树（发布提交见 `v0.78.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 3 张工作卡：[BUG-289](../work-items/BUG-289.md)、[BUG-290](../work-items/BUG-290.md) 与 [FEAT-167](../work-items/FEAT-167.md)。

## 验证

在冻结源码后运行 `tools/dev_check.py --work-item BUG-289`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.78.0`、`python bridge.py build` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过），并对实际生成的 `MCP_CREO_MechDog-0.78.0-source.zip` 执行干净目录解压 + `CREO_MCP_TOOL_PROFILE=full` 冒烟单测验证。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 与 C++ 源文件零新增回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 20） |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| 原生增量编译（`python bridge.py build`） | `build/creo_worker.exe` 编译成功 |
| Creo 10.0.0.0 原生实机（release 42） | 2 组场景通过（均重载 true）：场景 A（job `f96e7e21…`）`zero_material_delta_count=1` + `fit="tight"` `effective_zoom=1.1365` 居中无裁切；场景 B（job `fa9b08c5…`/`40144a5d…`）`blend_rebuild_status="regenerated"` + `edge_filter(adjacent_surface_types)` 批量 R5 圆角 `-1371.0248 mm³` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |
| 干净 `source.zip` 解压冒烟单测 | `CREO_MCP_TOOL_PROFILE=full` 下原 0.77.0 失败 2 用例与 `test_bug289_feat167` / `test_bug290_package_allowlist` 全通过 |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.78.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-289](../work-items/BUG-289.md) | 已有修复但待验收 | 0.78.0 | v0.78.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 6/6 与 Creo 10 实机 2 组场景通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [BUG-290](../work-items/BUG-290.md) | 已有修复但待验收 | 0.78.0 | v0.78.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 2/2 与干净 `source.zip` 解压冒烟单测全通过；远端下载复核与用户侧升级验收待验。 |
| [FEAT-167](../work-items/FEAT-167.md) | 已有修复但待验收 | 0.78.0 | v0.78.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 6/6 与 Creo 10 实机 `edge_filter(adjacent_surface_types)` 批量圆角通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |

## 附件

- `MCP_CREO_MechDog-0.78.0-source.zip`
- `MCP_CREO_MechDog-0.78.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.78.0-seed-library.zip`
- `MCP_CREO_MechDog-0.78.0-seed-library.zip.sha256`

种子包 SHA256 为 `e78a3326823f5b1b80468776fb92bab71db9ed0d75db2f3aa9e10d7aca4f0712`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.78.0)

## 相对上一正式包核对（上一版本：0.77.0）

上一正式源码包已按 v0.77.0 发布后核对记录验证。本版更新了 `native/loft_seed.cpp`、`native/generic_verify.cpp`、`native/generic_run.cpp`、`native/generic_dispatch.cpp`、`native/preview.h`、`native/result_delivery.h`、`native/geometry_selectors.cpp`，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.77.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.77.0` 无变更 | 原文件随包分发 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1` | 与上一版一致，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8` | 与上一版一致，直接复用 |
| worker EXE | `a68b1e120377e7fed21d62cffe5d6215f6cf40fd28a9933f7b6d55f2230b0ce5` | 升级源码后需执行 `python bridge.py build` 重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
