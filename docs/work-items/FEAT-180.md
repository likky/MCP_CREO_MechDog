# FEAT-180：倒角共面分离面按边邻接消歧 + 能力检索补齐

分类：**已有修复但待验收**（2026-12-17）。类型：功能。优先级：P1。目标版本：0.87.0。登记日期：2026-12-17。

来源与关联：2026-12-17 gripper 反馈 §二.1（P11 钳指盖板 C 型槽，job `26b2a89b…`）、§二.5 补充观察（D1/D2 落面方向不明）、§三.3；关联 FEAT-177（per-set `reference_surface`，`PRO_E_RNDCH_REFERENCE_SURFACE`）。

## 问题或目标

已证实现象：P11 前立面 `y=-15.719` 被空腔 `z∈[2,5]` 隔成两块共面但不连通的平面（surface id `87`/`95`）。`chamfer(d1_d2)` 传 `reference_surface: {kind:"plane", normal:[0,-1,0], offset:15.719}` 直接报 `Plane reference must identify exactly one surface; 2 candidate surface(s) match … (ids: 87,95)`，必须拆两条 chamfer op 用 `semantic_ref`+`bbox_mm` 各自锚定。另 `creo_capabilities(keyword="chamfer")` 检索未透出 FEAT-177 逐边 `reference_surface` 与 D1/D2 落面方向说明，调用方只能靠实测质心反推。

预期行为：① 倒角解析 `{kind:"plane"}` 参考面时，结合当前待倒角边自身的两个相邻面（`ProEdgeNeighborsGet`）做邻接消歧——恰好 1 个相邻面满足 `(normal, offset)` 即直接采用，0 个或 2 个命中仍明确拒绝并列出相邻面诊断；② `creo_capabilities` 按关键词透出匹配的 `boundary_highlights` 与精简字段描述。

## 范围

- **包含**：`native/generic_round.cpp`（`d1_d2`/`distance_angle`、单边引用 set、`{kind:"plane"}` 参考面的邻接消歧，其余 kind 解析路径零回归）；`tools_server.py`/`capabilities.py`（`matching_boundary_highlights` 与字段 `description` 精简透出，纳入 32 KiB 预算裁剪阶梯）。
- **不包含**：round（圆角）；`semantic_ref`/`surface`/`datum_feature` 等其他参考面 kind 的解析改动；非单边 set（多边一组）的邻接消歧（维持现有全局解析）。

## 验收标准

| 环境 / 用例 | 命令或操作 | 可判断的预期结果 |
| --- | --- | --- |
| Windows / Python 回归单测 | capabilities 关键词检索 `chamfer` | 透出 `FEAT-177` 逐边参考面与 `chamfer_d1_d2_direction` 边界说明；预算门禁 golden 不超限 |
| Windows 原生门禁 | `bridge.py build` + clang-format + TU ≤2000 行 | 编译通过、无格式外溢、布局门禁过 |
| 本机 Creo 10 | P11 场景上下两长棱一个 chamfer op（`d1_d2`、`{kind:"plane"}`）对照拆两 op | 单 op 与拆两 op V/A 逐位一致、`saved_file_reloaded_and_verified=true`；0/2 命中时明确报错不猜测 |

## 实现与证据

- 实现（提交 `48375e52`）：`native/generic_refs.cpp` 抽出共享平面匹配谓词（`plane_desired_direction`/`plane_matches`，与全局 `{kind:"plane"}` 分支同 1e-7/1e-6 容差）并新增 `resolve_plane_reference_within`（候选面限定解析，0/2 命中报相邻面 id+法向+逐面 verdict）与 `resolve_chamfer_reference_surface`（单边 set + plane 形式走 `ProEdgeNeighborsGet` 邻接消歧，其余形式/失败路径回落全局 `resolve` 零回归）；`native/generic_round.cpp` 倒角 `PRO_E_RNDCH_REFERENCE_SURFACE` 写入点接入。`tools_server.py`：`matching_operations[*]["fields"]` 增一行 `description`（Pydantic schema 截取 140 字符）、`matching_boundary_highlights` 按关键词匹配 `KNOWN_LIMITATIONS`；预算阶梯裁剪顺序：字段 description → 边界高亮 → fields → 工具/op/类目列表（截断标记前置计入体积，防标记字节把已压进预算的载荷再顶出）。`capabilities.py` `chamfer_d1_d2_direction` 补 FEAT-180 语义。
- 单测：`tests/unit/test_feat180_chamfer_coplanar_and_capabilities.py` 7 例（chamfer 高亮透出含 FEAT-177/180、字段 description、裸查询无高亮、32 KiB 预算确定性、裁剪阶梯 3 例）。
- 门禁：`bridge.py build` 编译过（`build\creo_worker.exe`）；clang-format 23.1.3 无外溢；native TU 行数门禁过（generic_round.cpp 1967 行 ≤2000）；`tools/dev_check.py --skip-unit` 全绿。
- 实机（Creo 10，本批实机脚本 case 1）：C 型槽前立面（y=0 被空腔隔成两块共面）上下两条长棱 `d1_d2` 倒角——单 op（`reference_mode="sequential"`、per-set `{kind:"plane"}`）与拆两 op **V=4432.500000 / A=1956.623059 / cg=[20.0, 6.3807106599, 5.0685279188] 逐位一致（dV=0、dA=0）**、两者 `saved_file_reloaded_and_verified=true`（jobs `62f34001…` / `33142085…`）；**支持边界**：`single_feature` 多 set + 操作级平面参考面同样一次建成且 V/A/cg 与前两者一致（job `43e48220…`）；0 相邻命中时明确拒绝并列出相邻面诊断（`0 of 2 adjacent candidate(s) match … ([{id,…}])`）。
- 未测：非轴对齐面 D1/D2 方向（FEAT-177 遗留）；WorkBuddy 黑盒。
