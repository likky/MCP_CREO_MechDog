# 选择器、基准面与坐标系参考

> 所属总览：[REFERENCE_SYNTAX.md](../REFERENCE_SYNTAX.md)

## 显式平面几何 ID（BUG-084 / T03）

`datum_plane.id` 使用当前模型 `creo_inspect_model(section="datum_planes")` 返回的**基准平面几何 ID**；`plane.id` 使用当前模型中经验证为平面的几何 ID；`surface.id` 沿用面几何 ID，草图支撑面仍须确实平面。特征标签使用 `datum_feature`。特征 ID 与几何 ID 不互换，同一个数字也不能靠类型猜测重解释。

```json
{"kind":"datum_plane","id":163}
{"kind":"plane","id":163}
{"kind":"surface","id":163}
{"kind":"datum_feature","label":"right_plane"}
```

前三个 ID 只是格式示例，调用前须从**目标模型本次巡检**选取。显式 `plane`/`datum_plane` ID 与同一引用对象的 `axis`、`normal`、`offset` 互斥，连默认 `axis:"z"` 或 `offset:0` 同现也拒绝；不带 ID 时保留几何筛选模式。`creo_create_sketch.plane` 的字典把上述一个裸引用放在 `reference` 内，可另给 `origin`、`u_axis` 帧字段。支撑面缺失、非平面或不唯一时明确失败，不能回退默认 XY。结果 `operations[]` 的 `surface_id`、`origin`、`normal`、`u_axis`、`v_axis` 来自原生解析；`u_axis` 必须非零且在真实支撑面内有非零投影。无新 Toolkit 连接的离线验证不能替代这些几何数值的实机核验。

## 平面 axis/normal 筛选器（匹配已有面，P05）

不带 ID 的平面引用是**已有面筛选器**，合法形状例如：

```json
{"kind": "plane", "axis": "z"}
{"kind": "plane", "normal": [0, 0, 1], "offset": 10}
```

语义是在**当前模型中**按法向（`axis` 是 `x/y/z` 的简写，`normal` 是任意非零 3D 向量）和偏置匹配一张已有的平面支撑面；候选不唯一或不存在时明确失败。它**不是**"按法向创建新基准面"的输入，服务也没有按法向建面的入口；需要新基准面时用 `creo_datum_plane`（其 `reference` 内部的筛选 offset 与操作自身的 offset 是分开的两个值）。缺 `kind` 的引用、未知标签在入口即拒绝，不透出 JSON 缺键异常。字典 offset 旧摘要（0.9.0 反馈 F4 S6）指的就是该筛选器的 `offset` 字段：它是匹配条件，不是新建偏移距离。

**两种平面形式的取舍（BUG-116，0.19.3 反馈）**：`{kind:"plane",normal,offset}` 按几何位置在**面集合**里找面，`{kind:"datum_plane",axis,offset}` 只在**基准面集合**里找。真实模型同一高度常有多张平行基准面（草图支撑面会被自动创建为 `no_name` 基准面），此时 `datum_plane` 形式会被拒绝。拔模 `neutral_plane` 等"取某个高度的平面"场景优先用几何形式，或直接用巡检返回的 `plane`/`surface` ID；被拒绝时回执会给出匹配到的候选数、候选 ID 列表，并用 `failed_reference field=...` 指名是哪个参数解析失败。

## 基准面角度的正负与位置

`creo_datum_plane` 和计划中的 `datum_plane` 使用带符号的度数。`angle` 的正向按 `axis` 所引用的**实际有向轴**应用右手定则。沿轴从正端朝负端看，正角为逆时针。用 `creo_inspect_model(detail="full", section="datum_axes")` 读取轴的 `direction` 和 `origin`。用 `creo_inspect_model(detail="full", section="datum_planes")` 复核已保存平面的 `normal` 和 `origin`，并按 `feature_geometry` 将特征 ID 对应到平面几何 ID。

