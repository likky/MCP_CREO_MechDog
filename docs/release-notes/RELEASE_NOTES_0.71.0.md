# MCP_CREO_MechDog 0.71.0 版本说明

2026-12-13 MINOR · 公开工具 **130**（默认 `compact` 暴露 **14** 核心工具） · 内置种子 **12** 枚 · 上一版本：0.70.0。

本版交付 **建模性能与 Token 消耗深度优化（Phase 1–4）** 及 **第二轮指甲刀跨软件实建 P1–P3 反馈修复**。

## 一、建模性能与 Token 消耗深度优化（[FEAT-159](../work-items/FEAT-159.md)）

- **分级校验机制（`verify_mode`）**：在 `schema.py`、`generic_bridge.py`、`creo_execute_plan` / `creo_execute_ir` 及单步写工具（`creo_extrude`、`creo_set_dimensions`、`creo_set_sketch_dimensions`）新增 `verify_mode`（`"memory"` | `"final_reload"` | `"every_step_reload"`，默认 `"final_reload"`）。
  - `final_reload`（默认）：批内前 $N-1$ 步仅在内存执行 `ProSolidRegenerate()` 与轻量体积/曲面数校验，跳过中间磁盘写与重载，仅最后一步完成一次完整保存与重载校验（`saved_file_reloaded_and_verified=true`）。
  - `memory`：全程仅内存再生与校验、不落盘，结果标记 `verify_mode="memory"` 与 `saved_file_reloaded_and_verified=false`，保留单通道锁、revision 递增及已有 checkpoint 失败回滚。
- **RAII 显示冻结（`ScopedDisplayFreeze`）**：新增 `native/display_freeze.h`，在多特征批量循环期间通过 `PRO_FEAT_CR_DO_NOT_DISPLAY` 抑制 Creo 图形窗口与模型树实时重绘；作用域正常结束或异常回滚退出时自动恢复并统一执行 `ProTreetoolRefresh` + `ProWindowRepaint`；中间步骤不触发预览截图。
- **`compact` 精简工具集暴露（`tool_profile`）**：新增 `src/creo_mechdog/config.py` 与 `config.example.json` 的 `tool_profile` 配置（`"compact"` | `"full"`，默认 `"compact"`，支持 `CREO_MCP_TOOL_PROFILE` 覆盖）。`compact` 模式仅向客户端暴露 14 个核心工具并折叠握手期 `$defs`，将握手 Schema 字节从 `491,525` 降至 `33,046`（估算 Token 从 `122,869` 降至 `8,261`，削减 **93.28%**）；内部 130 工具与 `creo_execute_plan` 全部操作保持完整可用，新增 `creo_capabilities(category=...)` 支持按需查询操作语法与配方。
- **复杂自由曲面配方懒加载与测速门禁**：在 `templates/recipes/` 建立 `boundary_blend.md`、`variable_section_sweep.md`、`surface_merge_solidify.md`（含标准 `creo-ir/1.0` JSON 与 `semantic_ref` 拓扑选择器示例），精简 `AGENTS.md` 与默认 System Prompt 路由指引；升级 `tools/mcp_gate.py` 集成 8 特征复合零件实机测速与 Token 对比。

## 二、第二轮指甲刀实建反馈修复与建模经验沉淀（[BUG-280](../work-items/BUG-280.md)）

- **相切弧端点焊接诊断与自动吸附（P1-4）**：`endpoint_weld` 逐对输出拒绝原因（`circle_relation`）并在 `snap_endpoints=true` 时支持微调大半径圆弧实现严格相切吸附。
- **满板厚孪生边圆角互斥诊断（P1-5）**：`degenerate_full_round` 明确标注孪生边对 `mutually_exclusive` / `twin_pair_count` 并给出按相邻面拆分指引；`sequential` + `skip_failed` 不再首步整批拦死。
- **非主平面 `mirror_plane`（P2-5）**：`ExtrudeOp.mirror_plane` 支持偏置与面坐标系草图 3D 镜像反射展开。
- **接口一致性与装配重载（P3-8 / P3-9）**：`creo_get_job` 兼容 `response_detail` 别名；`creo_regenerate(reload_components=true)` 支持装配重载磁盘最新零件世代；`creo-modeling` skill 补充第二轮实建经验。

## 三、验收摘要与未测范围

- **Creo 10.0.0.0（release 42）实机测速**（`tools/mcp_gate.py --live --confirm-session-usable`，7/7 全部通过）：
  - 8 特征复合零件（草图 + 拉伸 + 双孔 + 语义圆角 + 曲面拉伸 + 边界填充曲面，验证体积 `57575.1326 mm³`）：`every_step_reload` `7,452 ms`（原生 `5,828 ms`）→ `final_reload` + 显示冻结 `4,793 ms`（原生 `3,172 ms`，端到端提速 **35.68%** / 原生提速 **45.57%**，`saved_file_reloaded_and_verified=true`）→ `memory` `4,575 ms`（原生 `2,969 ms`，端到端提速 **38.61%** / 原生提速 **49.06%**）。
  - 工具列表握手 Token：`full` 130 工具 / 491,525 bytes / ~122,869 tokens → `compact` 14 工具 / 33,046 bytes / ~8,261 tokens（削减 **93.28%**）。
- **离线门禁**：全量单元测试（`tools/test_unit.py`）、风格基线（0 lint / 0 unformatted）、离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`）、台账与文档链接门禁全通过。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。详情见 [发布记录 v0.71.0](../validation/RELEASE-0.71.0.md)。

## 四、升级提示

本版更新了 `native/generic_run.cpp`、`native/geometry.cpp`、`native/generic_sketch.cpp`、`native/generic_solid.cpp` 并新增 `native/display_freeze.h`，升级后需运行 `python bridge.py build` 重新编译 `creo_worker.exe` 并重启 MCP 服务；常驻回调与 loader DLL 如指纹变化会自动重建。默认 `tool_profile` 已切换为 `"compact"`（14 核心工具），如需暴露全部 130 工具可在 `config.json` 设置 `"tool_profile": "full"` 或环境变量 `CREO_MCP_TOOL_PROFILE=full`。
