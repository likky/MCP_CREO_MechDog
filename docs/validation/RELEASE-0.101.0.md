# 发布记录 v0.101.0

2026-12-22 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.100.0（`v0.100.0`，提交 `0af14616c93bbfde048f4208eba80de992fed83f`）。

## 验收范围

基于 `main` 发布提交（见 `v0.101.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 4 项：`FEAT-217`、`BUG-336`、`FEAT-218`、`FEAT-219`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_doc_drift.py`、`tools/check_native_layout.py`、`tools/check_release_records.py --version 0.101.0`、`tools/dev_check.py`（风格基线 + 离线验收 + 全量单元测试）；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`creo_worker.exe`） | 更新 `native/point_probe.cpp` 后重编 `creo_worker.exe` 成功（SHA256 `61172f07851eab67f9ca22a41f1602f7c27b64be16ddf28d5b64af6e54c89d6d`，14,632,448 bytes）；`check_native_layout` 0 问题 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py` 通过 |
| 台账、文档链接、漂移与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_doc_drift` / `check_release_records` 0 问题 |
| Creo 10 实机回归（`test_v0101_track_feedback_live.py`） | 全项通过（`model_id=bce6909ec6ca42288742eecc08c5ac38`，`rev=3`，全部 `saved_file_reloaded_and_verified=true`）：`FEAT-217` 621 点闭环路径 24 站窗口切除自动单草图批处理合并为 2 个 op（`job_id=55d5898963f142eabf973583ecb9c576`，实测 `ΔV=-92160.00 mm³`，与理论值 `-92160.00 mm³` 零误差）；`FEAT-217` 8 站甲/乙交错 `plane_mode="radial"` + `draft_angle=15°` 径向拔模凸台一次成功（`job_id=58e8f601b91c4a7e8ea5671258686d12`，净增 `+13053.27 mm³`，单实体 `bodies=1`）；`BUG-336` `probe_points`（`job_id=1d6ca7a1e85f4ba6b72618dd8d8a13d7`）正确输出 `interval_basis="signed_offset_along_unit_direction_from_point_mm"`、`inside_solid_method="three_non_axis_ray_majority_vote"`、`interval_origin_mm` 与 `material_intervals_world_mm`（`start_mm[2]=-30.0`, `end_mm[2]=+30.0`, `length_mm=60.0`） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.101.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| FEAT-217 | 已实现并经单元测试与 Creo 10 实机验证 | 0.101.0 | v0.101.0 | 已完成（0.101.0 交付） | `curve_array_extrude` 提升 `path_points` 上限至 2000 并明文标注折线弧长采样与局部坐标系；新增 `batch_mode` 默认将不重叠平面切除合并为单张多轮廓草图 + 1 次拉伸；新增 `plane_mode="radial"`、`radial_side`、`radial_offset` 与 `station_profiles` 周期交替径向拔模凸台阵列。 |
| BUG-336 | 已实现并经单元测试与 Creo 10 实机验证 | 0.101.0 | v0.101.0 | 已完成（0.101.0 交付） | `probe_points` 在保留 `material_intervals_mm` 向后兼容的基础上新增 `interval_basis`、`inside_solid_method`、`interval_origin_mm` 与 `material_intervals_world_mm`，消除偏移量与世界坐标口径歧义。 |
| FEAT-218 | 已实现并经单元测试验证 | 0.101.0 | v0.101.0 | 已完成（0.101.0 交付） | `creo_capabilities(keyword=...)` 精确命中 op 名时默认返回精简单 op 回执（传 `verbose=true` 或 `detail="full"` 展开模糊家族）；`execute_plan`/`new_loft_part` 排队回执说明 `wait_seconds` 25 s 上限与 `creo_get_job(detail="summary")` 顶层字段口径。 |
| FEAT-219 | 已实现并经单元测试与文档门禁验证 | 0.101.0 | v0.101.0 | 已完成（0.101.0 交付） | 同步 `creo-modeling` 手册至 `0.101.0`，补齐 `curve_array_extrude` 完整口径、`sweep` 闭环截面基准换算与 `sample_points_world_mm` 验算、`probe_points` 判读口径与无图探点组合矩阵、以及 `summary` 字段层级说明。 |

## 附件

- `MCP_CREO_MechDog-0.101.0-source.zip`
- `MCP_CREO_MechDog-0.101.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.101.0-seed-library.zip`
- `MCP_CREO_MechDog-0.101.0-seed-library.zip.sha256`

种子包 SHA256 为 `3b2435eff44bb2d47926762098adda1227ff67b9825a6c6edfcc890a23e9831d`（种子库内容未变更，仅种子清单版本随 0.101.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。已通过 `tools/check_release_assets.py --tag v0.101.0` 远端逐个下载核对并自证通过（详见 `docs/development/RELEASE-POSTCHECK-2026-11-07.md`）。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.101.0)

## 相对上一正式包核对（上一版本：0.100.0）

| 项目 | 本机核对值 | 对 0.100.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.100.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `61172f07851eab67f9ca22a41f1602f7c27b64be16ddf28d5b64af6e54c89d6d`（14,632,448 bytes，更新 `native/point_probe.cpp` 重编） | 升级后重启 MCP 服务并允许首次重编 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.100.0 一致 | 直接沿用 |
