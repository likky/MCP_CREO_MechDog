# 经验草稿区

每次建模任务结束按格式追加；同主题稳定后并入对应 references 文件，并在此处标“已并入”。

格式：`日期 · 症状 → 正确做法 → 证据（MCP 版本 / job_id）→ 适用版本 → 状态`

## 2026-12-12 · 指甲刀 v2.8 复建（P02 压力杆耗时 51 min）

- 退化圆角反复试错 4 次 → 先 `dry_run`，距离 = 2×R 就按相邻面分组 → 0.69.0，P02 → 0.69.0 起 → **已并入 round.md**
- `datum_plane+offset` 找不到斜口面 → 按位置找面用 `{kind:"plane",normal,offset}`，模型里没有的面用三点法 → 0.69.0 → **已并入 planes.md**
- 规格书 7 处弧的顺/逆标反 → 一律用三点劣弧 → 0.69.0 → **已并入 sketch.md**
- 写了 5 个一次性解析脚本读 `native_result.json` → 先用 `sections` 过滤 → 0.69.0 → **已并入 job_results.md**
- 浅坑两侧各切一刀，多一次提交 → 同 plan 用 `mirror_plane` 展开 → 依据工具说明，P02 未实测 → 0.69.0 → **已并入 cut.md**（首次实测后补证据）
- **规格书估算值混进验收值**：裁宽后体积 798.6 实为 781.861（规格书自洽表不闭合），通槽 76.3 实为 58.606（规格书按平均料厚 1.52 估算，实际板厚 1.0）→ 锚点表分“实测 / 估算”两栏，估算值只作量级参考 → 0.69.0，P02 job `46f91aa9…` → 通用 → **已并入 cut.md**
- **装配位姿矩阵**：规格书给 6 位小数，直接提交会被 1e-7 正交检查拒绝 → 客户端 Gram-Schmidt 正交化后 `as_given`，或用 `rotation_input:"orthonormalize"`；矩阵**行** = 局部 X/Y/Z 轴在父坐标中的像，平移单位 mm → 0.69.0，P06 job `47332bbd…` → 0.69.0 起 → 草稿
- **逻辑棱边计数对不上**（规格书 50 vs 模型 188）：口径问题，验收退回体积/面积/质心三项 → 0.69.0 → 通用 → 草稿

## 2026-12-12 · 指甲刀 v2.8 第二轮（P04/P02/总装）

- **弧-弧接点微裂 1e-7 mm 致拉伸失败** → 相邻两弧求两圆精确交点；相切弧因舍入微相离时微调大圆半径至严格相切 → 0.69.0，P04 / P02 job `a5432a96…` → 0.69.0 起 → **已并入 sketch.md**
- **样条面积差 2.9 mm² 且 58 段折线过约束** → 精度敏感样条直接 Sagitta 自适应折线，单草图控 ≤ 25–30 实体 → 0.69.0，P04 → 0.69.0 起 → **已并入 sketch.md**
- **满板厚圆角孪生边同批与 `full_round` 失败** → `dry_run` 报 `2×R` 就直接按相邻面拆两次调用，不硬交整组、不盲试 `full_round` → 0.69.0，P02 → 0.69.0 起 → **已并入 round.md**
- **装配 `creo_regenerate` 未重载新零件世代** → 0.69.0–0.70.0 更新零件 `.prt` 后装配用新装重建，不要指望普通 `creo_regenerate` 刷新缓存（BUG-280 起提供 `reload_components=true`） → 0.69.0，P06 job `df6cc920…` → 0.69.0–0.70.0 → 草稿

## 2026-12-13 · 指甲刀 v2.8 第三轮（0.70.0，5 零件 + 总装全通）

- **0.70.0 的 compact profile 只有 14/130 个工具，没有 `creo_get_job`** → 算子级诊断（`degenerate_full_round`、`edge_diagnostics`、`cut_volume_check`）一律读不到；`response_detail="full"` 也被静默降级成 compact → 只能用 `volume_before/after` + `per_edge` 反推 → 0.70.0，P02 job `29e8bc59…`、`7a89f666…` → **0.72.0 已恢复**（compact 16/130 含 `creo_get_job`，`detail="full"` 正常；本条目仅作历史对照）
- **薄板 R=半板厚圆角：按相邻面 9+9 两组 `single_feature` 在 0.70.0 仍一次成功** → −6.4084 / −6.0344，`created_surface_count` 27/29，合计 −12.4428（TXT 解析 −12.30）→ 0.70.0，job `29e8bc59…` → **已并入 round.md**
- **草图"周边边"要先剔除相切链再分组**：20 条周边边里有 2 条是 S1 轮廓折弯处的相切边（`adjacent_surfaces` 分处两个 G1 相切面），对它们做圆角是**加料**而非去料 → 按 `adjacent_surfaces` + 二面角筛，得 9+9 → 0.70.0 → **已并入 round.md**
- **`counts.surfaces` 在圆角落盘后不刷新**（edges 50→56、包围盒已变、`round_chamfer_inventory` 已认 2 个特征，surfaces 仍 20；同回执 `step_verifications[0].surface_count=29`）→ 面数验收一律以 `step_verifications` 或 `creo_inspect_model(section="surfaces")` 为准，不信 `counts.surfaces` → 0.70.0 → **已并入 job_results.md**（已登记 A4）
- **`step_verifications` 永远少最后一条算子**（2 算子→1 条、5 算子→4 条、8 算子→7 条）→ 最后一步的生效证据用终态 `inspection` 补 → 0.70.0 → **已并入 job_results.md**（已登记 A5）
- **装配验收拆成"位姿层"与"零件层"两步**：用实测零件质心 × 回读 `transform` 重组装配质心，残差 0.00001 mm 即证明位姿零误差；再用 TXT 零件数值 + 同一位姿重组，与 TXT 独立实测差 0.0003 mm 即反证位姿表与读法正确 → 剩余偏差才能干净地归到零件几何 → 0.70.0，P06 job `132493bef…` → 通用 → 留存本文件（装配主题按 SKILL.md 归口 lessons）
- **`assemble_component` 必须让第一个组件带真实 placement**：`packaged` 的首件在 Creo 里不成立 → 把 `fixed` 的那件排到 ops[0]（本例下夹），其余用 `packaged` 冻结在给定位姿 → 0.70.0 → 留存本文件（0.72.0 的 P06 五件全 `fixed`，位姿回读逐位一致，可作首选写法）
- **插值样条的面积误差只体现在型值点之间**：`geometry_deviation` 报 0、`closed_contour_count=1` 全绿，但 Creo 求解面积 88.955 vs 输入 91.878（差 2.92 mm²），成品 −2.82% → 只要零件里有 ≥2 段样条，必须**额外**用 `solved_section_area_mm2` 与解析值对比，不能只看 `geometry_deviation` → 0.70.0，P04 → 通用 → **已并入 sketch.md**（已登记 A7）

