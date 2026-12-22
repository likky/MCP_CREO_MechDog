# 发布记录 v0.103.0

2026-12-22 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.102.0（`v0.102.0`，提交 `5f2c38e2d66d2fafb01c805d66e3032933a73e2d`）。

## 验收范围

基于 `main` 发布提交（见 `v0.103.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 6 项：`BUG-339`、`BUG-340`、`FEAT-224`、`FEAT-225`、`FEAT-226`、`FEAT-227`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_doc_drift.py`、`tools/check_native_layout.py`、`tools/check_release_records.py --version 0.103.0`、`tools/dev_check.py`（风格基线 + 离线验收 + 全量单元测试）；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`creo_worker.exe`） | 更新 `native/generic_sketch.cpp`、`native/sketch_coordinates.cpp`、`native/sketch_solver.cpp`、`native/generic_inspection.cpp`、`native/generic_dispatch.cpp`、`native/assembly_constraints.cpp` 及新增 `native/lump_connectivity.h` 后重编 `creo_worker.exe` 成功（SHA256 `8140fb1650e20dafbb8f95704119c3d9f2803f2e535854d763b6b066a9a8597e`，14,726,144 bytes）；`check_native_layout` 0 问题 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py` 通过 |
| 台账、文档链接、漂移与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_doc_drift` / `check_release_records` 0 问题 |
| Creo 10 实机回归（`test_v0103_hummingbird_feedback_live.py`） | 3/3 全项通过（全部 `saved_file_reloaded_and_verified=true`）：`BUG-339` Body7 倾斜解析面 4 段相切圆弧（R16.2/R43.4/R222.0/R18.0）经 `pin_coordinate_origin` 重试 `ProSectionSolveRigid` 一次通过（`job_id=d9c40775a2de4b0e928e3415c98f9aaf`，`max_deviation_mm=1.97e-13`，体积 `9282.700541 mm³` 精确闭合，`section_area_agreement=-0.0082%`）；`FEAT-224` 悬空加料块检出 `body_counts.connected_lumps=2`、`connectivity.disconnected_lump_detected=true` 与顶层 `DISCONNECTED_LUMP_DETECTED` 告警（`job_id=b5da8cceb8c84a9ba2fcf1b96b1e813a`）；`BUG-340` 只读 `chamfer(dry_run=true)` 失败回执明确提示模型未变更且未被保护（`job_id=23f426cdd9ca45dca867aa5a84dfd2ee`）；`FEAT-225` 装配 `component_constraints(type="lock")` 折叠为 `PRO_ASM_FIX` 并回执 `lock_as_fixed=true`（`job_id=21aa739fb35b428880bb2aaa4932d8c4`） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.103.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-339 | 已实现并经单元测试与 Creo 10 实机验证 | 0.103.0 | v0.103.0 | 已完成（0.103.0 交付） | 倾斜解析面 `ProSectionSolveRigid` 失败时先钉住 `csid` 原点重试，解决相切大半径弧链 0.157 mm 漂移，并补齐 `rigid_solve`/`worst_entity`/>0.05% 面积告警。 |
| BUG-340 | 已实现并经单元测试与 Creo 10 实机验证 | 0.103.0 | v0.103.0 | 已完成（0.103.0 交付） | 只读 `dry_run` 或 `no_effect` 失败时 `recovery_guidance` 不再误报模型锁定保护需 reconcile。 |
| FEAT-224 | 已实现并经单元测试与 Creo 10 实机验证 | 0.103.0 | v0.103.0 | 已完成（0.103.0 交付） | `body_counts` 与 `extrude(mode="add")` 新增 `connected_lumps`/`disconnected_lump_detected` 及 `DISCONNECTED_LUMP_DETECTED` 顶层告警。 |
| FEAT-225 | 已实现并经单元测试与 Creo 10 实机验证 | 0.103.0 | v0.103.0 | 已完成（0.103.0 交付） | `component_constraints` 新增 `lock`/`fixed` 语义别名，折叠为 `PRO_ASM_FIX` 并回执 `lock_as_fixed=true`。 |
| FEAT-226 | 已实现并经单元测试与 golden 门禁验证 | 0.103.0 | v0.103.0 | 已完成（0.103.0 交付） | `creo_export_model(response_detail="summary")` 精简预览回执、`creo_inspect_model(include_summary=false)` 与翻页游标解耦 `fields`。 |
| FEAT-227 | 已实现并经单元测试与文档门禁验证 | 0.103.0 | v0.103.0 | 已完成（0.103.0 交付） | 同步 `creo-modeling` 手册至 `0.103.0`，覆盖蜂鸟扑动机两份反馈的全部实战经验。 |

## 附件

- `MCP_CREO_MechDog-0.103.0-source.zip`
- `MCP_CREO_MechDog-0.103.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.103.0-seed-library.zip`
- `MCP_CREO_MechDog-0.103.0-seed-library.zip.sha256`

种子包 SHA256 为 `8a2c7a0200877187875fc1b9b5ad1231093d97bdc0f2cec781902b2caa96c902`（种子库内容未变更，仅种子清单版本随 0.103.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。已通过 `tools/check_release_assets.py --tag v0.103.0` 远端逐个下载核对并自证通过（详见 `docs/development/RELEASE-POSTCHECK-2026-11-07.md`）。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.103.0)

## 相对上一正式包核对（上一版本：0.102.0）

| 项目 | 本机核对值 | 对 0.102.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.102.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `8140fb1650e20dafbb8f95704119c3d9f2803f2e535854d763b6b066a9a8597e`（14,726,144 bytes，更新 6 个原生 TU 与新增 `lump_connectivity.h` 重编） | 升级后重启 MCP 服务并允许首次重编 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.102.0 一致 | 直接沿用 |
