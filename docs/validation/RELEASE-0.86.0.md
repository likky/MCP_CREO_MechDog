# 发布记录 v0.86.0

2026-12-17 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.85.0（`v0.85.0`，提交 `3b6f61ba1e663f50ea4c989388a74edb3c022147`）。

## 验收范围

基于 `main` 发布提交（见 `v0.86.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0 / MSVC x64 与匹配 Toolkit SDK。本版交付 2 张工程整理工作卡：[DEV-133](../work-items/DEV-133.md)、[DEV-134](../work-items/DEV-134.md)。来源：阶段四计划（native Toolkit RAII 守卫与根目录入口规范化）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.86.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py`；打包绑定的全量单测报告在发布提交（见 `v0.86.0` 标签）上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），DEV-130 解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 生产代码 | 新增 `native/toolkit_raii.h`（`ProArrayHandle<T>`/`ScopedHandle<T, FreeFn>`），迁移 18 个 Worker 原生源码文件；`pyproject.toml` `[project.scripts] creo-mechdog`、`__main__.py` 无参入口与 7 个根垫片 import 时弃用提示；`server._SOURCE_NAMES` 纳入 `native/toolkit_raii.h` |
| 原生构建 | `bridge.py build` 成功生成 `build/creo_worker.exe`（MSVC + 本机 Toolkit SDK） |
| 离线原生回归 | `tools/test_toolkit_raii.py` `success=true`（释放一次/空守卫/重分配/提前返回/异常/`release()`/移动语义）；`tools/live_tests/test_stl_export.py` `cases=27` 通过；`tools/test_surface_measure_guard.py` `cases=3` 通过 |
| 实机（本机 Creo 10.0.0.0） | `tools/live_tests/test_general.py` 首轮 5 个作业（`ee04dbb6…`、`ddeb102a…`、`bc309efe…`、`1a0ea269…`、`4bf3439d…`）均 `stage=verified` 且 `saved_file_reloaded_and_verified=true`，含草图/拉伸/改尺寸与多母线支架体的体积和包围盒断言 |
| 离线单测 | 新增 `tests/native/test_toolkit_raii.cpp`、`tools/test_toolkit_raii.py`、`tests/unit/test_legacy_shims.py`，`test_f08_contract.py` 源码哨兵适配 RAII 写法；全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |
| 门禁 | `check_native_layout.py` `consistent=true`（50 个 Worker TU）；`check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题；`dev_check.py` 风格 0 回归、离线验收 3/3 |
| 入口验证 | 可编辑安装生成 `.venv/Scripts/creo-mechdog.exe`，入口元数据 `('creo-mechdog', 'creo_mechdog.__main__:main')`；`tools/test_mcp.py --legacy-entry` `tool_count=130, session_connected=true`；`seeds.py` CLI 零 DeprecationWarning |

未测范围：WorkBuddy 黑盒；Creo 9/12.4 独立对照；实机驱动未跑到末尾的转体与钣金盘用例（复跑时在 `creo_extrude` 遇到 `toolkit-channel.json` 的 `WinError 5`，为环境通道占用，非几何失败）；真实 MCP 客户端逐一切换到 `creo-mechdog` 入口。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.86.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [DEV-133](../work-items/DEV-133.md) | 已有修复但待验收 | 0.86.0 | v0.86.0 | 已有修复但待验收 | 已有修复但待验收 | `toolkit_raii.h` 与 18 个源码文件迁移；离线原生单测、构建、全量单测与 5 个实机作业通过；余更多实机回归。 |
| [DEV-134](../work-items/DEV-134.md) | 已有修复但待验收 | 0.86.0 | v0.86.0 | 已有修复但待验收 | 已有修复但待验收 | `creo-mechdog` 入口、7 个根垫片 import 弃用提示与文档同步；余真实客户端配置复核。 |

## 附件

- `MCP_CREO_MechDog-0.86.0-source.zip`
- `MCP_CREO_MechDog-0.86.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.86.0-seed-library.zip`
- `MCP_CREO_MechDog-0.86.0-seed-library.zip.sha256`

种子包 SHA256 为 `5a531d47b4af593c54d8c5f2e407a12ce91a93872d88d7a8a83ac061b6e9bf65`（种子库内容未变更，仅种子清单版本随 0.86.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.86.0)

## 相对上一正式包核对（上一版本：0.85.0）

| 项目 | 本机核对值 | 对 0.85.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.85.0 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.85.0 一致 | 无变化，直接复用 |
| callback DLL | 与 0.85.0 一致 | 无变化，直接复用 |
| worker EXE | **重新编译**（DEV-133 RAII 迁移涉及 18 个 Worker 原生源码文件） | 需随包替换 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.85.0 一致 | 直接沿用 |
