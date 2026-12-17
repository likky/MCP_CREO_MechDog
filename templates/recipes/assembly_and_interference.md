# 多零件装配与干涉自检配方（`creo_execute_plan` / `creo_assemble_component` / `creo_check_interference`）

适用：多零件固定位姿装配、带旋转矩阵的装配、装配干涉检查、组件包围盒/位姿分页核对、删件替换。
所有几何参数单位为 mm；旋转角度为度。装配作业同样走单通道，串行提交。

## 1. 标准流程

1. **准备零件**：每个零件用 `creo_execute_plan` 建好并等待 `status="succeeded"` 与 `saved_file_reloaded_and_verified=true`，记下 `model_id` 与 `revision`。装配只引用已保存且 `ready` 的模型快照。
2. **创建装配**：两种等价路线：
   - **计划内批量装配**：`creo_execute_plan(model_type="assembly", model_name=..., operations=[assemble_component, ...])`（推荐，一次保存重载）；
   - **分步装配**：先 `creo_new_assembly()`，再用 `creo_assemble_component(model_id, expected_revision, label, source_model_id, ...)` 逐个加入。
3. **位姿参数**：
   - `translation=[x,y,z]`（mm）。
   - 旋转二选一：`rotation=[rx,ry,rz]`（XYZ 欧拉角，依次绕 X、Y、Z）或 `rotation_matrix`（嵌套 3×3 行向量矩阵，local→parent：`p_parent = p_local · M + translation`，三行分别为局部 X/Y/Z 轴在父坐标系中的方向）。
   - 矩阵必须在 `1e-7` 内正交且 `det=+1`，默认 `rotation_input="as_given"` 原样应用不修复；位姿表来自四舍五入的小数时可传 `rotation_input="orthonormalize"`，在 `1e-3` 残差内做 Gram-Schmidt 正交化并在回执 `orthonormalized` 报告前后残差与最大角度/尺度误差。
   - `placement` 语义：
     - `"fixed"`（默认）：应用平移/旋转并固定；
     - `"packaged"`：按给定位姿零约束放置；
     - `"default"`：吸附到装配原点，传入非零 `translation` 或非单位旋转会被准入拒绝（`placement="default"` 与位姿互斥）；
     - `"constraints"`：配合 `constraints` 列表做 mate/align/insert/csys 约束。
   - 第一个组件要有真实放置（`fixed` 或 `default`）；后续组件可用 `packaged`。
4. **干涉检查**：`creo_check_interference(model_id, include_subassemblies=false)` 是只读调用（不改 revision、不打断游标）。
   - 成功走 ProFit 时：`method="pro_fit_exact"`、`exact_check_available=true`、`has_interference`、`interference_count`、`total_interference_volume_mm3`、`interferences[]`。
   - 每对干涉含 `part_1` / `part_2` 业务身份：`label`、`source_model_id`、`source_revision`、`label_state`（顶层单绑定为 `"single"`，多绑定/未绑定 `label=null`），以及 `component_path` / `model_name`（Creo 内部拷贝名）。
   - 仅当 ProFit 失败时降级 `method="aabb_proxy_only"`、`exact_check_available=false`、`has_interference=null`、`aabb_overlap_detected`；**AABB 代理不能当成精确干涉结论**，需要向用户说明未测到精确穿透。
5. **组件位姿与包围盒核对**：
   - `creo_list_components(model_id, fields=["label","source_model_id","feature_id","transform"], limit=40, cursor=...)`：按需取字段并跟随 `next_cursor` 翻页；`transform` 是 4×4 行向量矩阵，平移为 `transform[3][0:3]`、旋转为 `transform[0:3][0:3]`。
   - `creo_inspect_model(model_id, detail="full", section="component_bounds", limit=10)`：读顶层 `data.component_bounds[]`（每组件世界包围盒，带 `label`/`source_model_id`/`feature_id`）；`section="component_cylindrical_axes"` 取圆柱轴记录；`detail="compact"` 摘要中有 `bounding_box_mm`、`envelope_consistency` 与 `outline_vs_tessellation`。
   - 游标绑定装配 `revision` 与字段投影；模型改动后旧游标会被拒绝，需要从第一页重读。
6. **修改与替换**：
   - 每个 `assemble_component` 都会在装配目录复制一份独立物理快照；源零件之后改版**不会**自动传播到已装配实例。
   - 刷新源快照：`creo_regenerate(model_id, expected_revision, reload_components=true)`（保留位姿/约束，回执报告 `stale_component_sources`）；
   - 或 `creo_remove_component(model_id, expected_revision, label="...")` 后重新装配；删组件保留源零件与原生文件。

## 2. 标准装配 `creo_execute_plan` 示例

先建好两个零件 `part_a`（20×20×10）、`part_b`（20×20×10），把 `part_b` 绕 Z 旋转 30°（0.866/0.5 为四舍五入值，开启正交化）放到 `part_a` 上方。示例中的两个 32 位十六进制 `source_model_id` 是占位值，实际调用时替换为已保存零件的 `model_id`：

```json
{
  "model_name": "bracket_assembly",
  "model_type": "assembly",
  "replace_if_exists": true,
  "response_detail": "summary",
  "wait_seconds": 25,
  "operations": [
    {
      "op": "assemble_component",
      "label": "i001_base",
      "source_model_id": "0123456789abcdef0123456789abcdef",
      "translation": [0, 0, 0],
      "placement": "fixed"
    },
    {
      "op": "assemble_component",
      "label": "i002_cover",
      "source_model_id": "fedcba9876543210fedcba9876543210",
      "translation": [30, 0, 10],
      "rotation_matrix": [
        [0.866, 0.5, 0.0],
        [-0.5, 0.866, 0.0],
        [0.0, 0.0, 1.0]
      ],
      "rotation_input": "orthonormalize",
      "placement": "packaged"
    }
  ]
}
```

## 3. 干涉与验收自检

- 装配完成后立即调用 `creo_check_interference(model_id)`：
  - 期望无干涉时断言 `has_interference=false`、`interference_count=0`；
  - 若示例位姿让两件重叠，`total_interference_volume_mm3` 应等于独立估算的重叠体积（例如 20×20×10 两件错位 15 mm → 5×20×10 = 1000 mm³，容差 1 mm³），并按 `part_1.label`/`part_2.label` 对上组件业务名。
- 装配体积应等于各组件体积之和（重叠加料前）：`creo_inspect_model(detail="compact")` 的 `inspection.volume_mm3` 与逐件体积相加对账；`bounding_box_mm` 应覆盖所有组件的平移/旋转后包络。
- 位姿自检：`creo_list_components(fields=["label","source_model_id","transform"])` 读回 `transform[3][0:3]` 确认平移与输入一致；旋转矩阵有舍入误差时观察 `orthonormalized.max_angle_deg` 与 `original_residual`。
- **常见失败自愈**：
  - `placement="default"` 被拒（带非零 pose）：改用 `"fixed"` 或 `"packaged"`；
  - 矩阵非正交/行列式不为 +1：客户端先按 `x = normalize(X); y = normalize(Y - (Y·x)x); z = cross(x, y)` 正交化，或显式 `rotation_input="orthonormalize"`；
  - 源零件改版后装配里还是旧形状：`creo_regenerate(reload_components=true)` 或删件重装，不要期待自动同步；
  - 组件多导致回执超预算：按 `next_cursor` 翻页读 `component_bounds` / `creo_list_components`，不要只看第一页就断言组件数。
