# MCP_CREO_MechDog 0.103.0 发布说明

上一版本：0.102.0（`v0.102.0`，提交 `5f2c38e2`）。

- **适用场景**：基于蜂鸟翅膀扑动机（8 零件 + 23 组件总装）两份 `0.102.0` 实机建模反馈，重点修复倾斜解析平面含大半径/相切圆弧链草图 `ProSectionSolveRigid` 退化产生 0.157 mm 漂移的高危缺陷、修复只读 `dry_run` 失败误报模型锁定保护、新增单实体内悬空孤立块（disconnected lump）检测与告警、新增装配 `lock`/`fixed` 配合语义别名、精简 JPEG 导出与巡检分页载荷，并同步更新 `creo-modeling` 调用手册。
- **缺陷修复与新能力（`BUG-339`、`BUG-340`、`FEAT-224`、`FEAT-225`、`FEAT-226`、`FEAT-227`）**：
  - **`BUG-339`（倾斜解析平面含大半径/相切圆弧链草图刚体求解修复与诊断增强）**：
    - `native/generic_sketch.cpp` 在 `ProSectionSolveRigid` 初次失败时先调用 `pin_coordinate_origin` 将截面坐标系 `csid` 钉住到投影参考线再重试刚体求解，解决倾斜解析平面使用过质心辅助锚定面时 `ProSectionSolveRigid` 返回 `-1` 退回坐标尺寸并产生 `0.157 mm` 非刚体漂移的问题（Body7 实测漂移降至 `1.97e-13 mm`，体积 `9282.700541 mm³` 精确闭合）；
    - 回执新增 `solver.rigid_solve`（`attempted`/`succeeded`/`code`/`pinned_origin_retry`/`error_messages`），偏差拒绝报错输出 `worst_entity` 并提示拆分大半径/相切弧；`section_area_agreement` 对 `>0.05%` 面积差发出顶层 `SKETCH_AREA_DRIFT_WARNING`（`severity="warning"`）。
  - **`BUG-340`（只读 `dry_run` 失败 `recovery_guidance` 不再误报锁定保护）**：
    - `rollback_status.ensure_native_outcome` 识别 `readonly=true` 或 `terminal_effect.managed_model.effect == "no_effect"`，明确提示“模型未变更且未被保护，可直接改参重试无需 `creo_reconcile_model`”。
  - **`FEAT-224`（孤立不连通实体块检测与告警）**：
    - 新增 `native/lump_connectivity.h`，在 `inspection()` 的 `body_counts` 与 `extrude(mode="add", new_body=false)` 的 `connectivity` 回执中通过共享边拓扑连通分量与 AABB 嵌套判别（排除内部空腔）输出 `connected_lumps`、`connected_shells` 与 `disconnected_lump_detected`，检测到悬空不连通块时自动在顶层 `warnings` 发出 `DISCONNECTED_LUMP_DETECTED`。
  - **`FEAT-225`（装配 `component_constraints` 支持 `lock`/`fixed` 语义别名）**：
    - `AssemblyConstraint` 接受 `type="lock"` / `"fixed"`（无需面引用），原生自动折叠为 `PRO_ASM_FIX` 并将同组其余配合设为非求解 `PRO_ASM_CONSTR_ATTR_INACTIVE`，回执 `lock_as_fixed=true` 与 `lock_constraint_count`。
  - **`FEAT-226`（`creo_export_model` 精简回执与 `creo_inspect_model` 分页瘦身及游标解耦 `fields`）**：
    - `creo_export_model` 新增 `response_detail="summary"|"compact"|"full"`，传 `"summary"` 直出 `preview.path` 与关键导出字段，避免 ~700 行冗余 JSON 截断；
    - `creo_inspect_model` 新增 `include_summary=false` 省略分页重复 ~8 KiB 摘要，且翻页 `cursor` 不再绑定 `fields`。
  - **`FEAT-227`（`creo-modeling` Skill 手册同步）**：
    - 将 `SKILL.md`、`planes.md`、`spec_parsing.md`、`assembly.md`、`round.md`、`visual_check.md`、`job_results.md` 同步至 `0.103.0`，补齐倾斜解析面相切弧链、面草图外法向手性与孤立块告警、13 元组 `row` vs `column` 非对称点强制预检、延后倒角 `near` 点重算与相切传播、`plan_file` 裸数组要求及精简导出/巡检用法。
- **验证证据**：重编 `creo_worker.exe` 成功（详见[发布记录](../validation/RELEASE-0.103.0.md)）；`ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py`（风格基线 + 离线契约 + 全量单元测试）全绿；`check_doc_links` / `check_backlog_counts` / `check_doc_drift` / `check_native_layout` 0 问题；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机 `tools/live_tests/test_v0103_hummingbird_feedback_live.py` 3/3 全项通过（全部 `saved_file_reloaded_and_verified=true`）。
- **兼容性与升级说明**：本次更新 `native/generic_sketch.cpp`、`native/sketch_coordinates.cpp`、`native/sketch_solver.cpp`、`native/generic_inspection.cpp`、`native/generic_dispatch.cpp`、`native/assembly_constraints.cpp` 及新增 `native/lump_connectivity.h` 并重编 `creo_worker.exe`（回调 DLL 与 `protk.dat` 无需变更），升级后需重启 MCP 服务并允许首次重编/复用 `creo_worker.exe`。公开工具仍为 130（默认 `compact` 暴露 20，向后兼容）。
- **未测范围**：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。
