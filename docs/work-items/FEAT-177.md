# FEAT-177：chamfer(d1_d2) 支持 per-set reference_surface 多参考面

分类：**已有修复但待验收**（2026-12-16）。类型：功能。优先级：P2。目标版本：0.85.0。登记日期：2026-12-16。

来源与关联：2026-12-16 验收反馈 §3.3（gripper P03 Ø8 通孔两端 1×45° 倒角）；关联 REFERENCE_SYNTAX chamfer 契约、SDK `ProChamfer.h PRO_CHM_D1_X_D2`（`PRO_E_RNDCH_REFERENCE_SURFACE` Required）。

## 问题或目标

已证实现象：`chamfer_type='d1_d2'` 的 `reference_surface` 是操作级单值顶层字段，无法在各 references set 内分别指定（set 内放 `reference_surface` 被 schema 拒绝）；`reference_mode='sequential'` 的「一个 op 内每个 reference 单独成特征」不能为每个特征配不同参考面。同一零件不同端面的 D1/D2 倒角必须拆成多个 chamfer op（反馈方两个 op 成功，job `3badb179…`）。

预期行为：每个 reference set（或 sequential 下每个 reference）可自带 `reference_surface`；一个 chamfer op 能表达「一端参考顶面、另一端参考底面」的多组 d1_d2 倒角。SDK 语义不变：每个倒角特征仍写自己的 `PRO_E_RNDCH_REFERENCE_SURFACE`。

## 范围

- **包含**：`src/creo_mechdog/schemas/solid.py`（ChamferOp schema 与校验）、`server_parts/tools_sketch_solid.py` 参数面、op→原生 payload、`native/` 倒角元素树逐特征参考面、REFERENCE_SYNTAX/capabilities 文案。
- **不包含**：round（圆角）；`reference_surface` 自动几何推断（不做相邻面猜测）。

## 验收标准

| 环境 / 用例 | 命令或操作 | 可判断的预期结果 |
| --- | --- | --- |
| Windows / Python 回归单测 | chamfer schema 校验用例 | per-set `reference_surface` 合法；缺参考面仍拒绝且文案保留 SDK 依据 |
| 本机 Creo 10 | P03 Ø8 孔两端 1×45° 倒角合并为一个 chamfer op（两 set 各带 reference_surface） | 单 op 两特征建成、V/A 与拆两 op 结果一致、保存重载通过 |

## 实现与证据

- 实现：`schemas/solid.py` 支持 per-set `reference_surface`（解析顺序：set 内 > 操作级 > 报错，缺省报错文案逐字保留 SDK 依据；per-set 仅 `reference_mode='sequential'` 生效，非 sequential 明确拒绝）；`native/generic_round.cpp` 逐特征元素树按 set 参考面写 `PRO_E_RNDCH_REFERENCE_SURFACE`（`expanded_edge_set` 透传 edge_filter/all_arcs 展开）；`plan_mirror.py` 同规则镜像；`docs/REFERENCE_SYNTAX.md`/`capabilities.py` 同步契约。
- 单测：`tests/unit/test_feat177_chamfer_per_set_reference.py` 11 例 + 回归 196 例全过；`bridge.py build` 编译成功（`build\creo_worker.exe`）、clang-format 23.1.3 无格式外溢、native 布局门禁 ≤2000 行过。
- 实机（Creo 10，live 脚本 case 2）：P03 场景 Ø8 孔两端 1×45° 一个 chamfer op（`reference_mode='sequential'`、两 set 各带 `reference_surface`）建成 → **V=15470.118003 A=4923.954174，与拆两 op 的 legacy 建法 dV=0.00e+00 dA=0.00e+00**，`saved_file_reloaded_and_verified=true`。
- 基线：v0.85.0 发版提交（哈希 POSTCHECK 回填）。未测：非 sequential 单特征多 set 配不同参考面（设计上拒绝）；edge_filter/all_arcs 展开 + per-set 面的实机组合（离线覆盖）；D1/D2 落面方向在非轴对齐面上的复核。