Creo 10.0.0.0 实测，默认 `flip=false`，`RIGHT` 面起始法向为 `(1, 0, 0)`。绕过模型原点的 Z 轴旋转后，两种有向轴下生成的纯旋转面均通过该轴，`origin` 在测量精度内为 `(0, 0, 0)`。保存重载后的法向如下。

| 实测轴方向 | `angle=+54` 的法向 | `angle=-54` 的法向 |
| --- | --- | --- |
| `+Z` | `(0.587785, 0.809017, 0)` | `(0.587785, −0.809017, 0)` |
| `−Z` | `(0.587785, −0.809017, 0)` | `(0.587785, 0.809017, 0)` |

需要通过 `(−5.090109, −7.005933, 0)` 的平面时，先绕 `+Z` 转 `+54°`，再用第二个 `datum_plane` 沿旋转后的法向偏移 `−8.65981 mm`。把第一步角度换为 `−54°` 并使用相同偏移，得到镜像点 `(−5.090109, +7.005933, 0)`。

外部报告曾用 `−54°` 得到正 Y 法向（原报告也记录该轴实测方向为 `−Z`），另有报告用 `+54°` 得到相同法向；本机在 Creo 10 已用 `−Z` 和 `+Z` 分别复现两种结果。轴方向足以解释这组差异，同一有向轴下两个 MCP 历史版本是否存在行为差异尚未对跑。 BUG-094 实机与历史记录

## 任意平面 coordinates 标注（FEAT-010 / T04）

`dimensioning="auto"`（默认）在没有用户尺寸或约束且图元支持坐标标注时选择 `coordinates`，包括单圆和其他小轮廓。创建与替换都在求解后、完成特征后核对绝对偏差，整体平移计入偏差。默认上限为 `1e-5 mm`，显式 `geometry_tolerance_mm` 可设定上限。超差或无法完成测量会拒绝提交。样条插值 `spline`、椭圆及带用户尺寸或约束的创建请求继续走 `autodim`。

`dimensioning="coordinates"` 与 auto 路由的坐标标注不再限于主平面字符串：字典平面（任意有效支撑面）同样创建完整坐标尺寸，编辑路径（`creo_update_sketch_geometry`）不再因非主平面法向拒绝或强制退回 autodim。坐标尺寸在**原生 section 局部坐标**中创建并回读核验；草图 U 轴与 section 轴成任意角度时，输入 u/v 分量按主导 section 轴命名（日志 `COORDINATE_AXES`），不再报 "requires principal section axes"。