## 2026-12-13 · 指甲刀 v2.8 第四轮（0.72.0，5 零件 + 总装全通，P02 一次落地）

- **`edge_filter` 三件套是"整圈棱边"唯一可行的写法**：`{"edge":{"kind":"edge_filter","on_face":{"kind":"surface","id":N},"exclude_tangent_edges":true,"expected_count":9,"expected_count_mode":"exact"}}` → dry_run 精确匹配 9 条（8 条轮廓边 + 1 条端面边），`tangent_edge_ids:[]`，正式提交 9/9 全 succeeded，−6.0344 / −6.4084 → 0.72.0，P02 job `844f8a5f…`/`e0904200…`/`bda3a541…` → **已并入 round.md**
- **`on_face` 只吃 `{kind:'surface',id:N}`**（拓扑序号，不是几何锚点）：圆角落盘后 29 个面全部重编号，第二个面必须重新 inspect 抓 id。`{kind:'plane',normal,offset}` 能否用于 `on_face` 文档未写、未验证 → 0.72.0 → **已并入 round.md**（并登记为能力缺口 P1-2）
- **0.72.0 的 `dry_run` 不再回 `degenerate_full_round`**：同一件、同 R0.5、板厚 1.0，`precheck` 只给 `half_thickness_warning:false` + `estimated_material_delta_mm3`，与"2R=板厚"的事实相反 → 退化判断只能客户端自己算 `2R ≥ 局部宽度`，不能指望预演 → 0.72.0，job `844f8a5f…` → **已并入 round.md**
- **`circular_edge` 被 schema 拒收** → 一律用 `{kind:'geometry_selector',target:'edge',center_mm,radius_mm,tolerance_mm,full_circle:true}`；整圆不写 `full_circle` 会报 "matched 2 arcs of one circle" 且收紧 `tolerance_mm` 无效；`full_circle:true` 实为"挑一段确定的弧"，不是"选中整圆" → 0.72.0 → **已并入 round.md**
- **`endpoint_policy:"weld"` 强制要求 `max_endpoint_move_mm`**，否则整条 plan 被拒 → 尺寸链正确输入的模型直接删掉 `endpoint_policy` 走默认 `report`，靠三点弧共用端点天然闭合（实测 max gap 1e-14，P02 五张草图零未闭合）→ 0.72.0 → **已并入 sketch.md**
- **镜像侧的弧行起终点顺序会与遍历方向相反（改正早前误判）**：真正的错位不在 P02.S1（S1 十条逐段首尾相接、四条弧端点均在圆上，是对的一次；早前"S1 标注错位一格"的诊断有误，10.62 的面积来自我校验脚本按行序硬拼造成的自交，不是规格书缺陷），而在 **P02.S2 第 9/10 行**与 **P02.S3 第 6 行**——写成"从右往左"，与前后段首尾对不上（S3 断口 6.23 mm，正好是 T6/T7 的 u 间距）→ 修法：按 `row[i].p_end == row[i+1].p_start` 校链，或按最近邻重连；**★ 弧自检的等距判据抓不到**（对称弧正反写都等距）→ 0.72.0，P02 → **已并入 sketch.md**
- **规格书对账表的过程锚点不可信，用棱柱求交精确式复核**：`V = ∫ w(z)·t(z) dz`（两个正交棱柱的交），纯 TXT 段表积分得 781.852、Creo 同刻 781.881（差 0.004%），而规格书写 798.6（其 −1657.4 应为 −1674.1）→ 过程锚点只当量级参考，成品锚点才作判据 → 0.72.0，P02 → 通用 → **已并入 sketch.md**
- **弯折区不能用"轮廓面积 × 平均料厚"估切除量**：钩部通槽跨 z=−48.2…−58.9，−55 之后板已卷成 J 钩，规格书估 76.3、实际 58.61（−23%）→ 有弯折的区间一律以实测 `material_delta_mm3` 为准 → 0.72.0，job `595c8ad3…` → **已并入 cut.md**
- **`extrude.mirror_plane` 首次实测**：P02 浅坑 + `"mirror_plane":"XZ"` → 自动展开成"镜像草图（原点 (0,−0.5,0)、法向 (0,−1,0)、v 轴取反）+ 第二刀"，双面各切 0.1 实测 −38.85×2；几何完全正确，但特征树多一个切除、少一个镜向特征 → 0.72.0，job `031615b0…` → **已并入 cut.md**
- **解析平面的局部轴约定：`{origin,normal,u_axis}` 时 v = n × u**。所以"上视 (u,v)→(u,0,−v)"在 normal=(0,1,0)、u=(1,0,0) 下 v 正好 = (0,0,−1)，**用恒等映射（kind="xy"）直接提交段表即可**，不需要那层 mirror 变换；反过来若 plane= 主平面 "XZ"（v=+Z），就必须先做 `v'=−v` → 0.72.0，P02 浅坑/通槽/斜口 → **已并入 planes.md**
- **装配 5 件全 `fixed` + 绝对位姿足够，且精度可到 10 µm**：客户端 Gram-Schmidt（修正量 ≤8.95e-7）后包络 18.7124×55.3126×74.9026 对规格书 18.708×55.311×74.912，三轴差 +0.004/+0.002/−0.009 mm；装配体积 = 五件体积之和 11 位有效数字闭合 → 0.72.0，job `caf5064d…` → 装配矩阵经验按 SKILL.md 归口本文件，暂不单列 references
- **P02 圆角排在切口之前（按规格书动作顺序）的代价**：动作 7 的棱边斜口原本在锐边上切 2.08 mm³，落到已 R0.5 圈圆的棱边上只切 1.61 mm³（只削圆角）。若按"先切口再圆角"能保住 2.08 但会让切口边缘也进圆角候选。两种顺序都可行，**必须在报告里声明选了哪种、差多少** → 0.72.0，job `93449b12…` → **已并入 cut.md**


## 2026-12-13 · 指甲刀 v2.8 第五轮（0.73.0，5 零件 + 总装全通，全流程只走 MCP）

