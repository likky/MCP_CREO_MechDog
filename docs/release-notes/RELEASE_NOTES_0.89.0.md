# MCP_CREO_MechDog 0.89.0 发布说明

上一版本：0.88.0（`v0.88.0`，提交 `fcea8083`）。

- **适用场景**：面向 AI Agent 一次画准常见机械零件并自主视觉自检纠偏、显著加速高频列表查询，并完成结果裁剪层与原生 C++ 分派层的架构收敛。
- **正式功能**：
  - `FEAT-182`（Agent 配方库与视觉自检闭环）：新增 5 篇高频机械零件族实战配方（`shaft_step_and_keyway` 台阶轴键槽、`flange_and_bolt_hole_pattern` 法兰螺栓孔阵列、`thin_wall_housing` 薄壁抽壳外壳、`sheetmetal_bent_bracket` 钣金折弯支架、`assembly_and_interference` 多零件装配与干涉自检，配方总量 6 → 11，镜像至 `templates/recipes/`），并在 `.agents/skills/creo-modeling/references/visual_check.md` 建立正交/等轴测 JPEG + 几何回执自检闭环。
  - `FEAT-137`：`creo_capabilities(detail="full")` 的 `cursor` 同时兼容既有的不透明快照游标与 `"offset:limit"` 简写（如 `"0:5"`），越界与非法格式返回清晰错误。
  - `FEAT-113`：新增 `src/creo_mechdog/query_index.py` 增量侧车索引缓存，使 `creo_list_models` 与 `creo_list_jobs` 避免全量扫描目录（500 目录基准测试分别提速 9.1x–16.3x 与 4.2x–4.5x），并在索引缺失/损坏/外改时自动重建。
- **架构收敛与可观测性**：
  - `DEV-141`：新增进程内 200 条有界飞行记录器 `src/creo_mechdog/flight_recorder.py`（仅在超时/`unknown_outcome`/异常时落盘 `flight_timeline.json` 并在 `get_job` 摘要透出）；将 `src/creo_mechdog/results/` 预算裁剪与分级逻辑统一为声明式 `ResultProjector`（golden 快照逐字节不变）；将 `native/generic_dispatch.cpp` 84 操作长 `if/else` 链重构为静态 `op -> handler` 注册表并重新编译 `creo_worker.exe`。
- **验证证据**：已重编 `creo_worker.exe`（`SHA256: CB67513C475C577688CB0185EF79D146686BEB523F62D006FF1A5DBE278EF7DA`）并在 Creo 10.0.0.0 跑通全部 **56 场景公开 MCP 黑盒回归**（`run_id=c5dd1e`，56/56 通过，耗时 `338.578s`）及公开 MCP stdio 端到端冒烟（11 配方、`offset:limit` 分页、`list_jobs`/`list_models`）；`tools/dev_check.py --skip-unit` 风格 0 回归、离线验收 3/3 通过；全量单元测试 0 失败（报告绑定 `tools/package.py`）；DEV-130 解压冒烟通过。详见[发布记录](../validation/RELEASE-0.89.0.md)。
- **兼容性与升级说明**：纯增量化工程改进、向后兼容所有公开工具契约；本版改动了 `native/generic_dispatch.cpp`，源码升级用户需执行一次 `bridge.py build` 重新编译 `creo_worker.exe`（Creo 回调 DLL 与注册方式无需改动）。
- **未测范围**：本机无 Creo 9 / 11 / 12.4 运行环境，仅在 Creo 10.0.0.0 实机验收（收到具体环境反馈后再跟进）；飞行记录器真实超时与 Named Pipe daemon 路径已由单元测试覆盖，未人为制造真机卡死故障。
