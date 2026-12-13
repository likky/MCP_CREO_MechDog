# 发布记录 v0.71.0

2026-12-13 MINOR，公开工具 130（默认 `compact` 暴露 14），内置种子 12 枚。上一版本：0.70.0（`v0.70.0`，提交 `bb4abcedb948c812bc627314c48b9de2729a2d50`）。

## 验收范围

基于 `codex/bug280-nailclipper-round2-fixes` 合入 `main` 后的工作树（发布提交见 `v0.71.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 2 张工作卡：[FEAT-159](../work-items/FEAT-159.md) 与 [BUG-280](../work-items/BUG-280.md)。

## 验证

在冻结源码后运行 `tools/dev_check.py --skip-unit`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.71.0` 与全量单元测试 `tools/test_unit.py --report <本轮报告路径>`（作为 `--unit-report` 传入 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 868 文件 + C++ 113 文件零回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 14） |
| 台账、文档链接与发布记录门禁 | `consistent: true`（438 唯一 ID，0 断链，0 问题） |
| Creo 10.0.0.0 原生实机（release 42） | `tools/mcp_gate.py --live --confirm-session-usable` 7 / 7 PASS：8 特征复合零件（`V=57575.1326 mm³`）`every_step_reload` `7,452 ms`（原生 `5,828 ms`）→ `final_reload` + 显示冻结 `4,793 ms`（原生 `3,172 ms`，提速 35.68% / 45.57%，`saved_file_reloaded_and_verified=true`）→ `memory` `4,575 ms`（原生 `2,969 ms`，提速 38.61% / 49.06%）；工具列表握手 Token `full` 122,869 → `compact` 8,261（削减 93.28%）；另 BUG-280 4 组实机场景全通过（重载 true） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py --unit-report` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.71.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [FEAT-159](../work-items/FEAT-159.md) | 已有修复但待验收 | 0.71.0 | v0.71.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 11/11、全量 `dev_check` 与 Creo 10 实机测速 7/7 全通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-280](../work-items/BUG-280.md) | 已有修复但待验收 | 0.71.0 | v0.71.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 11/11、全量 `dev_check` 与 Creo 10 实机 4 场景全通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |

## 附件

- `MCP_CREO_MechDog-0.71.0-source.zip`
- `MCP_CREO_MechDog-0.71.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.71.0-seed-library.zip`
- `MCP_CREO_MechDog-0.71.0-seed-library.zip.sha256`

种子包 SHA256 为 `11cc59196810bbd8dcfddb87de3cf57d0369dbd07d360627c89fb63e460e6104`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后核对：四附件已于 2026-12-13 通过 `gh release download v0.71.0` 从远端 Release 逐个下载复核，`tools/check_release_assets.py --tag v0.71.0 --dir ... --body-file ...` 退出码 0，两个 sidecar 与 ZIP 摘要一致且 Release body 双摘要自证通过。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.71.0)

## 相对上一正式包核对（上一版本：0.70.0）

上一正式源码包已按 v0.70.0 发布后核对记录验证。本版更新了 `native/generic_run.cpp`、`native/geometry.cpp`、`native/generic_sketch.cpp`、`native/generic_solid.cpp` 并新增 `native/display_freeze.h`，第三方头与许可无变更。

| 项目 | 本机核对值 | 对 0.70.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.70.0` 无变更 | 原文件随包分发 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1` | `bridge.py build` 按指纹自动维护 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8` | `bridge.py build` 按指纹自动维护 |
| worker EXE | `07d4491c53df1d0de3859ac8f13c201e0cf853bb88cc460466557865983430a3` | 升级源码后需执行 `python bridge.py build` 重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
