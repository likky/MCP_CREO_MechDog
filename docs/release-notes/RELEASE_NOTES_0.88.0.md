# MCP_CREO_MechDog 0.88.0 发布说明

上一版本：0.87.1（`v0.87.1`，提交 `0dc10af4`）。

- **适用场景**：面向 AI Agent 自动建模验证、轻量化台账治理以及修复 `creo_execute_ir` 在真实实机提交时因二次校验必拒的问题。
- **正式功能**：
  - [DEV-136](../work-items/DEV-136.md) / [DEV-139](../work-items/DEV-139.md)：新增仅走公开 MCP stdio 协议的自动化黑盒回归代理 `tools/blackbox/` 与 **56 个全链路金标场景**（`s01`–`s56`，覆盖协议/校验、IR、草图原语与自动焊、基础实体与螺旋扫掠、圆角/倒角诊断、阵列镜像/多实体、种子放样、钣金、装配与工程图预览），并在 `tools/package.py` 打包白名单中一并分发。
  - [DEV-140](../work-items/DEV-140.md)：建立按 9 大实际建模域划分的[功能能力地图](../CAPABILITY_MATRIX.md)与轻量化[统一台账](../BACKLOG.md)（497 行精简为待办清单）；正式废止 WorkBuddy 人工黑盒与 Creo 9/12.4 跨版本对照前置门槛，裁剪 478 份历史工作卡与 `0.82.0`–`0.87.0` 历史发布记录（完整保留于 Git 标签 `archive/pre-feature-ledger-v0.87.1`），并精简发布门禁（保留元数据一致、种子 SHA256 与四附件、全量单测报告绑定、源码包解压 golden 冒烟四道硬安全门禁）。
- **缺陷修复**：
  - [BUG-309](../work-items/BUG-309.md)：修复 `creo_execute_ir` 将 `compile_ir()` 已校验操作再传入 `general.submit()` 触发 `operations[...].defaulted_fields: Extra inputs are not permitted` 二次校验必拒缺陷；新增 `CompiledIR.raw_operations` 并通过实机 `s30`（job `e168698b…`）复验与重载校验。
  - [BUG-310](../work-items/BUG-310.md)：修复 `release_integrity._work_item_problems` 在已核验发布（`remote_verification="verified"`）交付 ID 事后归档至 `BACKLOG_COMPLETED.md` 时被冻结 `主台账` 单元格字面比对误拒打包的问题，补充正反两项回归单测。
- **内部整理**：
  - [DEV-137](../work-items/DEV-137.md) / [DEV-138](../work-items/DEV-138.md)：新增只读待验收分诊工具 `tools/triage_acceptance.py` 并完成首轮历史台账收敛。
- **验证证据**：Creo 10.0.0.0 上公开 MCP 黑盒全量 **56/56 通过**（`run_id=5b0c68`，耗时 `317.953s`）；`tools/dev_check.py --skip-unit` 风格 0 回归、离线验收 3/3 通过；`tools/check_backlog_counts.py` 与 `tools/check_doc_links.py` 均 0 问题；全量单元测试 0 失败（报告绑定 `tools/package.py`）；DEV-130 解压冒烟通过。详见[发布记录](../validation/RELEASE-0.88.0.md)。
- **兼容性与升级说明**：纯 Python 服务端、黑盒测试工具与治理文档升级；原生执行器二进制（`creo_worker` 与回调 DLL）与 `0.87.1` 完全一致，本机现有 Creo 注册无需重编或重装即可直接升级。
- **未测范围**：本机无 Creo 9 / 11 / 12.4 运行环境，仅在 Creo 10.0.0.0 实机验收（收到对应版本实际反馈后再另行跟进）；C++ 原生代码本版未改动未重编。
