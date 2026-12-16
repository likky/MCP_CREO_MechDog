# FEAT-176：Python 静态几何/拓扑预检前置 + IR 结构化自愈回执（延迟磁盘重载仅核查）

- 分类：**已有修复但待验收**
- 类型：FEAT
- 优先级：P1
- 状态：已有修复但待验收
- 登记日期：2026-12-16
- 目标版本：0.84.0
- 日期+CREO+版本号：2026-12-16 + Creo 10.0.0.0 + 0.83.0 基线
- 现象与影响：原“阶段三”诉求为 Python 端在发送指令给 `native/` 之前做纯数学/拓扑预检并结构化自愈提示、以及批次内延迟磁盘重载。核查结论：延迟磁盘重载已由 FEAT-159（`verify_mode` 三级校验）完整交付，本条不重复实现；静态预检已有 `schema.validate_operations`、`profile_diagnostics`、`generic_parts/preflight.py` 与实体 schema 覆盖大半，但存在 5 类缺口（IR 错误被压扁为单串、`execute_ir(model_id=...)` 跳过同 IR 依赖顺序、`b_spline` 共线/切矢冲突无预警、闭合检查缺展开后防线与结构化回执、计划路径预检错误无结构化 payload），无效请求会占用串行 Toolkit 通道并产生难以自愈的模糊报错。
- 根因与背景：`ir_compiler.compile_ir` 将 `validate_operations` 异常统一包装为 `IR_SCHEMA_VALIDATION_FAILED` 单一文本；`_require_prior_label` 在 `allow_external_refs=True` 时完全跳过；`b_spline` 校验仅有 degree/knots/weights/零弦长/fairness，无共线退化与端点切矢方向冲突；`validate_solid_profile` 抛纯文本 `ValueError`，MCP 边界无 `suggested_fix`。
- 目标与范围：
  1. 新增 `src/creo_mechdog/static_preflight.py`：草图闭合/重复点/零长度结构化拒绝（不静默过滤）、`b_spline` 共线退化与端点切矢冲突告警、特征标签引用顺序校验（含 `<label>_sk`/`<label>_leg2` 内部名与内置平面）、参数越界兜底检查，统一 `PreflightReport`/`PreflightError`（`ValueError` 子类，payload 含 `label`/`reason`/`suggested_fix`；`PreflightError` 本体落位 `validation_errors.py` 以避免循环导入）。
  2. 接入 `profile_diagnostics.solid_profile_issues`（结构化问题列表 + 原 `validate_solid_profile` 文本包装兼容）、`schema.validate_operations`、`ir_compiler.compile_ir`（`operation_nodes` 映射、Pydantic 错误逐条结构化、`CompiledIR.warnings`）、`server.invoke`（`preflight_rejected` 结构化 `CallToolResult`）、`generic_bridge.submit`（job 目录与 `admission_holder()` 之前最终预检）。
  3. 延迟重载仅核查：`final_reload` 默认、`every_step_reload` 逐步落盘、`memory` 不落盘、单步工具行为不变；补充 Python 契约断言与实机 `step_verifications` 对照，`native/` 零生产改动。
- 实现期关键决策（相对原方案的两处收窄，均为规避误伤）：
  1. 引用顺序的「后定义」检查不放在 `validate_operations`，改到 `generic_bridge.submit` 最终预检与 `compile_ir` 末段：删除-重建同名标签（FEAT-149 `sk_reuse` 流）里重建前的引用合法指向旧特征，`validate_operations` 无模型别名上下文会误伤；在 submit 处有 aliases 可做同名遮蔽放行。`feature_state` 目标按既有约定整体排除（其目标按契约只指向既有特征，由 `feature_state` 自身校验负责）。
  2. `REFERENCE_UNRESOLVED` 仅对**新建模型**（`known_labels` 为空集，计划外只可能有内置模板名）判定并给 `close_matches`；已有模型的未知名称仍由原生名称解析兜底（`native/aliases.*` 的 alias_entry + 名称回退），避免把原生可解析的名称误拒。
  3. 参数越界按字段自身 Pydantic 约束（`Field(gt=0)` 等，含 `Positive` 别名的 `Annotated` 元数据）精确比对，不用 TypeAdapter 二次验证，杜绝误报。
- 验收与判定标准：
  1. 新增 `tests/unit/test_feat176_static_preflight.py` 覆盖闭合/重复点/零长度结构化拒绝、`b_spline` 共线/切矢告警、引用顺序（后定义/未解析/别名/内置名）、参数越界、IR 结构化错误与 `server.invoke` 结构化返回、`verify_mode` 透传契约。
  2. 定向回归 `test_ir_compiler`、`test_ir_contract_golden`、`test_operation_validation_messages`、`test_profile_checks`、`test_v068_perf_and_compact` 全部通过；全量 `tools/dev_check.py`、`check_doc_links`、`check_backlog_counts` 通过。
  3. Creo 10 实机多步计划对照：`final_reload` 中间步骤 `step_verifications[*].reloaded=false`、末步 `reloaded=true` 且 `saved_file_reloaded_and_verified=true`；`every_step_reload` 中间步骤 `reloaded=true`；单步工具默认仍即时保存重载。
  4. 拒绝时 `native_called=false`、`job_created=false`、不占 Toolkit 通道；旧错误码/文案子串保持兼容。
