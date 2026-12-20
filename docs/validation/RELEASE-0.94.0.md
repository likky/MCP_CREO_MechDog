# 发布记录 v0.94.0

2026-12-20 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.93.0（`v0.93.0`，提交 `8bd65d3926646b79cd361e687214c71851f173fa`）。

## 验收范围

基于 `main` 发布提交（见 `v0.94.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 7 项：`BUG-323`、`BUG-324`、`BUG-325`、`FEAT-195`、`FEAT-196`、`FEAT-197`、`FEAT-198`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.94.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report build/release-0.94.0/unit_report_0.94.0.json`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 重编 `build\creo_worker.exe`（14,510,592 bytes，SHA256 `aa36a6e871ee2c96b6d164d3d39759fe42f9d15e6986f4921e4e150f5a5ecf62`）通过 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 专项单测与黄金快照 | `test_v094_rover_p17_fixes`（6/6）及 5 套件干净树冒烟全部通过 |
| Creo 10 实机 `test_v094_rover_p17_live.py` | 3/3 通过：① `p17_full_cross_job_mirror`：保留 TXT v1.5 原始 `0.000175 mm` 退化段 `l7` 自动清理通过、统一 `helical_sweep(trajectory="n9", constant_normal_direction=...)` 通过、`sample_points_world_mm` 与 TXT n10 坐标精确吻合、跨计划直接 `mirror(n12)` 一次成功，最终 `volume_mm3=22274.8764`（目标 `22268.8824`，误差 `+0.027%`）、`body_counts={objects:2, with_material:2, without_material:0}`、`z_range=[-12.5, 12.5]`、`saved_file_reloaded_and_verified=true`；② `same_plan_sweep_pattern_mirror`：同计划 `sweep` + `axis_pattern` 镜像一次成功（`volume_mm3=45597.0493`，`saved_file_reloaded_and_verified=true`）；③ `feature_state_orphan_body_cleanup`：连续 3 轮删特征重建每轮精确清理 1 个空体（`cleaned_counts_per_cycle=[1, 1, 1]`），最终保持 `objects=2, with_material=2, without_material=0`，`saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.94.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-323 | 已实现并经单测与 Creo 10 实机验证 | 0.94.0 | v0.94.0 | 已完成（0.94.0 交付） | `HelicalSweepOp` 与 `expand_helical_sweep` 统一支持 `constant_normal_direction`、`pivot_direction`、`profile_frame` 及互斥校验。 |
| BUG-324 | 已实现并经单测与 Creo 10 实机验证 | 0.94.0 | v0.94.0 | 已完成（0.94.0 交付） | `feature_state(delete)` 默认 `clean_orphan_bodies=true`，删除特征后自动回收 `without_material` 孤立空体并返回清理计数。 |
| BUG-325 | 已实现并经单测验证 | 0.94.0 | v0.94.0 | 已完成（0.94.0 交付） | 修复 `force_new_session` 在 Windows 双进程（`parametric`+`xtop`）下丢失 `launched_process` 并补齐 `-36` 多会话恢复指引。 |
| FEAT-195 | 已实现并经单测与 Creo 10 实机验证 | 0.94.0 | v0.94.0 | 已完成（0.94.0 交付） | `mirror` 特征级镜像回放扩展支持 `sweep` 与 `axis_pattern`（同计划展开 + 跨计划原生持久回放）。 |
| FEAT-196 | 已实现并经单测与 Creo 10 实机验证 | 0.94.0 | v0.94.0 | 已完成（0.94.0 交付） | `sweep_geometry` 新增 `section_frame.origin_mm`/`u_world`/`v_world`/`normal_world` 与 `profile_point_to_world_mapping`（含样本 3D 世界坐标）。 |
| FEAT-197 | 已实现并经单测与 Creo 10 实机验证 | 0.94.0 | v0.94.0 | 已完成（0.94.0 交付） | 草图 preflight 新增 `repair_degenerate_segments` 与默认微段自动清理桥接，直接通过 TXT P17 `n5` 的 `l7` 退化线段。 |
| FEAT-198 | 已实现并经单测与文档门禁验证 | 0.94.0 | v0.94.0 | 已完成（0.94.0 交付） | `capabilities` 对 `usable_now=false` 能力族补充 `unusable_reason`，并同步更新 `.agents/skills/creo-modeling/` 至 0.94.0。 |

## 附件

- `MCP_CREO_MechDog-0.94.0-source.zip`
- `MCP_CREO_MechDog-0.94.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.94.0-seed-library.zip`
- `MCP_CREO_MechDog-0.94.0-seed-library.zip.sha256`

种子包 SHA256 为 `8b4f63863aff6caabfad1c8c5219d04c6828a0c41594ba293503b7a33e2f302f`（种子库内容未变更，仅种子清单版本随 0.94.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.94.0)

## 相对上一正式包核对（上一版本：0.93.0）

| 项目 | 本机核对值 | 对 0.93.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.93.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `aa36a6e871ee2c96b6d164d3d39759fe42f9d15e6986f4921e4e150f5a5ecf62`（14,510,592 bytes，已重编） | **需重新运行 `bridge.py build` 并重启 MCP 服务** |
| `protk.dat` 与注册路径 | 与 0.93.0 一致 | 直接沿用 |