- 创建、就地编辑与同几何快捷路径共用同一坐标变换（T03 实际帧 `origin/u_axis/v_axis`）与 1e-5 mm 回读门槛；不放宽阈值、不改输入坐标、不静默降级，核验失败如实报错并回滚。
- 中心线按**直线身份核验**：比较方向与两端点到目标无限线的偏移（日志 `COORDINATE_CENTERLINE_IDENTITY`），不依赖可能被求解器滑动的端点。轴平行中心线仍用基准投影线偏移尺寸固定；斜中心线不生成已知不稳定的端点尺寸（日志 `COORDINATE_CENTERLINE_SKEW`），仅靠核验兜底。
- **共享顶点与轴对齐共坐标跳过（BUG-174 / P4）**：`dimensioning="coordinates"` 对已标注过的共享折线顶点（`COORDINATE_SHARED_VERTEX_SKIPPED`）以及轴对齐线段上与起点同轴的终点分量（`COORDINATE_AXIS_LINE_SHARED`）不重复落尺寸，以避免与内核推断的重合/水平/竖直约束冲突导致过约束。因此 4 条直线组成的轴对齐矩形只会生成 5 个独立坐标尺寸（加 2 个原点固定尺寸），**不能用原始尺寸个数判断轮廓是否完全约束**；坐标保真度一律由求解并再生后的 `geometry_deviation`（逐点最大偏差与去平移残差 ≤ 1e-5 mm）判定。
- **三点斜基准面自动垂直锚定参考（BUG-173 / P2）**：在 `datum_plane {kind:"through_points"}` 等斜基准面上创建草图时，`ProSectionEntityFromProjection` 对不垂直于草图平面的基准面返回 `-2`（`PRO_TK_BAD_INPUTS`）。当支撑面法向恰好与某一个已有基准面垂直（`orientation_exact=true`）但模型中缺少第二个同时垂直于支撑面与 orientation 面的基准面时，执行器会在创建草图前自动补建一个过轮廓形心、法向为 `cross(support_normal, orient_normal)` 的辅助基准面（日志 `SKETCH_ANCHOR_HELPER=1`），并在同支撑面的后续草图中自动复用；无需调用方手工预建锚定面。草图回执的 `section_references` 记录 `anchor_count`、`reference_incomplete`、`helper_anchor_created` 与 `origin_pin_available`；若 `ProSectionSolve` 仍失败，报错直接给出 `ProSectionSolve` 返回码、救援 `ProSectionAutodim` 返回码及 `section_references` 摘要。
- **盲切去料比例诊断（BUG-174 / P3）**：`extrude mode="cut"` 且 `depth_type="blind"` 成功去料时，回执附加只读的 `cut_volume_check`（`profile_area_mm2`、`effective_depth_mm`、`expected_prism_volume_mm3`、`actual_removed_mm3`、`removal_ratio`、`low_removal_warning`）。当实际去料低于解析棱柱体积 `area × depth` 的 5%（`low_removal_warning=true`）时提示核对切除 `direction` 或草图轮廓是否大部落在实体外；合法的部分交集切除仍正常提交，不因该告警回滚。
- 图元集合与互斥边界不变：line/centerline/rectangle/polyline/circle/arc/b_spline；显式 dimensions/constraints 与 coordinates 仍互斥；ellipse/spline 仍走 autodim，本项不扩展。

## 坐标容差与旋转范围（BUG-108 / BUG-111，R13）

**`geometry_tolerance_mm` 的含义**：它是**验收放行阈值**（判定求解结果是否可接受），不是求解精度设置，也不会让内核"解得更好"。显式传值时按该值判定；缺省时 `coordinates` 按**输入小数位**推导（FEAT-133）：取输入长度里最少的小数位 d（夹在 3–6 位），容差为 `max(1e-5, 0.5×10^-d)`，即三位小数 → 5e-4 mm，五位及以上仍回落到 1e-5 mm 下限，回执 `tolerance_source="input_precision"`。autodim 缺省按 1e-3 mm 只告警不拒绝。

**显式 `dimensioning="coordinates"` 的形状与平移判据**：坐标求解可能整体移动截面（外部实测 1.6e-5 ~ 4e-3 mm）。显式选择该模式时，按既有的形状残差与平移上限分别验收：

```json
{"geometry_deviation": {"max_deviation_mm": 0.000016, "shape_deviation_mm": 0.0,
                        "residual_mm": 0.0, "rigid": true,
                        "translation_mm": {"u": 0.000016, "v": 0.0},
                        "accepted_rigid": true},
 "sketch_shifted": {"detected": true, "rigid": true, "accepted_rigid": true,
                    "translation_mm": {"u": 0.000016, "v": 0.0}, "residual_mm": 0.0}}
```

- 可证刚体平移且平移量 ≤ **1e-2 mm** → 放行，`accepted_rigid=true`，日志 `GEOMETRY_DEVIATION_RIGID_ACCEPTED`；
- 刚体平移超过 1e-2 mm → 拒绝，错误里同时给平移量与该上限；
- **真实变形（残差超过本次有效容差）仍拒绝**：三位小数输入的缺省容差是 5e-4 mm，而不是 1e-5 mm；显式 `geometry_tolerance_mm` 仍是收紧/放宽验收的唯一手段，回执会同时给出 `effective_tolerance_mm` 与偏差。
- **三套容差的作用顺序（BUG-303 修订）**：精确链并 1e-9 mm → 默认自动焊接（report 模式对 ≤ `AUTO_MICRO_GAP_SNAP_MM`=1e-3 mm 的缝隙自动吸附闭合并出 `snap_endpoint_receipt`，判定与构建同一份几何）→ 闭合轮廓采样 1e-4 mm（只裁决自动焊后仍残留的接合，如无法重写的弧-弧对）→ 求解后几何偏差（本条，缺省按输入精度）。`geometry_tolerance_mm` 不覆盖前三者；不想让任何几何移动时用极小 `max_endpoint_move_mm`（如 1e-12）钉死，接合将按原样裁决（坐标模式的近容差接合仍会建议 `endpoint_policy='weld'`）。

