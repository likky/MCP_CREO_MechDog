# 发布记录 v0.93.0

2026-12-20 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.92.0（`v0.92.0`，提交 `4d7555ea18684b40e6d645c4c5778603964742cf`）。

## 验收范围

基于 `main` 发布提交（见 `v0.93.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 4 项：`BUG-321`、`BUG-322`、`FEAT-193`、`FEAT-194`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.93.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report build/release-0.93.0/unit_report_0.93.0.json`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 重编 `build\creo_worker.exe`（14,473,216 bytes，SHA256 `cebf52f91a10ed6cbe146cd932f7f71634af3d643a05bbe08b71a00851176df7`）通过 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 专项单测与黄金快照 | `test_v093_round_edgefilter_feedback`（9/9）及 5 套件干净树冒烟全部通过 |
| Creo 10 实机 `test_v093_round_edgefilter_live.py` | 4/4 通过：① `BUG-322`（job `56f5180dee184da3b22178d2f7605dcf`）：4 处凸 R3 外角弧 `dry_run` 全部报出 `round_size_reaches_arc_radius`（4/4）；② `FEAT-193` 凹凸过滤（job `d7cfe651b1a5466b8ea70d27b9459b87`）：同一 `Z=10` 面 `convexity="convex"` 8 边 + `convexity="concave"` 2 边双圆角一次成功，`volume_mm3=17482.7727`，`saved_file_reloaded_and_verified=true`；③ `BUG-321`（job `dd128b4f90654c39a1198b2a6491ebe4`）：槽口隔开的 2 段断开同圆 R20 弧 `dry_run` 报告 `duplicate_circle_pairs=[]`；④ `FEAT-193` 独立 `exclude_tangent_edges`（job `6d4d60e372f34b25bdaf87fd4c0fba95`）：8 条锐边一次倒角成功，`volume_mm3=438.9706`，`saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.93.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-321 | 已实现并经单测与 Creo 10 实机验证 | 0.93.0 | v0.93.0 | 已完成（0.93.0 交付） | 修复 `detect_duplicate_circle_pairs` 未校验端点相连导致断开同圆弧段误报 `duplicate_circle_pairs`。 |
| BUG-322 | 已实现并经单测与 Creo 10 实机验证 | 0.93.0 | v0.93.0 | 已完成（0.93.0 交付） | `collect_feasibility_warnings` 新增凸圆弧 `size >= arc_radius_mm` 退化预警 `round_size_reaches_arc_radius` 与 `max_feasible_size_mm`。 |
| FEAT-193 | 已实现并经单测与 Creo 10 实机验证 | 0.93.0 | v0.93.0 | 已完成（0.93.0 交付） | `edge_filter` 新增 `convexity: "convex" | "concave"` 并支持 `exclude_tangent_edges`/`exclude_coplanar_edges` 独立作为过滤条件。 |
| FEAT-194 | 已实现并经单测与文档门禁验证 | 0.93.0 | v0.93.0 | 已完成（0.93.0 交付） | 更新 `.agents/skills/creo-modeling/` 至 0.93.0（补注 `compact` 干涉检查路由、`revolve` `start_mm`/`end_mm`、`convexity`/`round_size_reaches_arc_radius` 与低版本降级提示）。 |

## 附件

- `MCP_CREO_MechDog-0.93.0-source.zip`
- `MCP_CREO_MechDog-0.93.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.93.0-seed-library.zip`
- `MCP_CREO_MechDog-0.93.0-seed-library.zip.sha256`

种子包 SHA256 为 `bcebc8fc5c894bca090a79287a6420b77db4ca3e9b9a60da60cac67d2e3dfe23`（种子库内容未变更，仅种子清单版本随 0.93.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.93.0)

## 相对上一正式包核对（上一版本：0.92.0）

| 项目 | 本机核对值 | 对 0.92.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.92.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `cebf52f91a10ed6cbe146cd932f7f71634af3d643a05bbe08b71a00851176df7`（14,473,216 bytes，已重编） | **需重新运行 `bridge.py build` 并重启 MCP 服务** |
| `protk.dat` 与注册路径 | 与 0.92.0 一致 | 直接沿用 |
