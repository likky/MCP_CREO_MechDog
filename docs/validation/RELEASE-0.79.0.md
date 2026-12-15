# 发布记录 v0.79.0

2026-12-15 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.78.0（`v0.78.0`，提交 `08eb4d86ff45c124e7e9d9716caf69093136323c`）。

## 验收范围

基于 `codex/feat-168-loft-planes-preflight` 合入 `main` 后的工作树（发布提交见 `v0.79.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 3 张工作卡：[BUG-291](../work-items/BUG-291.md)、[BUG-292](../work-items/BUG-292.md) 与 [FEAT-168](../work-items/FEAT-168.md)。

## 验证

冻结源码后运行 `tools/dev_check.py`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.79.0`、`python bridge.py build` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 与 C++ 源文件零新增回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 20） |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| 原生增量编译（`python bridge.py build`） | `build/creo_worker.exe` 编译成功 |
| Creo 10.0.0.0 原生实机（release 42） | BUG-291 准入即拒（复现原失败 U 形薄环带）；FEAT-168 `YZ`/`XZ`/`YZ` 三场景放样；BUG-292 `1600×520`/`800×1200`/`1000×1000` 三场景，均 `saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.79.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-291](../work-items/BUG-291.md) | 已有修复但待验收 | 0.79.0 | v0.79.0 | 已有修复但待验收 | 已有修复但待验收 | 准入拦截与原失败输入复现通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [BUG-292](../work-items/BUG-292.md) | 已有修复但待验收 | 0.79.0 | v0.79.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 总装三组宽高比实机通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [FEAT-168](../work-items/FEAT-168.md) | 已有修复但待验收 | 0.79.0 | v0.79.0 | 已有修复但待验收 | 已有修复但待验收 | `YZ`/`XZ`/`YZ` 三场景体积与解析值吻合、重载 true；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |

## 附件

- `MCP_CREO_MechDog-0.79.0-source.zip`
- `MCP_CREO_MechDog-0.79.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.79.0-seed-library.zip`
- `MCP_CREO_MechDog-0.79.0-seed-library.zip.sha256`

种子包 SHA256 为 `17ef7f66e890168a827bdf2a46751299756d3b00aec7650e23125e6355cc3f7f`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.79.0)

## 相对上一正式包核对（上一版本：0.78.0）

上一正式源码包已按 v0.78.0 发布后核对记录验证。本版更新了 `native/preview.h`、`native/generic_verify.cpp`、`src/creo_mechdog/generic_bridge.py`、`src/creo_mechdog/server_parts/tools_model.py`、`src/creo_mechdog/server_parts/tools_server.py` 与 `src/creo_mechdog/capabilities_parts/families_surface.py`，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.78.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.78.0` 无变更 | 原文件随包分发 |
| loader DLL | 与 `v0.78.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| callback DLL | 与 `v0.78.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| worker EXE | 由本版源码重编（`python bridge.py build`） | 升级源码后需重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
