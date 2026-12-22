# 发布记录 v0.102.0

2026-12-22 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.101.0（`v0.101.0`，提交 `8dfc920603dd00186fed0c1366b666abe635e21f`）。

## 验收范围

基于 `main` 发布提交（见 `v0.102.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 6 项：`BUG-337`、`FEAT-220`、`BUG-338`、`FEAT-221`、`FEAT-222`、`FEAT-223`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_doc_drift.py`、`tools/check_native_layout.py`、`tools/check_release_records.py --version 0.102.0`、`tools/dev_check.py`（风格基线 + 离线验收 + 全量单元测试）；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`creo_worker.exe`） | 更新 `native/mirror_draft_sweep.cpp`、`native/assembly_constraints.cpp`、`native/point_probe.cpp`、`native/generic_round.cpp` 后重编 `creo_worker.exe` 成功（SHA256 `b8aab23767d8f1426cf10ad49f71d5daaa3c2ea8714b00a94ed69afee7d1542b`，14,693,888 bytes）；`check_native_layout` 0 问题 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py` 通过 |
| 台账、文档链接、漂移与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_doc_drift` / `check_release_records` 0 问题 |
| Creo 10 实机回归（`test_v0102_claw_feedback_live.py`） | 3/3 全项通过（全部 `saved_file_reloaded_and_verified=true`）：`BUG-337` 不对齐 `profile_frame` 快速失败回滚并报出实际 `section_frame` 与 `trajectory_reversed=true`（`job_id=07d4bb60815942d585982e9d3729147e`），按回执对齐后一次成功（`job_id=39f5f0666d8746b69433dc63229b03e8`）；`FEAT-222` 单 op `full_round` + `edge_filter` 自动配对 4 条对称端面边为 2 组满板厚圆角（`job_id=cfb0a0cbc20d4e97aac3a33b50f89114`，实测 `ΔV=-362.141 mm³` 与解析 `-362.141 mm³` 零误差）；`FEAT-220`/`FEAT-221`/`BUG-338` 零件替换后 `regenerate(reload_components=true, rebind_by_name=true)` 原地刷新双实例体积 `2000.0 -> 4000.0 mm³`（`job_id=90fefcdb223e4f0ea2351423b20ac878`）、装配体 `probe_points` compact 直出结果与精确合并区间 `[0,10]`/`[30,40]`（`job_id=b8ddf532073340faafa8463e9e88af07`）、同名装配 `replace_if_exists=true` 覆盖成功（`job_id=3a768133c0634c71b2d7d8b7393b8077`） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.102.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-337 | 已实现并经单元测试与 Creo 10 实机验证 | 0.102.0 | v0.102.0 | 已完成（0.102.0 交付） | `sweep` 显式 `profile_frame` 不在实际起扫端截面平面内时快速失败回滚并输出实际 `section_frame` 与 `trajectory_reversed`，消除静默错位 90° 实体。 |
| FEAT-220 | 已实现并经单元测试与 Creo 10 实机验证 | 0.102.0 | v0.102.0 | 已完成（0.102.0 交付） | `creo_new_assembly` 支持 `replace_if_exists=true`；`creo_regenerate` 支持 `rebind_by_name=true` 与 `component_source_overrides` 原地重绑并刷新装配组件源。 |
| BUG-338 | 已实现并经单元测试与 Creo 10 实机验证 | 0.102.0 | v0.102.0 | 已完成（0.102.0 交付） | 将 `probe_points` 纳入 `field_tiers` 与 `compact_sections` 白名单，compact 回执直接保留 `probe_points` 结果。 |
| FEAT-221 | 已实现并经单元测试与 Creo 10 实机验证 | 0.102.0 | v0.102.0 | 已完成（0.102.0 交付） | `probe_points` 扩展至支持装配体根坐标系跨组件只读探点，返回 `hit_components` 与跨组件合并世界区间。 |
| FEAT-222 | 已实现并经单元测试与 Creo 10 实机验证 | 0.102.0 | v0.102.0 | 已完成（0.102.0 交付） | `full_round` 支持 `edge_filter`、2k 对称孪生边自动配对与多组 `references[]`/`reference_mode="sequential"`。 |
| FEAT-223 | 已实现并经单元测试与文档门禁验证 | 0.102.0 | v0.102.0 | 已完成（0.102.0 交付） | 同步 `creo-modeling` 手册至 `0.102.0`，覆盖上述修复与机械爪实战经验。 |

## 附件

- `MCP_CREO_MechDog-0.102.0-source.zip`
- `MCP_CREO_MechDog-0.102.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.102.0-seed-library.zip`
- `MCP_CREO_MechDog-0.102.0-seed-library.zip.sha256`

种子包 SHA256 为 `670993db819e1d10499387555593d70399fb67d76f2ada2dcb686e120cd6dc48`（种子库内容未变更，仅种子清单版本随 0.102.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。已通过 `tools/check_release_assets.py --tag v0.102.0` 远端逐个下载核对并自证通过（详见 `docs/development/RELEASE-POSTCHECK-2026-11-07.md`）。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.102.0)

## 相对上一正式包核对（上一版本：0.101.0）

| 项目 | 本机核对值 | 对 0.101.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.101.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `b8aab23767d8f1426cf10ad49f71d5daaa3c2ea8714b00a94ed69afee7d1542b`（14,693,888 bytes，更新 4 个原生 TU 重编） | 升级后重启 MCP 服务并允许首次重编 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.101.0 一致 | 直接沿用 |
