# 装配位姿、13 元组、手性镜像件与组件阵列（assembly）

基线 0.90.0（含 `BUG-312` SO(3) 组件阵列、`FEAT-183` `transform_13` 与手性诊断）。汇总自 23 份跨软件建模说明书（18/23 含 13 元变换、13/23 含装配阵列、9/23 含子装配、7/23 含镜像组件/手性件）。

## 13 元组位姿直传（`transform_13`，FEAT-183）

- 跨软件规格书（如 SolidWorks `MathTransform.ArrayData`）给出 13 个数 `[r00,r01,r02, r10,r11,r12, r20,r21,r22, tx,ty,tz, scale]`。
- **0.90.0 起直接传 `transform_13`**（无需手写拆矩阵脚本）：
  - 默认 `transform_13_length_unit="m"`（自动将 `tx,ty,tz` 乘以 `1000` 转为 mm）；若已是 mm 则显式传 `"mm"`。
  - 若来源表为列向量乘法（**`P_root = A · P_local + T`**，即使说明书把 3×3 矩阵 `A` 按“行主序”展开成 9 个数，只要点是右乘列向量），必须传 **`rotation_convention="column"`**（默认 `"row"` 是左乘行向量 `P_root = P_local · R + T`）；若平移单位已是 mm 须显式传 `transform_13_length_unit="mm"`。
  - 若来源表只保留 4–6 位小数（正交残差 `1e-6 ~ 1e-4`），同步传 `rotation_input="orthonormalize"`（Gram-Schmidt 清理至 `1e-16` 再过 Creo 10 的 `1e-7` 门禁）。
  - `scale`（第 13 项，下标 12）必须为 `1.0`；`transform_13` 与 `rotation`/`rotation_matrix`/非零 `translation` 互斥。

## `det = -1` 手性镜像件（`CHIRAL_MIRROR_TRANSFORM`）

- Creo 装配禁止非法反射矩阵（`ProAsmcompAssemble` 严格要求 `det = +1`）。
- 0.90.0 起传入 `det ≈ -1` 矩阵会立即报 `CHIRAL_MIRROR_TRANSFORM` 并给出修法。
- **正确做法**：绝不要靠转置或改写行符号强行凑 `det=+1`（那会变成另一姿态）；必须另建镜像零件 `.prt`（`mirror(references=[{"kind":"part"}], keep_original=false)` 或镜像草图重建），再用 `det=+1` 旋转矩阵装配。
- **例外辨析**：部分规格书标注 “180° 旋转不是镜像（`det=+1`）”，直接装配同一 `.prt` 即可；`MirrorComponent`（手性相反，`det=-1`）才必须拆镜像件。

## 装配组件阵列（`assembly_pattern`，BUG-312）

- 0.90.0 已修复旧版“欧拉角线性相加”与“丢弃 `rotation_matrix`”缺陷：
  - `mode="circular"` 使用精确 Rodrigues SO(3) 矩阵合成（`R_inst = R_base @ R_step`），保证任意倾斜轴与非零基础姿态均严丝合缝且正交误差 `< 1e-14`。
  - 支持 `full_circle=true`（自动 `360/count`）或 `total_angle_deg`（含首尾端点 `total/(count-1)`），与显式 `increment_deg` 互斥。
  - 支持 1-based `skip_instances`（例如 `[3]` 跳过第 3 个工位，至少保留 1 个实例）。
  - `mode="linear"` 完整保留 `rotation_matrix` 及 `rotation_convention`/`rotation_input`/`orthonormalized`。

## 大装配分批与双阶段验收

- **分批落位**：组件较多（>10 件）时按每批 **5–8 个** 提交 `creo_execute_plan`，斜置件（非 90° 整数倍）单独核对 `component_bounds` 与质心。
- **路径与约束**：`placement="default"` 仅限单位位姿原点对齐，传位姿必须用 `placement="fixed"`（或 `"packaged"`）；`fixed` 优先于复杂 `constraints` 复现跨软件 13 元组精确姿态。
- **首件约束**：多组件装配时首件用 `fixed`（或 `default`），不要以 `packaged` 作为首件。
- **两阶段验收**：
  1. **位姿层**：用各零件实测质心 × 回读 `transform` 计算装配质心，与总装质心对比残差 `< 0.01 mm` 即证明位姿零误差。
  2. **干涉与体积层**：`creo_check_interference` 直接返回组件业务 `label`/`source_model_id`；总装体积应精确等于各零件体积之和（11 位有效数字闭合）。
- **子装配与零件缓存**：修改子零件 `.prt` 后，对装配调用 `creo_regenerate(reload_components=true)`（或重建总装）刷新快照。
