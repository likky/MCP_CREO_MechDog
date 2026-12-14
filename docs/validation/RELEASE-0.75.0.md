# 发布记录 v0.75.0

2026-12-14 MINOR，公开工具 130（默认 `compact` 暴露 19），内置种子 12 枚。上一版本：0.74.0（`v0.74.0`，提交 `686641d81e54c202fb69c7f32218c22d0adf7600`）。

## 验收范围

基于 `codex/feat163-bug285-v075-drone-petal-fixes` 合入 `main` 后的工作树（发布提交见 `v0.75.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 2 张工作卡：[FEAT-163](../work-items/FEAT-163.md) 与 [BUG-285](../work-items/BUG-285.md)。

## 验证

在冻结源码后运行 `tools/dev_check.py --work-item FEAT-163`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.75.0` 与全量单元测试 `tools/test_unit.py`（绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 872 文件 + C++ 115 文件零回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 19） |
| 台账、文档链接与发布记录门禁 | `consistent: true`（447 唯一 ID，0 断链，0 问题） |
| Creo 10.0.0.0 原生实机（release 42） | 2 / 2 场景全通过：单草图 4 条同心散热槽切除 + `volume_tolerance_mm3=1.0` + `cut_interval_mm`（`[0,0,10]→[0,0,7]`）+ 大小写不敏感 `label_filter` + 统一 `endpoints_mm`（34/34 边）（job `412bd882…`，重载 true）；被打断 Ø25.4 圆盘缘 `circle_policy="all_arcs"` 圆角（job `adcf7d26…`，`ΔV=-15.5226 mm³`，重载 true） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.75.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [FEAT-163](../work-items/FEAT-163.md) | 已有修复但待验收 | 0.75.0 | v0.75.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 8/8、布局门禁 9/9、compact 门禁 14/14、全量 `dev_check` 与 Creo 10 实机 2 场景全通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-285](../work-items/BUG-285.md) | 已有修复但待验收 | 0.75.0 | v0.75.0 | 已有修复但待验收 | 已有修复但待验收 | 单测、全量 `dev_check` 与 Creo 10 实机通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |

## 附件

- `MCP_CREO_MechDog-0.75.0-source.zip`
- `MCP_CREO_MechDog-0.75.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.75.0-seed-library.zip`
- `MCP_CREO_MechDog-0.75.0-seed-library.zip.sha256`

种子包 SHA256 为 `cdb797de2ff9dd13e0578672e29b61685f80d26c9340c33768cd7da17277d8b8`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后核对：四附件已于 2026-12-14 通过 `tools/check_release_assets.py --tag v0.75.0` 从远端 Release 逐个下载复核并退出码 0，两个 sidecar 与 ZIP 摘要一致且 Release body 双摘要自证通过。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.75.0)

## 相对上一正式包核对（上一版本：0.74.0）

上一正式源码包已按 v0.74.0 发布后核对记录验证。本版更新了 `native/section_diagnostics.h`、`native/generic_solid.cpp`、`native/geometry_selectors.cpp`、`native/generic_round.cpp` 与 `native/generic_inspection.cpp`，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.74.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.74.0` 无变更 | 原文件随包分发 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1` | 与上一版一致，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8` | 与上一版一致，直接复用 |
| worker EXE | `054a230e55fe938e012c812bd54a9a688ec8aa3a8b993395ff703729621f12a1` | 升级源码后需执行 `python bridge.py build` 重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
