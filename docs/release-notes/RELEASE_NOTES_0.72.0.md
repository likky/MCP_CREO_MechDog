# MCP_CREO_MechDog 0.72.0 版本说明

2026-12-13 MINOR · 公开工具 **130**（默认 `compact` 暴露 **16** 核心工具） · 内置种子 **12** 枚 · 上一版本：0.71.1。

本版聚焦 **防返工精度守卫、圆角干跑预检分组、同名一键覆写与按需截图/紧致取景**（[FEAT-160](../work-items/FEAT-160.md)、[BUG-282](../work-items/BUG-282.md)）。

## 一、核心能力增强（[FEAT-160](../work-items/FEAT-160.md)）

- **N1 草图解析面积与内核面积自动交叉校验（`section_area_agreement`）**：草图回执自动比对 `profile.material_area_mm2` 与 `native_section.solved_section_area_mm2`；当偏差 `|delta_pct| > 0.5%` 时自动追加 `SKETCH_AREA_MISMATCH` 告警（附 `b_spline.through_points` 切换指引），并在含插值 `spline` 的草图上标注 `contains_interpolating_spline=true` 与 `area_fidelity_note`。
- **N5 `round(dry_run=true)` 预检块（`precheck`）**：自动输出 `tangent_edge_ids`（建议剔除的 G1 相切链）、`estimated_material_delta_mm3` 与 `suggested_expected_material_delta_mm3`（±35% 建议区间）、`half_thickness_warning`、`twin_pair_count` 及无冲突两分组建议 `suggested_groups`（`group_a`/`group_b`）。
- **N6 同名覆写与按需跳过默认预览**：`creo_execute_plan` 与 `creo_execute_ir` 新增 `replace_if_exists: bool = False`（同名新模型自动擦除会话旧副本后重建，消除改名重投）与 `skip_preview: bool = False`（跳过中间/默认 `preview.jpg` 渲染，再省 25%–45% 原生耗时，回执 `preview_status="skipped"`）。
- **A9 JPEG 紧致取景与缩放**：`JpegOptions` 新增 `fit: "default" | "tight"` 与 `zoom: 0.1..20.0`，通过 `ProWindowCurrentMatrixGet` + `ProWindowPanZoomMatrixSet` 施加居中缩放并回传 `pan_zoom` 与 `effective_zoom`。

## 二、回执一致性收口（[BUG-282](../work-items/BUG-282.md)）

- **N2**：`profile` 新增 `input_entity_count`（逻辑输入实体数）与 `sampled_segment_count`（采样/展开段数），保持 `entity_count` 向后兼容。
- **N4**：新建模型失败且已被 `failed_model_cleanup` 擦除（`status="erased"` / `new_model_cleanup_confirmed`）时，不再输出矛盾的 `recovery_guidance`。
- **N7**：内联等待完成时同步回填 `wait_mode="inline"` 与 `waited_seconds = round(inline_wait_ms / 1000, 3)`。
- **A5**：`step_verifications` 补齐最后一条操作记录（完整覆盖 `0..N-1`）。

## 三、验收摘要与未测范围

- **Creo 10.0.0.0（release 42）实机复测**（4/4 全通过）：
  - 样条探针 + `skip_preview=True`（job `c66acba8…`）：`section_area_agreement` 精准拦截 `-4.2223%` 面积差（`SKETCH_AREA_MISMATCH`）、`input_entity_count=4`、`step_verifications` 含全部 2 步 `["s_probe", "e_probe"]`、`preview_ms=0`（重载 true）。
  - 同名覆写 `replace_if_exists=True`（job `8a3531a9…`）：成功覆盖同名会话模型（重载 true）。
  - `round(dry_run=True)` 预检（job `abe88de2…`）：1.0 mm 板 R0.5 准确输出 `estimated_material_delta_mm3=-8.5841`、`half_thickness_warning=true`、`twin_pair_count=2` 及 `suggested_groups`。
  - JPEG 紧致取景导出（job `4dd00505…`）：`fit="tight", zoom=2.0` 返回 `pan_zoom=0`、`effective_zoom=3.6`、`raster=0` 且文件落盘。
- **离线门禁**：全量单元测试（`tools/test_unit.py`，0 失败）、风格基线（0 lint / 0 unformatted）、原生布局门禁、离线验收 3/3、台账与文档链接门禁全通过。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。详情见 [发布记录 v0.72.0](../validation/RELEASE-0.72.0.md)。

## 四、升级提示

本版更新了 `native/round_per_edge.h`、`native/generic_round.cpp`、`native/generic_run.cpp`、`native/generic_dispatch.cpp` 与 `native/preview.h`，升级后需运行 `python bridge.py build` 重新编译 `creo_worker.exe` 并重启 MCP 服务；常驻回调与 loader DLL 无变更，无需重新注册。
