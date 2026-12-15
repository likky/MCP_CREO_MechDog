# 发布记录 v0.81.0

2026-12-15 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.80.0（`v0.80.0`，提交 `f07585a7db5ed35e0246b2c133470453e73cb995`）。

## 验收范围

基于 `main` 发布提交（见 `v0.81.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 6 张工作卡：[BUG-294](../work-items/BUG-294.md)、[BUG-295](../work-items/BUG-295.md)、[BUG-296](../work-items/BUG-296.md)、[FEAT-170](../work-items/FEAT-170.md)、[FEAT-171](../work-items/FEAT-171.md)、[FEAT-172](../work-items/FEAT-172.md)。

## 验证

冻结源码后运行 `bridge.py build`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.81.0`、`ruff check`/`ruff format --check` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 编译链接 `build/creo_worker.exe` 通过 |
| Lint / 未格式化 | 改动 Python 文件 0 / 0；改动 C++ 文件 0 格式回归 |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| Creo 10.0.0.0 原生实机（release 42） | jobs `e4c4347d…`/`30b7b682…`/`40b22c2c…`（解析平面复用回执与告警、镜像展开 compact、圆柱面 `axis_midpoint_mm`/`axis_span_mm`、同名冲突与覆写）、job `0d0660ed…`（护卫舰倾斜板 `sk_bwcurv_p7` 漂移 58.27 mm→`2.274e-13 mm`）、job `e234b97f…`（护卫舰球鼻艏 8 截面 B 样条无手动容差通过且 `before_save_geometry.bbox_mm.max[2]=-4593.522` 与重载一致），均 `saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与本版 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.81.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-294](../work-items/BUG-294.md) | 已有修复但待验收 | 0.81.0 | v0.81.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [BUG-295](../work-items/BUG-295.md) | 已有修复但待验收 | 0.81.0 | v0.81.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机 `sk_bwcurv_p7` 零漂移通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [BUG-296](../work-items/BUG-296.md) | 已有修复但待验收 | 0.81.0 | v0.81.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机球鼻艏通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [FEAT-170](../work-items/FEAT-170.md) | 已有修复但待验收 | 0.81.0 | v0.81.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [FEAT-171](../work-items/FEAT-171.md) | 已有修复但待验收 | 0.81.0 | v0.81.0 | 已有修复但待验收 | 已有修复但待验收 | 离线单测与文档门禁通过；WorkBuddy 黑盒待验。 |
| [FEAT-172](../work-items/FEAT-172.md) | 已有修复但待验收 | 0.81.0 | v0.81.0 | 已有修复但待验收 | 已有修复但待验收 | 离线单测与文档门禁通过；WorkBuddy 黑盒待验。 |

## 附件

- `MCP_CREO_MechDog-0.81.0-source.zip`
- `MCP_CREO_MechDog-0.81.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.81.0-seed-library.zip`
- `MCP_CREO_MechDog-0.81.0-seed-library.zip.sha256`

种子包 SHA256 为 `b86f41cf0821004cf40a239635da3d7b41ab73f44cb0839a2dd4b72f11b6c03d`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.81.0)

## 相对上一正式包核对（上一版本：0.80.0）

上一正式源码包已按 v0.80.0 发布后核对记录验证。本版更新了原生 C++ 执行器（`native/` 8 个文件，需重新编译 `creo_worker.exe`）、Python 服务端（`src/creo_mechdog/`）与调用端 Skill（`.agents/skills/creo-modeling/`）；第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.80.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.80.0` 无变更 | 原文件随包分发 |
| loader DLL | 与 `v0.80.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| callback DLL | 与 `v0.80.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| worker EXE | 本版包含 C++ 修复（BUG-294/295/296、FEAT-170） | 升级后运行 `python bridge.py build` 重编并重启 MCP 生效 |
| `protk.dat` 与注册路径 | 与上一版一致 | 直接沿用现有原生注册 |
