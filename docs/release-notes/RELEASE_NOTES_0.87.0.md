# MCP_CREO_MechDog 0.87.0 发布说明

上一版本：0.86.0（`v0.86.0`，提交 `dc986c12`）。

- **适用场景**：以 MCP 黑盒方式批量建模、装配与自查的自动化客户端；本版不改几何语义，重点消除「只读查询打断翻页」「干涉结果不可读」「倒角共面分离面被拒」「compact 回执过重」四类调用端摩擦。
- **缺陷修复**：[BUG-306](../work-items/BUG-306.md) 只读作业（`check_interference`、导出等）改写模型簿记键不再使 `creo_inspect_model` 的 `next_cursor` 报 `Snapshot or query changed`——翻页身份只哈希已保存快照本体（`inspection`/`aliases` 细节对按 ref/内联内容归一），真实改模（`revision`/`part_sha256`/快照刷新/`feature_state`）仍会使游标失效；`creo_list_models` 翻页剔除簿记键（列表被重排序列时仍按设计拒绝续页）。
- **缺陷修复**：[BUG-307](../work-items/BUG-307.md) 字段命名与体量：`inspection_summary` 质心同时出 `center_of_gravity`（历史键）与 `center_of_gravity_mm`，`surfaces[]` 圆柱/圆锥/圆环面同时出 `radius` 与 `radius_mm`；默认 `compact` 不再把同一权威摘要复制两份（只留 `inspection_summary`，与 `poll` 视图同向），显式 `sections=["inspection"]`/`["inspection_summary"]` 两块名都可命中。
- **功能增强**：[FEAT-179](../work-items/FEAT-179.md) `check_interference` 干涉对 `part_1`/`part_2` 直出 `label`、`source_model_id`、`source_revision`、`label_state`（严格按 model_identity+feature_id 绑定，多绑定/未绑定不误绑；嵌套子装配路径仅出 `top_component_label`/`top_source_model_id`），`creo_check_interference` 与 `creo_execute_plan` 两入口同源。
- **功能增强**：[FEAT-180](../work-items/FEAT-180.md) `chamfer(d1_d2)`/`distance_angle` 的 `{kind:"plane",normal,offset}` 参考面按待倒角边自身的两个相邻面消歧（`ProEdgeNeighborsGet`，与全局解析同 1e-7/1e-6 容差）：同一平面被空腔隔成多块共面面片时逐边各取自己的面片，一个 op 即可完成（实机单 op 与拆两 op V/A/cg 逐位一致）；0/2 相邻命中仍拒绝并列出相邻面 id 与法向。`creo_capabilities(keyword=...)` 新增 `matching_boundary_highlights` 与字段一行 `description`（32 KiB 预算阶梯：description → 高亮 → fields → 列表，截断标记计入体积）。
- **工程整理**：[DEV-135](../work-items/DEV-135.md) `creo-modeling` Skill 基线同步 0.87.0，补 `semantic_ref.bbox_mm` 全边包含、倒角 D1/D2 落面方向与 FEAT-177/FEAT-180 写法、`response_detail="summary"` 首选、`check_interference` 身份与只读游标边界。
- **验证证据**：离线全量单测与 `dev_check` 风格/离线验收门禁通过；本机 Creo 10.0.0.0 实机 3/3 组对照通过（C 型槽共面分离面单 op 对照拆两 op `dV=0`/`dA=0`、`single_feature` 多 set 同几何、0 命中拒绝带相邻面诊断；总装翻页游标穿越只读干涉检查后完整翻完 3 组件、干涉对直出 `i001`/`i002` 且体积 1000.000 mm³ 与解析一致；小零件 compact 单摘要块 18,242 字节且别名直读），全部 `saved_file_reloaded_and_verified=true`。详见[发布记录](../validation/RELEASE-0.87.0.md)。
- **兼容性与升级说明**：默认 `compact` 的 `result.inspection` 重复块移除是唯一的回执形状变化（读 `result.inspection_summary` 的调用方不受影响；要旧块名显式 `sections=["inspection"]`）；其余字段只增不删。原生执行器因倒角参考面解析重新编译，升级后随包替换 `creo_worker.exe`；回调 DLL、loader 与第三方头保持不变。
- **未测范围**：WorkBuddy 黑盒；Creo 9/12.4 独立对照；非轴对齐面上的 D1/D2 落面方向（FEAT-177 遗留）；`aabb_overlaps` 干涉对的身份装饰（明确不在范围）；`creo_list_models` 被重排时的列表续页体验（按设计拒绝，未做稳定排序改造）。