- **0.73.0 的 compact 把 `dry_run` 的 `precheck` 整块换成空对象 `{}`，不是缺数据**：同一 job 用 `creo_get_job(detail="full", section="operations_result")` 读回来是全的（`non_tangent_edge_count`、`non_tangent_total_length_mm`、`half_thickness_warning`、`min_adjacent_wall_width_mm=1.0`、`estimated_material_delta_mm3`、`suggested_expected_material_delta_mm3`、`thin_wall_edge_ids`、`edge_filter_matches[].matched_count`、逐边 `edge_diagnostics`）→ 预演后**必须再发一次 full 取数**，别把空对象当成"预检无诊断" → 0.73.0，job `0c320917…` → **已并入 round.md**（并登记问题 P1-1）
- **一个 round op 的逐边诊断就顶满 32 KiB**：2 个 op 的 dry_run job，full 视图 `returned_count=1 / total=2 / complete=false` + `next_cursor`，两个 op 要翻两页 → 预演只选**一组边**做，不要一次预演多组 → 0.73.0 → **已并入 round.md**
- **`degenerate_full_round` 在 0.73.0 已消失**，改由 `half_thickness_warning:true` + `half_thickness_note` + `min_adjacent_wall_width_mm` 表达（语义更强：直接说"R ≥ 相邻侧壁宽的一半，两侧分开做"）→ 凭旧字段名读会拿到 undefined → **已并入 round.md**
- **`{}` 与 `no_effect` 组合会骗人**：`precheck:{}` + `effect_status:"no_effect"` 既可能是"0 命中"，也可能是"9 命中且预演不改几何"；两者在 compact 回执里**完全同形** → 只能靠 full 的 `matched_count`，或直接给 `expected_count_mode:"exact"` 让命中数不符时失败 → 0.73.0 → **已并入 round.md**
- **`on_face:{kind:"plane",normal,offset}` 被受理但不证明命中**：schema 收了、op `succeeded`，但 compact 无 `matched_count`，等于无法验收；只有 `{kind:"surface",id:N}` 能配合 `expected_count` 自证 → 圆角选面只用拓扑 id → 0.73.0 → **已并入 round.md**
- **圆角后"同一面"的边界会变**：P02 顶层 9 边圆角成功后，面 190 的边界多出 `811/835/816` 等圆角新生边（`type:12` 曲线），`area_mm2` 从整面掉到 7.35 → **第二组圆角绝不能沿用同一个 `on_face`**，否则是在给圆角再倒圆角 → 0.73.0，job `19e6f420…` → **已并入 round.md**（并登记问题 P2-1）
- **`counts.surfaces` 在 0.73.0 圆角后仍不刷新**（50 边→56 边、包围盒已变、`round_chamfer_inventory` 已 2 个特征，`counts.surfaces` 还是 20）→ 与 0.70.0 同症；面数一律取 `step_verifications[].surface_count` 或重新 inspect → 0.73.0 → 已有 A4，此轮再确认
- **R0.5 全圆角两组的实测与 0.70.0/0.72.0 逐位一致**（−6.4084 / −6.0344，`created_surface_count` 27/29）→ 该分组是跨版本稳定的，可直接复用，不必再试整组 → 0.73.0，job `19e6f420…` → **已并入 round.md**
- **`b_spline` + `through_points` 不是"过点插值"**：3 点段报 `degree 3 needs at least 4 through_points`，降阶后 `geometry_tolerance_mm` 判 `max deviation 14.913 mm` 直接拒绝 → 想严格过型值点只能客户端加密后走 `spline`（CR 步长 1.2 mm，P04 V +0.392%/A +0.093%）→ 0.73.0 → **已并入 sketch.md**（并登记问题 P2-2）
- **`SKETCH_AREA_MISMATCH` 告警的建议值不一定可行**：它建议 "prefer b_spline with through_points or denser interpolation points"，前者不可行（见上条）、后者意味着几何已不是原样条 → 收到该告警时先判断"能不能改型值点"，不能就只能接受偏差并在交付里声明 → 0.73.0，P04 → **已并入 sketch.md**
- **附录 D 的 6 位小数位姿矩阵正交残差 7.2e-7~9.4e-7，全部超 1e-7 准入**：客户端 `x=normalize(X); y=normalize(Y−(Y·x)x); z=x×y` 后残差 ≤2.2e-16，`transform` 回读逐位等于输入，装配体积 11 位闭合、包络三轴差 ≤0.002 mm → 这是**唯一可复现**的装配位姿做法 → 0.73.0，job `d97ee2f1…` → 与 0.72.0 一致，此轮再确认
- **位姿读法要先用 TXT 的零件体积/质心在客户端预演一遍再提交**：预测 CoG (−49.5102,−35.6128,122.8409) 对 TXT (−49.5101,−35.6130,122.8409) 残差 <0.001 mm，才证明"行=局部轴、平移=原点"的读法没错；装配实测 CoG 残差 0.080 mm 里，位姿贡献 <0.001，其余全是零件自身质心偏差 → 0.73.0 → 通用 → 留存本文件
- **`creo_inspect_model(section="edges")` 没有按面过滤，也没有字段投影**：50 条边分 2 页（46+4），每页固定带约 4 KB 样板；要"某面上的全部边"只能用 `near` + `max_distance_mm` 猜（7 mm 球 23 条里只有 12 条真属于该面）→ 圆角前先按 `adjacent_surfaces` 手工筛，或在 `creo_round` 里用 `on_face` 让服务端筛 → 0.73.0 → 登记问题 P1-4

## 2026-12-14 · 护卫舰 / 无人机 / 5花机构三轮汇总（0.74.0–0.75.0 新能力与避坑）

- **误以为 `compact` 模式不能做批量圆角预演 / 抽壳 / 同名重建 / 干涉检查** → `creo_execute_plan` 内直接支持 `round(dry_run=true)` + `edge_filter(on_face)` 批量倒圆、`shell` 抽壳、`replace_if_exists=true` 同名覆写；`check_interference` 已在 0.68.0（BUG-276）修复为精确内核检查（不再回退 AABB）；0.75.0 起 `compact` 白名单已补齐 `creo_callback_status` / `creo_new_loft_part` / `creo_list_seeds`（19 工具） → 0.75.0 起 → 通用
- **放样前先看 `creo_capabilities` 的 `usable_now`** → 回调未就绪时不要硬试 `loft` / `surface_loft(element_tree)`；同零件变截面优先 `revolve(new_body=true)` ∩ `extrude(new_body=true)` + `boolean_bodies(method="intersect", targets=[{kind:"body",label:...}], tools=[{kind:"body",label:...}])`（支持 body label，无需整数 ID） → 0.74.0 起 → 通用
- **`revolve` 用 `axis:{kind:"sketch_points"}` 触发偏移拒收，或轴线边拆成两段 180° 共线边导致再生失败** → 一律在草图里画 `centerline` 并省略 `axis`，且沿轴线段合并成单条直线 → 0.74.0，无人机 job `140c02df…`/`ff51ba7f…` → 通用
- **`arc_reseat="fit_endpoints"` 仍被内核拒绝且报 6e-7 mm 簇展宽** → 不要继续叠加 `snap_endpoints`，直接把弧改写成 `three_points=[start, on_arc, end]` → 0.70.0–0.75.0，5花机构 job `482fc659…` → 0.75.0 起报错已直接引导 `three_points`
- **双侧等体积叠层盲切（blind cut）判层** → 0.75.0 起成功盲切回执直接携带 `cut_interval_mm`（沿法线起止偏距与起止点），可直接确认切到哪一层；不确定方向时可对 `cut` 或 `add` 均传 `into_material=true` → 0.74.0–0.75.0 起 → 通用
- **被相切面打断的圆边圆角** → `geometry_selector(full_circle=true)` 可用 `circle_policy="largest_arc"`（取最长单弧）或 0.75.0 新增 `circle_policy="all_arcs"`（展开同圆全部弧段） → 0.75.0 起 → 通用
- **`assertions.volume_tolerance` 与 `wait_seconds` 语义** → `volume_tolerance`（别名 `volume_tolerance_mm3`）是**绝对值 mm³**（默认 0.01，不是百分比）；`creo_execute_plan(wait_seconds=...)` 内联等待上限 25 s，长任务返回 `running` 后改用 `creo_get_job(detail="poll", wait_seconds=60)` → 0.75.0 起 → 通用
- **`creo_inspect_model(section="features", label=...)` 大小写 & `edges.endpoints_mm`** → 0.75.0 起 `label` 过滤不区分大小写（小写 `ex_notch` 可匹配 `EX_NOTCH`），且所有边记录统一带 `endpoints_mm` → 0.75.0 起 → 通用