- 验证证据（2026-12-16，Windows，Python 3.12.10，源码基线 commit `3028ad68b6a680b076007a98505017f8c4aca26e` + 本条 dirty 改动，分支 `codex/FEAT-176-static-preflight`，环境 `.venv`）：
  1. 新增离线单测 `tests/unit/test_feat176_static_preflight.py` 30 例全过：闭合/重复点/零长度结构化拒绝（含 payload `native_called=false`/`job_created=false`、输入不可变、合法开放草图放行、`THIN_MULTIPLE_OPEN_CONTOURS` 文案+payload）、`b_spline` 共线/切矢冲突告警与不误报（含半圆垂直切矢）、引用顺序（后定义/同名遮蔽放行/新建模型未解析+相近建议/已有模型名称自主/内置名/`<label>_sk`·`<label>_leg2` 内部名/`feature_state` 排除）、参数越界（零深度/负壁厚/非有限值/合法值放行）、IR 结构化（`node_id`/`field`/`suggested_fix`/不透输入、`IR_PREFLIGHT_REJECTED`、`IR_INVALID_PARAM` 兼容、warnings 挂载）、`server.invoke` 结构化返回与旧 `ToolError` 契约、`verify_mode` 默认与 `execute_ir` 透传、submit 拒绝先于 `admission_holder`/`job_path`。
  2. 定向回归 127 例全过（`test_ir_compiler`、`test_ir_contract_golden`、`test_operation_validation_messages`、`test_profile_checks`、`test_sketch_stability`、`test_v068_perf_and_compact`、`test_frigate_round2_fixes`、`test_profile_endpoint_diagnostics`、`test_t06_multi_contours` 等）；另单独验证 `test_loft_section_ids`（整数节号+空别名既有模型的名称引用场景，实现期发现并修复一处 `REFERENCE_UNRESOLVED` 误报，见「实现期关键决策 2」）。
  3. 全量单测 `.\.venv\Scripts\python.exe tools\test_unit.py`：多轮 0 失败/0 错误（如 run_id `2dfb025c61d043ef9fab47b0e57084d2`，5615 项登记 / 14 跳过）；发布绑定的最终报告与运行状态以 [发布记录](../validation/RELEASE-0.84.0.md) 的 BUG-144 门禁逐字核对为准。
  4. 样式门禁 `tools/dev_check.py --skip-unit`：本次改动 10 个文件全部通过 Ruff lint + format（`ruff check`/`ruff format --check` 零诊断）；剩余 79 条 style regression 全部为本条之前已存在的未跟踪 `work/*` 脚本（`native/sketch_solver.cpp` 已格式化清零），不属 FEAT-176 范围（见未测范围）。
  5. `tools/check_doc_links.py`（495 文件/1330 链接一致）、`tools/check_backlog_counts.py`（479/246/173/60，分类计数一致）通过。
  6. **Creo 10 实机延迟重载对照（2026-12-16，经 MCP 工具面黑盒执行，模型 `feat176_reload_probe`，job `7aa31025…`/`75da37f5…`/`f0b108c1…`）**：
     - `final_reload` 4 步计划：`result.step_verifications[0..2].mode="final_reload"、regenerated=true、reloaded=false`，`[3]`（末步）`reloaded=true`，`saved_file_reloaded_and_verified=true`；
     - `every_step_reload` 2 步计划：两步均 `mode="every_step_reload"、reloaded=true`，`saved_file_reloaded_and_verified=true`；
     - 单步计划默认：`step_verifications[0].mode="final_reload"、reloaded=true`，`saved_file_reloaded_and_verified=true`。
     即批内中间步骤仅内存再生、整批末尾一次保存重载、强制逐步落盘开关与单步即时保存重载行为全部保持 FEAT-159 契约，`native/` 零改动。
- 未测范围：
  1. `tools/dev_check.py` 全量样式门禁在本工作区当前无法整体通过：80 条回归全部来自本条之前已存在的未跟踪用户脚本（`work/frigate_20261215/`、`work/frigate_v2_mcp/`、`work/nail_v28_20261215/`）与既有 dirty 的 `native/sketch_solver.cpp`，按约定不改写他人在制文件；本次改动文件零诊断。
  2. 新 Python 预检逻辑未在**运行中的** MCP 服务进程实测（该进程早于本次源码，`creo_session_status` 报 `service_source_changed`；重启服务会动客户端连接，未擅自执行）；预检拒绝的实机零通道证据以离线单测的 `admission_holder`/`job_path` 未调用断言为准。延迟重载核查不受影响（`native/` 与 `verify_mode` 链路未改动）。
  3. 缺 Creo 9 / Creo 12.4.0.0 对照（本机仅 Creo 10）；WorkBuddy 黑盒验收未执行；`REFERENCE_UNRESOLVED` 对已有模型刻意放行原生名称解析，该兜底的实际拒绝文案仍是原生旧文案（未重新实测）。
  4. 尚未提交发版：仅登记开发分支，未合入 `main`、未升级版本、未发 Release。
- 关联条目：FEAT-159（`verify_mode` 分级校验与延迟重载已交付，本条只核查）、BUG-293/BUG-291（草图自交/轮廓相交诊断基础）、FEAT-169（`b_spline` 切矢与 fairness 基础）、DEV-126（离线契约快照防线）。
