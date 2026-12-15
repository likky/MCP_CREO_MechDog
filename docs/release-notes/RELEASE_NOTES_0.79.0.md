# MCP_CREO_MechDog 0.79.0 发布说明

发布日期：2026-12-15（MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。上一版本：0.78.0（`v0.78.0`，提交 `08eb4d86ff45c124e7e9d9716caf69093136323c`）。
交付条目：[BUG-291](../work-items/BUG-291.md)、[BUG-292](../work-items/BUG-292.md)、[FEAT-168](../work-items/FEAT-168.md)

## 主要更新

### 1. 放样准入前置拦截自交截面（BUG-291）
- `src/creo_mechdog/generic_bridge.py::new_loft_part()` 在提交前遍历已校验截面的 `sketch_warnings`，命中 `SKETCH_SELF_INTERSECTION` 或 `SKETCH_CONTOUR_INTERSECTION` 时立即拒绝并点名截面标签与交叉实体对，同时返回 `suggested_fix`（修正交叉线段/弧方向，或将绕艏尖的 U 形薄环带拆成左右单舷两个独立放样件）。
- 修复前同一输入会先把请求送进 Creo、耗时约 60 s 后才在 `verify_seed_solid` 以种子几何未重建失败；现在准入阶段即拒绝，不创建 job、不占用 Toolkit 单通道。工具说明与 `creo-modeling` Skill `sweep.md` 同步。

### 2. 放样截面支持 YZ/XZ 平行平面族（FEAT-168）
- `creo_new_loft_part` 的截面平面准入从「仅 XY、沿 Z 递增」放宽为「`XY`（沿 Z）/`YZ`（沿 X）/`XZ`（沿 Y）任一主平面族、偏移严格递增」，`section_plane` 写入 `loft_seed` 绑定；混合平面族或非递增偏移仍在准入阶段拒绝。
- 原生 `verify_seed_solid` 按 `section_plane` 映射到对应法向轴核对实体端面跨度，并在回执补充 `section_plane`、`section_axis`、`section_span_mm`（`XY` 场景继续保留 `section_z_mm`），同时保留对种子残留几何 `Z=[0, 30]` 的检测。
- 竖放船体（沿 X 放样）、水平剖面（沿 Y 放样）不再需要绕道多段扫掠或旋转；`creo_capabilities`、`tools_model`/`tools_server` 工具说明与 `creo-modeling` Skill（`SKILL.md`、`references/sweep.md`、`references/round.md`、`references/lessons.md`）同步。

### 3. JPEG `fit="tight"` 宽屏/竖屏居中裁切（BUG-292）
- `native/preview.h` 保持图形窗口虚拟视口 `[0, 1000] × [0, 843.75]` 内 90% 安全贴边（绝不越过窗口硬裁切边界），并新增基于 Windows WIC 的 `preview_center_crop_jpeg`：当 `fit="tight"` 且请求像素宽高比明显偏离窗口比例、模型在目标短边仍留 ≥8% 余量时，按原生视口比例过采样后居中裁切到目标像素尺寸，失败时无感回退直接输出，并写回 `aspect_crop_applied`。
- `preview` 顶层直接输出 `effective_zoom` 与 `aspect_crop_applied`（保留 `codes.effective_zoom` 兼容），`compact` 视图完整透出，宽屏导出不再出现大面积灰边。

## 验证摘要

- **离线门禁**：`tools/dev_check.py` 代码风格 0 告警、0 格式问题，离线验收 3/3 通过，全量单元测试通过（见 `tools/package.py` 绑定本轮报告，0 失败）；`tests/unit/test_bug291_feat168.py` 4/4。
- **原生编译**：`python bridge.py build` 编译成功（`build/creo_worker.exe`）。
- **Creo 10.0.0.0（release 42）实机验证**（均 `saved_file_reloaded_and_verified=true`）：
  - BUG-291 复现：原失败 U 形薄环带输入在准入阶段即报 `Section bulwark_lo: SKETCH_SELF_INTERSECTION (bl_i1+bl_i2)` 并附 `suggested_fix`，无 job、无 Creo 往返；拆单舷后两个薄带环放样成功。
  - FEAT-168：`YZ` 2 截面直纹（job `a9ac0d219cc94152aeac8f3f24fe4bd6`）体积 `23333.3333 mm³`、`XZ` 2 截面直纹（job `0eb95d3be0c94bb9ab16d7fe54e0e5ea`）`18666.6667 mm³`，均与解析棱台精确吻合；`YZ` 3 截面平滑（job `ff3102ed053542b1a22bc6f7f0b52099`）`65287.1831 mm³`；回执 `blend_rebuild_status="regenerated"`、`seed_residual_geometry=false`。
  - BUG-292：真实总装 `frigate_asm`（85.6 m × 13.8 m × 28.3 m）宽屏 `1600×520`（job `a4f251cbdf694daf92b0cf89190e93df`）`aspect_crop_applied=true`、`effective_zoom=1.1370`；竖屏 `800×1200`（job `48b5b4a9b8dc4ac3a4282fa373c0e3bc`）与方形 `1000×1000`（job `a71a11e1907a4f09a730700bc0c5ef05`）`aspect_crop_applied=false`，三组均完整居中无裁切。
- **未测范围**：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。
