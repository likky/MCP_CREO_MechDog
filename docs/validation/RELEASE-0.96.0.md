# 发布记录 v0.96.0

2026-12-20 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.95.0（`v0.95.0`，提交 `b5860b919107a5f5e661369d068d4e31ff252737`）。

## 验收范围

基于 `main` 发布提交（见 `v0.96.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 5 项：`BUG-328`、`BUG-329`、`FEAT-205`、`FEAT-206`、`FEAT-207`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.96.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report build/release-0.96.0/unit_report_0.96.0.json`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 重编 `build\creo_worker.exe`（14,522,368 bytes，SHA256 `6c9a3846ed9977f5c9b5ac24dcd892d7dc91ce1e6c158d5ef5d4b90424edb595`）通过 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 专项单测与黄金快照 | `test_v096_rover_feedback_fixes`（8/8）及 5 套件干净树冒烟全部通过 |
| Creo 10 实机 `test_v096_rover_feedback_live.py` | 2/2 通过：① `BUG-329` 首特征 90° 弯头扫掠（job `dcdeba4fd33044da82a615e5ffe7541e`）`bodies=1, without_material=0, vol=13259.6612 mm³`，`saved_file_reloaded_and_verified=true`；② `FEAT-205`/`FEAT-206`/`BUG-328` 轮胎 `constant_normal_follow_axis(twist_segments=4)` + `start_direction=[-1,1,0]` + 10× `axis_pattern` + 同计划 `mirror`（job `c09f53c6595e4b4b8d6b08086ebde44d`）一次通过，`max_xy=25.7398 mm`、`z=[-12.5, 12.5]`，`saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.96.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-328 | 已实现并经单测与 Creo 10 实机验证 | 0.96.0 | v0.96.0 | 已完成（0.96.0 交付） | 将 `expand_helical_sweep_ops` 提前至 `adapt_feature_mirrors` 之前，打通同计划 `mirror` 展开 `helical_sweep` 及其 `axis_pattern`（含多段），并更新过期报错文案。 |
| BUG-329 | 已实现并经单测与 Creo 10 实机验证 | 0.96.0 | v0.96.0 | 已完成（0.96.0 交付） | `native/mirror_draft_sweep.cpp` 在 `sweep(mode="add", new_body=false)` 后自动清理 `without_material` 孤立默认空体，首特征扫掠保持 `bodies=1`。 |
| FEAT-205 | 已实现并经单测与 Creo 10 实机验证 | 0.96.0 | v0.96.0 | 已完成（0.96.0 交付） | `helical_sweep` 新增 `frame_mode="constant_normal_follow_axis"` 与 `twist_segments`，按段中点角绕轴旋转 `profile_frame` 并自动兼容 `axis_pattern`/`mirror`。 |
| FEAT-206 | 已实现并经单测与 Creo 10 实机验证 | 0.96.0 | v0.96.0 | 已完成（0.96.0 交付） | `helical_sweep` 新增 `start_direction` 钉死 0° 基准，并在回执显式输出 `local_u_axis`/`local_v_axis`/`axis_unit`/`start_point_mm`/`end_point_mm`。 |
| FEAT-207 | 已实现并经单测验证 | 0.96.0 | v0.96.0 | 已完成（0.96.0 交付） | 更新 `creo-modeling` skill（基线 `0.96.0`），补齐 `revolve` 浅弧 `centerline` 优先提示、`mirror` `helical_sweep` 说明与 `constant_normal_follow_axis`/`start_direction` 规则。 |

## 附件

- `MCP_CREO_MechDog-0.96.0-source.zip`
- `MCP_CREO_MechDog-0.96.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.96.0-seed-library.zip`
- `MCP_CREO_MechDog-0.96.0-seed-library.zip.sha256`

种子包 SHA256 为 `7468f212ed98b87c3b98bd3fb86c94048bf1bcb49a43bddb240517f84f319b89`（种子库内容未变更，仅种子清单版本随 0.96.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.96.0)

## 相对上一正式包核对（上一版本：0.95.0）

| 项目 | 本机核对值 | 对 0.95.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.95.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `6c9a3846ed9977f5c9b5ac24dcd892d7dc91ce1e6c158d5ef5d4b90424edb595`（14,522,368 bytes，已重编） | **需重新运行 `bridge.py build` 并重启 MCP 服务** |
| `protk.dat` 与注册路径 | 与 0.95.0 一致 | 直接沿用 |
