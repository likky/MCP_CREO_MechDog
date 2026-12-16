# 发布记录 v0.82.0

2026-12-16 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.81.0（`v0.81.0`，提交 `89bbf931667185b0fcc14a0f190a7c695fc1cfea`）。

## 验收范围

基于 `main` 发布提交（见 `v0.82.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 4 张工作卡：[BUG-297](../work-items/BUG-297.md)、[BUG-298](../work-items/BUG-298.md)、[FEAT-173](../work-items/FEAT-173.md)、[FEAT-174](../work-items/FEAT-174.md)。

## 验证

冻结源码后运行 `bridge.py build`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.82.0`、`ruff check`/`ruff format --check` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 编译链接 `build/creo_worker.exe` 通过 |
| Lint / 未格式化 | 改动 Python 文件 0 / 0；改动 C++ 文件 0 格式回归 |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| Creo 10.0.0.0 原生实机（release 42） | job `929c194e56cb4cbd9db82dc4e0f69377`（种子放样 3 截面 `before_save_geometry.bbox_mm.source="solid_face_tessellation"`、`max[2]=158.7500` 与重载一致）；job `74a2a60cbdeb47f3903b7e0a7125205d`（续建 + 轴阵列自动前置 `axis_auto_reordered=true`，rev2）；job `37ae9651267f4dccb93cbfd27b22e51f`（不可前移轴 `AXIS_PATTERN_AXIS_AFTER_LEADER` 且回滚成功）；jobs `fc5911bf…`/`0cb1794c…`（M6×0.25 60/150 圈外螺纹外圆柱真切穿、径向 ±3.000 mm）及独立复测 `4974fc8c…`/`54e47639…`（360 圈自动分块、44 实例整机），均 `saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单元测试通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与本版 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.82.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-297](../work-items/BUG-297.md) | 已有修复但待验收 | 0.82.0 | v0.82.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [BUG-298](../work-items/BUG-298.md) | 已有修复但待验收 | 0.82.0 | v0.82.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机 60/150/360 圈通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [FEAT-173](../work-items/FEAT-173.md) | 已有修复但待验收 | 0.82.0 | v0.82.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机正/负向通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [FEAT-174](../work-items/FEAT-174.md) | 已有修复但待验收 | 0.82.0 | v0.82.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |

## 附件

- `MCP_CREO_MechDog-0.82.0-source.zip`
- `MCP_CREO_MechDog-0.82.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.82.0-seed-library.zip`
- `MCP_CREO_MechDog-0.82.0-seed-library.zip.sha256`

种子包 SHA256 为 `d36de6a1cf99f5fb61cad848058129f21f4e4ef240dee8337a8da1bb301e32ab`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.82.0)

## 相对上一正式包核对（上一版本：0.81.0）

上一正式源码包已按 v0.81.0 发布后核对记录验证。本版更新了原生 C++ 执行器（`native/` 4 个文件：`generic_dispatch.cpp`、`generic_verify.cpp`、`mirror_draft_sweep.cpp`、`placement.cpp`，需重新编译 `creo_worker.exe`）、Python 服务端（`src/creo_mechdog/`）与调用端 Skill（`.agents/skills/creo-modeling/`）；第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.81.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.81.0` 无变更 | 原文件随包分发 |
| loader DLL | 与 `v0.81.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| callback DLL | 与 `v0.81.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| worker EXE | 本版包含 C++ 修复（BUG-297/298、FEAT-173/174） | 升级后运行 `python bridge.py build` 重编并重启 MCP 生效 |
| `protk.dat` 与注册路径 | 与上一版一致 | 直接沿用现有原生注册 |