## 2026-12-14 · 四旋翼无人机第二轮（11 件 + 24 实例一次装配，0.74.0 运行 / 0.75.0+ 对齐）

- **多实体并合优先 `mode="add"` 自动并合，不要绕 `new_body=true + boolean_bodies(method="union")`** → 两根正交相交纺锤回转体 `boolean_bodies(union)` 报 `-1`，改第二次回转直接 `mode="add"` 一次成功（job `c993e208…`）；仅在需要 `intersect`/`subtract` 或局部裁剪体时再用 `new_body=true + boolean_bodies` → 0.74.0 起 → 通用
- **三截面相切纺锤的回调无关等价建模**：三点圆弧轮廓绕轴回转 360°（弧心落在回转轴上）与三截面相切放样几乎同形，P01 机身包络 679.448×132.08×679.448、体积偏差仅 +0.9% → 通用 → 草稿
- **`axis_pattern` 不能以圆角/倒角为种子（`-25`）** → 对称圆角组改用单次 `round` + `edge_filter(expected_count)` 一次选齐全部对称边 → 0.74.0，job `8b4d21c1…` → **已并入 round.md**（BUG-286 起返回 `AXIS_PATTERN_UNSUPPORTED_LEADER`）
- **回转轮廓轴线上不要拆成两段共线线段** → `(0,17.272)→(0,7.62)→(0,0)` 报 `unregenerated`，合并为 `(0,17.272)→(0,0)` 一次成功 → 0.74.0，job `8e5796f1…` → **已并入 sketch.md**（BUG-286 起前置 `REVOLVE_AXIS_COLLINEAR_SPLIT` 拦截）
- **源码改动后未重启服务会导致 `source_changed_since_startup=true` 且放样门禁判 `unknown`** → 先看 `creo_server_info` 版本与漂移告警，必要时重启服务再调 `creo_callback_status`（0.75.0 起已在 `compact` 工具集内）→ 0.75.0 起 → 通用
- **24 实例复杂装配 `rotation_matrix` 行约定再次实证**：按规格书三根局部基向量逐行填入 `rotation_matrix`（不转置），24 实例一次提交通过（job `36932823…`），整机 Y 包络 297.250 mm / 最高点 577.771 mm 精确命中 → 0.74.0 起 → 通用

## 2026-12-14 · 简易护卫舰全舰建模（6 零件 + 总装，0.75.0 运行 / BUG-287 & FEAT-165）

- **回调不可用/源码漂移时多放样体绕行**：`creo_loft`/`surface_loft` 被拒时，把各放样体拆成独立零件用无回调 `creo_new_loft_part`（内置 12 枚种子含 `two_straight` 与 `eight_smooth`）建好，再通过 `creo_execute_plan(model_type="assembly")` 精确位姿组装；非 XY 截面（如沿 X 分布的 8 截面球鼻艏）先在局部 XY 建好再在装配里乘 `rotation_matrix` 旋转对齐（job `d255d698…`/`52991e5d…`） → 0.75.0 起 → 通用
- **薄壁曲面放样（`surface_loft + thicken`）无回调替代**：把上下两缘各自向内偏移 `t` 拼成封闭薄带环，直接作为 `creo_new_loft_part(interpolation="straight")` 的两个截面，一次成型变截面斜围板（job `ba4af057…`，85.6 m 前伸 20 mm 围板一次通过） → 0.75.0 起 → 通用
- **`extrude.draft_angle` 正负号实测**：正值向外张开（flare，如驾驶室 `+15°`），负值向内收窄（taper，如屋盖 `-42°`、圆台 `-7.5°`）；落盘后用 `creo_inspect_model(section="features", label=..., include_extent=true)` 核对（job `bb1748d9…` → `55409c27…`） → 通用 → **已并入 sketch.md**
- **闭合 `b_spline` 拉伸切除 `ProFeatStatus=6` 零去料**：即使草图闭合偏差 `1.49e-11 mm` 仍会失败回滚（job `a98b872e…`/`4cfe6e46…`）；改设 `approximation_segments=20` 一次通过（job `39ea1124…`） → 0.75.0 起 → **已并入 sketch.md / cut.md**
- **内联完成需要极简回执**：`creo_execute_plan` / `creo_new_loft_part` 传 `response_detail="summary"` 或 `"poll"`（FEAT-165 起支持）可直接返回紧凑终态回执，避免 2000 行 compact 文本被客户端截断落盘 → FEAT-165 起 → 通用

## 2026-12-14 · 简易护卫舰第二轮（4 零件 + 总装，0.76.0 运行 / BUG-288 & FEAT-166）

- **`assemble_component` 用 `placement="default"` 静默忽略位姿**：0.76.0 中球鼻艏传了 `translation`/`rotation_matrix` 但配 `placement="default"`，结果落回装配原点（job `a140e74c…`）；改 `placement="fixed"` 后正确（job `5ba05e18…`）。BUG-288 起 `placement="default"` 带非单位位姿会在准入阶段直接拒绝并提示改用 `fixed` → 通用 → **已并入 SKILL.md**
- **查装配逐组件包围盒不要看 `inspection.component_bounds`**：摘要块只放 `counts`/`items_hint`，真正逐组件包围盒在 `creo_inspect_model(detail="full", section="component_bounds")` 的 `data.component_bounds`（BUG-288 起已提到响应顶层并附带 `label`/`source_model_id`），或 `creo_get_job(detail="compact", sections=["component_bounds"])` → BUG-288 起 → **已并入 job_results.md**
- **源码漂移时 `creo_callback_status` 可同时查看底层探针结论**：BUG-288 起在 `readiness="unknown"` / `reason="service_source_changed"` 旁保留 `probe_readiness` 与 `loft_admittable_now`，无需盲猜回调 DLL 是否已加载；回调不可用时直接看 `creo_capabilities(category="surface")` 顶部的 `callback_free_alternatives` → BUG-288 起 → **已并入 SKILL.md**
- **放样大截面与同名覆盖**：FEAT-166 起 `creo_new_loft_part` 支持 `plan_file`、`replace_if_exists=true`、`wait_seconds`，且 `compact` 白名单新增 `creo_erase_session_models`（20 工具），不再需要反复换名 → FEAT-166 起 → **已并入 SKILL.md / job_results.md**
- **同草图相切闭环（H 标记 3 矩形）被 `[tangent]` 拒绝**：合并为 12 点单一外轮廓一次通过（job `b62de56d…`）；解析平面不带 `"kind": "analytic"`；`thin` 开放折线拉伸与 `sweep` 圆杆在 0.76.0 实测可用 → 通用 → **已并入 sketch.md / planes.md**

