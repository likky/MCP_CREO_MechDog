# 发布记录 v0.95.0

2026-12-20 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.94.0（`v0.94.0`，提交 `ec6d8c8c457767f77c4651c32063bcf5a4f5bdcd`）。

## 验收范围

基于 `main` 发布提交（见 `v0.95.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 8 项：`BUG-326`、`BUG-327`、`FEAT-199`、`FEAT-200`、`FEAT-201`、`FEAT-202`、`FEAT-203`、`FEAT-204`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.95.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report build/release-0.95.0/unit_report_0.95.0.json`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 重编 `build\creo_worker.exe`（14,520,320 bytes，SHA256 `bed3e3215351f40b11f835087311c6d0086026204c06e02076392f6516d29a36`）通过 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 专项单测与黄金快照 | `test_v095_acceptance_fixes`（9/9）及 5 套件干净树冒烟全部通过 |
| Creo 10 实机 `test_v095_acceptance_live.py` | 4/4 通过：① `FEAT-199` 实机 `session_groups=1 (responsive=1, unresponsive=0)`；② `BUG-326`/`BUG-327` 含 3 μm 退化段草图自动清理 + 圆弧轮廓 `helical_sweep(constant_normal_direction)` 输出 3 个世界坐标样本点，`vol=6052.9068 mm³`，`saved_file_reloaded_and_verified=true`；③ `FEAT-200`/`FEAT-204` 跨计划 `mirror(lug_pat)` compact 回执完整输出 `expansion_map`（含轨迹/扫掠/阵列 leader 与 feature_id），`cross_cad_surface_summary` 将 `fillet`/`tabulated_cylinder` 归并至 `bspline`；④ `FEAT-203` 从历史 2 步 job 链提取 plan 重放重建新零件，`vol=6345.6336` 对比原件 `6345.6336`（差 `0.000000 mm³`），`saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照；`close_unresponsive_sessions=true` 真实杀进程路径仅在单测模拟验证。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.95.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-326 | 已实现并经单测与 Creo 10 实机验证 | 0.95.0 | v0.95.0 | 已完成（0.95.0 交付） | `sweep_geometry.profile_point_to_world_mapping.sample_points_world_mm` 支持 `arc`/`spline`/`b_spline` 采样，并补充 Front 平面螺旋扫掠官方示例。 |
| BUG-327 | 已实现并经单测与 Creo 10 实机验证 | 0.95.0 | v0.95.0 | 已完成（0.95.0 交付） | 自动退化微段容差提升至 `0.005 mm`，扩展桥接 `polyline`/`spline`/`b_spline` 端点，统一 `schema.py` 与 `static_preflight.py` 预检路径。 |
| FEAT-199 | 已实现并经单测与 Creo 10 实机验证 | 0.95.0 | v0.95.0 | 已完成（0.95.0 交付） | `session_candidates` 新增 `session_groups` 分组与 `Not Responding` 告警，`creo_startup_status` 新增受控 `close_unresponsive_sessions=true` 清理重连路径。 |
| FEAT-200 | 已实现并经单测与 Creo 10 实机验证 | 0.95.0 | v0.95.0 | 已完成（0.95.0 交付） | `mirror` 跨计划原生与同计划展开回执完整输出 `expansion_map` 并在 compact 视图保留；`plan_mirror.py` 兼容归一化后的 `increment_deg` 整圆阵列。 |
| FEAT-201 | 已实现并经单测验证 | 0.95.0 | v0.95.0 | 已完成（0.95.0 交付） | `creo_callback_status(enable_autostart=true)` 受控写入 `config.json` 并重发 `protk.dat`；`loft`/`surface_loft` 未加载拦截附完整原因与替代路线。 |
| FEAT-202 | 已实现并经单测验证 | 0.95.0 | v0.95.0 | 已完成（0.95.0 交付） | `creo_capabilities(detail="full", section="operations_index")` 动态输出全部 `creo_execute_plan` 操作速查索引与最小示例。 |
| FEAT-203 | 已实现并经单测与 Creo 10 实机验证 | 0.95.0 | v0.95.0 | 已完成（0.95.0 交付） | 新增 `model_replay.py` 与 `creo_execute_plan(replay_from_model_id=...)`，沿 `last_job` 链重放历史建模计划构建新模型并输出体积/面积差。 |
| FEAT-204 | 已实现并经单测与 Creo 10 实机验证 | 0.95.0 | v0.95.0 | 已完成（0.95.0 交付） | `creo_inspect_model` 新增 `cross_cad_surface_summary` 与 `surface_type_aliases`，明确 Creo 面型与跨 CAD/SolidWorks `bspline` 对应关系。 |

## 附件

- `MCP_CREO_MechDog-0.95.0-source.zip`
- `MCP_CREO_MechDog-0.95.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.95.0-seed-library.zip`
- `MCP_CREO_MechDog-0.95.0-seed-library.zip.sha256`

种子包 SHA256 为 `f97884cedfa2b1da35f2d5c2aa029cf1f7c9a2b3e442bab8b05b77d77511f481`（种子库内容未变更，仅种子清单版本随 0.95.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.95.0)

## 相对上一正式包核对（上一版本：0.94.0）

| 项目 | 本机核对值 | 对 0.94.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.94.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `bed3e3215351f40b11f835087311c6d0086026204c06e02076392f6516d29a36`（14,520,320 bytes，已重编） | **需重新运行 `bridge.py build` 并重启 MCP 服务** |
| `protk.dat` 与注册路径 | 与 0.94.0 一致 | 直接沿用 |
