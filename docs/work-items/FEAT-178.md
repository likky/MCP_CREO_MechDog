# FEAT-178：edge_filter.near_point_mm 自动补齐 expected_count_mode='closest'

分类：**已有修复但待验收**（2026-12-16）。类型：功能。优先级：P3。目标版本：0.85.0。登记日期：2026-12-16。

来源与关联：2026-12-16 验收反馈 §3.5（P15 管 `round(dry_run=true)` 定点选边）。

## 问题或目标

已证实现象：`edge_filter.near_point_mm` 不带 `expected_count_mode='closest'` 时被拒绝（`is only meaningful with expected_count_mode='closest'`）；补上 `expected_count=1, expected_count_mode='closest'` 后 dry-run 成功。定点选边的语义就是「取最近」，要求调用方再写一遍模式属重复负担。

预期行为：检测到 `near_point_mm` 且调用方未显式给 `expected_count_mode` 时，自动按 `'closest'` 补齐并在回执/校验提示中标注推导来源；显式传值仍优先；与 `expected_count` 的组合语义不变。

## 范围

- **包含**：`src/creo_mechdog/geometry_selectors.py` 校验链路、相关 schema 文档、回归单测。
- **不包含**：`edge_filter` 其它字段语义、`point_mm` 曲线边匹配。

## 验收标准

| 环境 / 用例 | 命令或操作 | 可判断的预期结果 |
| --- | --- | --- |
| Windows / Python 回归单测 | `near_point_mm` 无 `expected_count_mode` 的校验用例 | 自动补 `closest` 通过；显式值优先；非法组合仍拒绝 |
| 本机 Creo 10 | P15 `round` dry-run 定点选边（不带 mode） | dry-run 成功且选中边为最近边 |

## 实现与证据

- 实现：`geometry_selectors.py` 校验链在 `near_point_mm` 存在且未显式给 `expected_count_mode` 时推导 `'closest'`（显式值优先、`exact/at_least`+near_point 组合仍按原文案拒绝），normalized 带 `expected_count_mode_source="derived_near_point"`；**native `geometry_selectors.cpp` 同步推导**（用户 dict 原样流到执行器，否则 dry-run/实机仍拒），回执 `edge_filter_matches` 与 `results/limits.py` compact 白名单保留推导标记；`bridge.py build` 编译成功。
- 单测：`tests/unit/test_feat178_bug304.py` 13 例全过（推导/显式优先/非法组合保持原文案/无 near_point 不变）。
- 实机（Creo 10，live 脚本 case 3，Ø7×20 管）：`round` 带 `near_point_mm`、不带 `expected_count_mode` → 推导 closest、圆角特征建成（V=768.548012）、`saved_file_reloaded_and_verified=true`（native 选边改动实机生效）。
- 基线：v0.85.0 发版提交（哈希 POSTCHECK 回填）。未测：`expected_count='all'`+near_point 组合仍拒（既有口径未动）；多义多候选排序的实机复核。