## 2026-12-14 · 简易护卫舰第三轮（10 零件 + 总装，0.77.0 → 0.78.0 修复同步）

- **U 形薄环带截面不能走 `creo_new_loft_part`**：两舷 + 艏尖绕成一个闭合薄带环（20 mm 厚、19 m 长、尖点掉头）时，回执 `Rebound seed Blend solid does not reach the requested end planes (measured Z=[0,30])`，实测就是种子残留几何（surfaces=6/edges=12），把截面整体下移到 −1800/0 同样复现；**拆成单舷闭合薄带环（4 实体：外弧、艏尖封、内弧、艉端封）立即成功**，两舷各 1.1785 m³ → 0.78.0（BUG-289）起失败回执显式返回 `blend_rebuild_status="unregenerated"` + `seed_residual_geometry=true` + `suggested_fix` → 证据 job `78143e31…`/`761b174c…`（失败）对 `03337a98…`/`1f537643…`/`5b1ef9ad…`（成功） → **已并入 sweep.md**
- **`sweep` 的 section frame 规则要记住**：`origin`=轨迹起点，`u_axis`=全局 +X 在该点截面平面上的投影（与路径切向平行时回退 +Y），`v = n × u`；艏弧起点切向为 +X，故 u=+Y、v=+Z，矩形 `min[-20,0]/max[0,1800]` 才是"向船内 20 mm、竖直 1800"的墙；连续折线可当单条 trajectory 扫出 U 形圆杆 → 通用 → 证据 job `e6f104df…`/`afa5d2cc…` → **已并入 sweep.md**
- **加料 extrude 整体落在已有实体内部时是静默空操作**：0.77.0 回执 `material_effect="unchanged"`、`succeeded`+`committed`、`material_delta_mm3=0`，不告警 → 0.78.0（BUG-289）起自动挂载 `warnings: [{code:"zero_material_delta",...}]` 并汇总 `zero_material_delta_count`/`zero_material_delta_labels` → 0.77.0 job `276535b5…`（`dc_conn_x`）→ **已并入 SKILL.md**
- **竖直 X/Y 截面多截面放样（`YZ` / `XZ` 平行平面族）**：0.77.0–0.78.0 的 `creo_new_loft_part` 仅收 `XY` 水平截面（球鼻艏 7 个 X 截面被迫近似或旋转装配）→ **FEAT-168 起原生支持 `XY`/`YZ`/`XZ` 同族平行截面严格递增放样**；同时 **BUG-291 起自交截面（`SKETCH_SELF_INTERSECTION`）在准入前直接拒绝并提示拆单舷** → Creo 10 实测 `YZ` 2/3/8 截面（含真实球鼻艏 `c12339e1…`）与 `XZ` 2 截面全部通过 → **已并入 sweep.md / SKILL.md**
- **宽幅 JPEG `fit="tight"` 灰边过大与 `effective_zoom` 自查**：0.78.0 `ProRasterFileWrite` 在 `1600×520` 上按窗口 1.185:1 居中留灰边致 85.6 m 舰体仅占 ~34% 宽 → **BUG-292 起宽/竖屏自动原生宽高比过采样 + WIC 居中裁切（`aspect_crop_applied=true`），并在 `preview` 顶层直接返回 `effective_zoom`** → Creo 10 `frigate_asm` 1600×520 实测通过（job `a4f251cb…`）→ **已并入 SKILL.md**




## 2026-12-15 · 指甲刀 TXT v2.8 全件 0.79.0 复建（P01–P05 + 总装全通）

- **round dry_run 在 compact 被折成 `precheck:{}` 与 32 KiB 截断核心字段（BUG-293 已修复）**：0.79.0 `compact` 误用 `compact_loft_precheck` 清空圆角预检并丢弃 `edge_filter_matches`/`section_area_agreement` → **BUG-293 起 `compact_precheck` 区分圆角/放样，compact 及 32 KiB 裁剪均直接保留 `non_tangent_edge_count`/`tangent_edge_count`/`estimated_material_delta_mm3`/`half_thickness_warning`、`edge_filter_matches[].matched_count`、`section_area_agreement` 与 `material_removed_mm3`** → 0.79.0 P02 job `8a7bfef0…`/`9a500f7e…` → **已并入 round.md / job_results.md**
- **`creo_inspect_model(surface_filter={"type":"plane","normal":[0,1,0]})` 返回反向平行面（FEAT-169 已修复）**：0.79.0 对 `normal` 取 `abs(dot)` 同时命中 `+Y`/`-Y` → **FEAT-169 起 `surface_filter.normal` 默认有向匹配（`normal_directed=true`），传 `normal_directed=false` 才同时匹配 `±normal`** → 0.79.0 model `cae55b98…` rev1 → **已并入 round.md**
- **薄板 R=半板厚圆角分两 job 各 9 条 edge_filter(on_face) 仍一次成功**：`size:0.5`、`exclude_tangent_edges:true`、`expected_count:9 exact`；上侧 −6.4084、下侧 −6.0344 mm³，与 0.70/0.72/0.73 逐位一致；上侧后表面表 20→29，底面 id 81 本次未变但必须每次 inspect 取 → 0.79.0，jobs `ab3274a1…`/`b2bad2d0…` → **已并入 round.md**
- **P02 浅坑 + `mirror_plane:"XZ"` 在 0.79 仍展开为 4 op（双草图+双切除）**：双面各 −38.8515 mm³；钩部通槽 symmetric 40 实际 −58.6091；钩背斜口按 TXT 斜面 `{origin:[0,27.559,-34.061],normal:[0,0.629004,-0.777402],u:[-1,0,0],v:[0,0.777402,0.629004]}` 放在圆角之后仍切 −2.0843 mm³（与 TXT ≈2.08 一致，旧版“只剩 1.61”在 0.79 未复现）；P02 最终 V=631.042（+0.259%）、CG 差 0.065 mm → 0.79.0，job `9a500f7e…` → **已并入 cut.md**
- **TXT v2.8 仍有 4 处弧 `dir` 与劣弧相反 + S3 段序反向**：P02.S2 两条左侧弧 R46.009/R40、P02.S3 两条 R1.126；按“半径匹配后自动取劣弧（±180° 才信 dir）”、并按点序重排 S3 后全部闭合；三点弧 max_gap=0 → 0.79.0，job `9cfdcfa9…` → 规则仍有效
- **样条误差与 `b_spline.through_points` 用法（FEAT-169 / BUG-293 已修复）**：`spline` 直接提交 P04 内核面积 −3.18%；旧测 `b_spline.through_points` 报错是因为显式写了 `degree:3`（3 点段）或误传 `dimensioning="autodim"` → **FEAT-169 起 `b_spline.through_points` 新增可选 `start_tangent`/`end_tangent`（3 点+双切矢可做三次插值），省略 `degree` 自动降阶，保持 `dimensioning="auto"`/`"coordinates"` 刚体求解零漂移；`SKETCH_AREA_MISMATCH` 文案已同步修正** → 0.79.0 jobs `03cdc5b2…`/`7d400d89…` → **已并入 sketch.md**
- **P05 按 TXT 字面步骤结果**：V=60.163（−1.81%）、A=250.709、Y±2.4737、10 面 vs TXT 61.271 / Y±2.5 / 8 面；解析核对支持 60.08，TXT 三组数值互斥（R1.2 吃尽凸缘后 Ø6.1 切掉顶面），满板厚退化圆角不以拓扑面数/退化细条面作判据 → 0.79.0，job `bd6a71c5…` → **已并入 round.md**
- **总装 5 件全 `fixed` + 13 元组转置为行向量**：先 Gram-Schmidt（残差 9.4e-7→2e-16），`rotation_matrix` 行 = TXT 列（局部轴像），平移 m×1000；TXT 零件质心预演 CG 残差 0.00015 mm，实测组装 V=3401.7245（件和 11 位闭合）、包络 18.7076×55.3125×74.9114 → 0.79.0，job `d91c1101…` → 与 0.72/0.73 一致
- **schema 小坑（FEAT-169 已修复）**：**FEAT-169 起 `circle` 实体同时接受 `radius` 与 `diameter` 别名**，缺字段时明确列出 `name, center, radius (or diameter)`；`round.md` 示例已统一为 `size` → 0.79.0 → **已并入 sketch.md / round.md**

