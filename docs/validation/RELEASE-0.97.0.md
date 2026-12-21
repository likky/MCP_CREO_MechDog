# 发布记录 v0.97.0

2026-12-21 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.96.1（`v0.96.1`，提交 `0ad6a3513bee936e7c2eacb81ac5090b7067c696`）。

## 验收范围

基于 `main` 发布提交（见 `v0.97.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 1 项：`DEV-142`（仓库瘦身与 AI 研发工程治理，按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_doc_drift.py`、`tools/check_native_layout.py`、`tools/check_release_records.py --version 0.97.0`、`tools/dev_check.py --work-item DEV-142`（风格基线 + 离线验收 + 全量单元测试）；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 拆分 4 个贴线 TU 与 `stl_export.h` 后重编 `creo_worker.exe` 成功（SHA256 `86714f7e4febe4a3e1e6e5c3cda706960f118d4cf75c5c5cc7b6129004e69745`，14,544,896 bytes）；`check_native_layout` 0 问题 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 0 回归（`pyproject.toml` 哈希未变，`style-baseline.json` 0 回归）；`tools/dev_check.py --work-item DEV-142` 通过 |
| 台账、文档链接、漂移与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_doc_drift` / `check_release_records` 0 问题 |
| 仓库瘦身量化对比 | 受控文件 `2,649 → 2,482`；`docs/` Markdown `~1,048 KB → 495 KB`；`lessons.md` `44.6 → 3.7 KB`；`BACKLOG_COMPLETED.md` `92.9 → 15.9 KB`；>2000 行 Python 文件 `4 → 0`；贴线 C++ TU `4 → 0`；`recipes` 双份 → 单源 |
| Creo 10 公开 MCP 黑盒回归 | `run_id=a2992a` 8/8 通过（58.141s：`s01`/`s05`/`s11`/`s14`/`s15`/`s16`/`s18`/`s26`，覆盖协议、草图、拉伸/回转、壳体、导出、圆角预检/倒角、选边过滤与配方分页） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 其余 48 个场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.97.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| DEV-142 | 已实现并经全量单测、离线门禁与 Creo 10 黑盒实机验证 | 0.97.0 | v0.97.0 | 已完成（0.97.0 交付） | 归档并裁剪历史文档与 134 个无引用实机脚本、按域拆分 `REFERENCE_SYNTAX.md`、统一 `src/creo_mechdog/recipes/` 单源、新增 `.ignore` 与 `tools/check_doc_drift.py`、拆分 4 个贴线 C++ TU 与 4 个 2,000+ 行 Python 模块、`NATIVE_TUS`/`_SOURCE_NAMES` 自动发现、浓缩 6 份历史验证 JSON。 |

## 附件

- `MCP_CREO_MechDog-0.97.0-source.zip`
- `MCP_CREO_MechDog-0.97.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.97.0-seed-library.zip`
- `MCP_CREO_MechDog-0.97.0-seed-library.zip.sha256`

种子包 SHA256 为 `2c1503ff49a37735b20c130c9036b907b662a2138466012e378d664dc44f46fb`（种子库内容未变更，仅种子清单版本随 0.97.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。已通过 `tools/check_release_assets.py --tag v0.97.0` 远端逐个下载核对并自证通过（详见 `docs/development/RELEASE-POSTCHECK-2026-11-07.md`）。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.97.0)

## 相对上一正式包核对（上一版本：0.96.1）

| 项目 | 本机核对值 | 对 0.96.1 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.96.1 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `86714f7e4febe4a3e1e6e5c3cda706960f118d4cf75c5c5cc7b6129004e69745`（14,544,896 bytes，C++ TU 拆分重编） | 升级后重启 MCP 服务并允许首次重编 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.96.1 一致 | 直接沿用 |
