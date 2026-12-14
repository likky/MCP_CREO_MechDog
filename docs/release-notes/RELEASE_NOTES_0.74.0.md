# MCP_CREO_MechDog 0.74.0 发布说明

发布日期：2026-12-14（MINOR，公开工具 130 / 默认 compact 16，内置种子 12 枚）。上一版本：0.73.0（`v0.73.0`，提交 `0b7177f76adbeea152087beea311a26a946cdc37`）。
交付条目：[FEAT-162](../work-items/FEAT-162.md)、[BUG-284](../work-items/BUG-284.md)

## 主要更新

### 1. 放样可用性单一判定与无回调替代路线（P0-1、P0-2）
- **`usable_now` 单一布尔判定**：`creo_capabilities` 所有能力家族与 `direct_blend_callback` 统一新增 `usable_now: bool`（综合 `enabled` 与 `runtime_ready`/回调状态），无需再自行拼接多个字段判断 `loft`/`surface_loft` 当前是否可调用。
- **`BLEND_CALLBACK_SETUP_REQUIRED` 同零件替代指引**：回调未就绪被拒时，除新建零件 `creo_new_loft_part` 外，直接给出同零件无回调替代路线（拔模拉伸、`revolve(new_body=true)` ∩ `extrude(new_body=true)` 配合 body `label` 布尔交集、分段拉伸/旋转）。
- **`boolean_bodies` body `label` 引用文档补全与实机闭环**：在 `references.py`、`creo_boolean_bodies`、`families_surface.py` 与 `boundary_highlights` 中完整补充 `{kind: "body", label: "<creating_feature_label>"}` 写法与同计划 `new_body=true` 交集配方。

### 2. 拉伸切割/增料方向诊断与 `into_material` 增强（P1-1、P1-2）
- **零去料切割双侧材料探测**：原生零去料分支（`native/cut_diagnostics.h`）实测草图法线正/负两侧材料区间写入 `cut_geometry_context.material_interval_mm`，在错误文案、`summary` 与 `suggestions` 中直接区分“方向反了（并点名反方向与 `into_material=true`）”与“切在空气里”。
- **`ExtrudeOp.into_material=true` 支持 `mode="add"`**：向已有实体方向长料，回执发布 `extrude_direction`（`mode="surface"` 仍拒绝）。
- **背向悬空增料非阻断告警**：常规 `mode="add"` 若现有实体严格位于草图平面反侧且存在 `> 1e-3 mm` 间隙，返回 `direction_may_be_flipped=true` 与 `material_side_warning`（贴面凸台不误报）。

### 3. 坐标草图提示修复、斜基准面容差与查询/预览体验（P1-3、P2-1、P2-2、P2-3）
- **修复 `input_precision` 漏打 `hint`**：坐标草图偏差拒收新增 `suggested_geometry_tolerance_mm`（按实测偏差 ×2 取整）并填入 `failed_operation.hint`；非主轴倾斜基准面省略 `geometry_tolerance_mm` 时自动采用 `0.01 mm` 下限（`tolerance_source="inclined_plane_default"`）。
- **单 op 子树直出**：`creo_get_job(detail="full", section="operations_result[i]")` 在整条记录 ≤ 32 KiB 预算时一次性原样返回（`subtree_inline=true`、`total=1`），仅超限时回退叶子分页。
- **JPEG 预览 `fit="bbox"` 与 `target_mm` 聚焦**：新增 `fit="bbox"`（1.8× 紧致缩放）与 `target_mm: [x, y, z]` 视口平移聚焦，并补齐 `creo_export_model` 工具参数说明。
- **能力边界集中同步**：在 `creo_capabilities` 新增 `boundary_highlights` 并更新 `through_points` Creo 10.0.0.0 实机状态、`draft_angle + symmetric` 双特征展开、`linear_pattern` 支持 `cut` 及 `feature_state delete` 自动包含 `no_name` 基准面说明。

## 验证摘要

- **离线门禁**：`tools/dev_check.py --work-item FEAT-162` 全量通过（代码风格 0 告警、离线 MCP 验收全绿、全部单元测试 5450/5450 通过）。
- **Creo 10.0.0.0（release 42）实机验证**（5/5 全通过，修改作业全部 `saved_file_reloaded_and_verified=true`）：
  - `boolean_bodies(method="intersect")` 仅用 body `label`（job `6b5e909b…`）：旋转体 ∩ 棱柱，Z 精确 `[-10, 10]`、体积 `30611.567 mm³`、`bodies=1`。
  - `operations_result[1]` 单 op 直出：`complete=true`、`subtree_inline=true`、`total=1`。
  - JPEG `fit="bbox"` + `zoom=2.0` + `target_mm=[20, 0, 0]`（job `9566db17…`）：8227 字节、`pan_zoom_code=0`。
  - 零去料切割双侧区间诊断（job `099cc9fd…`，`rollback_succeeded=true`，`material_interval_mm=[-10, 0]`）+ `into_material=true` 重提成功（job `8cc3b5aa…`，体积 `7500.0 mm³`）。
  - `mode="add", into_material=true` 向内增料 + 悬空背向增料告警（job `83b76d42…`）及三点斜基准面 `inclined_plane_default` / `0.01 mm`（job `8ea225cb…`）。