## 2026-12-15 · 指甲刀 v2.8 · 0.80.0 五件 + 总装复建（两处静默错误与 BUG-294/FEAT-170 修复）
- **解析平面 `origin` 分量写错导致复用主平面（BUG-294 已补回执与告警）**：`{origin:[0,0,1.9],normal:[0,1,0],u_axis:[1,0,0]}` 中法向是 Y 轴，把 1.9 写进 Z 分量导致 `dot(origin, normal)=0`（法向偏距为 0，仅面内平移 Z=1.9），支撑面复用 XZ 主平面（`surface_id=4`），凸台落在 Y ±0.6（应为 `origin:[0,1.9,0]` 或 `plane="XZ", offset=1.9`）。**BUG-294 起**回执新增 `plane_reused`、`reused_principal_plane`、`origin_normal_offset_mm` 与 `plane_reuse_warning`（透出至顶层 `warnings`）。证据 job `a98bae1d…` vs `66e0d2a0…` → **已并入 planes.md**
- **180° 半圆弧用劣弧规则会静默取反（BUG-294 已补 `ARC_SEMICIRCLE_DIRECTION_AMBIGUOUS` 告警）**：P02 槽底半圆（R2.5，dir=+1）在 (u,v)→(u,0,−v) 镜像映射下取反后构成合法闭合凹形（非自交），`closed_contour_count=1`、`max_endpoint_gap_mm=0`、`section_area_agreement` 全绿，切除量 38.97（应 58.61）。修法：在**规格书坐标系内**按 dir 定中点、再把中点随端点一起映射（镜像映射手性会翻）。证据 job `8a83b458…` → `b2c91243…` → **已并入 sketch.md / job_results.md**
- **规格书斜面法线与其 v 轴不正交会被准入直接拒收**（`plane.normal must be perpendicular to both u_axis and v_axis`），按 u×v 反解修正符号即可；本次 P03/P04 的 Ø6.054 孔轴实测 (0,0.99862,−0.05248) 过 (0,1.476,−5.464)，与 D018 精确吻合 → 0.80.0。
- **`creo_inspect_model` 圆柱面 `origin` 是面参考点不是轴心（FEAT-170 已补 `axis_origin_kind` / `axis_midpoint_mm` / `axis_start_mm` / `axis_end_mm` / `axis_span_mm`）**：旧版需 `origin + t·axis` 反解，FEAT-170 起直接读 `axis_midpoint_mm` / `axis_span_mm` → **已并入 job_results.md**
- **P05 体积 −1.81% 是规格书自洽性问题，不是建模偏差**：按动作 1–5 解析核对 192.423+2×14.137−2×7.246−146.041=60.163，与内核逐位一致；Y=±2.4737 是 R1.2 圆角把顶面吃光后 Ø6.1 削出的刀口边，非误差 → 0.80.0。
- **P03 体积 +3.43% 来自 P03.S1 seg 8（2 点样条）缺形状信息**：按 SEG 行算截面 94.919（内核 94.917 吻合 0.0025%），而正文端面实测 88/92；同花瓣轮廓的 P04 只 −0.12% → 0.80.0。

## 2026-12-15 · 简易护卫舰 · 0.80.0 实战与 BUG-295/FEAT-171 修复
- **倾斜解析平面直线多边形 58 mm 漂移（BUG-295 已修复）**：护卫舰艏部围板 `sk_bwcurv_p7`（X=80.3 m 处 4.47 m × 3.68 m 倾斜四边形）在 0.80.0 上跳过 `ProSectionSolveRigid`，`ProSectionSolve` 报“发现多余尺寸”后退回 `ProSectionAutodim` 产生 58.27 mm 漂移；切 `autodim` 报 `AutodimensionSketch code -1`（jobs `7f9fea36…`/`783c6608…`）。**BUG-295 起**所有倾斜解析平面（`!orientation_exact`）默认走 `ProSectionSolveRigid` 零漂移锁定坐标，且 `AutodimensionSketch` 失败附带完整求解器与参考诊断 → **已并入 planes.md**
- **compact 模式 20 工具集仍支持圆角/倒角/抽壳/薄壁拉伸**：它们都在 `creo_execute_plan` 的 `operations[]` 内（`round`/`chamfer`/`shell`/`draft`/`extrude(thin=...)`），无需独立工具 → **已并入 job_results.md**
- **无多向拔模与无回调放样时的近似配方与边界**：① 矩形非均匀收窄方锥塔（3×3 m → 1.6×1.2 m）可用 XZ 梯形拉伸 + 两侧 Y 向三角楔贯穿切除精确拼出；② 无回调放样时，双弧曲面舷墙可拆每侧 8 块倾斜薄板近似、7 截面球鼻艏可用多段椭圆拉伸叠接近似，但须在交付说明中明确标注“折线/台阶近似”，不可宣称与源曲面工程级一致 → 0.80.0，job `d2379613…`

