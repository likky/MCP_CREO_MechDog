# 发布记录 v0.92.0

2026-12-19 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.91.0（`v0.91.0`，提交 `48a74665ccd2074d6683d561c4772da9f90d98bb`）。

## 验收范围

基于 `main` 发布提交（见 `v0.92.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 7 项：`BUG-317`、`BUG-318`、`BUG-319`、`BUG-320`、`FEAT-190`、`FEAT-191`、`FEAT-192`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.92.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report build/release-0.92.0/unit_report_0.92.0.json`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 重编 `build\creo_worker.exe`（14,465,024 bytes，SHA256 `517c0871ca3eb03f20045f63f7b933eca466cae385bb0fd196a0db1eaea88507`）通过 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 专项单测与黄金快照 | `test_v092_rover_gearpump_feedback`（9/9）、`test_capability_pages`、`test_feedback0510_bug201_capability_stats`、`test_frigate_round3_fixes` 及 5 套件干净树冒烟全部通过 |
| Creo 10 实机 `test_v092_rover_gearpump_feedback_live.py` | 3/3 通过：① `constant_normal` 螺旋扫掠 + `Arc(center+start+end+dir)` 与 `Arc(three_points)`：`frame_mode=constant_normal_dir`、`profile_frame_applied=true`、`section_normal=[5.55e-17, 5.55e-17, 1.0]`、`z_range_mm=[-0.0, 12.5]`、`volume_mm3=89.5008`、`saved_file_reloaded_and_verified=true`；② `Rectangle(center/width/height)` + `hole point_on_face`：`normal=[-1,0,0]` 准确报出 `OPPOSITE outward normal` 与 `Nearest planar candidates`，改外法向 `[1,0,0]` 钻孔成功并重载通过；③ 跨计划 `revolve` 镜像：`vol1_mm3=2356.1945 -> vol2_mm3=4712.3890`（精确 2.0×），`saved_file_reloaded_and_verified=true` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.92.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-317 | 已实现并经单测与 Creo 10 实机验证 | 0.92.0 | v0.92.0 | 已完成（0.92.0 交付） | 修复 `Arc` 二次校验互斥误报与 `transform_entity_2d`/`reflect_entity_v` 圆弧角旋转/补弧缺陷。 |
| BUG-318 | 已实现并经 Creo 10 实机验证 | 0.92.0 | v0.92.0 | 已完成（0.92.0 交付） | `point_on_face` 失败输出最近 5 个候选平面与反向外法向 `OPPOSITE outward normal` 诊断。 |
| BUG-319 | 已实现并经单测验证 | 0.92.0 | v0.92.0 | 已完成（0.92.0 交付） | `capability_pages` 将会话已验证 family 升为 `callable` 并新增 `submittable_family_count`。 |
| BUG-320 | 已实现并经单测验证 | 0.92.0 | v0.92.0 | 已完成（0.92.0 交付） | `creo_startup.status()` 在 `checking` 且底层已连通时输出 `admission_open=true` 与 `recommended_action=proceed_or_wait`。 |
| FEAT-190 | 已实现并经单测与 Creo 10 实机验证 | 0.92.0 | v0.92.0 | 已完成（0.92.0 交付） | `sweep.constant_normal_direction`（`PRO_FRAME_CONST_Z_DIR`）、`helical_sweep(frame_mode="constant_normal", trajectory=...)` 与配方/手册更新。 |
| FEAT-191 | 已实现并经单测与 Creo 10 实机验证 | 0.92.0 | v0.92.0 | 已完成（0.92.0 交付） | `Rectangle(center/width/height)`、`arc_reseat` 推荐 `three_points` 中点、`edge_filter.merged_same_circle_count`。 |
| FEAT-192 | 已实现并经 Creo 10 实机验证 | 0.92.0 | v0.92.0 | 已完成（0.92.0 交付） | `revolve_spec` 持久化与跨计划 `revolve` 镜像回放（修复内部曲线抢先匹配）。 |

## 附件

- `MCP_CREO_MechDog-0.92.0-source.zip`
- `MCP_CREO_MechDog-0.92.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.92.0-seed-library.zip`
- `MCP_CREO_MechDog-0.92.0-seed-library.zip.sha256`

种子包 SHA256 为 `fa2ec909a9a9c4548bc26f91c942731f1de242e9c29f0b380c8e47eb5e45927b`（种子库内容未变更，仅种子清单版本随 0.92.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.92.0)

## 相对上一正式包核对（上一版本：0.91.0）

| 项目 | 本机核对值 | 对 0.91.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.91.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `517c0871ca3eb03f20045f63f7b933eca466cae385bb0fd196a0db1eaea88507`（14,465,024 bytes，已重编） | **需重新运行 `bridge.py build` 并重启 MCP 服务** |
| `protk.dat` 与注册路径 | 与 0.91.0 一致 | 直接沿用 |
