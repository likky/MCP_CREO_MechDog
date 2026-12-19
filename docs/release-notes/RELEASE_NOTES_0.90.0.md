# MCP_CREO_MechDog 0.90.0 发布说明

上一版本：0.89.1（`v0.89.1`，提交 `b947a8f5`）。

- **适用场景**：系统对照 `C:\Users\Administrator\Downloads\txt` 下的 23 份跨软件三维建模说明书，补齐装配 13 元组位姿直传与 SO(3) 阵列、弧形槽/偏移拉伸/整圆轴阵列/回转镜像、按面型面积汇总以及 3 篇新配方与建模 skill 参考手册，显著降低跨软件 CAD 说明书复建成本。
- **缺陷修复**：
  - `BUG-312`：修复 `expand_assembly_pattern` 丢弃 `rotation_matrix` 与圆周模式欧拉角线性相加（SO(3) 非交换错误）的问题；改为精确 Rodrigues + `transpose(Rz Ry Rx)` 行向量矩阵合成，线性模式完整保留 `rotation_matrix`/`rotation_convention`/`rotation_tolerance`/`rotation_input`/`orthonormalized`，并新增 `full_circle`、`total_angle_deg` 与 1-based `skip_instances`。
- **功能增强**：
  - `FEAT-183`：`AssemblyPose` 新增 `transform_13` 与 `transform_13_length_unit`（默认 `"m"` 自动 ×1000 转为 mm，校验 `scale=1.0` 与互斥字段，直接复用 `rotation_convention`/`orthonormalize`）；`_rotation_matrix` 与 `orthonormalize_rotation_matrix` 对 `det ≈ -1` 反射矩阵抛出 `CHIRAL_MIRROR_TRANSFORM` 并给出另建镜像 `.prt` 的修复指引。
  - `FEAT-184`：新增 4 项高频建模便利能力——`arc_slot` 弧形槽草图图元（4 段 G1 相切圆弧零间隙展开，已同步登记坐标求解/偏差/预检/镜像）、`extrude.start_offset` 偏移起始适配（`XY:+Z`、`YZ:+X`、`XZ:-Y`、解析平面 `+n`）、`axis_pattern.full_circle`/`total_angle_deg` 与同计划 `revolve` 镜像展开（`det=-1` 自动翻向与 `thin_side`）。
  - `FEAT-185`：`creo_inspect_model`（`model_queries.inspect_page`）新增 `surface_type_summary`，按 `ProSrftype` 枚举（`ProSurfacedata.h`：34=`plane`、36=`cylinder`、37=`cone`、38=`torus` 等）与字符串兼容汇总各面型数量与面积（不改动 `inspection_summary` 与 golden 快照）。
  - `FEAT-186`：新增 3 篇工程配方（`cross_software_assembly_poses`、`helical_spring_and_fastener`、`rib_slot_and_curve_array`，总数 11→14，镜像至 `templates/recipes/`），升级 `.agents/skills/creo-modeling/` 至 `0.90.0`（新增 `references/assembly.md`、`spec_parsing.md`、`features.md`，更新 `SKILL.md`/`sketch.md`/`cut.md`/`job_results.md`）。
- **验证证据**：`ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 通过（离线验收 3/3 通过）；新增 `tests/unit/test_v090_spec_gaps.py`，全量单元测试 0 失败（报告绑定 `tools/package.py`）；5 套件干净树解压冒烟通过；Creo 10.0.0.0 实机验证零件 `v090_part_live`（体积误差 `0.0010 mm³`、`surface_type_summary` 面积和误差 `0.000000 mm²`）与装配 `v090_asm_live`（4 实例、13 元组正交化 + SO(3) 圆周阵列跳站）均 `saved_file_reloaded_and_verified=true`。详见[发布记录](../validation/RELEASE-0.90.0.md)。
- **兼容性与升级说明**：纯 Python / 配方 / Skill 升级，无 C++ 原生源码变更，公开工具仍为 130（默认 `compact` 暴露 20）；`0.89.1` 用户直接升级无需重编 `creo_worker.exe` 或回调 DLL。
- **未测范围**：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照；实机验证覆盖本机 Creo 10.0.0.0。