## 2026-12-15 · FEAT-169 复盘（b_spline 面积对账 / fairness）

- 本节原文在 v0.80.0 提交时因编码损坏不可读，已移除。0.80.0 的 b_spline 面积对账与 fairness 修订（FEAT-169）现行做法见 `sketch.md`（`section_area_agreement`、`start_tangent`/`end_tangent`、`circle` 的 `diameter` 别名）与 `docs/work-items/FEAT-169.md`；`BSPLINE_FAIRNESS_WARNING` 改按 `curve_overshoot_mm` 判定的记录见该工作卡。

## 2026-12-15 · 四旋翼无人机 v1.4 · 0.81.0 全机 11 件 / 24 实例复建（BUG-297 / FEAT-173 同步）
- **误以为 `creo_new_loft_part` 生成的零件不能再追加特征而多拆零件总装（BUG-297 已澄清）**：P03 种子放样出 `drone_blade` 后，实测可继续用 `creo_execute_plan` 追加轮毂、通孔、基准轴、重排与 180° 轴阵列，保持为**单件单 body**（11 件 / 24 实例总装而非 32 实例） → 0.81.0，jobs `32255470…`/`72059dca…`/`f4d5810d…` → **已并入 SKILL.md / sweep.md**
- **种子放样特征直接做 `axis_pattern` 因轴排在 leader 之后失败（FEAT-173 已自动前置）**：0.81.0 须 `datum_axis` → `reorder_features(before="p03_wing")` → `axis_pattern`（job `f4d5810d…`）；FEAT-173 起独立 `datum_axis`（及纯基准祖先）不依赖 `leader` 时自动前置重排（`axis_auto_reordered=true`） → 0.81.0 → **已并入 sweep.md / job_results.md**
- **无回调放样替代与 3 截面 `smooth` 中段外鼓**：`creo_new_loft_part` 无端相切/切线因子控制，P03 `Z ±158.750` 精确命中但 `X ±31.364` 外鼓 +8.14 mm；轴对称/正交纺锤与臂端锥改用三点圆弧 `revolve(mode="add")`（正交体直接 `add` 并合，job `73cda729…`），无外部模型精准闭合 8.2B Y 包络 280.521…577.771 → 0.81.0 → **已并入 SKILL.md / sweep.md**
- **`before_save_geometry.bbox_mm` 与最终保存态差 ~0.12 mm（BUG-297 已统一）**：0.81.0 取 `ProSolidBodyOutlineGet`（Z max `158.870` vs `creo_inspect_model` `158.750`）；BUG-297 起优先采用 `solid_face_tessellation` 的 `bounding_box_mm` → 0.81.0 → **已并入 job_results.md**
- **十字 R177.8 与盘缘 R12.7 避坑复验**：十字交线先 `creo_inspect_model(section="edges")` 锁 `type=12` 交线 id 一次 `round` 成功（job `8951aa3c…`）；盘缘 R12.7 排在臂端锥并合之前用 `geometry_selector(full_circle=true)` 一次成功（job `865df201…`），避开锥段打断圆边 → 0.81.0 → 通用

## 2026-12-16 · 机械爪 gripper v1.8 · 0.81.0 16 件 / 44 实例复建（BUG-298 / FEAT-174 修复）
- **0.81.0 `helical_sweep` 截面框架 `u_axis` 反号且多圈扭转致“内部假螺纹”**：`PRO_FRAME_DEFAULT_START_X` 在 `-Z` 切向螺旋上实际给出 `u_axis≈[-1,0,0]`（与文档 `+X` 相反），且 `PRO_FRAME_MIN` 每圈累计扭转 ~4.9°（60 圈 294°），首版 P01 体积 −0.053% 却只在圆柱内部挖出空腔（外圆柱 3632.7 mm² 未切开，job `b593c35d…`）→ **0.82.0+（BUG-298 / FEAT-174）起** `helical_sweep` 默认 `frame_mode="constant_axis"`（原生 `PRO_FRAME_PIVOT_DIR` + `PRO_FRAME_CONSTANT` 零扭转 + `profile_frame` 自动对齐 `u=+radial_outward, v=+axis`），并启用 `auto_chunk=true` 自动连续分块、compact 强制保留 `sweep_geometry`/`helical_sweep`；验收螺纹必须同时查外圆柱残面积与 `native_outline_mm`，不能只看体积 → **已并入 sweep.md**
- **外螺纹 `sweep(mode="cut")` 截面外缘与圆柱相切致再生失败**：外缘仅超出 Ø6 杆 1.3 µm（r=3.0013）报 `unregenerated`（job `a014edfa…`）；沿 30° 牙侧斜率外延到 r=3.05（槽口宽不变）一次通过（job `c7ccf21e…`）→ **已并入 sweep.md**
- **多闭环内嵌孔草图 / `round` 模式 / 54 齿 `linear_pattern` 正面验证**：基体草图直接内嵌孔圈与 24 段双闭环型腔（部分超板外）一次通过（P05 cg 精准命中）；`round(reference_mode="sequential", on_reference_failure="skip_failed")` 对 4–8 条对称棱一次成功但生成 N 个独立圆角特征（关注特征数时改 `single_feature`）；`linear_pattern` 以 `extrude(mode="cut")` 为 leader 的 54 齿锯齿阵列一次成功；`geometry_selector` 的 `point_mm` / `endpoints_mm` / `center_mm+radius_mm+axis+full_circle` 全部命中 → 0.81.0 → 通用

## 2026-12-17 · 机械爪 gripper v1.8 · 0.86.0 16 件 / 44 实例复建（BUG-306 / BUG-307 / FEAT-179 / FEAT-180 反馈）
- **`semantic_ref` 边 `bbox_mm` 只框中点报 `semantic_ref (edge) is UNRESOLVED`**（P10 边 `[0,3]` 只传 `[0.9,2.1]`，job `4931b85e…`）→ `bbox_mode="contains"` 须包住**整条边两端点**，从 `section="edges"` 抄边范围放大再传 → 0.86.0 → **已并入 round.md**
- **倒角 `d1_d2` 共面分离面报 `2 candidate surface(s) match`**（P11 C 型槽前立面被空腔隔成两块共面，job `26b2a89b…`）→ **0.87.0（FEAT-180）起** `{kind:"plane",normal,offset}` 按待倒角边相邻面自动消歧，一个 op 处理上下两棱；旧版本拆两个 `chamfer` op 用 `semantic_ref`+`bbox_mm` 分别锚定 → **已并入 round.md**
- **倒角 `d1_d2` 落面方向不明只能靠质心反推** → D1 落未被 `reference_surface` 命名的相邻面、D2 落 `reference_surface`（Creo 10 块探针）；查 `creo_capabilities(keyword="chamfer")` 的 `chamfer_d1_d2_direction` 高亮 → 0.71.0 起语义 → **已并入 round.md**
- **`response_detail="compact"` 回执 >30 KB 被宿主落盘**（P15 2-op 小零件 1,044 行，job `28d0adec…`）→ 常规批量首提 `response_detail="summary"`；**0.87.0（BUG-307）起** compact/poll 不再重复携带两份相同摘要，`inspection_summary` 质心补 `center_of_gravity_mm` 别名、`surfaces[]` 补 `radius_mm` 别名 → **已并入 job_results.md**
- **只读 `check_interference` 打断 `creo_inspect_model` 翻页游标**（`Snapshot or query changed`，ASM job `cddabb2a…`）→ **0.87.0（BUG-306）起** 只读查询不再使 `next_cursor` 失效（真改模仍失效；`creo_list_models` 被重排时仍按设计拒绝续页）→ **已并入 job_results.md**
- **干涉回执只有 Creo 内部拷贝名**（`C_CDDABB2A10624613_1`，6 对干涉要手动翻 `component_bounds` 反查）→ **0.87.0（FEAT-179）起** `part_1`/`part_2` 直出 `label`/`source_model_id`/`label_state` → **已并入 job_results.md**