**`rotation` 范围**：`geometry_transform` 与 `set_geometry_transform` 的每个 `rotation` 分量必须落在 **-180..180 度**。超范围在提交前拒绝并给等价值，例如：

```json
{"error": "rotation[2]=225 deg is outside the supported range of -180..180 deg; use the equivalent -135 deg"}
```

两种原生后端统一归一为 `(-180, 180]`，因此 `-135` 与 `225` 指向同一旋转（旧实现把负角 `+360`，两者走了不同路径）。失败回执带 `failed_transform`（`backend`、`rotation_deg`、`rotation_normalized_deg`、`translation_mm`、`keep_original`、`reference_count`、`reference_kinds`）。

**`keep_original` 批量复制（BUG-111，0.11.7 定因口径）**：`keep_original` 复制的是**整个当前体**，副本累积在**同一个 body** 内（特征数 +1/副本，不新增 body）。追加副本能否成功取决于"既有副本集合 × 该角度"，**不是副本数量上限**：本机 Creo 12.4 四个独立模型（C2/C3/C5 与 C6 批 B）同型失败于 `operation_index=4`（`failed_stage=execute_geometry_transform`，消息 `Regeneration produced a failed, suppressed or incomplete feature`，前序 op `effect_status=rolled_back`），而把 −135 放在首位的 C4 五个副本**全部成功**、拆成 4+3 两批的 C6 仍在批 B 首个 op 失败。**"单批 ≤4 个副本、下一批重新引用当前 body"的变通建议已作废**（拆批实测无效）：把副本集放在同一计划里提交即可；需要"固定原件"的副本时应另建模型。失败回执的 `failed_transform` 给出 `backend`、`rotation_deg`/`rotation_normalized_deg`、`keep_original`、`reference_count`，并附有界 `selection` 块（`requested_body_ids`、`selected_surface_count`、`model_counts_at_start`：`features`/`surfaces`/`bodies`/`active_bodies`，取自 op 开始时的巡检，巡检未提供的项记 `null`）；`failed_operation_index` 与 `failed_transform.label` 指明是哪一步失败。Creo 10 报告方在 `ProFeatureWithoptionsCreate` 上拿到裸 `-1`，位置相同，**Creo 10/9 行为仍未验证**。

## 组件身份查询（list_components）

`creo_list_components` 与 `creo_inspect_model` 的 components 节在组件记录上投影业务身份：每条带 `identity`（模型身份 + feature_id，即关联键本身）、`labels`、`label`（恰好一个绑定时为该值，否则 `null`）、`label_state`（`single`/`multi`/`unlabeled`）、`source_model_id`/`source_revision`（多标签或无绑定时为 `null`，不任选一个冒充）、`bindings`（每个绑定一条）。顶层另返回 `deleted_identities`（旧 feature_id 不在当前组件集时单独列出，绝不并入当前记录）与 `identity_key`。

`creo_remove_component(model_id=..., expected_revision=..., label="mount_a")` 接受插入时使用的装配标签。也可传 `component="mount_a"` 或 `component=特征ID`，两种字段任选其一。计划中的 `remove_component` 接受相同写法。

