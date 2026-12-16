# 发布记录 v0.84.1

2026-12-16 PATCH，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.84.0（`v0.84.0`，提交 `3514c14888591be53e26e68b006cdedf50825e04`）。

## 验收范围

基于 `main` 发布提交（见 `v0.84.1` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0。本版交付 1 张工作卡：[BUG-301](../work-items/BUG-301.md)。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.84.1`、`ruff check`/`ruff format --check` 与全量单元测试 `tools/test_unit.py`；打包绑定的全量单测报告与运行状态在发布提交（见 `v0.84.1` 标签）上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144）。

| 项目 | 结果 |
| --- | --- |
| 生产代码 | 无变更（仅 `tests/unit/test_worker_daemon.py` 补 `bridge.native_environment` 桩；工具面、原生与模型语义同 0.84.0） |
| 单测自洽验证 | `tests.unit.test_worker_daemon` 5 项通过；「`config()` 必不被调用」守卫探针 `HERMETIC_OK`（模拟无 `config.json` 环境不触达本机配置读取） |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |
| GitHub Actions | Development checks 全绿（见发布后核对） |

未测范围：沿用 0.84.0（WorkBuddy 黑盒、Creo 9/12.4 对照、运行中服务进程内预检实测）。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.84.1.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-301](../work-items/BUG-301.md) | 已有修复但待验收 | 0.84.1 | v0.84.1 | 已有修复但待验收 | 已有修复但待验收 | 单测自洽修复与守卫探针通过；最终验收为 v0.84.1 推送后 GitHub Actions Development checks 全绿。 |

## 附件

- `MCP_CREO_MechDog-0.84.1-source.zip`
- `MCP_CREO_MechDog-0.84.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.84.1-seed-library.zip`
- `MCP_CREO_MechDog-0.84.1-seed-library.zip.sha256`

种子包 SHA256 为 `2f8e36d628e10b07d04ad65909598b617c4c5abbd1972a7c739ea19009c04084`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.84.1)

## 相对上一正式包核对（上一版本：0.84.0）

| 项目 | 本机核对值 | 对 0.84.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.84.0 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.84.0 一致 | 无变化，直接复用 |
| callback DLL | 与 0.84.0 一致 | 无变化，直接复用 |
| worker EXE | 与 0.84.0 一致（未重编） | 无变化，直接复用 |
| `protk.dat` 与注册路径 | 与 0.84.0 一致 | 直接沿用 |
