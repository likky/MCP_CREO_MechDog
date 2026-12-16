# MCP_CREO_MechDog 后续优化计划与进度追踪表

> **历史基线**：`v0.61.0`（`main` @ `512b2926`，2026-12-06）。Phase 1–3 已随 `v0.61.1` 发版；Phase 4 的未关闭项继续在台账跟踪。各阶段的完整执行日志、命令输出与证据已归档在 Git 历史（提交 `cd9e59da` 之前）以及 [DEV-117](../work-items/DEV-117.md)–[DEV-120](../work-items/DEV-120.md) 工作卡。

## 总览进度

| 阶段 | 主题 | 进度 | 当前状态 |
| :--- | :--- | :---: | :--- |
| **Phase 1** | 仓库与本地环境快清理 | 4 / 4 | **已随 v0.61.1 发版**（[DEV-117](../work-items/DEV-117.md)） |
| **Phase 2** | 目录结构与发布包再瘦身 | 3 / 3 | **已随 v0.61.1 发版**（[DEV-120](../work-items/DEV-120.md)） |
| **Phase 3** | 核心超长文件拆分与编译提速 | 4 / 4 | **已随 v0.61.1 发版**（[DEV-118](../work-items/DEV-118.md)、[DEV-119](../work-items/DEV-119.md)） |
| **Phase 4** | 高优 P1 稳定性缺陷修复与补测 | 2 / 4 | T4.1/T4.2 已交付；T4.3（待反馈方复现）与 T4.4（缺 Creo 9/12.4 与 FEAT-125 黑盒）外部阻塞未关 |

## Phase 1–3 已完成摘要

- **Phase 1（DEV-117）**：cherry-pick BUG-243 并清理本地旧分支；`git gc --prune=now` 回收 2,393 个松散对象；新增 `tools/cleanup_local_artifacts.py` 并清理 `build/` 13 项（15.99 MB）；盘点 `models/` 保护 900 个具名模型。
- **Phase 2（DEV-120）**：127 个未被单测/门禁引用的历史实机脚本迁入 `tools/live_tests/`；12 个已关闭工作卡经 `archive/pre-workitems-cleanup-v0.61.0` 归档；删除零引用 `validation_install_fix.json`；其余证据 JSON 仍被 `capabilities.py` 或活跃文档引用而保留。
- **Phase 3（DEV-118 / DEV-119）**：`native/` 实现 `.cpp` 已拆为独立 TU 并支持增量编译（`check_native_layout.py` `problems=[]`）；`schema.py` 拆入 `schemas/`；`server.py`、`bridge.py`、`capabilities.py`、`operation_results.py`、`reconciliation.py`、`generic_bridge.py` 已按域拆分并保持对外 facade、MCP 工具顺序与单测快照一致。

## Phase 4 未关闭项

- [ ] **T4.3 [BUG-217](../work-items/BUG-217.md)**：远距起切 `extrude(mode="cut")` 误报 `no_material_removed`。两份夹具全新副本未复现；已补“前序切割可能已移除该区间”诊断建议，待反馈方用原始轮廓复现后再决定是否继续排查。
- [ ] **T4.4 `v0.61.0` 未测范围验收**：Creo 9 / Creo 12.4 实机回归；WorkBuddy 黑盒验收 [BUG-246](../work-items/BUG-246.md) / [FEAT-125](../work-items/FEAT-125.md)。无 `.git` 独立源码树全量单测与真实发布包复验已完成；Creo 9/12.4 未安装、FEAT-125 黑盒未执行，仍受阻。
- T4.1 [BUG-214](../work-items/BUG-214.md)（会话 `-11` 重启指引）与 T4.2 [BUG-220](../work-items/BUG-220.md)（草图拒收后清理）已修复并完成实机验收，详见对应工作卡。
