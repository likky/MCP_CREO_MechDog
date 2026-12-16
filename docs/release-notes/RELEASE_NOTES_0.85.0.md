# MCP_CREO_MechDog 0.85.0 发布说明

上一版本：0.84.1（`v0.84.1`，提交 `7fb2c8bb`）。

- **适用场景**：按规格书/TXT 三维说明建模的团队；本版消除「三位小数圆弧要手写容差」「两端倒角要拆两个操作」「官方包自带单测自败」三类高频摩擦，并修掉包络少报与失败回执误读。
- **正式功能**：[FEAT-177](../work-items/FEAT-177.md) `chamfer_type='d1_d2'` 支持 per-set `reference_surface`（`reference_mode='sequential'` 下每个倒角特征用各自参考面），同一零件不同端面的 D1/D2 倒角可合并为一个 chamfer 操作，实机与拆分建法 V/A 逐位一致；[FEAT-178](../work-items/FEAT-178.md) `edge_filter.near_point_mm` 未显式给 `expected_count_mode` 时自动推导 `'closest'`（Python 与原生双侧，回执标注推导来源），定点选边不再要求重复声明模式。
- **缺陷修复**：[BUG-303](../work-items/BUG-303.md) 三位小数圆弧缝隙（如规格书舍入的 2.3e-4 mm）默认即被自动焊接闭合并出 `snap_endpoint_receipt`——闭合判定与实际构建同一份几何（此前判定用 5e-7 mm 桩值预览，拒绝了执行链本就能修好的缝隙），端点形/角度形圆弧都默认可用，>1e-3 mm 的缝隙仍明确拒绝；[BUG-302](../work-items/BUG-302.md) compact 工具面 20 个工具描述全部静态化，golden 快照指纹与运行环境（FastMCP docstring 渲染差异）解绑，0.83.0 官方源码包「自带单测失败」不再复现；[BUG-304](../work-items/BUG-304.md) `native_outline_mm` 圆柱包络少报（Ø7 管实测 X=6.824）在 `outline_vs_tessellation.state=mismatch` 时输出 `recommended_envelope_key`（`bounding_box_extremes` 优先）与降级提示；[BUG-305](../work-items/BUG-305.md) 失败 job 回执新增 `cleanup_compensated`/`cleanup_compensation_note`，`rollback_succeeded=false` 与 `failed_model_cleanup=erased` 并存不再被误读为「有残留」，失败原因与位置照常保留。
- **内部整理**：[DEV-130](../work-items/DEV-130.md) 发布门禁新增「官方 source ZIP 解压后跑 golden 快照类单测」冒烟（篡改 golden 必红）；[DEV-131](../work-items/DEV-131.md) 补 Arc `dir` 约定转换规则与螺纹 cut_tip 越界量-V/A 偏差说明；[DEV-132](../work-items/DEV-132.md) 风格门禁只评审源码包范围（本地 `work/` 草稿排除）。
- **验证证据**：Creo 10 实机 `tools/live_tests/test_bug303_feat177_feat178_bug304_live.py` 4/4 CASE_PASS（默认缝隙建模三次 V 恒等 27479.835340 且重载验证；单 op 两端倒角 V/A 与拆两 op 逐位一致；`near_point_mm` 自动 closest 建圆角重载通过；Ø7 管包络复现少报并出推荐键）；失败回执 `cleanup_compensated` 经归一化读出通道实机确认；全量单元测试 0 失败（报告绑定 `tools/package.py`，见发布记录）。详见[发布记录](../validation/RELEASE-0.85.0.md)。
- **兼容性与升级说明**：默认行为两处升级——(1) report 模式对 ≤1e-3 mm 缝隙自动焊接并出回执（不接受任何几何移动时给极小 `max_endpoint_move_mm` 如 1e-12 钉死，接合将按原样裁决）；(2) `near_point_mm` 缺省 `expected_count_mode` 时按 `'closest'` 处理（显式传值语义不变）。其余字段、工具面与模型语义兼容 0.84.1，直接升级。
- **未测范围**：WorkBuddy 黑盒；Creo 9/12.4 对照；非 sequential 倒角多参考面（设计上拒绝）；gripper P07 全图逐弧复演；native 模板 `rollback_succeeded` 默认值源头修正（以 Python 投影层补偿表达替代）。
