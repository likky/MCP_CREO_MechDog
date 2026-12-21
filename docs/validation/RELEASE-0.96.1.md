# 发布记录 v0.96.1

2026-12-21 PATCH，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，无 C++ 原生变更。上一版本：0.96.0（`v0.96.0`，提交 `e2af9dfb05e3f8ff75bcbb700540d296243272e3`）。

## 验收范围

基于 `main` 发布提交（见 `v0.96.1` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 3 项：`BUG-330`、`FEAT-208`、`FEAT-209`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.96.1`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report build/release-0.96.1/unit_report_0.96.1.json`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 纯 Python / Schema / Skill 变更，原生 C++ 与 `creo_worker.exe` 与 `0.96.0` 逐字节一致，直接复用 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 专项单测与黄金快照 | `test_bug330_feat208_helical_frame_and_docs`（6/6）、`test_v096_rover_feedback_fixes`（8/8）及 5 套件干净树冒烟全部通过 |
| Creo 10 实机 `test_bug330_helical_profile_frame_live.py` | 1/1 通过：显式 `profile_frame` + `constant_normal_follow_axis(twist_segments=6)` + 10× `axis_pattern` + 同计划 `mirror`（job `669dbaeaa7e64ef19da6315986ae930f`，model `d1247794d3504d2ea098d51d86a5c552`）一次通过，`volume_mm3=12108.6437`、`max_xy=25.6752 mm`、`z=[-12.5, 12.5]`，`saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.96.1.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-330 | 已实现并经单测与 Creo 10 实机验证 | 0.96.1 | v0.96.1 | 已完成（0.96.1 交付） | `constant_normal_follow_axis` 实体/切除多段内部接缝自动加 `<=0.02 mm` 轴向微重叠防共面退化（首尾零超界），并在回执直出 `profile_frame_base_u_axis`/`profile_frame_base_v_axis`/`profile_frame_source`/`segment_overlap_mm`。 |
| FEAT-208 | 已实现并经单测验证 | 0.96.1 | v0.96.1 | 已完成（0.96.1 交付） | `creo_capabilities` 补齐 `revolve.axis`、`mirror.plane`、`datum_axis.references`、`helical_sweep.profile_frame` 的 ≤135 字符合法 JSON 示例。 |
| FEAT-209 | 已实现并经单测验证 | 0.96.1 | v0.96.1 | 已完成（0.96.1 交付） | 更新 `creo-modeling` skill（基线 `0.96.1`），补齐 `sweep.md`/`sketch.md`/`assembly.md`/`lessons.md` 跨软件建模避坑规则。 |

## 附件

- `MCP_CREO_MechDog-0.96.1-source.zip`
- `MCP_CREO_MechDog-0.96.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.96.1-seed-library.zip`
- `MCP_CREO_MechDog-0.96.1-seed-library.zip.sha256`

种子包 SHA256 为 `57f70cef4b69b7eaead4da46260a9a207bf3426ea22c9905d460bbc3ca049507`（种子库内容未变更，仅种子清单版本随 0.96.1 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.96.1)

## 相对上一正式包核对（上一版本：0.96.0）

| 项目 | 本机核对值 | 对 0.96.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.96.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `6c9a3846ed9977f5c9b5ac24dcd892d7dc91ce1e6c158d5ef5d4b90424edb595`（14,522,368 bytes，未变更） | 无需重编，仅需重启 MCP 服务加载新 Python 代码 |
| `protk.dat` 与注册路径 | 与 0.96.0 一致 | 直接沿用 |
