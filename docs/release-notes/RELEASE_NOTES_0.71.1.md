# MCP_CREO_MechDog 0.71.1 版本说明

2026-12-13 PATCH · 公开工具 **130**（默认 `compact` 暴露 **16** 核心工具） · 内置种子 **12** 枚 · 上一版本：0.71.0。

本版紧急修复 `v0.71.0` 实测反馈的三项高优问题（[BUG-281](../work-items/BUG-281.md)）。

## 一、修复内容（[BUG-281](../work-items/BUG-281.md)）

- **P0-1 `compact` 白名单补齐 `creo_get_job` 与 `creo_get_recipe`**：在 `src/creo_mechdog/config.py` 将 `creo_get_job` 与 `creo_get_recipe` 加入 `COMPACT_TOOL_WHITELIST`（14→16 工具）。超过 12s 内联等待的长任务或需要查看 `operations_result[i]` / `degenerate_full_round` / `edge_diagnostics` 的场景均可正常调用 `creo_get_job`，同时握手 Schema 仍从 `491,525` bytes 缩减至 `40,280` bytes（估算 Token 削减 **91.81%**）。
- **P0-2 修复 `response_detail="full"` 被静默降级为 `compact`**：`server.py:invoke()` 在调用 `inline_wait.await_terminal_if_requested()` 时透传 `response_detail`，当调用方显式传 `response_detail="full"` 且作业在 12s 内联完成时，直接返回完整分页回执（不再静默降级为 `compact`）。
- **P1-3 修复满板厚相切圆角 `created_surface_area_mm2` 误报 `0.0` 及 `step_verifications` 归属标注**：
  - `native/generic_round.cpp` 在调用 `collect_created_surface_metrics` 前显式 `ProSolidRegenerate`，并区分 `evaluated_surface_count` / `area_eval_failed_count`；当满板厚相切圆角新面被 Creo 合并进相邻相切面导致 `evaluated_surface_count == 0` 时，重试再生后诚实返回 `created_surface_area_mm2: null` 及 `created_surface_area_note`（同步在 `native/generic_dispatch.cpp` 增加 `is_number()` 保护，杜绝空值类型异常）。
  - `native/generic_run.cpp` 在 `step_verifications` 中新增 `label` 字段，明确标注每步中间 `surface_count` 对应的特征，消除与最终 `counts.surfaces` 的混淆。

## 二、验收摘要与未测范围

- **Creo 10.0.0.0（release 42）实机复测**（job `ab6919bcd8a54e5f88b8f81dd8d9f5af`，1.0 mm 薄板对边 R0.5+R0.5 满板厚圆角，`saved_file_reloaded_and_verified=true`）：`rnd_top` 实测 `evaluated_surface_count=2`、`created_surface_area_mm2=62.83185307`；`rnd_bot` 诚实返回 `evaluated_surface_count=0`、`created_surface_area_mm2=null` 及合并说明；`step_verifications` 带 `label` 准确反映 `ext`（6 面）→ `rnd_top`（8 面）→ 最终 `counts.surfaces=6`。
- **离线门禁**：全量单元测试（`tools/test_unit.py`，0 失败）、风格基线（0 lint / 0 unformatted）、离线验收 3/3、台账与文档链接门禁全通过。
- **未测范围**：Creo 9 / 11 / 12.4 实机与 WorkBuddy 黑盒复测。详情见 [发布记录 v0.71.1](../validation/RELEASE-0.71.1.md)。

## 三、升级提示

本版更新了 `native/generic_round.cpp`、`native/generic_dispatch.cpp` 与 `native/generic_run.cpp`，升级后需运行 `python bridge.py build` 重新编译 `creo_worker.exe` 并重启 MCP 服务；常驻回调与 loader DLL 无变更，无需重新注册。
