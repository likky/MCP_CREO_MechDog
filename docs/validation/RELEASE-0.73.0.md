# 发布记录 v0.73.0

2026-12-13 MINOR，公开工具 130（默认 `compact` 暴露 16），内置种子 12 枚。上一版本：0.72.0（`v0.72.0`，提交 `0a1d0b4224845407c3214287a614463aad75ff5f`）。

## 验收范围

基于 `codex/v0730-sketch-edge-round-ux` 合入 `main` 后的工作树（发布提交见 `v0.73.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 2 张工作卡：[FEAT-161](../work-items/FEAT-161.md) 与 [BUG-283](../work-items/BUG-283.md)。

## 验证

在冻结源码后运行 `tools/dev_check.py`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.73.0` 与全量单元测试 `tools/test_unit.py`（绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 870 文件 + C++ 114 文件零回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 16） |
| 台账、文档链接与发布记录门禁 | `consistent: true`（443 唯一 ID，0 断链，0 问题） |
| Creo 10.0.0.0 原生实机（release 42） | 4 / 4 场景全通过：`Arc.arc_policy="minor"` + `endpoint_policy="weld"` 默认 0.01 mm 容差（job `d8cfab69…`，体积 `199.1415925 mm³`，重载 true）、`edge_filter.on_face: {kind:"plane", normal:[0,0,1], offset:1.0}` + `round(dry_run=True, size=0.5)`（job `b0ad95d9…`，命中 5 条边，`half_thickness_warning=true` / `adjacent_wall_span` / `min_adjacent_wall_width_mm=1.0`）、同几何平面实圆角（job `a341381f…`，体积 `199.1416 → 196.0131 mm³`，重载 true）、`b_spline.through_points` `parameterization="uniform"`（job `fe64b66d…`，体积 `425.9735 mm³`，重载 true） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.73.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [FEAT-161](../work-items/FEAT-161.md) | 已有修复但待验收 | 0.73.0 | v0.73.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 11/11、布局门禁 9/9、全量 `dev_check` 与 Creo 10 实机 4 场景全通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-283](../work-items/BUG-283.md) | 已有修复但待验收 | 0.73.0 | v0.73.0 | 已有修复但待验收 | 已有修复但待验收 | 单测、全量 `dev_check` 与 Creo 10 实机通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |

## 附件

- `MCP_CREO_MechDog-0.73.0-source.zip`
- `MCP_CREO_MechDog-0.73.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.73.0-seed-library.zip`
- `MCP_CREO_MechDog-0.73.0-seed-library.zip.sha256`

种子包 SHA256 为 `e7ee3ff9936ba3005f91b590dae95b3afb03db89a2e297d93694172ea895c832`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后核对：四附件已于 2026-12-13 通过 `gh release download v0.73.0` 从远端 Release 逐个下载复核，`tools/check_release_assets.py --tag v0.73.0 --dir ... --body-file ...` 退出码 0，两个 sidecar 与 ZIP 摘要一致且 Release body 双摘要自证通过。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.73.0)

## 相对上一正式包核对（上一版本：0.72.0）

上一正式源码包已按 v0.72.0 发布后核对记录验证。本版新增 `native/edge_filter_plane.h` 并更新了 `native/geometry_selectors.cpp` 与 `native/round_per_edge.h`，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.72.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.72.0` 无变更 | 原文件随包分发 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1` | 与上一版一致，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8` | 与上一版一致，直接复用 |
| worker EXE | `f625143792a58c02721c53f69ad27f0d69fc47b7972c28406f095ede216ea7fb` | 升级源码后需执行 `python bridge.py build` 重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