label 永远不是身份：同名 label 可以存在于不同模型，删除重插后 label 不变但 feature_id 换新，因此求交只在同一模型身份内按 feature_id 进行。物理副本名 `c_<job>_<n>` 是原生身份，不做改写。组件身份投影及保存重载、删除重插后不误指已随 0.10.0 实机通过，见 FEAT-023。

## 零匹配边选择器的诊断范围（DEV-098）

`{"kind":"geometry_selector","target":"edge",...}` 零匹配时拒绝，多匹配按默认要求或显式消歧规则处理。失败回执给出 `candidate_count`、`matched_ids`、`tolerance_mm`；**零匹配**时 `geometry_selector_diagnostic.nearest_edges` 另列最多 5 条最近的可匹配边，按误差再按 id 升序：

- 端点/点形式：`id`、`endpoints_mm`（模型坐标换算后的毫米端点）、`error_mm`；端点形式另有 `endpoint_errors_mm`，带 `point_mm` 时另有 `point_error_mm`。
- 圆形式：`id`、`center_mm`、`radius_mm`、`radius_error_mm`、`center_error_mm`、`error_mm`；带 `axis` 过滤时另有 `axis_error_deg`。

零命中时的 `nearest_edges` 只供诊断。模型空间边选择器可传 `on_face:{"kind":"surface","id":N}`，使用本次巡检的面 ID，只保留与该面相邻的边。含 `point_mm` 的模型空间边选择器会按点到有限直线、圆弧或 **样条/曲线边的采样折线** 的距离匹配；仅单点锚时可显式传 `ambiguity:"nearest"`，按同一距离选取容差内的唯一最近边（`point_mm` 不是直边专用；曲线边是否可测取决于巡检是否给出采样折线）。第一与第二近的差不超过 1e-6 mm 则拒绝。成功回执 `geometry_selector_resolution` 给出选中的边及消歧信息，失败回执保留 `matched_ids`。特征重建可替换边或面；重新巡检当前几何，再提交当前面 ID 或边 ID。`sheetmetal_flange` 旧 `edge_geometry` 路径继续使用 `edge_geometry_diagnostic`（字段见上文 DEV-074 增量）。

`circular_edge` 选择器加 `full_circle:true` 时默认仍严格拒绝被打断的整圆（BUG-232）。若圆被相邻特征裁掉一小段（如盘缘 331.93°），显式加 `circle_policy:"largest_arc"`（FEAT-132）会选取包角最大的弧，并在回执给出 `selected_sweep_deg`、`total_sweep_deg`、`total_length_mm`、`partial_circle="interrupted"`；不传策略时保持拒绝，避免把残缺圆误当整圆。

`round`/`chamfer` 的 `references` 支持 `{"edge":{"kind":"edge_filter",...}}` 批量取边（按长度区间/曲线类型过滤，命中多条时每条各成一个 set）；全圆 `surface_type="full_round"` 不接受 `edge_filter`，因为全圆必须精确命名两条边。

`{"kind":"geometry_selector","target":"surface",...}` 零匹配时同样给出 `geometry_selector_diagnostic.nearest_surfaces`（最多 5 条，按误差再按 id 升序，只列可命名的 planar/cylindrical 面）：每条含 `id`、`type`（`plane`/`cylinder`）、`origin_mm`、`normal` 或 `axis`、`error_mm`；带 `axis` 过滤时另有 `axis_error_deg`，带 `radius_mm` 时另有 `radius_mm`/`radius_error_mm`，带 `center_mm` 时另有 `center_axis_distance_mm`，带 `points_mm` 时另有 `points_offset_mm`。`radius_mm`/`center_mm` 只适用于圆柱面，方向正确但类型不符的面仍只出现在 `type_rejected_ids`。该列表同样是诊断，不会自动选中。

装配坐标选择器：`coordinate_space="assembly"` 先按 occurrence 放置把端点/点/圆心/轴换算到组件模型坐标系，回执里的测量值都是**模型坐标**；失败回执额外给 `requested_coordinate_space="assembly"`，重试时应使用换算后的模型坐标或直接给当前巡检的 id。
