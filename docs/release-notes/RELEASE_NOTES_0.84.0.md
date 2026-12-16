# MCP_CREO_MechDog 0.84.0 发布说明

上一版本：0.83.0（`v0.83.0`，提交 `f7c511be764b904f40338bae27cded5b8f6c7725`）。

- **适用场景**：希望在指令发给原生建模内核**之前**就拦下无效草图/特征计划并拿到可自愈的结构化提示；排查大作业（结果超过 32 KiB）`detail='full'` 翻页取不全回执的问题；或让开发门禁在风格回归发生时仍跑完离线验收与全量单测、CI 不再出现 `unit_tests: not_run`。
- **正式功能**：[FEAT-176](../work-items/FEAT-176.md) Python 端静态几何/拓扑预检前置：草图闭合、重复点/零长度边结构化拒绝（不再静默过滤），`b_spline` 共线退化与端点切矢方向冲突给出明确告警，特征标签引用顺序与参数越界兜底检查；IR 编译/计划提交失败返回结构化自愈回执（`label` / `reason` / `suggested_fix`，`native_called=false`），无效请求不再占用串行 Toolkit 通道。`verify_mode` 延迟磁盘重载（`final_reload`）行为已实机对照核查，FEAT-159 契约保持不变。
- **缺陷修复**：[BUG-300](../work-items/BUG-300.md) 终态 failed / unknown_outcome 大作业（>32 KiB）`detail='full'` 第 2 页起永远报「Snapshot or query changed」：读取时合成的视图装饰字段（`native_progress` 等）不再参与游标快照指纹，翻页恢复可用；真实落盘变更仍会使游标失效。
- **内部整理**：[DEV-129](../work-items/DEV-129.md) `tools/dev_check.py` 门禁不再短路：风格回归或离线验收失败只记入阶段错误，离线验收与全量单测照跑并汇总进 `report["error"]`；[DEV-128](../work-items/DEV-128.md) 实机草图稳定性驱动 `tools/live_tests/test_sketch_stability.py` 读回适配 `detail='full'` 分页与 `aliases_ref`/`inspection_ref` 侧车，并把刚性求解（无驱动尺寸）剖面的编辑/回滚期望适配到现行契约。
- **验证证据**：`tests/unit/test_bug300_terminal_job_paging.py`（4 项）与 `tests/test_development_workflow.py` 新增回归（3 项）通过；离线 MCP 契约/更新检查/模型回收脚本退出码 0；全量单元测试 0 失败（报告绑定 `tools/package.py`，见发布记录）；实机 `tools/live_tests/test_sketch_stability.py --resume` 8/8 用例全过（`PUBLIC_COORDINATES_PASS`，boundary 最大偏差 0.0021 mm < 0.15 mm、`solver.used=coordinates`、`saved_file_reloaded_and_verified=true`，失败作业回滚实证）。详见[发布记录](../validation/RELEASE-0.84.0.md)。
- **兼容性与升级说明**：`creo_get_job` 各视图的字段与契约不变，仅分页游标快照口径收窄（此前多页读取根本无法完成）；`dev_check` 报告新增聚合 `error` 语义（既有字段名不变），退出码规则不变（任一阶段失败仍为 1）；建模操作语义与单位约定（长度 mm、角度度）不变，直接升级无需数据迁移。
- **未测范围**：WorkBuddy 黑盒验收；Creo 9 / 12.4 环境对照（本机实测为 Creo 10.0.0.0）；运行中服务进程内的预检实测；分页装饰字段跨页取值漂移的消费端影响未做专项评估。
