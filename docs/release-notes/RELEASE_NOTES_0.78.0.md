# MCP_CREO_MechDog 0.78.0 发布说明

发布日期：2026-12-14（MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。上一版本：0.77.0（`v0.77.0`，提交 `aea267f4e26b5d0aa06c7c2df828305dd2a9041a`）。
交付条目：[BUG-289](../work-items/BUG-289.md)、[BUG-290](../work-items/BUG-290.md)、[FEAT-167](../work-items/FEAT-167.md)

## 主要更新

### 1. 种子放样诊断、预览取景、回调快照与写盘/零增量保护（BUG-289）
- **种子放样残留几何诊断**：`native/loft_seed.cpp` 与 `native/generic_verify.cpp` 在重绑前记录种子基线（`seed_baseline`），校验失败时显式区分残留种子几何并输出 `blend_rebuild_status`（`regenerated`/`unregenerated`/`failed`）、`seed_residual_geometry`、`suggested_fix`（提示薄 U 形绕尖环带拆单舷）与 `affected_alternatives`，并在 `compact`/`summary` 视图中保护透出。
- **回调忙时返回上次已验证快照**：`creo_callback_status` 在 `channel_busy`/`probe_timeout`/`probe_failed`/`connection_failed` 返回 `unknown` 时，自动附带 `last_verified_readiness`、`last_verified_at`、`last_verified_age_seconds`、`last_verified_reason`（并在 `detail="compact"` 中透出）。
- **JPEG `fit="tight"|"bbox"` 自适应贴边取景**：`native/preview.h` 与 `native/generic_dispatch.cpp` 移除固定 `1.8×` 放大，改为将模型 3D 包围盒 8 角点投影到屏幕坐标后求解 ~90% 贴边自适应缩放并居中，修复大长宽比模型被裁切 7/8 的问题，并在回执中附 `viewport_model_bbox_mm`。
- **所有权证据写盘退避重试与可重试指引**：`native/result_delivery.h` 的 `publish_native_json` 增加 5 次指数退避重试（20–320 ms）以吸收 Windows 瞬时文件锁；`jobs_view.py`/`job_compact.py` 对 `failure_phase="connect"` 且未变更模型的失败附 `retry_recommended=true`、`retry_after_seconds=2`、`retry_reason`。
- **加料 0 体积显式告警与汇总**：`results/annotations.py` 对 `mode="add"` 且 `succeeded`/`committed` 但 `|material_delta_mm3| < 1e-6` 的特征挂载 `warnings: [{code:"zero_material_delta", ...}]` 与 `zero_material_delta_note`，并在顶层及 `compact`/`summary` 汇总 `zero_material_delta_count` 与 `zero_material_delta_labels`。
- **`edge_filter` 大弧/自由曲线范围修复**：`native/geometry_selectors.cpp` 将圆弧 `x/y/z_range_mm` 判定由圆心改为弧起/中/终点，并将自由曲线（`curve_start`/`curve_midpoint`/`curve_end` 与 `length_mm`）纳入过滤。

### 2. 官方源码包白名单补齐（BUG-290 / PKG-0770-001）
- 修复 `tools/package.py::source_files()` 漏打包 `.agents/skills/**/*.md` 与 `templates/recipes/*.md` 导致官方干净源码包解压跑自带单测 2 项缺文件失败的问题；
- 新增 `tests/unit/test_bug290_package_allowlist.py` 校验打包白名单与解压字节一致性，并在发版前对实际生成的 `MCP_CREO_MechDog-0.78.0-source.zip` 执行干净目录解压冒烟单测。

### 3. `edge_filter` 相邻面类型筛选与 `creo-modeling` Skill 同步（FEAT-167）
- `edge_filter` 新增 `adjacent_surface_types`（`plane`/`non_planar`/`cylinder`/`cone`/`torus`/`ruled`/`revolved`/`spline`/`b_spline`/`freeform`/`any`），支持无手工 edge id 批量选中放样体下缘等面交线；
- `.agents/skills/creo-modeling` 新增 `references/sweep.md`（详解 `sweep` section frame 规则与薄壁 U 形放样拆单舷），并同步更新 `references/round.md`、`SKILL.md` 与 `references/lessons.md`。

## 验证摘要

- **离线门禁**：`tools/dev_check.py --work-item BUG-289` 全量通过（代码风格 0 告警、离线 MCP 验收全绿、全部单元测试通过）；`tests/unit/test_bug289_feat167.py` 6/6、`tests/unit/test_bug290_package_allowlist.py` 2/2；官方 `MCP_CREO_MechDog-0.78.0-source.zip` 干净目录解压 `CREO_MCP_TOOL_PROFILE=full` 冒烟单测全通过。
- **原生编译**：`python bridge.py build` 编译成功（`build/creo_worker.exe`）。
- **Creo 10.0.0.0（release 42）实机验证**（均 `saved_file_reloaded_and_verified=true`）：
  - 场景 A（job `f96e7e21e87e4aa794709cd42a40fbaf`）：`8560×1380×1000` 长条 + 内部零增量块 + `fit="tight"` 1600×600 顶视图，实测 `zero_material_delta_count=1`、`effective_zoom=1.1365`、`viewport_model_bbox_mm` 回传且整条模型居中无裁切。
  - 场景 B（Loft job `fa9b08c5600d473099a9b5aa59015979` + Round job `40144a5d8e2b41f0a06bc7001c98ab94`）：大弧放样 `blend_rebuild_status="regenerated"`、`seed_residual_geometry=false`，无手工 edge id 仅凭 `z_range_mm` + `adjacent_surface_types: ["plane", "non_planar"]` 批量完成 R5 船底过渡圆角（`-1371.0248 mm³`）。
- **未测范围**：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。
