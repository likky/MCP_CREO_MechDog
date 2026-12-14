# MCP_CREO_MechDog 0.75.0 发布说明

发布日期：2026-12-14（MINOR，公开工具 130 / 默认 compact 19，内置种子 12 枚）。上一版本：0.74.0（`v0.74.0`，提交 `686641d81e54c202fb69c7f32218c22d0adf7600`）。
交付条目：[FEAT-163](../work-items/FEAT-163.md)、[BUG-285](../work-items/BUG-285.md)

## 主要更新

### 1. 同心圆弧相交误报修复与草图诊断纠偏（B-4、A1、A2）
- **修复同圆心同半径不相交圆弧误判相交**：`profile_diagnostics.py` 改用圆弧角度区间重叠判定 `_cocircular_arc_overlap()`，不再把圆心 `(0,0)` 当交点误杀电机顶面多条同心散热槽。
- **消除 `5.9e-7 mm` 浮点尘埃误导**：`native/section_diagnostics.h` 区分 `>= 1e-5 mm` 真微缝与 `< 1e-5 mm` 浮点尘埃，后者不再引导无效 `snap_endpoints`，直接推荐 `three_points=[start, on_arc, end]`。
- **`weldability.kernel_snap_risk`**：对预检 `1e-4 mm` 内闭合但超过 `1e-5 mm` 内核安全界的微缝显式标出风险。

### 2. `compact` 工具集自救闭环与盲切/圆边/巡检体验增强（P0-1/P0-3、B1、B2、B-3、B-8）
- **`compact` 补齐放样自救三工具（16 → 19 工具）**：白名单新增 `creo_callback_status`、`creo_new_loft_part`、`creo_list_seeds`；Creo 10 `surface_loft(element_tree)` 拒收报错附带无回调实体替代路线。
- **成功盲切回执新增 `cut_interval_mm`**：发布沿草图法线的实切起止偏距与起止坐标（并在 `compact` 透出），叠层零件双侧等体积切除可直接判层。
- **大小写不敏感特征过滤**：`creo_inspect_model(section="features", label=...)` 改为不区分大小写，小写 `ex_notch` 直接命中 Creo 大写特征 `EX_NOTCH`。
- **被打断圆缘 `circle_policy="all_arcs"`**：`geometry_selector(full_circle=true)` 新增 `all_arcs` 策略，在圆角/倒角中自动展开同圆全部弧段。
- **边巡检统一 `endpoints_mm`**：所有直线、圆弧与曲线边记录均补充 `endpoints_mm: [[x0,y0,z0],[x1,y1,z1]]`。

### 3. 断言/等待语义对齐与 `creo-modeling` Skill 同步（B-5、B-7、B3）
- `assertions.volume_tolerance` 明确为绝对 mm³ 并支持 `volume_tolerance_mm3` 别名；`creo_execute_plan` 文档明确 25 s 内联等待上限与 `creo_get_job(wait_seconds=...)` 长轮询分工；`references.py` 补齐 `all_arcs` / `ambiguity='nearest'` / `on_face` 说明；`.agents/skills/creo-modeling/` 同步升级至 0.75.0 基线。

## 验证摘要

- **离线门禁**：`tools/dev_check.py --work-item FEAT-163` 全量通过（代码风格 0 告警、离线 MCP 验收全绿、全部单元测试通过）。
- **Creo 10.0.0.0（release 42）实机验证**（2/2 全通过，均 `saved_file_reloaded_and_verified=true`）：
  - 单草图 4 条同心散热槽切除 + `volume_tolerance_mm3=1.0` + `cut_interval_mm`（`[0,0,10]→[0,0,7]`）+ 大小写不敏感 `label="cut_slots"` + `endpoints_mm`（34/34 边）（job `412bd882…`）。
  - 被打断 Ø25.4 圆盘缘 `circle_policy="all_arcs"` 圆角（job `adcf7d26…`，`ΔV=-15.5226 mm³`）。