## 2026-12-19 · 四旋翼无人机 v1.4 · 0.90.0 全机复建（BUG-313 / BUG-314 / FEAT-187 / FEAT-188）
- **远端偏置面深盲切 `CUT_MATERIAL_REMOVED_MM3=0.0`**（P01 `YZ offset=-254, depth=236.22` 失败，改 `offset=0, start_offset/depth=35` 一次成功）→ 简单方块上 `YZ/XY` 负偏置方向本身正常，复杂曲面/圆角交叉体优先从中心面配合 `start_offset` 切；失败回执 `cut_geometry_context` 已补齐 `feature_extent_mm` 与 `extrude_tree_readback`（`BUG-313`） → **已并入 cut.md**
- **`round(dry_run=true)` 超过 10 边静默截断、凹圆角估算 `-ΔV` 符号反、同面圆弧误报 `half_thickness_warning`、`sequential` 少去重边** → `BUG-314` 已改为全边计算 `precheck`（前 10 条回显 + `edge_diagnostics_total`）、按 `edge_convexity` 正确区分凹 `+ΔV`/凸 `-ΔV`、区分同面圆弧 `same_face_tangent_warning` 与对向薄壁、`per_edge` 追加 `status:"deduplicated"`、`round_failure_summary` 直出 `failure_class`/`max_feasible_size_mm` → **已并入 round.md**
- **十字纺锤大圆角与相邻小圆角避让**：P01 应先完成十字交线大凹圆角 `R177.8` 再叠方台/开槽；相邻已存在 `R2.54` 倒圆的棱边直接上 `R3.81` 易干涉失败，应先确认相邻面是否已有 `fillet`/`torus`（`BUG-314` 失败引导已自动提醒） → 0.90.0+ → 通用
- **60+ 边分页载荷过大与 Creo 10 预览显示坐标系三角架** → `FEAT-187` 新增 `creo_inspect_model(detail="full", section=..., fields=[...])` 字段投影，并在 `native/preview.h` 补齐 `DISPLAY_COORD_SYS` 等真实 Creo 10 配置选项 → **已并入 round.md / visual_check.md**
- **Y-up 零件/装配预设视角错位** → 传自定义 `jpeg_options.view_matrix` 获取严格 Y-up 俯/前/右视 → **已并入 visual_check.md**

## 2026-12-19 · H-845 斯图尔特平台 v1.2 · 0.90.0 全机复建（BUG-315 / BUG-316 / FEAT-189）
- **内凹台阶大倒角静默失真与预检符号反（P06 `n5` `d=21` on `18.5mm` 台阶，job `498d2042…`）** → `BUG-315` 已修复 `chamfer` 凹边 `+ΔV` 预检符号、新增 `concave_chamfer_exceeds_step_width` 警告；遇此提示改用 `revolve(mode="add")` 精确造锥台 → **已并入 round.md**
- **耳座内缘倒角失败且无指引（P09 `n14`/`n15`）** → `BUG-315` 为 `chamfer` 失败补齐 `propagate='chain'` 与 `revolve/extrude(mode='cut')` 引导 → **已并入 round.md**
- **跨多面 25° 倒角无法批处理（P07 `n23`/`n26` 60 条六角竖边）** → `FEAT-189` 新增 `distance_angle` 逐边 `angle_reference`（`sequential`）与 `angle_reference="auto_planar_neighbor"` → **已并入 round.md / features.md**
- **`on_reference_failure="skip_failed"` 不跳过零匹配 `edge_filter`（P07 job `130ecca9…`）** → `BUG-315` 现直接跳过零匹配项并返回 `degraded=true` → **已并入 round.md**
- **`revolve.direction` 在 `normal=[0,-1,0]` 解析平面与右手定则直觉相反（P09 job `62c67457…`）** → `positive` 沿草图平面 `+normal` 扫掠，非旋转轴右手定则 → **已并入 planes.md / features.md**
- **`visual_check.md` 旧 Y-up `view_matrix` 示例俯/右视转置** → 0.91.0 已更正为按列排布的右/上/朝镜头矩阵（俯视 `[[1,0,0],[0,0,1],[0,-1,0]]`，右视 `[[0,0,1],[0,1,0],[-1,0,0]]`）→ **已并入 visual_check.md**

## 2026-12-21 · 火星车结构原型 v1.5 · 0.96.0 17 零件 / 4 装配复建（BUG-330 / FEAT-208 / FEAT-209）
- **`helical_sweep(frame_mode="constant_normal_follow_axis")` 未传 `profile_frame` 时默认用世界 XY 而非 `local_u/v`（P17 `rv_tyre` 外径鼓大 +0.764 mm，job `d1b428f5…`），且传显式 `profile_frame` 在 `c1` 共面接缝报 `unregenerated`（job `d1afcbe8…`）** → `BUG-330` 起多段实体/切除模式内部接缝自动加 `<=0.02 mm` 微重叠消除共面退化（首尾端面零超界），并在回执直出 `profile_frame_base_u_axis`/`profile_frame_base_v_axis`/`profile_frame_source`/`segment_overlap_mm` → **已并入 sweep.md**
- **浅弧回转用 `axis:{kind:"sketch_points"}` 触发 `REVOLVE_SKETCH_POINTS_DISTORTED`（P14 `rv_cup` R102.3 弧漂移 0.035 mm，job `b447b43c…`）** → 新建回转草图优先直接写入 `{"type":"centerline",...}` 并省略 `revolve.axis`（job `9058646e…` 一次通过，误差 -0.0004%）→ **已并入 sketch.md**
- **`P_root = A·P_local + T` 行主序 9 元旋转矩阵对应 `rotation_convention="column"`** → 配合 `transform_13_length_unit="mm"` + `rotation_input="orthonormalize"`，A01–A04（含 37 组件 / 5 嵌套子装配总装）质心闭合误差 `< 0.009 mm` → **已并入 assembly.md**
