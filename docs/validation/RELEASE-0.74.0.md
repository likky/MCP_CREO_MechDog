# 发布记录 v0.74.0

2026-12-14 MINOR，公开工具 130（默认 `compact` 暴露 16），内置种子 12 枚。上一版本：0.73.0（`v0.73.0`，提交 `0b7177f76adbeea152087beea311a26a946cdc37`）。

## 验收范围

基于 `codex/feat162-bug284-v074-frigate-fixes` 合入 `main` 后的工作树（发布提交见 `v0.74.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 2 张工作卡：[FEAT-162](../work-items/FEAT-162.md) 与 [BUG-284](../work-items/BUG-284.md)。

## 验证

在冻结源码后运行 `tools/dev_check.py --work-item FEAT-162`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.74.0` 与全量单元测试 `tools/test_unit.py`（绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 871 文件 + C++ 115 文件零回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 16） |
| 台账、文档链接与发布记录门禁 | `consistent: true`（445 唯一 ID，1931 链接 0 断链，0 问题） |
| Creo 10.0.0.0 原生实机（release 42） | 5 / 5 场景全通过：`boolean_bodies` 仅用 body `label` 旋转体∩棱柱（job `6b5e909b…`，体积 `30611.567 mm³`，Z `[-10, 10]`，重载 true）、`operations_result[1]` 单 op 子树直出（`subtree_inline=true`，`total=1`）、JPEG `fit="bbox"` + `zoom=2.0` + `target_mm=[20, 0, 0]`（job `9566db17…`，8227 B，`pan_zoom_code=0`）、零去料切割双侧区间诊断（job `099cc9fd…`，回滚 true，`material_interval_mm=[-10, 0]`）+ `into_material=true` 重提成功（job `8cc3b5aa…`，体积 `7500.0 mm³`，重载 true）、`mode="add", into_material=true` + 悬空背向增料告警（job `83b76d42…`，重载 true）及三点斜基准面 `inclined_plane_default` / `0.01 mm`（job `8ea225cb…`，重载 true） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.74.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [FEAT-162](../work-items/FEAT-162.md) | 已有修复但待验收 | 0.74.0 | v0.74.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 8/8、布局门禁 9/9、全量 `dev_check` 与 Creo 10 实机 5 场景全通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-284](../work-items/BUG-284.md) | 已有修复但待验收 | 0.74.0 | v0.74.0 | 已有修复但待验收 | 已有修复但待验收 | 单测、全量 `dev_check` 与 Creo 10 实机通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |

## 附件

- `MCP_CREO_MechDog-0.74.0-source.zip`
- `MCP_CREO_MechDog-0.74.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.74.0-seed-library.zip`
- `MCP_CREO_MechDog-0.74.0-seed-library.zip.sha256`

种子包 SHA256 为 `2ec6914c3b76f502c25b80c5e3b9c366b511856696b1df4a84b95100bf0fc7fa`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后核对：四附件已于 2026-12-14 通过 `tools/check_release_assets.py --tag v0.74.0` 从远端 Release 逐个下载复核并退出码 0，两个 sidecar 与 ZIP 摘要一致且 Release body 双摘要自证通过。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.74.0)

## 相对上一正式包核对（上一版本：0.73.0）

上一正式源码包已按 v0.73.0 发布后核对记录验证。本版新增 `native/cut_diagnostics.h` 并更新了 `native/generic_solid.cpp`、`native/sketch_coordinates.cpp`、`native/generic_sketch.cpp`、`native/generic_api.h`、`native/preview.h` 与 `native/generic_dispatch.cpp`，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.73.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.73.0` 无变更 | 原文件随包分发 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1` | 与上一版一致，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8` | 与上一版一致，直接复用 |
| worker EXE | `7e77cddcc9c3245a8fc10d3e5b6b2afc9a17063baa8b6e2f417490ee9b5ff5bf` | 升级源码后需执行 `python bridge.py build` 重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
