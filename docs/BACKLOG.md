# 统一开发台账

最新正式版 **0.87.1**（2026-12-17 PATCH，公开工具 130 / 默认 compact 20，内置种子 12 枚）。交付 [BUG-308](work-items/BUG-308.md)：修复 `v0.87.0` 新增实机测试脚本 `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` 的 2 处 Ruff 导入排序与格式回归，恢复全库风格 0 回归与 GitHub Actions `Development checks` 全绿；工具面、原生二进制与模型语义与 `0.87.0` 完全一致。完整近况见 [近期动态](#近期动态)，当前分类统计见 [使用与计数](#使用与计数)，更早记录见 Git 历史与各版本发布记录。

## 使用与计数

每个 ID 仅一行，保留优先级、当前状态、剩余工作和工作卡入口。目标版本统一表示剩余范围的安排，已交付子项版本/日期保留在工作卡；未分配的新工作不继承旧已发布目标。无独立卡的存量 ID 链接至完成档案的原登记，本轮不批量补卡。

诊断交付不等于根因修复；部分交付不关整卡；缺其他版本证据不自动判未修。观察项等自然新现场，不制造故障。已完成且无保留范围的行移入 [完成档案](BACKLOG_COMPLETED.md#已完成事项)。原进展/证据保留日期，不再回填第二份待办。小修复沿用卡与证据，复杂跨模块任务才另建完整计划。

当前唯一 ID **500**（BUG **254**、FEAT **178**、DEV **68**）；2026-11-07整理时移入完成档案23项（含DEV-073、DEV-075），该句为历史时点，归档项不计入当前行数。DEV-077起运行 `python tools/check_backlog_counts.py` 自检声明行、表行与分类表三方计数，不一致exit 1；该脚本只校验计数，不替代逐ID人工核对。

| 当前分类 | 唯一 ID 数 |
| --- | --- |
| 仍需修复 | 3 |
| 待复现/待核实 | 32 |
| 已有修复但待验收 | 292 |
| 观察中 | 5 |
| 其它 agent 处理范围 | 20 |
| 开发中 | 0 |
| 部分交付，剩余待验收 | 64 |
| 部分交付，剩余待规划 | 28 |
| 待规划 | 56 |

BUG 分类是互斥主分类；“其它 agent”行仍写明已完成子项与真实缺口，勿重复派工。

## 仍需修复

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [BUG-017](work-items/BUG-017.md) | P1 | 仍需修复 | 未排期 | 取得 Creo 9 同环境最小输入，对照界面 Profile Rib 与 MCP 的材料侧、特征状态和失败阶段，定位修复点或明确支持边界。 |
| [BUG-034](work-items/BUG-034.md) | P1 | 仍需修复 | 未排期 | 种子在 Creo 9 加载 -16 复现，诊断已交付；待 Creo 9 SDK/许可及同版本种子复验。 |
| [BUG-131](work-items/BUG-131.md) | P1 | 仍需修复 | 未排期 | `revision==0` 新装配出口已在 Creo 10 实机验收（2026-11-27）；仍缺 Creo 10 原 23 组件装配与 `hom_1` 步骤以获取选择器阶段原生栈/轨迹并定位挂死根因。 |

<a id="输入或规则待核实"></a>

## 待复现/待核实

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [BUG-217](work-items/BUG-217.md) | P1 | 待复现/待核实 | 0.61.1（诊断增强）；根因未排期 | 2026-12-07 两份夹具全新副本均未复现远切失败：`test_bug216_218` 副本 `offset=-200, depth=182.22` 成功（job `91f1253e…`），原报告模型 `qd_p01_body` 副本 `offset=-254, depth=236.22` 也成功（job `fa872d46…`，revision 2）；只有“先近切再远切”时远切报 0，因共享 `x∈[-38.2,-17.78]` 材料已被切空。已补“前序切割可能已移除该区间”的失败建议，并在同模型重复切割实测确认消息与 `suggestions` 均带该提示（job `7a8380de…`、`59a4777a…`）。待反馈方用全新模型和原始 8 条栅缝轮廓单切复现。 |
| [BUG-147](work-items/BUG-147.md) | P2 | 已有诊断待材质实测 | 未排期 | 已补 Toolkit API 与返回码提示；Creo 10 实机复现同一 `material_query_failed`（`material_assigned=true`、`mass:-1`），指定 `density_g_cm3=7.85` 得 31.4 g what-if 正确。剩：带具体材质的密度读取归因、多实体与单位换算。 |
| [FEAT-069](work-items/FEAT-069.md) | P2 | 部分交付，剩余待验收 | 0.27.0（区域适配层子项）；原生选区未排期 | 已交付 `region_selection` 契约：三套原始签名、frame `(1.5,v,-u)` 校验、无序/反向等价、重复/歧义/零命中拒绝，`region_index_hint` 不参与。0.26.0 复核真实 TXT 三签名解析与唯一匹配通过；新增 `ExtrudeOp.region` + 派生草图适配（准入前展开、实体原样复制、`region_adaptation` 回执，离线 24 项），源草图须为坐标草图且只支持简单闭环。原生选区、实机去料与 Creo 10 未验。 |
| [BUG-004](BACKLOG_COMPLETED.md#legacy-bug-004) | P1 | 待复现/待核实 | 未排期 | 核对对象句柄、种子身份、直线/平滑/三截面编辑和重载；依赖：需可用 Creo 12 会话与原始失败输入。 |
| [BUG-011](BACKLOG_COMPLETED.md#legacy-bug-011) | P1 | 待复现/待核实 | 未排期 | 取得状态查询与提交时间线，标明快照时间及实时性；依赖：需真实异常通道现场；禁止主动制造。 |
| [BUG-012](BACKLOG_COMPLETED.md#legacy-bug-012) | P1 | 待复现/待核实 | 未排期 | 区分未尝试/成功/失败/未知；核对新件无检查点和旧字段兼容；依赖：需失败样例与当前回执对照。 |
| [BUG-015](BACKLOG_COMPLETED.md#legacy-bug-015) | P2 | 待复现/待核实 | 未排期 | 以真实 body ID 做干净件/组合件保存重载对照，定位保存阶段；依赖：t30_probe 模型、原生返回与 Creo 会话。 |
| [BUG-016](BACKLOG_COMPLETED.md#legacy-bug-016) | P2 | 待复现/待核实 | 未排期 | 核对 side、工具面与切除语义，做双侧几何、体积及重载对照；依赖：原报告操作输入及 Creo 可用会话。 |
| [BUG-018](BACKLOG_COMPLETED.md#legacy-bug-018) | P2 | 待复现/待核实 | 未排期 | 逐输入结果契约已实施；历史 effect/status 矛盾需按当前返回核对，关联 T02/T13。 |
| [BUG-031](work-items/BUG-031.md) | P1 | 待复现/待核实 | 未排期 | 先建并查询唯一 x=45 平面，再与显式 ID/标签对照；依赖：需 Creo 几何对照。 |
| [BUG-035](work-items/BUG-035.md) | P1 | 待复现/待核实 | 未排期 | 补 shell+孔夹具，对照轴阵列与树依赖、材料体积；依赖：缺完整原模型/leader 历史与 Creo 实机。 |
| [BUG-037](work-items/BUG-037.md) | P1 | 待复现/待核实 | 未排期 | 测尺寸类型×引用数量及端点矩阵；依赖：缺完整草图请求与 Creo 9/12 对照。 |
| [BUG-039](work-items/BUG-039.md) | P2 | 待复现/待核实 | 未排期 | 与 extrude 对照原生 body ID、材料、体积、重载；依赖：曲面来源、厚度、侧及原 job/model。 |
| [BUG-041](work-items/BUG-041.md) | P2 | 待复现/待核实 | 未排期 | 先定普通约束非零 offset 契约，再加准入拒绝或显式转换，验证面距及保存值；依赖：原始约束输入/回读，或构造最小对照的 Creo 会话。 |
| [BUG-048](work-items/BUG-048.md) | P2 | 待复现/待核实 | 未排期 | 补等价特征序列并隔离镜像、顺序、变换和壳引用，取得原生诊断；依赖：原模型、引用、job；可用 Creo 会话。 |
| [BUG-049](work-items/BUG-049.md) | P1 | 待复现/待核实 | 未排期 | 原件取得后同件 gap/snapped 对照，确认多环支持边界；依赖：缺 gear10.json/sketch_entities.json。 |
| [BUG-052](work-items/BUG-052.md) | P2 | 待复现/待核实 | 未排期 | 以已知几何查询 Toolkit 返回语义，再设计兼容的 geometry_type 字段；依赖：平面/圆柱等原生夹具与 Creo 查询。 |
| [BUG-053](work-items/BUG-053.md) | P1 | 待复现/待核实 | 未排期 | 同一快照分段计时及调用计数后再选优化；依赖：缺大模型样本与阶段日志。 |
| [BUG-058](work-items/BUG-058.md) | P1 | 待复现/待核实 | 未排期 | 只在自然现场采集进程、窗口和通道时间线；依赖：需外部 Creo 9 无主窗口现场。 |
| [BUG-060](work-items/BUG-060.md) | P2 | 待复现/待核实 | 未排期 | 核对 schema/resolve 接受的引用类型，明确报错或扩展支持，验证重载；依赖：原始 S6 输入、固定面选择规则与 Creo 会话。 |
| [BUG-061](work-items/BUG-061.md) | P2 | 待复现/待核实 | 未排期 | 与 BUG-031 联查解析路径；明确接受或拒绝并给出 datum_plane 替代；依赖：用户契约决定与 Creo 几何对照。 |
| [BUG-063](work-items/BUG-063.md) | P1 | 待复现/待核实 | 未排期 | 取得外部轴引用形式/原模型并对照修复后 BUG-084；依赖：缺外部 Creo 10 原案。 |
| [BUG-065](work-items/BUG-065.md) | P2 | 待复现/待核实 | 未排期 | 保留 Creo 10 原案待复现；斜交与单平面回归依关联矩阵；依赖：外部原始模型与 Creo 10 环境。 |
| [BUG-066](work-items/BUG-066.md) | P2 | 待复现/待核实 | 未排期 | 取原 Part1/Part2、同作业请求及图像；实机逐图复核失真路径；依赖：原模型、preview.jpg、同作业 JSON。 |
| [BUG-075](work-items/BUG-075.md) | P2 | 待复现/待核实 | 未排期 | 下次自然出现时收集 worker 日志和时序，辨别探针异常/连接竞争；依赖：自然复发时原始探针日志。 |
| [BUG-078](work-items/BUG-078.md) | P1 | 待复现/待核实 | 未排期 | 偶发编辑 -1 未复现；三旧现场待选择 restore_baseline；依赖：现场日志/操作者。 |
| [BUG-081](work-items/BUG-081.md) | P1 | 待复现/待核实 | 未排期 | 自然现场验证 MCP 拒绝时序后决定 alive=None 规则；依赖：缺同型残留 worker/外部 Creo 9 现场。 |
| [BUG-085](work-items/BUG-085.md) | P1 | 待复现/待核实 | 未排期 | 自然事故时采集 nmsd 身份、worker 与源码指纹；依赖：缺原始时序和受控现场。 |
| [BUG-091](work-items/BUG-091.md) | P1 | 待复现/待核实 | 未排期 | 自然现场核对分层事实与外部时间线；依赖：缺真实断连/挂起现场。 |
| [BUG-106](work-items/BUG-106.md) | P2 | 部分交付（文案+裁定）；实机链路待验 | 0.27.0（离线裁定）；实机复测未排期 | 文案已修；2026-11-17 离线裁定不纳入 `adopt_session_copy`（一致性判定/身份改写/审计边界未冻结，现有两步文案已覆盖可恢复路径），反向断言保持 0 命中。只剩真实同名外部模型的 save/erase 两步链路实机复测。 |
| [BUG-109](work-items/BUG-109.md) | P1 | 待复现/待核实 | 未排期 | 自然现场取得子阶段时间线以定位阻塞；依赖：缺 Creo 9 真实停滞的 native.log/request.json。 |
| [BUG-211](work-items/BUG-211.md) | P1 | 待复现/待核实 | 未排期 | Creo 10 四孔盘圆角作为阵列源在创建时报 -25，回滚通过；同半径多边圆角重载通过。2026-12-01 第二轮：孔缘 R1 与盘缘 R2 圆角作 leader 在 general/identical/varying（新增 `axis_pattern.regen_method`）下均 -25；圆角后以孔为 leader 的 4×90° 阵列成功（减 678.584 mm³，重载 true）。剩原 rev3 副本与 4×90° 计划（release 41 再生成员失败阶段本机无法复现）。 |

## 已有修复但待验收

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [DEV-136](work-items/DEV-136.md) | P1 | 已有修复但待验收 | 未排期 | 公开 MCP stdio 黑盒回归代理 `tools/blackbox/` + 24 个金标场景（覆盖 44 项）+ 单测与打包白名单；Creo 10 实机 24/24 通过（`9a0af9`，不替代 WorkBuddy 人工黑盒）。剩：Creo 9/12.4 矩阵与合入/发版。 |
| [DEV-137](work-items/DEV-137.md) | P2 | 已有修复但待验收 | 未排期 | 只读分诊 `tools/triage_acceptance.py`：待验收 354 项多标签入桶并与 DEV-136 交叉产出 Rule 1(9)/1b(23)/2(26)/3(8) 候选清单；离线单测与全量门禁过。剩：维护者确认是否采用批量裁定规则与合入/发版。 |
| [BUG-308](work-items/BUG-308.md) | P1 | 已有修复但待验收 | 0.87.1 | 修复 `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` 的 2 处 Ruff 导入排序与格式回归（`v0.87.0` 推送后致 CI 失败）；`ruff check`/`ruff format --check` 与 `dev_check --skip-unit` 恢复 0 回归；最终验收=v0.87.1 推送后 GitHub Actions `Development checks` 全绿。 |
| [BUG-306](work-items/BUG-306.md) | P1 | 已有修复但待验收 | 0.87.0 | 只读作业改写簿记键使 `creo_inspect_model` 游标失效。修复：模型快照指纹只覆盖已保存快照本体（细节对 ref/内联归一），列表身份剔除簿记键（`mtime` 重排仍按设计拒绝）。单测 5 例 + 门禁过（`7f8a1584`）；实机翻页链过（job `518a2598…`）；剩：WorkBuddy 黑盒。 |
| [FEAT-179](work-items/FEAT-179.md) | P1 | 已有修复但待验收 | 0.87.0 | `check_interference` 干涉对直出 `label`/`source_model_id`/`label_state`（严格绑定不误绑，嵌套仅顶层归属）。单测 6 例（`61f1fb79`）；实机干涉直出 i001/i002 过（job `518a2598…`）；剩：WorkBuddy 黑盒。 |
| [FEAT-180](work-items/FEAT-180.md) | P1 | 已有修复但待验收 | 0.87.0 | 倒角 `{kind:"plane"}` 参考面按待倒角边相邻面消歧（共面分离面单 op 成解，0/2 命中明确拒绝）；`creo_capabilities` 透出 `matching_boundary_highlights` 与字段 description（预算阶梯内）。单测 7 例 + 编译/格式/行数门禁过（`48375e52`）；实机单 op 对照拆两 op dV=0/dA=0 过（jobs `62f34001…`/`33142085…`）；剩：WorkBuddy 黑盒。 |
| [BUG-307](work-items/BUG-307.md) | P2 | 已有修复但待验收 | 0.87.0 | 补 `center_of_gravity_mm`/`radius_mm` 兼容别名（旧键保留）；默认 compact 消除 `inspection`/`inspection_summary` 相同摘要重复拷贝（与 poll P2-1 同向，显式 sections 两块名可命中）。单测 7 例 + golden 7/7 免重生成（`7f8a1584`）；实机 compact 单摘要块 18,242 字节过（job `c947220b…`）；剩：WorkBuddy 黑盒。 |
| [DEV-135](work-items/DEV-135.md) | P2 | 已有修复但待验收 | 0.87.0 | `creo-modeling` Skill 同步 0.87.0（`semantic_ref` 全边包含、倒角方向与共面分离面、`response_detail="summary"` 首选、干涉身份与只读游标边界）。文档链接门禁过（`0e04428b`）；剩：调用端实读验证。 |
| [DEV-133](work-items/DEV-133.md) | P1 | 已有修复但待验收 | 0.86.0 | 新增 `native/toolkit_raii.h` 统一 RAII 守卫并迁移 Worker TU 的 ProArray/ProSelection/ProElement/ProElempath 分配点；离线原生单测、MSVC 构建与实机 5 个作业通过；剩：更多实机回归。 |
| [DEV-134](work-items/DEV-134.md) | P2 | 已有修复但待验收 | 0.86.0 | 补 `creo-mechdog` 控制台入口与根垫片 import 时 `DeprecationWarning`（脚本入口零告警），补回归单测并同步迁移/架构文档；剩：旧客户端配置复核。 |
| [BUG-302](work-items/BUG-302.md) | P1 | 已有修复但待验收 | 0.85.0 | compact 工具面 golden 描述指纹随 docstring 渲染漂移（3/20）致官方包单测失败。修复：20/20 静态 `_COMPACT_DESCRIPTIONS` + golden 重生成 + 禁止回落回归；剩：WorkBuddy 黑盒/反馈方干净树复测（DEV-130 门禁已自证）。 |
| [BUG-303](work-items/BUG-303.md) | P1 | 已有修复但待验收 | 0.85.0 | 三位小数圆弧闭合默认被拒：闭合判定预览（5e-7 桩值）与执行链 auto-weld（≤1e-3 mm）不一致。修复：判定镜像执行链自动焊（端点形/角度形均默认通过），>1e-3 仍拒；实机 3 次 V 恒等、重载过；剩：WorkBuddy 黑盒。 |
| [FEAT-177](work-items/FEAT-177.md) | P2 | 已有修复但待验收 | 0.85.0 | `chamfer(d1_d2)` per-set `reference_surface`（schema/op payload/原生逐特征 `PRO_E_RNDCH_REFERENCE_SURFACE`），一个 op 多组倒角。实机 P03 单 op 与拆两 op V/A 逐位一致、重载过；剩：WorkBuddy 黑盒、非轴对齐面 D1/D2 复核。 |
| [BUG-304](work-items/BUG-304.md) | P2 | 已有修复但待验收 | 0.85.0 | `native_outline_mm` 圆柱包络少报仍作主包络键。修复：mismatch 时输出 `recommended_envelope_key`（bounding_box_extremes 优先）+ 降级提示；实机 Ø7 管复现 6.824 少报并出推荐键；剩：WorkBuddy 黑盒。 |
| [FEAT-178](work-items/FEAT-178.md) | P3 | 已有修复但待验收 | 0.85.0 | `edge_filter.near_point_mm` 未显式给 `expected_count_mode` 时自动推导 `'closest'`（Python+native 双侧，回执标注来源）。实机 round 建成、重载过；剩：WorkBuddy 黑盒。 |
| [BUG-305](work-items/BUG-305.md) | P2 | 已有修复但待验收 | 0.85.0 | 失败 job 回执 `rollback_succeeded=false` 与 `failed_model_cleanup=erased` 语义矛盾。修复：投影层新增 `cleanup_compensated`/`cleanup_compensation_note`（不改写旧字段），归一化读出通道实机确认；剩：WorkBuddy 黑盒、360 圈失败场景复刻。 |
| [DEV-130](work-items/DEV-130.md) | P2 | 已有修复但待验收 | 0.85.0 | 发布门禁增加官方 source ZIP 解压后 golden 快照类单测冒烟（`GOLDEN_SMOKE_MODULES` 4 套件）；正例过、篡改 golden 负例红并点名用例；剩：随 v0.85.0 打包实跑一次。 |
| [DEV-131](work-items/DEV-131.md) | P3 | 已有修复但待验收 | 0.85.0 | Arc `dir` 约定转换规则（sketch-local CCW/CW + P07 示例）与螺纹 cut_tip-V/A 偏差关系文档澄清（REFERENCE_SYNTAX/creo-modeling 指南）；剩：文档门禁随发版复核。 |
| [DEV-132](work-items/DEV-132.md) | P3 | 已有修复但待验收 | 0.85.0 | 风格门禁只管源码包范围：`work/` 本地草稿纳入 Ruff 排除 + 配置指纹审核回填；dev_check 风格回归归零；剩：负例验证随发版执行。 |
| [BUG-301](work-items/BUG-301.md) | P1 | 已有修复但待验收 | 0.84.1 | `tests/unit/test_worker_daemon.py` 两个 `run_generic_via_daemon` 用例直连本机 `config.json`（经 `bridge.native_environment`），在无本机配置的 CI 上抛 `Missing config.json` 使全量单测报错（此前被 dev_check 风格短路掩盖，单测从未在 CI 跑到）。修复：测试补 `bridge.native_environment` 桩，单测全环境自洽；验收=v0.84.1 推送后 GitHub Actions Development checks 全绿。 |
| [FEAT-176](work-items/FEAT-176.md) | P1 | 已有修复但待验收 | 0.84.0 | Python 端静态几何/拓扑预检前置补齐（草图闭合与重复点/零长度结构化拒绝、`b_spline` 共线退化与端点切矢冲突告警、特征标签引用顺序、参数越界）与 IR 编译/计划提交结构化自愈回执（`label`/`reason`/`suggested_fix`，`native_called=false`）；`verify_mode` 延迟磁盘重载核查已实机对照（`final_reload`/`every_step_reload`/单步三例，FEAT-159 契约保持）。剩：WorkBuddy 黑盒、Creo 9/12.4 对照、运行中服务进程内预检实测。 |
| [BUG-300](work-items/BUG-300.md) | P1 | 已有修复但待验收 | 0.84.0 | 终态 failed/unknown_outcome 大作业（>32 KiB）`detail='full'` 翻页被逐读装饰字段锁死（`native_progress.log_age_seconds`/`idle_seconds` 等墙上时钟字段使游标快照指纹漂移，第 2 页起永远报「Snapshot or query changed」）。修复：`snapshot_fingerprint` 只覆盖持久化作业记录，真实落盘变更仍使游标失效。离线回归 4 项 + 实机大失败作业翻页已过；剩：WorkBuddy 黑盒未测。 |
| [DEV-129](work-items/DEV-129.md) | P1 | 已有修复但待验收 | 0.84.0 | `tools/dev_check.py` 门禁不再短路：风格回归/离线验收失败不再提前退出，离线验收与全量单测照跑并汇总进 `report["error"]`，CI 上 `unit_tests` 不再 `not_run`（`--skip-unit` 除外）。回归单测 3 项 + 全量单测已过；剩：以 v0.84.0 推送后 CI 全绿为最终验收。 |
| [DEV-128](work-items/DEV-128.md) | P2 | 已有修复但待验收 | 0.84.0 | 实机驱动 `tools/live_tests/test_sketch_stability.py` 读回适配 `detail='full'` 分页（BUG-088）与 `aliases_ref`/`inspection_ref` 侧车（BUG-077），并把 capsule 等刚性求解无尺寸剖面的编辑/回滚期望适配到 BUG-242/244 契约（几何编辑通道 + 探针草图回滚触发）。实机 `--resume` 8/8 用例全过（boundary 最大偏差 0.0021 mm < 0.15、`solver.used=coordinates`、`saved_file_reloaded_and_verified=true`、report19/capsule_xy 回滚实证）；剩：WorkBuddy 黑盒未测。 |
| [DEV-127](work-items/DEV-127.md) | P2 | 已有修复但待验收 | 0.83.0 | 声明式响应字段分级注册表（`essential`/`diagnostic`/`verbose`）替换手写白名单，接入 `enforce_compact_budget` 的 `verbose -> diagnostic` 阶梯降级与 `enforce_model_summary_budget`（永不截断 `essential`）；离线单测与门禁通过，未测 Creo 10/12.4 实机大放样/大装配 compact 回执与 WorkBuddy 黑盒。 |
| [FEAT-175](work-items/FEAT-175.md) | P2 | 已有修复但待验收 | 0.83.0 | compact 20 工具 `tools/list` schema 瘦身（23,368 字节，≤40 KiB）及顺序/SHA256 确定性快照门禁，扩展 `creo_capabilities(keyword=...)` 搜索与隐藏工具 `creo_execute_plan` op 路由，并同步 `creo-modeling` Skill；离线单测与门禁通过，未测 WorkBuddy 黑盒按需检索钣金/工程图建模。 |
| [BUG-299](work-items/BUG-299.md) | P1 | 已有修复但待验收 | 0.82.1 | 修复 `compact_operation`/`compact_job` 提前丢弃 9 项 `OUTCOME_OPERATION_KEYS` 及 `sheetmetal_planar_wall` 操作摘要、并修 `compact_edge_filter_matches` 漏保留原生 `edge_filter` 字段与 `matched_edge_summaries_count` 及去重 `feature_level_mirror`；离线全链路单测（29/29 + 全量 5,561 项）通过，未测实机与真实 native 返回体逐字段对照。 |
| [DEV-126](work-items/DEV-126.md) | P1 | 已有修复但待验收 | 0.82.1 | 纯 Python 离线契约快照与 32 KiB 预算裁剪回归防线（16 份真实对齐 golden JSON + 29 项新增测试含 `submit` 适配链与 `compact_job` 全链路回归，全量 5,561 项通过）；未测范围：真实 Creo native 返回体逐字段实机对照。 |
| [BUG-298](work-items/BUG-298.md) | P0 | 已有修复但待验收 | 0.82.0 | `sweep`/`helical_sweep` 新增原生 `PRO_FRAME_PIVOT_DIR`+`PRO_FRAME_CONSTANT` 零扭转框架与 `profile_frame` 确定性 2×2 对齐消除 `u_axis` 反号及多圈扭转，默认 `auto_chunk=true` 消除 2047 段静默截断，compact 强制保留 `sweep_geometry`/`helical_sweep`；单测与 Creo 10 实机 60/150 圈 M6×0.25 外螺纹（jobs `fc5911bf…`/`0cb1794c…`，外圆柱真切穿、径向 ±3.000 mm、重载 true）通过。剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [FEAT-174](work-items/FEAT-174.md) | P1 | 已有修复但待验收 | 0.82.0 | `SweepOp` 暴露 `pivot_direction`/`profile_frame`、`HelicalSweepOp` 默认 `frame_mode="constant_axis"`+`auto_chunk` 回执（含弦高误差）、`detail="summary"` 顶层透出 `center_of_gravity_mm`、同步 `creo_capabilities` 与 `creo-modeling` Skill 螺纹指南；单测与 Creo 10 实机通过。剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [BUG-297](work-items/BUG-297.md) | P1 | 已有修复但待验收 | 0.82.0 | `measured_bbox_mm` 优先采用 `solid_face_tessellation` 产出的 `bounding_box_mm` 消除 `before_save_geometry.bbox_mm` 与最终保存态差异，并澄清 `creo_new_loft_part` 零件可继续追加非放样特征保持单件建模；单测与 Creo 10 实机（job `929c194e…`，重载 true）通过。剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [FEAT-173](work-items/FEAT-173.md) | P1 | 已有修复但待验收 | 0.82.0 | `axis_pattern` 自动前置满足条件的后置 `datum_axis`（含纯基准祖先）至 `leader` 之前并透出 `axis_auto_reordered`（不可前移时报 `AXIS_PATTERN_AXIS_AFTER_LEADER` 回滚），同步无回调三点弧回转替代与四旋翼无人机实战至能力说明、配方与 `creo-modeling` Skill；单测与 Creo 10 实机正/负向（jobs `74a2a60c…`/`37ae9651…`，重载/回滚 true）通过。剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [BUG-296](work-items/BUG-296.md) | P1 | 已有修复但待验收 | 0.81.0 | 修复 `measured_bbox_mm` 共用 `any` 标志致全负 Y/Z 实体 `before_save_geometry.bbox_mm` 上限错报 `0.0`、`ARC_SEMICIRCLE_DIRECTION_AMBIGUOUS` 仅对未传 `dir`/非 `three_points` 的默认半圆弧告警消除 10 条误报、以及米级大坐标 `b_spline` 自动比例容差下限（`bspline_scale_default`）；单测 13/13 与 Creo 10 实机原失败球鼻艏 8 截面无手动容差一次通过（job `e234b97f…`，`before_save_max_z=-4593.522`，重载 true）。剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [FEAT-172](work-items/FEAT-172.md) | P2 | 已有修复但待验收 | 0.81.0 | `generic_bridge.submit` 锁前预分配 `job_id` 消除并发 `blocking_job_id=null`、`ToolkitBusy` 增 `same_client_process` 识别同客户端并行、`_feature_extents_mm` 仅聚合 `PRO_SURFACE` 并输出 `extent_basis="current_owned_surfaces"` 及 `creo-modeling` Skill 同步；单测 13/13 与文档/台账门禁通过。剩：WorkBuddy 黑盒。 |
| [BUG-295](work-items/BUG-295.md) | P0 | 已有修复但待验收 | 0.81.0 | 倾斜解析平面（`!orientation_exact`）无约束草图纳入 `ProSectionSolveRigid`（含米级大草图 `1e-4 mm` epsilon 回退）、`retry_without_inference` 拒绝用户顶点到参考/CSYS 的冗余 `SAME_POINT`、`AutodimensionSketch -1` 附求解器/参考诊断，以及 `note_native_outcome` 在干净成功作业后刷新 `toolkit_health.json` 消除残留 `recheck_required`；单测 13/13 + 启动回归 41/41 + Creo 10 实机原失败 `sk_bwcurv_p7` 漂移 58.27 mm→`2.274e-13 mm`（job `0d0660ed…`，重载 true）通过。剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [FEAT-171](work-items/FEAT-171.md) | P1 | 已有修复但待验收 | 0.81.0 | `creo_execute_plan`/`creo_new_loft_part` 对齐 `response_detail="summary"|"poll"` 内联与排队回执（`requested_response_detail`/`response_detail_note`）、docstring 明示 compact 20 工具集下 `round`/`chamfer`/`shell`/`draft`/`extrude(thin=...)` 均走计划 op、`ToolkitBusy` 补共享会话协作指引并同步护卫舰实战至 `creo-modeling` Skill；单测 31/31 与文档/台账门禁通过。剩：WorkBuddy 黑盒。 |
| [BUG-294](work-items/BUG-294.md) | P1 | 已有修复但待验收 | 0.81.0 | 解析平面草图新增 `plane_reused`/`reused_principal_plane`/`origin_normal_offset_mm` 与非零面内原点零法向偏距 `plane_reuse_warning`（透出顶层 `warnings` 并入 `compact` 白名单），180° 半圆弧新增 `ARC_SEMICIRCLE_DIRECTION_AMBIGUOUS` 告警；单测 13/13、全量单测与 Creo 10 实机（job `e4c4347d…`，重载 true）通过。剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [FEAT-170](work-items/FEAT-170.md) | P2 | 已有修复但待验收 | 0.81.0 | `mirror` 展开逐 op 透出 `mirror_expanded`/`mirror_source_label`/`feature_level_mirror` 与作业级 `mirror_expanded_count`/`mirror_expansion_note`、新建模型同名冲突/覆写补 `name_conflict`/`replaced_existing` 与台账归属、墓碑标签拒绝附 `suggested_label`、零件圆柱面巡检补 `axis_origin_kind`/`axis_start_mm`/`axis_end_mm`/`axis_midpoint_mm`/`axis_span_mm` 及 `creo-modeling` Skill 同步；单测 13/13、全量单测与 Creo 10 实机（jobs `e4c4347d…`/`30b7b682…`/`40b22c2c…`，重载 true）通过。剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [FEAT-169](work-items/FEAT-169.md) | P1 | 已有修复但待验收 | 0.80.0 | `b_spline.through_points` 新增可选 `start_tangent`/`end_tangent`（Piegl & Tiller §9.2.2，3 点+双切矢可做三次插值）、修 `uniform` 残差、非有理 `b_spline` 解析面积与 `section_area_agreement` 支持、`BSPLINE_FAIRNESS_WARNING` 改按实际曲线 `curve_overshoot_mm` 判定、`surface_filter.normal` 默认有向匹配、`Circle.diameter` 别名及同步 `creo-modeling` Skill；单测 64/64、Creo 10 实机（job `45a5d717…`，`delta_pct=-0.0006%`）与 WorkBuddy 黑盒 P04 全件（job `947b9685…`，质心 0.059 mm）通过。剩：Creo 9/12.4。 |
| [BUG-293](work-items/BUG-293.md) | P1 | 已有修复但待验收 | 0.80.0 | 修复 `compact` / 32 KiB 预算裁剪误用 `compact_loft_precheck` 清空 `round`/`chamfer` `dry_run` `precheck` 的缺陷，补齐 `edge_filter_matches`/`degenerate_full_round`/`section_area_agreement`/`material_removed_mm3` 保底透出并修正 `SKETCH_AREA_MISMATCH` 建议文案；单测 12/12、Creo 10 实机（job `326c89c3…`）与 WorkBuddy 黑盒复测通过。剩：Creo 9/12.4。 |
| [BUG-292](work-items/BUG-292.md) | P2 | 已有修复但待验收 | 0.79.0 | JPEG `fit="tight"` 宽屏/竖屏像素宽高比原生过采样 + WIC 居中裁切（`aspect_crop_applied`）消除大灰边，并在 `preview` 顶层透出 `effective_zoom`；Creo 10 `frigate_asm` 1600×520 / 800×1200 / 1000×1000 三组实机与单测通过。剩：发版、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-291](work-items/BUG-291.md) | P1 | 已有修复但待验收 | 0.79.0 | `creo_new_loft_part` 准入前置拦截 `SKETCH_SELF_INTERSECTION`/`SKETCH_CONTOUR_INTERSECTION` 并返回交叉实体与拆单舷 `suggested_fix`（复现原失败 U 形薄环带 `78143e31…` 已准入即拒）；单测 4/4 与离线验收通过。剩：发版、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-168](work-items/FEAT-168.md) | P1 | 已有修复但待验收 | 0.79.0 | `creo_new_loft_part` 与 `verify_seed_solid` 支持同族平行主平面 `XY`（沿 Z）/`YZ`（沿 X）/`XZ`（沿 Y）严格递增放样，并同步工具说明与 `creo-modeling` Skill；单测 4/4 与 Creo 10 实机 3 场景（`YZ` 2/3 截面、`XZ` 2 截面，全部重载 true）通过。剩：发版、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-290](work-items/BUG-290.md) | P1 | 已有修复但待验收 | 0.78.0 | `tools/package.py::source_files()` 补齐 `.agents/skills/**/*.md` 与 `templates/recipes/*.md` 白名单并新增 `test_bug290_package_allowlist.py` 与干净 `source.zip` 解压冒烟单测，修复官方源码包缺文件致 2 项自带单测失败（PKG-0770-001）。待发版与远端复核。 |
| [BUG-289](work-items/BUG-289.md) | P1 | 已有修复但待验收 | 0.78.0 | 种子放样残留几何诊断（`blend_rebuild_status`/`seed_residual_geometry`/`suggested_fix`）、`creo_callback_status` 忙时回传 `last_verified_*` 快照、JPEG `fit="tight"|"bbox"` 8 角点自适应贴边与 `viewport_model_bbox_mm`、`publish_native_json` Windows 写盘重试与 `connect` 阶段 `retry_recommended`、加料 0 体积 `zero_material_delta` 告警与汇总、`edge_filter` 修复大弧/自由曲线范围漏选；单测 6/6 与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-167](work-items/FEAT-167.md) | P2 | 已有修复但待验收 | 0.78.0 | `edge_filter` 新增 `adjacent_surface_types` 支持无 edge id 批量筛选放样体下缘等面交线，并同步补齐 `creo-modeling` Skill（新增 `references/sweep.md`，更新 `round.md`/`SKILL.md`/`lessons.md`）；单测 6/6 与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-288](work-items/BUG-288.md) | P1 | 已有修复但待验收 | 0.77.0 | 装配 `placement="default"` 拒绝非零位姿、`creo_inspect_model(detail="full", section=...)` 顶置 `data` 并为 `component_bounds`/`component_cylindrical_axes` 附带组件 `label`/`source_model_id`、源码漂移时 `creo_callback_status` 保留 `probe_readiness`/`loft_admittable_now`、`creo_capabilities(category="surface")` 置顶 `callback_free_alternatives` 及三点弧互斥报错补全 `center`/`radius` 提示。待发版与 Creo 9/12.4 及 WorkBuddy 黑盒验收。 |
| [FEAT-166](work-items/FEAT-166.md) | P2 | 已有修复但待验收 | 0.77.0 | `creo_new_loft_part` 补齐 `replace_if_exists`/`plan_file`/`wait_seconds`、`compact` 白名单加入 `creo_erase_session_models`（19→20 工具）及 `creo-modeling` Skill 实战同步。待发版与 WorkBuddy 黑盒验收。 |
| [BUG-287](work-items/BUG-287.md) | P1 | 已有修复但待验收 | 0.77.0 | 修复 `material_interval_along_normal` 行/列转置致 XZ/YZ 实体跨度与 `into_material` 错位、`cut_no_material_failure` 再生失败时补全闭合 `b_spline` 离散提示、JPEG `fit="tight"|"bbox"` 非原点模型平移补偿、以及 `creo_capabilities` 12 枚种子元数据与 `extrude_draft_sign`/`closed_bspline_cut` 提示。待发版与 Creo 9/12.4 及 WorkBuddy 黑盒验收。 |
| [FEAT-165](work-items/FEAT-165.md) | P2 | 已有修复但待验收 | 0.77.0 | `creo_execute_plan` / `creo_new_loft_part` 支持 `response_detail="summary"|"poll"` 内联精简回执（同步修复 `creo_new_loft_part` 内联细节位参丢失），并同步更新 `creo-modeling` Skill（`draft_angle` 符号、闭合 `b_spline` 切除、无回调多件放样与薄壁双截面技巧）。待发版与 WorkBuddy 黑盒验收。 |
| [FEAT-164](work-items/FEAT-164.md) | P1 | 已有修复但待验收 | 0.76.0 | `ChamferOp`/原生 `chamfer` 对齐 `reference_mode`、圆角/倒角同圆连续重复弧自动去重（`deduplicated_same_circle_refs`）并保留断开弧段、`radius_too_large`/`dry_run` 返回 `max_feasible_size_mm`、`creo_capabilities(category="solid")` 暴露 `loft`/`sweep` 及 `creo-modeling` Skill 同步；单测 7/7、布局门禁 9/9、compact 门禁 14/14 与 Creo 10 实机 4 场景全通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-286](work-items/BUG-286.md) | P1 | 已有修复但待验收 | 0.76.0 | `axis_pattern` 圆角/倒角种子报 `-25` 转为 `AXIS_PATTERN_UNSUPPORTED_LEADER` 并给 `edge_filter` 替代方案、`boolean_bodies` 失败诊断附 `mode="add"` 自动并合建议、`BLEND_CALLBACK_SETUP_REQUIRED` 在源码漂移时提示先重启服务、草图 `branched` 区分 `duplicate_vertex`/`duplicate_edge`、回转轴共线拆分段前置 `REVOLVE_AXIS_COLLINEAR_SPLIT`；单测 7/7 与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-163](work-items/FEAT-163.md) | P1 | 已有修复但待验收 | 0.75.0 | `compact` 补齐 `creo_callback_status`/`creo_new_loft_part`/`creo_list_seeds`（16→19 工具）与 Creo 10 `surface_loft` 替代指引、成功盲切 `cut_interval_mm`、`circle_policy="all_arcs"`、统一 `edges.endpoints_mm` 及 `creo-modeling` Skill 同步；单测 8/8、布局门禁 9/9、compact 门禁 14/14、全量 `dev_check` 与 Creo 10 实机 2 场景全通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-285](work-items/BUG-285.md) | P1 | 已有修复但待验收 | 0.75.0 | 修复同圆心同半径不相交圆弧误判轮廓相交（`_cocircular_arc_overlap`）、`label_filter` 大小写不敏感、亚 `1e-5 mm` 端点展宽改引 `three_points`、`weldability.kernel_snap_risk`、`volume_tolerance_mm3` 别名与 `wait_seconds` 25 s 上限说明；单测、全量 `dev_check` 与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-162](work-items/FEAT-162.md) | P1 | 已有修复但待验收 | 0.74.0 | `creo_capabilities` 统一 `usable_now` 判定与 `BLEND_CALLBACK_SETUP_REQUIRED` 同零件无回调替代路线、零去料切割双侧 `material_interval_mm` 与 `into_material=true` 建议（拆出 `native/cut_diagnostics.h`）、`ExtrudeOp.into_material=true` 支持 `mode="add"` 与背向悬空增料 `direction_may_be_flipped` 告警、`operations_result[i]` 预算内单 op 子树直出及 JPEG `fit="bbox"`/`target_mm` 聚焦；单测 8/8、全量 `dev_check` 与 Creo 10 实机 5 场景全通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-284](work-items/BUG-284.md) | P1 | 已有修复但待验收 | 0.74.0 | 补齐 `boolean_bodies` `{kind:"body", label}` 文档并实机验证旋转体∩棱柱、修复 `input_precision` 漏打 `hint` 并新增 `suggested_geometry_tolerance_mm` 与三点斜基准面 `0.01 mm` 默认容差（`inclined_plane_default`）、同步 `creo_capabilities` `boundary_highlights` 与 `through_points` Creo 10 实测状态；单测、全量 `dev_check` 与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-161](work-items/FEAT-161.md) | P1 | 已有修复但待验收 | 0.73.0 | `Arc.arc_policy="minor"|"major"`、`edge_filter.on_face` 几何平面 `{kind:"plane", normal, offset}`、`round(dry_run=true)` 单侧薄板边 `half_thickness_warning`（`adjacent_wall_span`）、`detail="full"` 分页首页 `operations_summary` 及 `b_spline.through_points` `parametrization="uniform"`/`parameterization` 别名；单测 11/11、布局门禁 9/9、全量 `dev_check` 与 Creo 10 实机 4 场景全通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-283](work-items/BUG-283.md) | P1 | 已有修复但待验收 | 0.73.0 | 草图 `[self_intersecting]` 自交诊断点名 >180° 优弧、`endpoint_policy="weld"` 漏传 `max_endpoint_move_mm` 保守默认 `0.01 mm`、同步 `edge_filter`/`creo_round`/`rotation_matrix` 文档并移除 `edge_types`/`min_length_mm`/`circular_edge` 过时示例及更新 `job_results.md` 备注；单测、全量 `dev_check` 与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-160](work-items/FEAT-160.md) | P1 | 已有修复但待验收 | 0.72.0 | 草图解析/内核双面积交叉校验 `section_area_agreement` 与 `SKETCH_AREA_MISMATCH` 告警、`round` 干跑 `precheck`（预估去料量、G1 相切边识别、半板厚警告与孪生边无冲突 `suggested_groups`）、同名覆写 `replace_if_exists`、按需跳过预览 `skip_preview`（`preview_status="skipped"`）与 JPEG 紧致取景 `fit="tight"`/`zoom`；单测 7/7、全量 `dev_check` 与 Creo 10 实机 4 场景全通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-282](work-items/BUG-282.md) | P2 | 已有修复但待验收 | 0.72.0 | `profile.input_entity_count` 与 `sampled_segment_count` 拆分、新建模型已清除时去掉矛盾 `recovery_guidance`、内联完成回填 `wait_mode="inline"` 与实等 `waited_seconds`、`step_verifications` 补齐最后一条操作记录；单测 7/7、全量 `dev_check` 与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-281](work-items/BUG-281.md) | P0 | 已有修复但待验收 | 0.71.1 | `compact` 白名单补齐 `creo_get_job` 与 `creo_get_recipe`（14→16 工具，Token 削减 91.81%）、修复内联等待静默降级 `response_detail="full"`、修复满板厚相切圆角 `created_surface_area_mm2` 误报 `0.0`（再生后重试、`evaluated_surface_count`/`created_surface_area_note` 与 `is_number()` 保护）及 `step_verifications` 补 `label`；单测 14/14、全量 `dev_check` 与 Creo 10 实机复测（job `ab6919bc…`，重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-159](work-items/FEAT-159.md) | P1 | 已有修复但待验收 | 0.71.0 | 分级校验 `verify_mode`（`memory`/`final_reload`/`every_step_reload`）、RAII `ScopedDisplayFreeze` 批量显示冻结、`tool_profile="compact"` 14 核心工具白名单（握手 Token 削减 93.28%）与 `creo_capabilities(category=...)`、复杂自由曲面配方懒加载（`templates/recipes/`）及 `tools/mcp_gate.py` 8 特征实机测速基准；单测 11/11、全量 `dev_check` 与 Creo 10 实机 7/7（端到端提速 35.68% / 原生提速 45.57%）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-280](work-items/BUG-280.md) | P1 | 已有修复但待验收 | 0.71.0 | 相切弧端点焊接逐对拒绝原因（`circle_relation`）与同链相切弧 `snap_endpoints` 吸附、满板厚孪生边圆角 `mutually_exclusive`/`twin_pair_count` 诊断与按面拆分指引、非主平面草图 `mirror_plane` 反射展开、`creo_get_job` `response_detail` 别名、`creo_regenerate(reload_components=true)` 重载最新零件世代；单测 11/11、全量 `dev_check` 与 Creo 10 实机 4 场景（全部重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-158](work-items/FEAT-158.md) | P1 | 已有修复但待验收 | 0.70.0 | 无引用解析草图平面（`origin+normal/u_axis/v_axis`）、多点 `datum_points` 单点名被 `through_points` 引用、`edge_filter` 二面角范围与共面边排除、`mirror` 跨任务已有实体拉伸特征 3D 镜像重放及巡检 `merged_counts.logical_edges`；单测 9/9、全量 `dev_check` 与 Creo 10 实机 4 组场景（全部重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-279](work-items/BUG-279.md) | P1 | 已有修复但待验收 | 0.70.0 | `round` 统一逐边回执 `per_edge`（含 `skip_failed` 分类原因）与 `full_round` 失败双边边距/共享面诊断、`creo_get_job` 单条超预算 op 降级摘要与 `operations_result[i]`/`operations_result_entries` 字段子树分页、`mode` 误传引导、`datum_plane` vs `plane` 能力说明、`compact` 截断显式告警与允许归档 `failed` 模型；单测 9/9、全量 `dev_check` 与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-157](work-items/FEAT-157.md) | P2 | 已有修复但待验收 | 0.69.0 | 移植工程图副本导入、原生尺寸公差（含可选 `label`/`enable_tol_display`）、形位公差框、Ra 粗糙度四项工具（公开工具 126→130）及 `drawing_delete` 支持 `gtol`/`roughness`，修复 ISO 毫米图逗号小数回读、Creo 10 空窗/未显示依赖窗擦除死锁与热连接释放；单测 7/7、全量 `dev_check` 与 Creo 10 实机 16 作业（英寸法兰 + 毫米新建图与既有工程图回归 + PDF）全通过。剩：Creo 9/11/12.4 与 WorkBuddy 黑盒。 |
| [BUG-278](work-items/BUG-278.md) | P0 | 已有修复但待验收 | 0.69.0 | 修复样条预检伪自交（真向心 Catmull-Rom）、样条与 `b_spline.through_points` 0.683 mm 漂移（`ProSectionSolveRigid` + `auto` 路由 `coordinates`）、`arc_reseat` 等距半径差与过期提示、`round` 单特征降级回执与 compact ΔV 透出、6 位小数弧刚体求解容差；单测 9/9 与 Creo 10 实机（job `bb91dc48…`/`119ffe45…`/`8c6fc3d0…`/`709299d7…`，样条/弧漂移 5.68e-14/8.88e-15 mm，全部重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-156](work-items/FEAT-156.md) | P0 | 已有修复但待验收 | 0.69.0 | `b_spline.through_points` 默认向心参数化与 `bspline_fit`/`bspline_fairness` 回执及越界告警、`extrude(mode="cut")` 原生 `cut_side="outside"`/`keep="inside"`（`PRO_EXT_MATERIAL_SIDE_ONE` + 特征树回读）与 `material_area_basis`、`edge_filter` `expected_count="all"` 与 `exclude_tangent_edges`、镜像能力声明 `feature_level_mirror=false` 与 `mirror_expanded`、`ARC_MAJOR_SWEEP` `suggested_fix`；单测 9/9 与 Creo 10 实机（job `119ffe45…`/`ca08549b…`/`01466e81…`，全部重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-155](work-items/FEAT-155.md) | P1 | 已有修复但待验收 | 0.69.0 | 特征局部包围盒（`feature_extent_mm`/`include_extent`/`bounding_box_extremes.feature_label`）、Body 稳定标签引用（`body_labels`/`{kind:"body",label}`）、`sketch.plane` 裸 datum 归一化、`expansion_map` 与 `sections=["failure"]`；单测与 Creo 10 实机（job `55cc6df7…`/`a9c06281…`/`1d135462…`，全部重载 true / 回滚 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-277](work-items/BUG-277.md) | P1 | 已有修复但待验收 | 0.69.0 | 跨闭环草图相交检测 `SKETCH_CONTOUR_INTERSECTION`、椭圆闭式面积与轮廓分析（`area_status="complete"`）、开放轮廓 `min_open_gap_mm` 与 `snap_endpoints` 提示、薄壁开放轮廓诊断及 `source_changed_since_startup` 顶层告警；单测与 Creo 10 实机（job `0bec6e3e…`，体积 `6283.1695 mm³`，重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-276](work-items/BUG-276.md) | P1 | 已有修复但待验收 | 0.68.0 | 修复 `check_interference` 零干涉误回退 AABB 与 Creo 10 跨装配缓存串读（`PRO_FIT_PART` + 窗口激活）、`poll`/`compact` 透出裁决字段并新增只读工具 `creo_check_interference`（公开工具 125→126）；单测与 Creo 10 实机（`wheel_asm` 零干涉 2.81 s + 碰撞双盒 4000.0 mm³ + 跨装配零串读）全通过。剩：Creo 9/12.4、子装配与 WorkBuddy 黑盒。 |
| [FEAT-154](work-items/FEAT-154.md) | P2 | 已有修复但待验收 | 0.68.0 | `set_material` 纯材料变更轻量化免重复全量巡检（`material_fast_path=true`，`wheel_tire` 183 特征 `native_total_ms` 56,188→1,468 ms 提速 38.3×、重载 true）并改用 `ProMaterialPropertySet` 修复更新已有材料报 `-2`；单测与 Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-152](work-items/FEAT-152.md) | P1 | 已有修复但待验收 | 0.67.0 | `hole.placement` 新增同计划 `feature_face` 与 `point_on_face`（省略 `reference1`/`reference2` 自动选正交基准面并算偏移）；单测与 Creo 10 实机同单双孔（job `9edcf1f0…`，体积 `28,159.1151 mm³` 零误差、`inline_completed=true`、重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-153](work-items/FEAT-153.md) | P1 | 已有修复但待验收 | 0.67.0 | `geometry_selector(endpoints_mm)` 空匹配返回 top 3 `nearest_candidates`，`round`/`chamfer` 新增 `expected_material_delta_mm3: {min, max}` 量级断言；单测与 Creo 10 实机（失配候选 job `31b8f9de…`、越界回滚 `a4dfffbe…`、命中通过 `f94da511…` 重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-275](work-items/BUG-275.md) | P2 | 已有修复但待验收 | 0.67.0 | `HoleOp` 离线/原生精准指槽位报错与 `creo_hole` 正反例文档、`creo_capabilities` 顶层 `callback_readiness_reason` 与三行 `manual_setup_checklist`；单测 5/5 通过。剩：WorkBuddy 黑盒复核。 |
| [DEV-125](work-items/DEV-125.md) | P1 | 已有修复但待验收 | 0.67.0 | 新增真机几何回归与分阶段毫秒测速门禁 `tools/mcp_gate.py` 及原生 `timings_ms` 阶段计时；离线与 Creo 10 实机冷/热对比 4/4 通过（热连接 `connect_ms=0`、全部重载 true）。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-150](work-items/FEAT-150.md) | P1 | 已有修复但待验收 | 0.67.0 | MCP 提交新增有界内联短等待（`inline_wait.py`，默认 12 s 消掉 `creo_get_job` 轮询）、只读/`dry_run` 跳过 `display_preview`（`preview_ms=0`）与 `creo_server_info` 版本漂移直显；单测与 Creo 10 实机（`inline_completed=true`、重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-151](work-items/FEAT-151.md) | P1 | 已有修复但待验收 | 0.67.0 | 新增常驻热连接 `creo_worker.exe daemon`（`worker_daemon.cpp`/`worker_daemon.py`，90 s 空闲休眠、`reset_generic_job_state()` 全量状态清零、无感冷启动降级）与批量同单指引收敛；Creo 10 实机 `connect_ms` 4,698→0 ms、连续单耗时 7.5→2.8 s、失败回滚跨单零串扰且重载 true。剩：90 s 自然空闲退出实测、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-146](work-items/FEAT-146.md) | P1 | 已有修复但待验收 | 0.66.0 | `creo_create_sketch` 新增 `offset` 曲线链偏置实体（`sketch_offset.py`，支持 `left`/`right`/`toward_point`/`away_from_point`、端点封口与 `R≤distance` 凹侧圆角自动收尖）；`native/generic_solid.cpp` 薄壁回转/拉伸回报 `material_side_probe`（裁剪边采样精确半径/轴向跨距）；Creo 10 实机与 WorkBuddy 黑盒（job `3143d7c4…`/`b219c435…`/`7956de03…`，轮辋 `563,238.2008 mm³`、`R=[46, 50]`，重载 true）全通过。剩：Creo 9/12.4。 |
| [FEAT-147](work-items/FEAT-147.md) | P2 | 已有修复但待验收 | 0.66.0 | `tools_attributes.py` 暴露独立工具 `creo_set_material`（公开工具 124→125），并在 `compact` 透出 `material_name`/`density_g_cm3`；Creo 10 实机与 WorkBuddy 黑盒（job `0270c96e…`/`89003739…`/`0f739754…`，钢/橡胶 `62.96 g`/`8.00 g`、装配总重 `70.96 g`、质量质心 `X=14.5096 mm`，重载 true）全通过。剩：Creo 9/12.4。 |
| [FEAT-148](work-items/FEAT-148.md) | P2 | 已有修复但待验收 | 0.66.0 | `creo_create_sketch`/`creo_update_sketch_geometry` 默认 `response_detail="compact"`（35 实体轮辋回执 25.9 KB→1,817 B）并保留 `operations_summary`/`offset_receipt`/`warnings`；`schema.py` 检测 `>180°` 圆弧（`ARC_MAJOR_SWEEP`）与轮廓自交（`SKETCH_SELF_INTERSECTION`）输出顶层 `warnings[]`；单测、Creo 10 实机与 WorkBuddy 黑盒（job `3143d7c4…`/`9e44f620…`）全通过。剩：Creo 9/12.4。 |
| [FEAT-149](work-items/FEAT-149.md) | P3 | 已有修复但待验收 | 0.66.0 | `creo_delete_feature`/`FeatureStateOp`/`native/feature_state.cpp` 支持 `purge_label=true` 释放标签并在墓碑冲突时给出 `label_blocked_reason='tombstone_of_feature_<id>'`；`model_queries.py` `counts` 拆分 `pattern_instances` 与 `native_feature_nodes`；单测、Creo 10 实机与 WorkBuddy 黑盒（job `e8a321c4…`/`59091588…`，`sk_reuse` 同名重建 + `features=17`/`pattern_instances=3`/`native_feature_nodes=14`，重载 true）全通过。剩：Creo 9/12.4。 |
| [BUG-274](work-items/BUG-274.md) | P1 | 已有修复但待验收 | 0.65.0 | `native/section_diagnostics.h` 修复薄壁旋转失败误报“必须闭合轮廓”并自动点名 `R<=offset` 退化圆弧、`compact_sections.py`/`results/limits.py` 补齐 `axis_pattern`/`revolve`/`shell` 新回执字段透出、`reconciliation_parts/actions.py` 放开仅存 `accept_live` 时的 `discard_new`、同步澄清 `envelope_basis_note` 与 `to_next`/多特征编组/单特征 dump 说明；Creo 10 实机（job `12068078…`）与 WorkBuddy 黑盒（job `64a66c0…`/`1c8e42b…`）及门禁全通过。剩：Creo 9/12.4。 |
| [BUG-273](work-items/BUG-273.md) | P0 | 已有修复但待验收 | 0.65.0 | `native/appearance.h` 将 5 个跨编译单元状态变量（`g_recolor`/`g_recolor_admission`/`g_recolor_admission_components`/`g_recolor_baseline_source`/`g_recolor_readonly`）由 `static` 改为 C++17 `inline`，彻底修复 `creo_recolor_assembly` 读到空基线死锁与重载后回读断链；Creo 10 实机（job `ca4aa1d2…`/`86391718…`）、WorkBuddy 黑盒（job `3714aec…`/`5e52982…`，双向 `abs_err=0.0`）及单测全通过。剩：Creo 9/12.4。 |
| [BUG-272](work-items/BUG-272.md) | P0 | 已有修复但待验收 | 0.65.0 | `native/generic_solid.cpp` 修复 `revolve` `sketch_points` 插入中心线触发 `autodim` 致闭合截面失真（改为 `ProSectionSolve` + 实体漂移守卫 ≤1e-4 mm 并回传 `sketch_points_axis_drift_mm`）、`schema.py` 同 plan sketch 同步预演 `python_default_microgap` 微缝吸附并补充 `snap_endpoints=true` 提示、`AxisOp` 自动归一化 `{kind:'datum_plane',label:...}` 为 `datum_feature`；Creo 10 实机、WorkBuddy 黑盒（job `07e6c977…`/`958adc0…`，漂移 `1.59e-14 mm`、重载 true）与单测全通过。剩：Creo 9/12.4。 |
| [FEAT-144](work-items/FEAT-144.md) | P0 | 已有修复但待验收 | 0.65.0 | `RevolveOp`/`creo_revolve` 补齐单侧薄壁 `thin_side`（`both`/`side_one`/`side_two`），新增独立特征删除工具 `creo_delete_feature`（封装 `feature_state`，公开工具 123→124）；Creo 10 实机、WorkBuddy 黑盒（三对照 job `0430255…`/`8e8f4f5…`/`ae47e22…` 与删特征 job `05316d6…`，重载 true）及单测全通过。剩：Creo 9/12.4。 |
| [FEAT-145](work-items/FEAT-145.md) | P1 | 已有修复但待验收 | 0.65.0 | `axis_pattern` 回传 `axis_origin_mm`/`axis_direction`/`instance_count`/`angles_deg`/`leader_has_cut` 与 `unexpected_volume_sign` 告警、`shell.remove_surfaces` 支持 `{kind:'cylinder'|'surface_filter'}` 自动展开两半圆柱并回报 `resolved_remove_surface_ids`、`creo_inspect_model` 新增 `surface_filter` 与 `compact` `primary_envelope_key`、`execute_plan(compact)` 附 `operations_summary`；Creo 10 实机、WorkBuddy 黑盒（job `958adc0…`/`dad08b9…`，重载 true）与单测全通过。剩：Creo 9/12.4。 |
| [FEAT-141](work-items/FEAT-141.md) | P0 | 已有修复但待验收 | 0.65.0 | `edge_filter` 新增 `merge_same_circle`（确定性保留最小边 ID）、U1/U2/U7 选择器报错映射提示与 U8 精确不匹配分拆建议；4 项单测与 Creo 10 实机（job `62150e30…`/`fd5e5de1…`，Ø12.7 通孔顶口 R2.0 体积 `27279.878→27243.219 mm³`，重载 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-142](work-items/FEAT-142.md) | P1 | 已有修复但待验收 | 0.65.0 | `RoundOp`/`ChamferOp`/`creo_round`/`creo_chamfer` 新增只读预演 `dry_run=true`（不改 revision/边 ID，输出 `resolved_references`/`edge_diagnostics`/`duplicate_circle_pairs`/`radius_feasibility_warnings`）与 `native/geometry.cpp` `-23` 陈旧 ID 回滚重排提示；2 项单测与 Creo 10 实机（job `6dde6d11…`/`107c9b21…`/`e7758443…`）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-143](work-items/FEAT-143.md) | P1 | 已有修复但待验收 | 0.65.0 | `native/solid_bounds.h` 为零件模式发布六向 `bounding_box_extremes`（`value_mm`/`point_mm`/`surface_id`/`source="solid_face_tessellation"`）；1 项单测与 Creo 10 实机（job `68ff456f…`，`60×40×12` 六向驻点逐轴一致）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-271](work-items/BUG-271.md) | P1 | 已有修复但待验收 | 0.65.0 | 单引用圆角失败补充 `failed_reference_index=0`/`native_error_code` 与相邻面有效宽度 `approx_width_mm` 的 `radius_too_large` 判定、`creo_capabilities` 暴露 `loft_callable_now`/`callback_free_alternative`/`autostart_config_key`、`creo_regenerate` 补装配快照语义说明；2 项单测与 Creo 10 实机（job `1b9ca212…`，R50 封闭圆边失败回滚 true）通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-270](work-items/BUG-270.md) | P2 | 已有修复但待验收 | 0.64.1 | `release_integrity.validate_release_body()` 要求发布说明同时包含源码包与种子包各自真实 sidecar SHA256，保留陌生 64-hex 拒绝；补齐单元与 CLI 无摘要负例，并在 POSTCHECK 补注 0.61.4/0.61.5/0.61.7 历史正文无摘要说明；待发版后复核。 |
| [FEAT-139](work-items/FEAT-139.md) | P1 | 已有修复但待验收 | 0.64.0 | C++ 执行入口状态守卫（Win32 互斥锁、`ProModeCurrentGet` 草绘挂起拦截、活跃模型与句柄校验及前置拒绝保护）；4 项单测与 Creo 10 实机互斥锁拦截（job `2639bea8…`，`ERR_EXECUTION_LOCKED`、`model_unchanged=true`）已通过。剩：Creo GUI 手动草绘态交互复核与 Creo 9/12.4 实机。 |
| [FEAT-140](work-items/FEAT-140.md) | P1 | 已有修复但待验收 | 0.64.0 | 独立批量 JSON IR 工具 `creo_execute_ir`（`creo-ir/1.0`、离线零副作用门禁）与 C++ `ProGeomitem` 语义解析器 `semantic_ref`（包围盒、法向量、邻接法向多重集合、曲线/边长度与 `RESOLVED`/`AMBIGUOUS`/`UNRESOLVED` 三态）；14 项单测与 Creo 10 实机（无 ID 语义选边倒圆 `79845.4862 mm³` 重载 true + 歧义 `AMBIGUOUS` 拒绝回滚）已通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [DEV-124](work-items/DEV-124.md) | P2 | 已有修复但待验收 | 0.64.0 | 复杂自由曲面/扫掠/IR 工艺配方懒加载（`creo_get_recipe` + `creo://recipes/{topic}` + 5 份独立配方文件）与默认 System Prompt 及工具描述精简；5 项单测、MCP 离线门禁（123 工具）与实机拉取已通过。剩：WorkBuddy 上下文实测。 |
| [FEAT-138](work-items/FEAT-138.md) | P1 | 已有修复但待验收 | 0.63.0 | `BSpline.through_points`（弦长参数化全局三次 B 样条插值，81 点残差 <1e-9 mm）、`Polygon`（外接/内切 3–64 边形）与 `Ellipse.rotation_deg`（非轴对齐展开为 4 段非有理三次 B 样条，规避 Creo 有理权重齐次缩放歧义）；12 项单测、Creo 10 实机三项（拱板 0.0024%、M10 六角 0.0%、30° 旋转椭圆 0.0068%，均重载 true）与 WorkBuddy 黑盒全通过。剩：Creo 9/12.4 实机。 |
| [BUG-267](work-items/BUG-267.md) | P1 | 已有修复但待验收 | 0.63.0 | `RoundOp`/`creo_round` 新增 `surface_type="full_round"`（边对 `PRO_ROUND_REF_EDGE_EDGE` 或面组 `PRO_ROUND_REF_SURF_SURF`+`REPLACE_SURFACE`，`PRO_ROUND_TYPE_FULL`，半径仅回显，另写 conic/spine per-set 元素），提交前校验单一 set/2 边/3 面/拒绝 `reference_mode` 等；Creo 10 实机圆头等厚板端头边对全圆通过（job `7521aef5…`，体积 −90.354 mm³、端带消失、重载 true），面组 `[底/顶/端带]` 全圆同报告通过（job `84206f27…`）。剩：变半径/终止条件与更多拓扑、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-268](work-items/BUG-268.md) | P1 | 已有修复但待验收 | 0.63.0 | `native/generic_round.cpp` 新增 `find_degenerate_full_round_pair`：相邻两条选中边间距≈2×size 时 `failure_class="degenerate_full_round"`，错误消息与 `round_failure.guidance` 直接给全圆重提样例；Creo 10 实机 2.54 厚圆头叶尖的 single_feature/sequential 两种模式均按预期失败并回滚（job `34a5531d…`/`2243e3c4…`）。剩：原始 P02/P03 模型、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-269](work-items/BUG-269.md) | P2 | 已有修复但待验收 | 0.63.0 | `native/solid_bounds.h` 的 `outline_vs_tessellation` 容差改为 `max(0.05, 2×target_chord_height_mm, 0.0005×最大包络)` 并发布 `tolerance_basis`；Creo 10 实机 R10 回转体 `state="consistent"`、`max_delta=0.00103`、`tolerance=0.05`。剩：弦高 0.05/0.0888 原误报现场、真实超差、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-132](work-items/FEAT-132.md) | P1 | 已有修复但待验收 | 0.63.0 | `circular_edge` selector 新增 `circle_policy="largest_arc"`（仅 `full_circle=true`）：被打断的整圆选包角最大弧并回执 `selected_sweep_deg`/`total_sweep_deg`/`partial_circle`；Creo 10 实机 336.93° 打断盘缘选 168.46° 弧建 R1（job `ca425596…`，体积 −12.455 mm³、重载 true），不传策略仍严格拒绝（job `6ab7027d…`）。剩：R12.7/331.93° 原案、`union` 多弧、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-133](work-items/FEAT-133.md) | P1 | 已有修复但待验收 | 0.63.0 | `geometry_deviation.entity_input_lengths` + `SketchOp`/`SketchGeometryOp` 派生 `input_precision_tolerance_mm`（三位小数→5e-4 mm，下限 1e-5），原生以 `tolerance_source="input_precision"` 采用，显式值优先；Creo 10 实机三位小数三点弧通过（偏差 1.0858e-4），显式 1e-5 仍拒绝（job `bafc2952…`/`45dd08b0…`）。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-134](work-items/FEAT-134.md) | P1 | 已有修复但待验收 | 0.63.0 | `creo_reconcile_model` 在仅 `abandon_new` 可用的新件保护态暴露 `discard_new`，`apply` 以同一原生擦除路径一步执行并记录 `requested_action`；离线单测通过，实机需“回滚未完成”现场，Creo 10 与 WorkBuddy 黑盒未验。 |
| [DEV-122](work-items/DEV-122.md) | P2 | 已有修复但待验收 | 0.63.0 | `creo_get_job` 新增 `detail="summary"`（无 operations），`compact/poll` 的 `sections` 接受 `component_bounds`/`component_cylindrical_axes` 并从完整巡检 sidecar 读取，`items_hint` 与实际路径对齐；Creo 10 实机 job `7521aef5…` 的 summary 返回 volume/bbox/save-reload，2 部件装配 job `f42b4b7e…` 的 compact `component_bounds` 两个实例盒与 full 逐盒一致。剩：WorkBuddy 黑盒与 compact 预算跨页压测。 |
| [DEV-123](work-items/DEV-123.md) | P2 | 已有修复但待验收 | 0.63.0 | `references.reference_capabilities` 与 `docs/REFERENCE_SYNTAX.md` 补全 round `edge_filter` 批量取边、`point_mm` 曲线边匹配、`circle_policy`、`full_round`、`cut_scope` 1–100 多实体配方与三套容差作用顺序；离线文档门禁通过，示例已在 Creo 10 实机路径使用，WorkBuddy 黑盒未验。 |
| [BUG-260](work-items/BUG-260.md) | P1 | 已有修复但待验收 | 0.62.1 | `blend_callback.py` 保留 `service_source_changed` 专属重启指引并为 `callback_advisory(..., source_changed=True)` 收敛为 `unknown/service_source_changed/restart_mcp_service`，`tools_service.creo_session_status()` 与 `creo_callback_status()` 共用 `_source_fingerprints() != _LOADED_FINGERPRINTS` 判定源；单测、WorkBuddy 黑盒一致性核验与全量 `dev_check` 通过，待 Creo 9/12.4 验收。 |
| [BUG-263](work-items/BUG-263.md) | P1 | 已有修复但待验收 | 0.62.2 | `edge_filter` 新增 `expected_count_mode=closest`（配 `near_point_mm`，exact 保持默认）与不匹配逐边长度/端点摘要、matches 落盘回执；单测与 Creo 10 实机（exact mismatch 摘要 + closest 近点选 4 顶孔口）通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [BUG-264](work-items/BUG-264.md) | P1 | 已有修复但待验收 | 0.62.2 | `native/generic_round.cpp` sequential 失败复用逐 reference 探测：错误消息指明失败 `reference_index`、确认唯一失败边并给 `skip_failed` 重试指引，`round_failure` diag 带 `reference_probe`；Creo 10 实机（接缝圆 R3 失败 + 探测文案）通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [FEAT-130](work-items/FEAT-130.md) | P1 | 已有修复但待验收 | 0.62.2 | round/chamfer 新增 `on_reference_failure="skip_failed"`（默认 `fail_all` 不变）：sequential 逐条尝试保留成功边，回执 `degraded=true` + `skipped_reference_count` + `failed_references`，全部失败仍整单失败；Creo 10 实机（1 跳过 2 保留、重载 true）与单测通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [BUG-265](work-items/BUG-265.md) | P2 | 已有修复但待验收 | 0.62.2 | round `reference_mode` 接受 `"batch"` 别名归一化为 `single_feature`，原 batch 非法值拒绝路径不再触发（ops 判别分支与分支级单句错误为既有能力）；单测与 Creo 10 实机（batch 建成 R2）通过，待 WorkBuddy 黑盒验收。 |
| [FEAT-131](work-items/FEAT-131.md) | P2 | 已有修复但待验收 | 0.62.2 | `inspection_summary` 新增 `round_chamfer_inventory`（`model_queries.py` 从 native features dimensions 派生：特征级半径/距离/角度、`scale_to_mm` 换算、active 聚合计数、装配 not_applicable、400 项截断）；单测与 Creo 10 实机（R2×1/R3×2/chamfer 2.54×45 聚合）通过，待 WorkBuddy 黑盒验收。 |
| [BUG-266](work-items/BUG-266.md) | P3 | 已有修复但待验收 | 0.62.2 | `native/generic_inspection.cpp` `inspect_edge()` 补 `length_mm`（直线=端点距、弧=r×扫角，与 selector 口径一致）与圆弧 `curve_radius_mm`，单位未知不输出；Creo 10 实机（圆弧 25.13/8.00、直边 120.00）与单测通过，待 WorkBuddy 黑盒验收。 |
| [DEV-121](work-items/DEV-121.md) | P3 | 已有修复但待验收 | 0.62.2 | `capability_pages.py` 分页预算 section 感知（`SECTION_PAGE_BYTES` references=4×32KiB，其余 32KiB 不变），`_metadata` 按 section 广告 `page_bytes`；单测与离线整读（11 条引用语法单页 complete）通过，待 WorkBuddy 黑盒验收。 |
| [BUG-261](work-items/BUG-261.md) | P1 | 已有修复但待验收 | 0.62.1 | `native/generic_round.cpp` 失败诊断新增 `failure_class`（`tangent_intersection`/`radius_too_large`/`kernel_rejected`）、`adjacent_surface_ids` 与替代建议；`native/geometry_selectors.cpp` 为 `full_circle=true` 部分圆弧补充 `ProEdgeXyzdataEval` 精确端点坐标、为 `point_mm` 空匹配补充 `nearest_distance_mm` 与最近 3 条候选边；Creo 10 实机（job `2bb24c3d…`/`14a76996…`/`82f1a037…`）、WorkBuddy 黑盒（job `88609365…`/`3286d08b…`）与全量 `dev_check` 通过，待 Creo 9/12.4 验收。 |
| [BUG-262](work-items/BUG-262.md) | P2 | 已有修复但待验收 | 0.62.1 | `native/sketch_coordinates.cpp` 坐标偏差拒绝追加 `geometry_tolerance_mm` 提示、`capabilities` 在 `sketch_dimensioning.principal_planes` 集中暴露 `XY`/`XZ`(`normal=[0,-1,0]`)/`YZ` 三元组、`creo_boolean_bodies` 文档明确无 `union_keep_bodies` 模式；单测、WorkBuddy 黑盒与全量 `dev_check` 通过。 |
| [BUG-257](work-items/BUG-257.md) | P1 | 已有修复但待验收 | 0.62.0 | `native/generic_solid.cpp` 补齐 Solid Cut 必填 `PRO_E_FEAT_FORM_IS_THIN`/`PRO_E_STD_MATRLSIDE`，零去料时回读 `ProFeatureStatusGet` 区分内核再生失败（`feature_regeneration_failed`/`created_feature_status`）与普通空切，`cut_geometry_context.py` 修正 `direction="symmetric"` 自相矛盾建议与 `depth_type="symmetric"` 笔误；Creo 10 实机（job `048c9f16…`、`1510b62c…`）、WorkBuddy 黑盒（job `2f11105c…`、`cfe1b081…`）与全量 `dev_check` 通过，待 Creo 9/12.4 验收。 |
| [FEAT-129](work-items/FEAT-129.md) | P1 | 已有修复但待验收 | 0.62.0 | 新增只读点在实体内与射线材料区间探测工具 `creo_probe_points`（`native/point_probe.cpp`，基于 `ProSolidRayIntersectionCompute`，1–64 点三倾斜射线多数投票 + 可选 `direction` 输出 `material_intervals_mm`），公开工具 120→121；Creo 10 实机（job `c6e1f02c…`、`e83bf0ec…`）、WorkBuddy 黑盒（job `8d11a96e…`）与全量 `dev_check` 通过，待 Creo 9/12.4 验收。 |
| [BUG-258](work-items/BUG-258.md) | P2 | 已有修复但待验收 | 0.62.0 | `feature_state.py` `validate_plan()` 追踪同 plan 更早 op 创建的标签及其状态，放行同 plan 创建+删除/抑制/恢复（仍拦截重复删除与直接恢复未抑制特征）；Creo 10 实机（job `fc1dd04e…`）、WorkBuddy 黑盒（job `c7efac6e…`，体积恢复 `1,000,000.000 mm³`，重载 true）与全量 `dev_check` 通过，待 Creo 9/12.4 验收。 |
| [BUG-259](work-items/BUG-259.md) | P2 | 已有修复但待验收 | 0.62.0 | `poll_job()` 去重重复 `inspection`/`inspection_summary`、`compact_sections` 对 `operations_result` 引导至 `sections=["operations"]`、`update_check` 本地超前文案列出双版本号，并对齐 `creo_execute_plan`/`creo_round`/`creo_new_loft_part`/`creo_inspect_model` 文档描述；WorkBuddy 黑盒（poll 去重、section 引导与 4 处描述）与全量 `dev_check` 通过。 |
| [BUG-253](work-items/BUG-253.md) | P1 | 已有修复但待验收 | 0.61.7 | `plan_mirror.py` 在 `adapt_mirrored_extrudes`/`adapt_feature_mirrors` 发生二维反射（`flip_u ^ flip_v`）时自动互换 `thin_side`（`side_one` ↔ `side_two`）并记录 `flipped_thin_side=true`；Creo 10 实机（`5ee8f673…`/`f9801a20…`）、WorkBuddy 黑盒（`e08abb44…`/`440eb60e…`，Y `[-6900,+6900]`、`4,000,000→3,600,000 mm³`，重载 true）与单测通过，待 Creo 9/12.4 验收。 |
| [BUG-254](work-items/BUG-254.md) | P3 | 已有修复但待验收 | 0.61.7 | `native/generic_verify.cpp` 在种子放样端面未到达报错附带实测/请求 Z 区间，`generic_bridge._loft_arc_failure_diagnostics()` 在放样失败时扫描 `loft_seed`/`seed_binding`/`loft` 截面 `>180°` 反绕弧并输出截面/实体/扫角与 `dir=-1 vs dir=1` 提示；WorkBuddy 黑盒（job `96d541f0…`，`measured Z=[-5.33e-15, 30]` + `bow_arc2 348.0 deg`）与单测通过，待 Creo 9/12.4 验收。 |
| [BUG-255](work-items/BUG-255.md) | P3 | 已有修复但待验收 | 0.61.7 | 修复 `capability_pages._session_verified_path()` 改用 `Path(bridge.ROOT) / "build"`、补充 `_FAMILY_OPERATION_ALIASES` 操作→家族映射并在 `runtime_callable_summary` 暴露 `verified_in_session_ops`；Creo 10 实机与 WorkBuddy 黑盒（job `5f25dd08…` 后返回 `verified_in_session_count=2`、`["sketch_dimensioning", "surface_solid"]`、`["extrude", "sketch"]`）及单测通过，待 Creo 9/12.4 验收。 |
| [BUG-256](work-items/BUG-256.md) | P2 | 已有修复但待验收 | 0.61.7 | `validation_errors.py`（`ValidationMCPServer.call_tool` + `operation_validation_error`）与 `schema.validate_operations()` 在多操作计划校验报错行末尾追加 `[label='...']`；WorkBuddy 黑盒（精确返回 `operations[1]... [label='wing_pos']` 且未创建作业）与单测通过，待 Creo 9/12.4 验收。 |
| [BUG-250](work-items/BUG-250.md) | P1 | 已有修复但待验收 | 0.61.5 | 薄壁拉伸（`thin`）多条开放链在 Python 预检（`THIN_MULTIPLE_OPEN_CONTOURS`）与原生诊断（`native/generic_sketch.cpp`）中均明确提示单链要求与拆分方法，不再误报“非闭合轮廓”；Creo 10 实机（job `b8cfed70…`）、WorkBuddy 黑盒（job `2d1a4b85…`）与单测通过，待 Creo 9/12.4 验收。 |
| [BUG-251](work-items/BUG-251.md) | P2 | 已有修复但待验收 | 0.61.5 | `validate_operations()` 对 `endpoint_policy="weld"` 同步预演可焊缝隙并在 `prepare_operations()` 中补齐 `line-arc` 受限吸附，消除 `[near_tolerance]` 拒绝与 weld 建议自相矛盾（保留不同圆心 `arc-arc` 须显式 `snap_endpoints=true`）；Creo 10 实机（job `881b0e8b…`）、WorkBuddy 黑盒（job `87301982…`，体积 `78,539.816 mm³`，重载 true）与单测通过，待 Creo 9/12.4 验收。 |
| [BUG-252](work-items/BUG-252.md) | P3 | 已有修复但待验收 | 0.61.5 | `native/generic_refs.cpp` `require_scopable_body()` 在 `F08_SCOPE_RESOLVE_FAILED` 报错中直接回传请求 ID 与 `available_body_ids=[...]`；Creo 10 实机（job `3e407662…`）与 WorkBuddy 黑盒（job `384663f9…`，回传 `available_body_ids=[51]`）通过，待 Creo 9/12.4 验收。 |
| [FEAT-127](work-items/FEAT-127.md) | P2 | 已有修复但待验收 | 0.61.5 | `ExtrudeOp`/`creo_extrude`/`native/generic_solid.cpp` 新增原生薄壁偏移侧 `thin_side`（`both` / `side_one` / `side_two`，对应 `PRO_EXT_MATERIAL_BOTH_SIDES`/`SIDE_ONE`/`SIDE_TWO`）并回传 `thin_side`；Creo 10 实机与 WorkBuddy 黑盒三对照（Y `[-10,+10]`/`[0,+20]`/`[-20,0]`，体积均 `20,000.00 mm³`，重载 true）与单测通过，待 Creo 9/12.4 验收。 |
| [FEAT-128](work-items/FEAT-128.md) | P1 | 已有修复但待验收 | 0.61.5 | 常驻回调新增显式 opt-in `allow_resident_callback_autostart`（默认 `false` 保持 `delay_start true`，显式 `true` 在 `protk.dat` 写 `delay_start false` 并落盘元数据）及引导提示；单测与 WorkBuddy 黑盒引导文案验收通过，待 Creo 10 冷启动实机验收。 |
| [FEAT-126](work-items/FEAT-126.md) | P2 | 已有修复但待验收 | 0.61.4 | `extrude` 新增原生 `depth_type="to_next"`（`PRO_EXT_DEPTH_TO_NEXT`）与方向二 `depth2_type="to_next"`（`PRO_EXT_DEPTH_FROM_NEXT`）、未指定 `scope` 的 `to_next` 切除自动绑定默认实体及特征树回读，支持一侧盲拉拔模、另一侧自动贴合下一个相交面；已通过 Creo 10 实机与 WorkBuddy 黑盒验收，待 Creo 9/12.4 验收。 |
| [BUG-249](work-items/BUG-249.md) | P1 | 已有修复但待验收 | 0.61.4 | `native/mirror_draft_sweep.cpp` 在 `sweep()` 截面求解/自动标注失败时释放元素树并输出含 `trajectory`、`profile` 实体数及 `>180°` 反绕弧（`dir=-1` vs `dir=1`）检查指引的诊断消息，消除裸 `AutodimensionSketch -1` 误导；已通过 Creo 10 实机与 WorkBuddy 黑盒正反例验收，待 Creo 9/12.4 验收。 |
| [BUG-248](work-items/BUG-248.md) | P0 | 已有修复但待验收 | 0.61.3 | 修复 WorkBuddy 宿主下同步通道 `-4`（`desktop_worker` 支持经 `parametric.psf` 路径安全恢复许可而不落盘秘钥、`session_probe` 传 `psf_path`、`session_models`/`session_assembly`/`session_erase` 报 `-4` 自动经 Explorer 重试）、`native/loft_mode.cpp` 窗口激活等待 1000→5000 ms + 500 ms 温和重试消除首放样 `-8` 竞态，以及零去料 B 样条/缺失目标实体诊断；WorkBuddy 黑盒四步复验已全过（无 `-4`/`-8`），待 Creo 9/12.4 验收。 |
| [BUG-247](work-items/BUG-247.md) | P1 | 已有修复但待验收 | 0.61.3 | `creo_startup.py` `_drive()` 保留 `total_deadline`，在循环中途调用 `launch_creo()` 成功后将连接 `deadline`/`_phase_deadline` 顺延为 `min(total_deadline, max(deadline, now + settings.timeout))`，修复旧会话探测耗尽预算后刚拉起新 Creo 只剩 ~1 s 探针即报 `probe_timeout` 诱导客户端反复重启的问题；新增 `tests/unit/test_bug247_startup_post_launch_budget.py` 3 项回归单测，待 Creo 9/12.4 与自然超时现场复验。 |
| [DEV-117](work-items/DEV-117.md) | P2 | 已有修复但待验收 | 0.61.1 | 完成优化计划 Phase 1：整合 `BUG-243` 并清理本地旧分支、执行 `git gc` 回收 30.17 MiB 碎片、新增 `tools/cleanup_local_artifacts.py`（默认 `--dry-run` + 用户模型硬保护）及单测、清理 `build/` 13 项历史测试产物（15.99 MB）、盘点 `models/`（保护 900 具名模型 / 标出 562 测试模型），并落盘 `docs/development/OPTIMIZATION_PLAN.md`；随 0.61.1 合入 `main` 发版。 |
| [BUG-246](work-items/BUG-246.md) | P1 | 已有修复但待验收 | 0.61.0 / 0.61.1 / 0.61.2 | WorkBuddy 黑盒已验 MCP-3/7/8 并修复 `creo_create_sketch` 丢字段；剩 `feature_state`、`rotation_matrix`、`-36`/`creo_new_sheetmetal`/MCP-9 黑盒与 Creo 9/12.4。 |
| [FEAT-125](work-items/FEAT-125.md) | P1 | 已有修复但待验收 | 0.61.0 | 2026-12-06 0.59.0 实建能力补齐已实现并通过 Creo 10 实机 `tools/live_tests/test_bug246_feat125_live.py` 4/4 保存重载验收（`sheetmetal_flange(bend_position="bend_outside")` 41 mm 毛坯直出 `X=-24.405`、`sheetmetal_bend(dry_run=True)` 零污染输出 `bend_effect`/`bend_allowance_mm`、`sheetmetal_attached_wall(profile=...)` 梯形增重 1000.0 mm³、`round` `edge_filter` 圆边批量选边）；待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [BUG-245](work-items/BUG-245.md) | P1 | 已有修复但待验收 | 0.60.1 | `adapt_feature_mirrors` 支持链式引用多特征镜像标签、同计划 `geometry_selector` 圆角/倒角镜像（先拉伸后修饰）及不可展开实体特征提交前报错；`geometry_selectors.cpp` 过滤圆孔接缝顶点处的内部圆柱接缝边并补充 `full_circle` 提示；`model_queries.py` 开放 `component_bounds`/`component_cylindrical_axes` 分页 section；Creo 10 实机 `tools/live_tests/test_bug245_hexapod_fixes.py` 与全量 `dev_check` 通过，待 WorkBuddy 黑盒验收。 |
| [BUG-244](work-items/BUG-244.md) | P1 | 已有修复但待验收 | 0.60.1 | `ProSectionSolveRigid` 前置采样并移除导致 Creo 10 崩溃的多余 `ProSectionAutodim`、`profile_dimensioning_choice` 在 `auto` 下纳入 `arc` 消除 `5.025->5.030` 舍入、挂死会话下 `force_new_session` 支持 `connection_failed`/`probe_timeout`；Creo 10 实机 `tools/live_tests/test_bug244_gripper_fixes.py` 与全量 `dev_check` 通过，待 WorkBuddy 黑盒验收。 |
| [BUG-243](work-items/BUG-243.md) | P2 | 已有修复但待验收 | 0.61.1 | `release_integrity._LINK_PATTERN` 支持一层嵌套标签（`[[MCP-P10-01]](../x.md)`），新增嵌套断链、越出包根与正常放行 3 项单测；0.59.0 发布说明 4 个嵌套链接（门禁匹配 6→10）纳入校验且 0 问题，随 0.61.1 发版。 |
| [BUG-237](work-items/BUG-237.md) | P1 | 已有修复但待验收 | 0.57.0 | 实体 `loft` 放开任意平行截面（XY/YZ/XZ/自定义平行面）且沿法向单调、原生闭合/零面积预检与面板主动取消、包围盒与侧边顶点对应防扭曲后验（`LOFT_TWIST_DETECTED`）；Creo 10 YZ 实机放样（`37333.33 mm³`、`crossed=0`）与单测通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [BUG-238](work-items/BUG-238.md) | P1 | 已有修复但待验收 | 0.57.0 | `plan_file` 对象包装报 `PLAN_FILE_NOT_ARRAY` 且入口转 `ToolError`、再生失败拼接特征名与原因、`feature_state` 默认 `include_dependencies=true`、`inspect_model(section="features", label=...)`、亚微米圆弧焊接与 panel 多曲线预检；Creo 10 实机与单测通过，待 WorkBuddy 黑盒验收。 |
| [BUG-239](work-items/BUG-239.md) | P2 | 已有修复但待验收 | 0.57.0 | 原生质量属性 `PRO_MP_DENS_DEFAULT` 失败回退 `ProSolidMassPropertyGet` 并输出完整 `inertia` 张量（`about_cg`/`about_csys`/`principal_moments`/`principal_axes`）；`sweep` 截面坐标系文档化与求解顶点偏差校验（`SWEEP_PROFILE_DEVIATION`）；Creo 10 实机立方体惯性张量（`16.6667 g·mm²`）与 `+Y` 扫描通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [FEAT-117](work-items/FEAT-117.md) | P1 | 已有修复但待验收 | 0.57.0 | 切除作用域 `scope.body_ids` 支持最多 100 实体（`ProElementReferencesSet`/`Get`）；同计划特征级镜像自动展开（含链式镜像）与原生 `quilt_feature` 安全解析、`inspect quilts` 暴露 `id`/`name`；Creo 10 实机多实体切除与特征/曲面镜像通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [BUG-240](work-items/BUG-240.md) | P2 | 已有修复但待验收 | 0.59.0 | 监视器支架七项修复已交付并通过 Creo 10 材质/`into_material`/空托管擦除实机；待 WorkBuddy 黑盒与 Creo 12.4。 |
| [FEAT-120](work-items/FEAT-120.md) | P2 | 已有修复但待验收 | 0.59.0 | 装配级几何审计（缺口文档 5.5）四项范围已交付：逐实例世界包围盒 `component_bounds`、极值反查 `bounding_box_extremes`（数值/网格点/实例/`surface_id`）、包络自洽 `envelope_consistency`、世界坐标圆柱面轴 `component_cylindrical_axes`（半径/单位轴/原点/面跨距，逐实例变换，上限 512）与 `native_outline_mm`/`outline_vs_tessellation` 三口径对照；摘要只带计数与极值。Creo 10 实机三实例装配与 46 实例只读反查通过（46 实例发布 205 条轴、未截断，极值仍反查到 76/127/172/175，原生轮廓与 tessellation `consistent`、delta 0.042894 mm）；带孔装配 4 条轴（R5、跨距 6、两个实例原点各自变换正确）、原生轮廓 delta 0；待 WorkBuddy 黑盒与 Creo 9/12.4 复测。 |
| [FEAT-118](work-items/FEAT-118.md) | P2 | 已有修复但待验收 | 0.57.0 | 对称带拔模自动拆两段拉伸与圆角自交预检（`DRAFT_FILLET_SELF_INTERSECTION`）、同草图相接闭合多边形自动 2D 并集（`contour_union.py`）、轻量 `status` 视图（<1 KB）、`round` 集合链标记 `solving_mode` 及装配副本磁盘口径；Creo 10 实机与单测通过，待 WorkBuddy 黑盒验收。 |
| [BUG-235](work-items/BUG-235.md) | P2 | 已有修复但待验收 | 0.56.0 | `Arc` 校验对 `start_deg`/`end_deg`/`direction`/`clockwise`/`ccw` 直接建议 `start_angle`/`end_angle`/`dir`，字典 `plane.reference` 报错补充 `"XY"|"XZ"|"YZ" + offset` 快捷写法提示；单测通过，待 WorkBuddy 黑盒验收。 |
| [BUG-236](work-items/BUG-236.md) | P3 | 已有修复但待验收 | 0.60.0 | `creo_get_job` 新增显式轻量轮询 `detail="poll"`：compact 去掉 `runner_identity`、`budgets.watch_files`、`full_detail_hint` 与显式 sections 时的 `omitted_sections`，保留 revision、失败坐标、recovery、rollback、saved-reload 证据及 timeout/stall 预算。同一运行中/成功/失败/unknown 记录实测 1,331→903、21,046→20,618、14,137→13,708、4,309→3,879 B；单测与 Creo 10 实机通过，待 WorkBuddy 黑盒验收。 |
| [BUG-242](work-items/BUG-242.md) | P1 | 已有修复但待验收 | 0.60.0 | 六项已全部交付：P10/P11 刚体求解、#4 共点弧诊断与显式重定圆心、#3 插值样条标注提示/有界自动标注、#5 可恢复归档、#6 位姿分页与 `detail="poll"`。Creo 10 实机 P10/P11、#4、#3、#5 装配归档保存重载与 #6 38 实例/轮询字节均通过；待 WorkBuddy 复测。 |
| [FEAT-122](work-items/FEAT-122.md) | P2 | 已有修复但待验收 | 0.60.0 | 首期归档/恢复已交付（`creo_set_model_archived`：默认隐藏、显式列出、按 ID 可读、旧游标失效、新引用拒绝）；9 项单测与 Creo 10 实机装配保存重载、文件 SHA256/revision 不变、恢复后再引用通过；并发压力与物理删除不在本期；待 WorkBuddy 复测。 |
| [BUG-230](work-items/BUG-230.md) | P1 | 已有修复但待验收 | 0.56.0 | `axis_pattern`/`linear_pattern` 纳入 `material_op` 回传 `volume_before_mm3`/`volume_after_mm3`/`volume_delta_mm3`/`regen_method`，`identical` 产生 `~count*V` 时输出 `non_merged_overlap_warning`，schema 与工具说明明确 `general` 合并语义；Creo 10 实机（`f508a13c`/`f314f3bd`/`f767c182`）与单测通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [BUG-231](work-items/BUG-231.md) | P1 | 已有修复但待验收 | 0.56.0 | `generic_round` 新增 `ScopedSelectorInspectionCache` 一次性预解析全部 `geometry_selector`（消除多组 48× 重复全量巡检）、`probe_round_references` 补阶段心跳、`RoundOp`/`creo_round` 新增 `reference_mode="sequential"`；Creo 10 实机 4 边串行圆角（`82320a96`，9.63 s，`-231.770 mm³`）与单测通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [BUG-232](work-items/BUG-232.md) | P1 | 已有修复但待验收 | 0.56.0 | `full_circle: true` 严格校验命中同圆弧总包角 ≥359°，截断弧直接拒收并列实测包角/弧长与周长对比，命中时回显 `length_mm`/`sweep_deg`/`is_closed`/`is_full_circle`；Creo 10 实机（`5d80d0b0` 整圆通过、`f389ba78` 321.06° 截断弧拒绝）通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [BUG-233](work-items/BUG-233.md) | P2 | 已有修复但待验收 | 0.56.0 | `revolve` 缺显式轴且草图无构造中心线时在 Python 预检与 C++ 原生均直接报 `REVOLVE_AXIS_MISSING` 并给添加 `centerline` 或显式 `axis` 指引；单测通过，待 WorkBuddy 黑盒验收。 |
| [BUG-234](work-items/BUG-234.md) | P2 | 已有修复但待验收 | 0.56.0 | 提交回执与 compact 投影补 `operations_received`/`operations_accepted`，`creo_execute_plan` 文档明示 200 操作硬上限与 `feature_state`/`linear_pattern`/`axis_pattern`/`mirror` 单行示例；Creo 10 4-op 实机（`f508a13c`）与单测通过，待 WorkBuddy 黑盒验收。 |
| [FEAT-115](work-items/FEAT-115.md) | P2 | 已有修复但待验收 | 0.56.0 | `assemble_component`/`component_placement` 新增显式 `rotation_input="orthonormalize"`（仅对残差 ≤1e-3 的右手矩阵做 Gram-Schmidt 并回传 `orthonormalized` 指标，默认 `as_given` 严格 1e-7 不变）；Creo 10 实机装配（`b454e952`，1.17e-6→2.22e-16）与单测通过，待 WorkBuddy 黑盒与 Creo 9/12.4 验收。 |
| [FEAT-116](work-items/FEAT-116.md) | P2 | 已有修复但待验收 | 0.56.0 | 新增独立工具 `creo_linear_pattern`（公开工具 117→118）；Creo 10 实机 3 孔线性阵列（`f767c182`，`-1570.8 mm³`）与单测通过，待 WorkBuddy 黑盒验收。 |
| [BUG-225](work-items/BUG-225.md) | P2 | 已有修复但待验收 | 0.55.1 | `BLEND_CALLBACK_SETUP_REQUIRED` 内置种子列表更新为 12 枚（`2/3/4/5/6 straight & 2/3/4/5/6/7/8 smooth`）并补无回调多零件装配提示（`creo_new_loft_part` + `creo_new_assembly` + `assemble_component`）；Creo 10 实机与单测通过，待 WorkBuddy 黑盒核对。 |
| [BUG-226](work-items/BUG-226.md) | P1 | 已有修复但待验收 | 0.55.1 | `extrude draft_angle` 补齐中性面/正外扩负内缩/`2*delta`/椭圆曲率半径描述，新增提交前 `_check_draft_collapse` 预检（圆/椭圆 `b^2/a`/矩形/槽口/多边形退化以 `DRAFT_COLLAPSES_SECTION` 拒绝并附最大安全角）；Creo 10 圆锥台公式实证、椭圆退化拒绝与 `-2.0°` 安全角实建（`64a183c9…`）及单测通过，待 WorkBuddy 黑盒核对。 |
| [BUG-227](work-items/BUG-227.md) | P2 | 已有修复但待验收 | 0.55.1 | `SketchOp.plane` 与 `creo_create_sketch` 补齐平面支撑默认 `u_axis`/`v_axis` 确定性推导及双轴显式锁定规则；Creo 10 实机 15° 斜壁一次性贴出 3 块窗片（`48186c84…`，体积精确 +72,000,000 mm³）与单测通过，待 WorkBuddy 黑盒核对。 |
| [BUG-228](work-items/BUG-228.md) | P1 | 已有修复但待验收 | 0.55.1 | `creo_new_loft_part` 截面预检提前执行 `endpoint_welding.prepare_operations`（`snap_endpoints=true` 省略 `closure_tolerance_mm` 时自动按 `2*max_endpoint_move_mm` 搜索配对、`weld` 同步放宽闭合预检），`profile_checks` 分支顶点补合并外轮廓提示；Creo 10 实机 `0.005 mm` 缝隙放样吸附建成（`90198a36…`）与单测通过，待 WorkBuddy 黑盒核对。 |
| [BUG-229](work-items/BUG-229.md) | P3 | 已有修复但待验收 | 0.55.1 | `b_spline_cut_approximation_segments` 补 24–64 分段建议；`creo_get_job` 补 ≥200 特征二次轮询与 `sections=[]` 裁掉 `inspection_summary` 说明；Creo 10 实机 24 段 Bezier 切除（`2f8b38c1…`）与 `sections` 校验及单测通过，待 WorkBuddy 黑盒核对。 |
| [BUG-221](work-items/BUG-221.md) | P2 | 已有修复但待验收 | 0.55.1 | `extrude mode="add"` 不支持 `depth_type="through_all"` 且 schema 无说明：`ExtrudeOp.depth_type`/`direction`/`depth` 描述已写明 `through_all` 仅限 `cut`、`symmetric` 时 `depth` 为总深，校验错误附 `blind + symmetric` 改法；全量单测与 Creo 10 实机（含机械爪 16 零件与对称盲深改法建模）通过，待 WorkBuddy 黑盒核对 `tools/list` 与错误文本。 |
| [BUG-222](work-items/BUG-222.md) | P2 | 已有修复但待验收 | 0.55.1 | `sketch endpoint_policy="weld"` 与 `max_endpoint_move_mm` 耦合无描述：两字段描述已写明依赖与 0.01–0.05 mm 推荐量级，错误文本同步；全量单测与 Creo 10 实机通过，待 WorkBuddy 黑盒核对。 |
| [BUG-223](work-items/BUG-223.md) | P2 | 已有修复但待验收 | 0.55.1 | `creo_list_components` 非法 `fields` 的 `ValueError` 未转 `ToolError` 被 SDK 掩码：已改经 `invoke`，错误回传 `unknown component field(s)` + 全部可用 key，`translation`/`rotation_matrix` 附 `transform` 投影提示，描述补字段词表与 `limit` 上限/32 KiB 预算语义；全量单测与 Creo 10 实机通过，待 WorkBuddy 黑盒核对。 |
| [BUG-224](work-items/BUG-224.md) | P3 | 已有修复但待验收 | 0.55.1 | `creo_get_job(detail="full")` 分页摘要缺 `saved_file_reloaded_and_verified`：`job_pages._summary` 在 `result` 含该键时每页顶层回传，与 instructions 口径一致；全量单测与 Creo 10 实机分页通过，待 WorkBuddy 黑盒核对。 |
| [FEAT-112](work-items/FEAT-112.md) | P3 | 已有修复但待验收 | 0.55.1 | `rotation_matrix` 低精度姿态表客户端 Gram–Schmidt 正交化示例：补 schema/能力表/`creo_execute_plan` 文档（x 归一化、y 去 x 分量、z = x×y），不改 1e-7 准入；全量单测与 Creo 10 实机 49 实例机械爪装配通过，待 WorkBuddy 黑盒核对描述。 |
| [BUG-216](work-items/BUG-216.md) | P1 | 已有修复但待验收 | 0.54.1 | `geometry_selector(point_mm)` 已支持 `edge_near_polylines`/`curve_points` 样条边匹配；Creo 10 实机 `test_bug216_218` 正交纺锤交线 `R177.8` 圆角（job `3d334d2a…`, `saved_file_reloaded_and_verified=true`）通过；待 Creo 9/12.4 与 WorkBuddy 黑盒验收。 |
| [BUG-218](work-items/BUG-218.md) | P2 | 已有修复但待验收 | 0.54.1 | `datum_feature` 解析已支持系统默认基准面名 `RIGHT`/`TOP`/`FRONT` 回退；Creo 10 实机 `test_bug216_218` 直接用 `RIGHT`+`FRONT` 创建 `y_axis`（job `f1db7e76…`, `saved_file_reloaded_and_verified=true`）通过；待 WorkBuddy 黑盒验收。 |
| [FEAT-105](work-items/FEAT-105.md) | P1 | 已有修复但待验收 | 0.54.2 | 草图 `Arc` 支持端点坐标构造（`center + start + end + dir`），并明确 `reorder_features` 已纳入 `execute_plan` 与 `mirror` SDK 边界；Creo 10 实机与单测通过，待 Creo 9/12.4 与 WorkBuddy 验收。 |
| [FEAT-106](work-items/FEAT-106.md) | P1 | 已有修复但待验收 | 0.55.0 | 草图新增 `rounded_rectangle`/`slot` 快捷原语、`creo_new_loft_part` 支持 `response_detail="compact"`、`ExtrudeOp` 新增 `b_spline_cut_approximation_segments`、回调 `service_source_changed` 明确区分重启 MCP；Creo 10 专项与简易护卫舰全流程实测通过，待 Creo 9/12.4 与 WorkBuddy 黑盒验收。 |
| [FEAT-107](work-items/FEAT-107.md) | P1 | 已有修复但待验收 | 0.55.0 | `ExtrudeOp`/`creo_extrude` 新增原生 `draft_angle`（`PRO_E_EXT_COMP_DRFT_ANG`）并回读 `draft_enabled`/`effective_draft_angle_deg`；Creo 10 专项及护卫舰驾驶室 +15°/桅杆 -15°&-7.5°/艉部附件 +5°&-12° 实测通过并保存重载，待 Creo 9/12.4 与 WorkBuddy 黑盒验收。 |
| [FEAT-108](work-items/FEAT-108.md) | P1 | 已有修复但待验收 | 0.55.0 | `ExtrudeOp` 新增 `mirror_plane`（`XY`/`XZ`/`YZ`）计划层对称镜像展开，绕过 `ProMirror.h` 不支持 `PRO_FEATURE` 限制；Creo 10 专项与护卫舰 11 组对称特征实测通过并保存重载，待 Creo 9/12.4 与 WorkBuddy 黑盒验收。 |
| [FEAT-109](work-items/FEAT-109.md) | P2 | 已有修复但待验收 | 0.55.0 | 新增单零件分色工具 `creo_recolor_part`（按 `part`/`body`/`feature`/`surface` 写 `ProMdlVisibleSideAppearancepropsSet` 并回读校验，公开工具 116→117）；Creo 10 专项 29 面与护卫舰 `bulb_bow_v2` 涂红回读重载通过，待 Creo 9/12.4 与 WorkBuddy 黑盒验收。 |
| [FEAT-110](work-items/FEAT-110.md) | P1 | 已有修复但待验收 | 0.55.0 | 扩充内置放样种子库至 12 枚（新增 `five_straight`、`seven_smooth`、`eight_smooth`，覆盖直纹 2–6 与光滑 2–8 截面）；Creo 10 实机制种、SHA256 校验与免回调 `creo_new_loft_part` 重绑重载全过，待 Creo 9/12.4 与 WorkBuddy 黑盒验收。 |
| [BUG-219](work-items/BUG-219.md) | P2 | 已有修复但待验收 | 0.54.1 | `creo_startup.py` 已改用 `callback_admission_status` 校验 `binding`，消除重启后陈旧缓存误报 `"ready"`；新增 `tests/unit/test_bug219_callback_advisory.py` 通过；待 WorkBuddy 黑盒验收。 |
| [BUG-212](work-items/BUG-212.md) | P2 | 已有修复但待验收 | 0.54.0（已交付）；WorkBuddy 黑盒待验 | `creo_axis_pattern` 文档称可直接传 `regen_method`，工具此前没有该参数（只有 `creo_execute_plan` 能用）。2026-12-01 工具新增 `regen_method`（general/varying/identical，默认 general），单测核对三个取值经 schema 准入；待合入后 WorkBuddy 黑盒验收。
| [BUG-213](work-items/BUG-213.md) | P1 | 已有修复但待验收 | 0.54.0（已交付）；WorkBuddy 黑盒待验 | 最近点入口把 `{kind:'surface',id:7}` 改写成边 7、`{id:7.9}` 截成边 7，文档签名误写 `point_mm`，工具说明把有限采样说成搜索全部局部极小。2026-12-01 入口改为只提升裸整数/`{id:N}`，其余形状提交前拒绝；`limit/samples/...` 不再 `int()/float()` 强转；说明与 REFERENCE_SYNTAX 同步收紧；待合入后 WorkBuddy 黑盒验收。
| [BUG-215](work-items/BUG-215.md) | P2 | 已有修复但待验收 | 0.54.0（已交付）；合入后验收 | reconciliation.apply 走桌面脱离 runner（`spawn_detached_runner` 返回 `(None, True)`）时取 `process.pid` 抛 AttributeError；改为 `getattr(process, "pid", None)`，新增回归用例，实测（job `9c4749ec…` 返回清单）通过；待合入后验收。 |
| [BUG-014](work-items/BUG-014.md) | P1 | 已有修复但待验收 | 0.51.1 | 0.49.0 外部报告装配计数假零已复现并修复：装配 `counts.surfaces/edges/quilts/bodies` 与 `merged_counts` 输出 null 并标 `not_applicable_for_assembly`，`counts.components`/体积/面积保留，普通零件真实零仍为 0；Creo 10 两实体装配三入口实机通过。v0.51.0 审查 P1-1 补修 `inspect_page()` 整份 `full` 快速路径：内联/分拆快照的 `inspection.counts.surfaces` 不再假零，随附 `inspection_summary` 始终可读，29 组件分页可齐读、体积/面积保留、持久化模型只读；离线同输入 13/34→34/34，新增 5 项回归。剩：Creo 9 外部 29 实例原案不在本机重放、WorkBuddy 黑盒。 2026-11-29 审查 P1：全量回读 `counts_applicability` 修复（`def6953d`）随 0.51.1 交付。 |
| [DEV-115](work-items/DEV-115.md) | P1 | 已有修复但待验收 | 0.51.1（审查 P1-3 收尾） | 实机验收脚本 `tools/test_feedback0490_live.py` 失败退出、证据保留与会话隔离：run_id 隔离证据/续跑引用、异常保留调用+job ID+断言+失败原因、`--phase all` 后续成功不掩盖前失败、按归属杀 Creo 进程、config.pro SHA256 前后一致、补齐受测模块指纹；替身 6 场景退出码 0/1/2/3/1/3，11 项回归通过。剩：本机 Creo 10 独占会话实跑、Creo 9/12.4、WorkBuddy 黑盒。 |
| [BUG-202](work-items/BUG-202.md) | P1 | 已有修复但待验收 | 0.50.0 | 面板锁未知 `model_id` 披露/活动持有者保护与退役、无 Creo `restore_baseline`/`accept_live` 提交前拒绝并保留状态已通过 Creo 10 实机；剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [DEV-113](work-items/DEV-113.md) | P1 | 已有修复但待验收 | 0.50.0 | `test_startup_retry.py` 改用显式事件握手消除 `join(2)` 竞态，隔离 `2×60` 与并发 `3×120` 压测均为 0 失败；剩：托管 CI 同并发复测。 |
| [BUG-203](work-items/BUG-203.md) | P1 | 已有修复但待验收 | 0.51.0 | 分离公开 `weld_pairs` 与内部 `weld_plan`；2026-11-28 新基线 40 弧 10 轮廓等价夹具复验：默认 weld 创建 job 前给出可执行诊断、显式 20 对 pairs 提交前拒绝、`snap_endpoints` job `c086775f…` `snap_applied_pairs=40`、体积 `184.9801642 mm³`、保存重载通过；剩：外部 `scripts/gear10.json`、Creo 9/12.4 与 WorkBuddy 黑盒。 2026-11-29 派工 C：gear10 原案正对照回填（job `f34b8788` V=184.98029560513092）；0.51.1 登记。 |
| [BUG-204](work-items/BUG-204.md) | P1 | 已有修复但待验收 | 0.51.1 | 冷启动 `not_loaded` 根因定位与 `callback_advisory`/恢复提示已交付；窄窗口实机通过；剩 Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-205](work-items/BUG-205.md) | P1 | 已有修复但待验收 | 0.54.0（release 41 准入已交付）；release 41 实机未排期 | 0.51.1 已交付 release 42 准入及面板指引。本轮修正 release 41 元素树前置拒绝，剩 release 41 实机测试、实际成型和 WorkBuddy 复验。放样与交线修复计划见工作卡。 |
| [BUG-206](work-items/BUG-206.md) | P2 | 已有修复但待验收 | 0.51.0 | `creo_list_seeds` 输出精确 9 组合与 `5/straight` 缺失并标明 `new_part_only`、显式 2–20；Creo 10 `5/straight`/`7/straight` 创建 job 前拒绝、默认 `2/straight` 新建体积 5131.268 mm³ 且 saved/reload 通过；剩：Creo 9/12.4、WorkBuddy 黑盒与 7 段内置种子功能范围。 |
| [BUG-207](work-items/BUG-207.md) | P1 | 已有修复但待验收 | 0.51.1 | 修正混合弧 `selection_reason`、补 `autodim→coordinates` 回退与 `PRO_2D_ELLIPSE` `coordinates` 标注/偏差快照，Creo 10 混合弧三路与偏置椭圆 `max_deviation=0.0` 重载通过。2026-11-29 派工 C：`ProError` 未进回退分支致 `autodim→coordinates` 对 Toolkit 返回码不可达，已修（`cbae7d97`）；等价样件单变量对照定位根因为 85.6 m 尺度 R0.1 艉圆角而非 2.78e-7 近容差缝隙；低于 1e-6 mm 缝隙的准入文案改为指向 `snap_endpoints`。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-208](work-items/BUG-208.md) | P1 | 已有修复但待验收 | 0.51.1 | `boolean_bodies` 支持活动初始体 `-5778`（4625.0 mm³、1 实体、重载通过）与空 `-5778` 拒绝（`BOOLEAN_BODY_NOT_FOUND`）及正+正对照（12000.0 mm³）。2026-11-29 派工 D：空钣金体清理对 `ProSolidBodyDelete=-1`（Creo 10 空初始体 -5778 不可删）改为跳过并披露（`EMPTY_BODY_DELETE_SKIPPED` + `empty_body_cleanup{deleted,skipped}`），D1 增料修复实机 V=2500（job `67c19380`）；钣金体 target 的 `boolean_bodies(union)` 在 Creo 10 与 12.4 均安全回滚拒绝（job `8dd611c8`），一体成形门禁保持（`44f44b36`）。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-209](work-items/BUG-209.md) | P2 | 已有修复但待验收 | 0.50.0 | `known_limitations` 披露相切/相交轮廓限制，共享边/点接触/自交三例提交前报错、合法嵌套 `1680.0 mm³` Creo 10 重载通过；剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-095](work-items/FEAT-095.md) | P2 | 已有修复但待验收 | 0.50.0 | 新增状态轮询 `detail="compact"`（实测缩减 90.7%–92.9% 至 1.2–1.9 KiB）及 20 操作计划体量量化；剩：WorkBuddy 黑盒与默认值变更兼容性评估。 |
| [FEAT-099](work-items/FEAT-099.md) | P2 | 已有修复但待验收 | 0.53.0（曲面体检）；0.58.0（采样 G1）；WorkBuddy 黑盒复测未排期 | 查边与接缝体检：扩展 `creo_measure_surface_group` 开放边 `midpoint_mm`/`normal`/`inward_direction`，新增 `creo_inspect_surface_quality`；2026-11-30 离线单测与 Creo 实机全过（矩形/带孔板、贴合/0.5 mm 缝隙/30° 折角/局部重合、平面/R20 圆柱/局部波纹，281 s）；2026-12-01 随 0.53.0 发布；0.58.0 交付整条接缝的采样 G1 判定与历史回执重放；剩：WorkBuddy 黑盒。 |
| [FEAT-100](work-items/FEAT-100.md) | P2 | 已有修复但待验收 | 0.53.0（已交付）；多分支实机与 WorkBuddy 黑盒未排期 | 空间曲线（`creo_curve_from_points` IBL 点列建线与误差回读、`creo_curve_two_projections` 双投影关联曲线及多分支披露、`curve_from_surface_uv` 原型）；2026-11-30 离线 16 项与 Creo 实机 3 组全过（最大过点误差 `8.7e-15 mm`、建面/改草绘关联更新/投影修剪 `saved_reloaded=true`，135.3 s）；2026-12-01 随 0.53.0 发布；剩：多分支实机、WorkBuddy 黑盒。 |
| [BUG-198](work-items/BUG-198.md) | P1 | 已有修复但待验收 | 0.49.0 | 修复 Windows JSON 原子替换把缺失目标/瞬时 `stat` 锁误判为永久 WinError 5 及 `.tmp` 清理失败，`dev_check` 4592 单测通过；剩：真实索引器/杀软锁与 WorkBuddy 黑盒。 |
| [BUG-210](work-items/BUG-210.md) | P1 | 已有修复但待验收 | 0.53.0（已交付）；余项未排期 | 面板路线退出括号按命令只注册一次；标记原子替换 rename 重试 12×5 ms 且失败文案只含 ASCII，`persist()` 用 replace 处理器，消除长会话第 N 轮 `callback_result.json` 被截成 0 字节、作业 600 s `unknown_outcome`（作业 `daf9c7e6…`）；原生单测通过，修复后同一会话 11 轮面板运行 5 票 code 0/`command_bracket`/无 `.tmp`；剩：修复后刻意重现双回调、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-199](work-items/BUG-199.md) | P0 | 已有修复但待验收 | 0.49.0 | 补全 Job Object 实测探测/Explorer 脱离、`tid==0` 防护、`owner_liveness`、`cancel_job` PID/128、`confirm_panel_closed` 死所有者解锁及模态框日志，Creo 10 断连清锁通过；剩：`WinSta0\Default` 断连保活、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-200](work-items/BUG-200.md) | P1 | 已有修复但待验收 | 0.49.0 | 移除 115 s 硬编码超时，落地可配/自适应 `utility_worker_timeout_seconds`（300–3600 s）及超时强杀证据，单测通过；剩：大模型实机加载与 WorkBuddy 黑盒。 |
| [BUG-201](work-items/BUG-201.md) | P2 | 已有修复但待验收 | 0.51.1 | `creo_capabilities` 的 `readiness`/`runtime_callable` 口径、compact 统计与审查修复已交付；剩 Creo 9/12.4、WorkBuddy 黑盒与同会话双采样。 |
| [FEAT-093](work-items/FEAT-093.md) | P1 | 已有修复但待验收 | 0.49.0 | 交付 `ExtrudeOp.depth2` 双向不等深拉伸、`datum_planes[].name` 及 `cut_scope` 边界说明，Creo 10 增/切与重载验收通过；0.51.0 通过项回填：job `f8f5c72a`（depth=3/depth2=2，V=499.99，bbox z=[-2,3]）与第五份 2000×1500×1100 大样（V=3.3e9）均通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-196](work-items/BUG-196.md) | P1 | 已有修复但待验收 | 0.51.1 | 只读回填、`stale_fields`、面积三态与 `measured_at` 已交付；审查修复随 0.51.1；剩 Creo 9/12.4、WorkBuddy 与 0.39.0 原模型复验。 |
| [BUG-197](work-items/BUG-197.md) | P2 | 已有修复但待验收 | 0.48.0 | 已交付 `bounding_box_status` `basis`/`query_code`、`compact_job` 巡检摘要、`creo_round`/`creo_chamfer` 参数示例与 `session_health` 连接/保存双子块拆分；Creo 10 实机与单测通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-194](work-items/BUG-194.md) | P1 | 已有修复但待验收 | 0.47.0 | `auto` 求解器恢复将 `b_spline`/`arc`/`spline`/`ellipse` 路由到 `autodim`；失败回执补 `dimensioning='autodim'`/`geometry_tolerance_mm=<cap>` 自助提示；Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-195](work-items/BUG-195.md) | P2 | 已有修复但待验收 | 0.47.0 | `bounding_box_status` 披露面细分内缩误差界；空件平面报错指向 `datum_plane`；边选择器歧义附 `adjacent_surfaces` 与新出口；Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-091](work-items/FEAT-091.md) | P3 | 已有修复但待验收 | 0.47.0 | `round` 增加 `expected_round_kind`/`expected_material_delta_sign` 期望断言；`sheetmetal_base_flange` 回执补 `envelope_mm`；Creo 10 实机通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-092](work-items/FEAT-092.md) | P3 | 已有修复但待验收 | 0.47.0 | 新增只读无锁工具 `creo_server_info`；`ExtrudeOp.region` 新增 `closed_chain` 封闭链选区；`closed_chain` Creo 10 实机与单测通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-146](work-items/BUG-146.md) | P1 | 已有修复但待验收 | 未排期 | 0.35.6 已交付恢复通道交接修复，Creo 10 已验证重启后的基线恢复。核对 0.34.0 缺少 launched_by 的旧作业；worker_started=true 且缺少原生身份时仍保留保护。 |
| [BUG-148](work-items/BUG-148.md) | P1 | 已有修复但待验收 | 未排期 | 0.35.6 已交付多开放轮廓的拆分指引。逐轮廓拉伸后复验完整结果，并补 Creo 9/12 对照。 |
| [BUG-149](work-items/BUG-149.md) | P1 | 已有修复但待验收 | 未排期 | 0.35.7 已验证 Creo 10 的只读残留释放。补采真实客户端中途退出及通道占用时的释放时序；外部环境、Creo 9/12 与 WorkBuddy 待验。 |
| [BUG-132](work-items/BUG-132.md) | P1 | 已有修复但待验收 | 未排期 | 取得 Arm7 原模型后，优先在 Creo 10 核对两个半圆柱面的 ID、同轴约束及保存重载；Creo 12.4 等价夹具已通过。 |
| [BUG-192](work-items/BUG-192.md) | P1 | 已有修复但待验收 | 0.46.0 | 修正 `draft` 基准面/实体面方向说明并新增 `material_effect`，Creo 10 实机 8/8 通过。剩：Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [FEAT-090](work-items/FEAT-090.md) | P1 | 已有修复但待验收 | 0.46.0 | 暴露草图端点焊接参数并支持 `arc-arc` 近容差共点吸附，Creo 10 实机 40 弧微间隙拉伸通过。剩：外部原件 gear10.json、Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [DEV-102](work-items/DEV-102.md) | P2 | 已有修复但待验收 | 0.46.0 | `creo_capabilities` 新增 `registered_but_unavailable_operations` 并补全 `region.interior_point_yz_mm` 文档。剩：WorkBuddy 黑盒。 |
| [BUG-036](work-items/BUG-036.md) | P1 | 已有修复但待验收 | 0.44.1 | 本版交付平面配合位姿校验。本机 Creo 10 复现约束写入成功而位姿未更新，冲突请求明确拒绝并验证回滚。外部 Creo 9 原案、Creo 12.4 与 WorkBuddy 待验证。 |
| [BUG-187](work-items/BUG-187.md) | P0 | 已有修复但待验收 | 0.51.1 | 0.47.1 交付主基准面偏移默认法线对齐 `frames.XY/XZ/YZ`、`plane_frame` 回执与字典草图 `frame_mismatch` 告警，本机 Creo 10 三组对照（`5600.0 mm³`、默认 `y∈[-37,-30]`、`flip` 告警与 `v_axis` 覆盖、保存重载）通过。2026-11-29 派工 B：XZ 偏移面方向稳定符合 frames（job `16a887ce` V=36540、bbox y[−33,33] 与预登记逐项吻合）；二.1 `direction="symmetric"` total-span 语义修复（`per_side_mm=37.0` 回执分解，`f7342507`）。剩：Creo 9 原案待验、Creo 12.4、WorkBuddy 黑盒。 |
| [BUG-188](work-items/BUG-188.md) | P0 | 已有修复但待验收 | 0.44.0 | `coordinates` 放行 `PRO_2D_CONSTR_CIRCLE` 并标记 `construction=true`，本机 Creo 10（2 构造圆+3 构造线、`1000.0 mm³`、保存重载）通过。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-189](work-items/BUG-189.md) | P2 | 已有修复但待验收 | 0.44.0 | `ValidationMCPServer.call_tool` 按 schema 拒绝未知工具参数并附拼写建议；单测与 `test_mcp.py --offline` 通过。剩：WorkBuddy 黑盒。 |
| [BUG-190](work-items/BUG-190.md) | P2 | 已有修复但待验收 | 0.44.0 | `creo_get_job` 失败作业顶层透传 `failed_operation_index`/`failed_stage`/`failure_phase`/`native_result_path`/`round_failure_summary`，原生 `round_failure` 文案指明 `operations[<i>]`；单测通过。剩：WorkBuddy 黑盒。 |
| [FEAT-088](work-items/FEAT-088.md) | P1 | 已有修复但待验收 | 0.44.0 | 装配新增 `placement:"packaged"`（保留变换、0 约束）并回读 `constraint_count`，本机 Creo 10 3 实例装配（`3000.0 mm³`、重心吻合、保存重载）通过。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [FEAT-089](work-items/FEAT-089.md) | P2 | 已有修复但待验收 | 0.44.0 | 本机 Creo 10 实测 `SheetmetalFlangeOp` 连续两段附着已有壁自由端并控制方向/材料侧（`7233.98 mm³`、保存重载），确认现有能力覆盖。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [FEAT-085](work-items/FEAT-085.md) | P2 | 已有修复但待验收 | 0.44.0 | 当前面过滤、唯一最近点选边与等距拒绝，Creo 10 薄板、圆盘、保存重载及回滚通过。原 Arm7 拓扑映射待验。 |
| [BUG-186](work-items/BUG-186.md) | P1 | 已有修复但待验收 | 0.44.0 | 截面伸展与厚度分别控制，四组合在 Creo 10 实测和保存重载通过。其它角度与报告方环境待验。 |
| [FEAT-084](work-items/FEAT-084.md) | P1 | 已有修复但待验收 | 0.44.0 | 独立组合法兰支持字典平面与首壁厚度方向，Arm2 钣金毛坯 X 宽 20 mm，保存重载和负例回滚通过。完整零件与外部环境待验。 |
| [BUG-183](work-items/BUG-183.md) | P1 | 已有修复但待验收 | 0.51.1 | 原生 `section_profile_summary` 计算 `solved_section_area_mm2` 并随草图/零切/成功切除回执发布，闭合 B 样条草图附 `b_spline_cut_risk`，`cut_volume_check` 支持 `blind`/`symmetric` 并回落至 `solved_section_area_mm2`；本机 Creo 10 实机 `100.0 mm²` / `299.9997 mm³` 通过并保存重载。2026-11-29 派工 B/E：中面对称孔双轴去料正确（job `150303b1` V=789042.80 与 Steinmetz 自洽）、真零反例正确判 `no_material_removed`（job `7e4cc31b`）；through_all 切除保留体积证据（`d149193d`）。剩：Creo 9/12、原 Arm7 工程、WorkBuddy 黑盒。 |
| [FEAT-082](work-items/FEAT-082.md) | P1 | 已有修复但待验收 | 0.43.0 | `JpegOptions` 新增 `right`/`left`/`back`/`bottom` 正交视图与 3×3 右手正交 `view_matrix`；本机 Creo 10 实机 3 mm YZ 薄板四视角渲染 `view_matrix_matches=true`，`right` 呈完整 60×40 轮廓。剩：Creo 9/12、装配多视角、WorkBuddy 黑盒。 |
| [BUG-184](work-items/BUG-184.md) | P2 | 已有修复但待验收 | 0.43.0 | 草图 `geometry_deviation` 补逐点 `point`/`requested_mm`/`actual_mm`/`delta_mm`，compact 超阈保留前 5 条 `displaced_sample`，明确 `geometry_tolerance_mm` 在 `autodim` 同样硬拒绝；单测与原生编译通过。剩：原 Arm7 `a7_s5` 实机复现、Creo 9/12、WorkBuddy 黑盒。 |
| [FEAT-083](work-items/FEAT-083.md) | P3 | 已有修复但待验收 | 0.43.0 | `ExtrudeOp.region` 新增曲线感知 `interior_point_yz_mm` 内点选区（支持圆弧与 B 样条，无需顶点对签名）；本机 Creo 10 实机 B 样条子区域切除精确 `800.0024 mm³` 并保存重载。剩：Creo 9/12、原 Arm7 工程、WorkBuddy 黑盒。 |
| [BUG-185](work-items/BUG-185.md) | P3 | 已有修复但待验收 | 0.43.0 | `creo_get_job` 参数 schema 标明 `section`/`cursor` 要求 `detail="full"`、`sections` 要求 `detail="compact"` 并补充报错指引；单测与离线 stdio 检查通过。剩：WorkBuddy 黑盒。 |
| [BUG-179](work-items/BUG-179.md) | P1 | 已有修复但待验收 | 0.42.0 | `ChamferOp` 新增 `propagate:"single"|"chain"`、倒角回执新增 `chamfered_edge_length_mm`/`created_surface_count`/`created_surface_area_mm2`、`chamfer_type` 补注说明；本机 Creo 10 实机 `single`(97.14 mm) vs `chain`(155.71 mm) 均通过并保存重载。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-180](work-items/BUG-180.md) | P1 | 已有修复但待验收 | 0.42.0 | 单/多边 `round`/`chamfer` 失败均返回 `round_failure.edge_diagnostics`（相邻面/二面角/端点邻边），`round` 回执新增有符号 `volume_delta_mm3` 与 `round_kind`；本机 Creo 10 实机凸/凹圆角与超限失败均通过。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [FEAT-080](work-items/FEAT-080.md) | P2 | 已有修复但待验收 | 0.42.0 | `ShellOp`/`creo_shell` 新增精确 `body_id` 单实体抽壳、`MirrorOp` 补替代指引、`creo_inspect_model` 分页新增 `total_count`/`page_count`；本机 Creo 10 实机两实体仅抽体 B（78752.0 mm³ 精确吻合）并保存重载。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-181](work-items/BUG-181.md) | P1 | 已有修复但待验收 | 0.42.0 | `ExtrudeOp.region` 新增交点分割与精确 Boehm B 样条节点插入及零命中 `closest_loop` 诊断；本机 Creo 10 实机含两相交三次 B 样条 YZ 草图子区域切除（300.0 mm³）通过并保存重载。剩：Creo 9/12、原 Arm7 完整工程、WorkBuddy 黑盒。 |
| [FEAT-081](work-items/FEAT-081.md) | P2 | 已有修复但待验收 | 0.42.0 | G2 圆角新增几何级 `g2_verification`（沿相切边界边求法向夹角与跨边界法曲率差）；本机 Creo 10 实机 R10 G2 圆角实测 `max_curvature_gap_inv_mm=0.0`、`verdict="pass"` 并保存重载。剩：Creo 9/12、非解析面 G2、WorkBuddy 黑盒。 |
| [BUG-182](work-items/BUG-182.md) | P1 | 已有修复但待验收 | 0.42.0 | 装配面/边选择器零命中每条候选新增 `suggested_reference`、报错直出最近候选、`assembly` 空间标注 `nearest_coordinate_space="component"` 与 `assembly_origin_mm`/`assembly_normal`；本机 Creo 10 实机验证通过。剩：Creo 9/12、全量 60 配合装配、WorkBuddy 黑盒。 |
| [BUG-176](work-items/BUG-176.md) | P1 | 已有修复但待验收 | 0.41.0 | Creo 10 三组用例已验。0.47.0 外部 Creo 9 在临时圆柱上复验整圆选择通过；仍缺发动机原件及接缝点、单点选弧的完整黑盒覆盖，Creo 12 待验。 |
| [FEAT-079](work-items/FEAT-079.md) | P1 | 已有修复但待验收 | 0.41.0 | 多引用 `round`/`chamfer` 失败时逐集探测定位 `failed_reference_index`/`failed_reference`/`round_failure` 并保持回滚；本机 Creo 10 实机精准定位索引 1 并完整回滚。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-177](work-items/BUG-177.md) | P2 | 已有修复但待验收 | 0.41.0 | 草图 `Arc.sweep_deg`（本机 Creo 10 实机 270° 优弧体积精确吻合）、`spline` 数值面积、`coordinates` 超差 `shifted_sample` 与 `XY`/`XZ`/`YZ` 基准面文档。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-178](work-items/BUG-178.md) | P2 | 已有修复但待验收 | 0.41.0 | `feature_state` 依赖展开 `include_dependencies=true` 与 `suggested_targets`、`component_changes` 1e-12 浮点噪声过滤、`creo_execute_plan` 空装配 `ToolError` 指引；本机 Creo 10 实机删除与装配插入均通过并保存重载。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-171](work-items/BUG-171.md) | P0 | 已有修复但待验收 | 0.40.0 | 恢复阶段超时写出结构化 `native_result.json`（`recovery_phase_timeout`）、消除 `restore_baseline` 重复二次 `inspection()`、恢复预算扩至 1800 s 并按 edges/features/surfaces 自适应、终态 `recovery_pending` 返回 `terminal_unconfirmed` 解锁指引；本机 Creo 10 实机 `restore_baseline` 一次完成（`INSPECT_SUMMARY=1`）并保存重载。剩：原始 53 特征 `carrier_v2`、Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-172](work-items/BUG-172.md) | P1 | 已有修复但待验收 | 0.40.0 | 消除草图/基准/拉伸流程 10+ 次冗余全量 `inspection()` 与逐半边 `fflush()` 刷盘，补 `INSPECT_PROGRESS`/`INSPECT_SUMMARY` 与遍历上限；本机 Creo 10 实机 B045 同等价 6 步作业全量快照由 15 次降至 3 次（9.1 s 完成）并保存重载。剩：原始 53 特征 `carrier_v2`、Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-173](work-items/BUG-173.md) | P1 | 已有修复但待验收 | 0.40.0 | 单轴倾斜三点基准面草图自动创建并复用正交辅助锚定平面（`SKETCH_ANCHOR_HELPER=1`），`coordinates` 求解失败同时报告 `ProSectionSolve` 与救援 `ProSectionAutodim` 返回码及 `section_references`；本机 Creo 10 实机 B045/B104 倾斜草图拉伸与切除精确匹配体积并保存重载。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-174](work-items/BUG-174.md) | P1 | 已有修复但待验收 | 0.40.0 | `dump_plan_operations` 保留显式 `chamfer_type`、盲孔切除新增 `cut_volume_check` 低去料告警、`spawn_detached_runner` 尝试 `CREATE_BREAKAWAY_FROM_JOB` 并披露 `runner_detached_from_job`；本机 Creo 10 实机内联 `d1_d2` 倒角与低去料告警通过并保存重载。剩：客户端退出脱离实测、Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-170](work-items/BUG-170.md) | P0 | 部分交付，剩余待验收 | 0.45.0 | 交付启动暂态诊断与共用截止时间。Creo 10 冷启动复现 `-4 → 0`，查找持续失败和探针超时通过对照。Creo 9 历史升级现场及 WorkBuddy 待验。 |
| [BUG-166](work-items/BUG-166.md) | P1 | 已有修复但待验收 | 0.39.0 | 跨会话 `restore_baseline`/`abandon_new` 解死锁、新增 `abandon_unknown_recovery`、单次 `budget_seconds` 与高边数自适应下限（6428 边 548 s）、`blocking_operation="recovery_pending"`；本机 Creo 10 实机 3/3 通过并保存重载。剩：原始 6428 边 M113 P05 模型、Creo 9/12、WorkBuddy 黑盒。 |
| [FEAT-076](work-items/FEAT-076.md) | P1 | 已有修复但待验收 | 0.39.0 | 边 `geometry_selector` 支持 `feature` 标签过滤、`creo_inspect_model` 新增 `near`/`max_distance_mm` 近邻查询与 `creo_round`/`creo_chamfer` 说明同步；本机 Creo 10 实机 `near` 定位 + 按特征边圆角精确去料并保存重载。剩：原始 6428 边件、Creo 9/12、WorkBuddy 黑盒。 |
| [FEAT-077](work-items/FEAT-077.md) | P2 | 已有修复但待验收 | 0.39.0 | 零件 JPEG 预览隐藏并恢复四项基准显示选项（不写 `config.pro`）；更新检查默认预算 5 s→15 s 且带 `advisory=true`；本机 Creo 10 实机零件预览/JPEG 导出隐藏与恢复全过。剩：Creo 9/12、WorkBuddy 黑盒。 |
| [BUG-169](work-items/BUG-169.md) | P1 | 已有修复但待验收 | 0.38.0 | `extrude` 等操作回执补齐 `feature_id`（全量+compact）；`linear_pattern` 双层拒绝非实体/零面 leader 与别名类型冲突并输出 `leader_kind`/`leader_surface_count`；本机 Creo 10 实机 4/4 + `test_linear_pattern` 3/3 通过并保存重载。剩：原案 B025 原始请求/模型快照、Creo 9/12 实机、WorkBuddy 黑盒。 |
| [FEAT-075](work-items/FEAT-075.md) | P1 | 已有修复但待验收 | 0.38.0 | `extrude mode="cut"` 开放单实体 `scope` 与 `through_all` 组合；本机 Creo 10 实机双体正交、三体双向对称、`-5778` 初始体及未知 ID 回滚 4/4 通过并保存重载。剩：Creo 9/12 实机、WorkBuddy 黑盒。 |
| [BUG-150](work-items/BUG-150.md) | P1 | 已有修复但待验收 | 0.35.8（初始实体作用域） | Creo 10 实机明确 `-5778` 是初始实体 ID，有无作用域均去料 800 mm³，保存重载通过。原护卫舰无作用域零去料待原件复现。 2026-11-29 派工 B：XZ 偏移凸耳预登记探针吻合（job `16a887ce` V=36540、bbox y[-33,33]）；Creo 9 原案待验，0.51.1 登记。 |
| [BUG-152](work-items/BUG-152.md) | P1 | 已有修复但待验收 | 0.36.0（恢复与保存修复）；原现场待原件 | 受管独立零件按目标目录原地保存，重载核对确切版本，MCP 支持客户端空 pending。原现场 Backup -1 根因待原件。 |
| [BUG-153](work-items/BUG-153.md) | P1 | 已有修复但待验收 | 0.36.0（显式近似与诊断）；精确切除待调查 | Creo 10 实机复现闭合 B 样条零去料。显式 21 段折线近似去料与手工折线一致，保存重载通过。精确切除仍有内核边界。2026-11-28 精确 `b_spline` 直接切除去料 `1049.9832 mm³`（误差 −0.0165）通过。2026-11-29 派工 E：through_all/through_next 切除保留 `cut_volume_check` 与 before/after 体积对（`d149193d`，8 项单测）。 |
| [BUG-154](work-items/BUG-154.md) | P1 | 已有修复但待验收 | 0.36.0（准入披露与种子校验）；外部七截面待样件 | 回调依赖在能力摘要披露，种子读取实际截面父特征与重载几何。Creo 10 两截面三种轮廓通过，外部七截面现场待样件。 |
| [BUG-155](work-items/BUG-155.md) | P0 | 已有修复但待验收 | 0.37.0 | 边选择器写入 `target=edge` 并按类型校验 id；选择器与显式 id 圆角实机通过、保存重载。剩：曲面选择器回归、Creo 9 实机、WorkBuddy。 |
| [BUG-156](work-items/BUG-156.md) | P0 | 已有修复但待验收 | 0.37.0 | 装配源走 `ProMdlnameCopy` 快照，三级嵌套实机通过、源子装配 SHA/revision 不变。剩：原始 P05、Creo 9 实机、WorkBuddy。 |
| [BUG-157](work-items/BUG-157.md) | P0 | 已有修复但待验收 | 0.37.0 | 看门狗观察 `native.log`；装配 `restore_baseline` 走 identity（500 mm³ 基线实机恢复）。剩：6428 边 identity、269 组件现场、Creo 9、WorkBuddy。 |
| [BUG-158](work-items/BUG-158.md) | P0 | 已有修复但待验收 | 0.37.0 | 回执/运行态/compact 同源披露作业与停滞预算；实机 600/600 一致。剩：真实长作业试探、Creo 9。 |
| [BUG-159](work-items/BUG-159.md) | P0 | 部分交付 0.37.0（Python 准入已修复；内核拉伸转 BUG-165） | 0.37.0（部分交付）；内核共享顶点未排期 | 1e-6 mm 弧接点不再误拒，40 段弧轮廓准入通过；内核仍拒绝拉伸，共享顶点转 BUG-165。剩：Creo 9、原始 40 段输入。 |
| [BUG-160](work-items/BUG-160.md) | P0 | 已有修复但待验收 | 0.37.0 | 坐标尺寸接受精确 B 样条；不完整分析面积返回 null 并带 `area_status`。实机 4 条闭合 B 样条通过并保存重载。剩：原始模型、Creo 9。 |
| [BUG-161](work-items/BUG-161.md) | P0 | 已有修复但待验收 | 0.37.0 | 同圆重复边在建特征前明确拒绝（72/90），单边 72 成功并保存重载。剩：原始垫板 116/174、Creo 9。 |
| [BUG-145](work-items/BUG-145.md) | P1 | 已有修复但待验收 | 0.35.6（修复已交付）；Creo Toolkit 探针与外部宿主未排期 | 真实 Explorer 的 Unicode 路径、清理异常和探针诊断离线验证通过；剩 Creo Toolkit 探针及外部宿主验收。 |
| [DEV-078](work-items/DEV-078.md) | P2 | 部分交付，实机待样件 | 0.59.0 | 四边双方向填充、独立角释放/quilt成形、多段flange全部门禁已在 2026-11-08 离线交付并冻结，3031单测与SDK12.4编译通过；2026-11-17 复核无离线剩余。剩余全是真实样件/实机：Offset/PunchDie、格栅实测、保存重载/回滚、Creo9/10、非mm、WorkBuddy。 2026-11-29 派工 D：一体成形实机评估完成（Creo 10/12.4 钣金体 union 均安全回滚拒绝），门禁保持；0.51.1 登记。2026-12-04：`sheetmetal_flange_profile` 以线轮廓 L 截面实机通过并解除门禁（折后 210×100×11、体积 21871.238898 mm³，展平 218.14×100×1、体积 21814.159265 mm³，均重载 true）；弧段在准入拒绝，corner relief/quilt form/fill 门禁不变。 |
| [BUG-010](BACKLOG_COMPLETED.md#legacy-bug-010) | P1 | 已有修复但待验收 | 未排期 | 视图 scale=2 已有成功证据；位置更新、图纸保存重载/revision 仍未验。 |
| [BUG-013](work-items/BUG-013.md) | P1 | 已有修复但待验收 | 未排期 | 摘要/分页已有；模型查询精确32KiB及单项超限未验，不能复用 capabilities 结论。 |
| [BUG-019](work-items/BUG-019.md) | P2 | 部分交付 0.32.0（边与面引用结构预检已实施；公开终验仍缺） | 0.32.0（子项已交付） | 引用语法主线已验；计划/三入口公开终验仍缺，先核真实请求和部署。 |
| [BUG-028](work-items/BUG-028.md) | P2 | 已有修复但待验收 | 未排期 | 计划入口整数/字符串/混合草图引用的建模/重载待验，校验通过不等于成功。 |
| [BUG-029](work-items/BUG-029.md) | P1 | 已有修复但待验收 | 未排期 | 重排主矩阵及 no-op 已验；原模型重建/复杂多特征树仍待验证。 |
| [BUG-030](work-items/BUG-030.md) | P1 | 已有修复但待验收 | 未排期 | 尺寸编辑主线已验；原报告失败例与受影响回归仍需原件/实机。 |
| [BUG-040](work-items/BUG-040.md) | P2 | 已有修复但待验收 | 未排期 | 补扫掠后状态变化、compact/full、异常查询；保留非活动记录；依赖：原始 sweep job/native JSON；受控 Creo 会话。 |
| [BUG-047](work-items/BUG-047.md) | P1 | 已有修复但待验收 | 未排期 | 两向单折边、四壁建成和无效边回滚已有实机记录；待核壁顶内外缘及连续折边的 flip 方向，并在回滚后复验合法折边。 |
| [BUG-057](work-items/BUG-057.md) | P1 | 已有修复但待验收 | 未排期 | 统一锁及本机三状态60轮已过；双进程200轮与 Win10/Python3.13 原环境待验。 |
| [BUG-062](work-items/BUG-062.md) | P1 | 已有修复但待验收 | 未排期 | centerline 核心两入口已验；保存重载全矩阵及其它构型按原卡保留。 |
| [BUG-072](work-items/BUG-072.md) | P2 | 已有修复但待验收 | 未排期 | 非毫米保护本机已验；公开复核待补，继续毫米准入与原件字节保护。 |
| [BUG-074](work-items/BUG-074.md) | P1 | 已有修复但待验收 | 未排期 | 历史身份停止证明已修；Windows 跨启动四动作与公开验收未齐，同次启动/未知仍拒绝。 |
| [BUG-079](work-items/BUG-079.md) | P1 | 已有修复但待验收 | 未排期 | 就地改弧半径已修；非主平面/外部完整编辑矩阵仍未验。 |
| [BUG-082](work-items/BUG-082.md) | P1 | 已有修复但待验收 | 未排期 | 主修复/外部 Creo 9 编辑已过；非主平面 autodim、贴轴基线及失败 revision 未齐。 |
| [BUG-083](work-items/BUG-083.md) | P2 | 已有修复但待验收 | 未排期 | Python 非法轴准入已修；原生 validate_revolve_axis 分支与外部原环境未验。 |
| [BUG-090](work-items/BUG-090.md) | P1 | 已有修复但待验收 | 未排期 | 0.10.0 已交付函数门控与实读回退，报告方已验证 Creo 10 SDK 零补丁编译。剩原环境下回退分支的板厚实读与建模验收。 |
| [BUG-098](work-items/BUG-098.md) | P1 | 已有修复但待验收 | 未排期 | 三点面阻塞已修并实机8/8；约束引用逐条核对仍未验证，保留数量校验安全边界。 |
| [BUG-101](work-items/BUG-101.md) | P1 | 已有修复但待验收 | 未排期 | 0.46.0 已支持近容差 arc-arc 端点焊接并在 Creo 10 验证等价夹具；取得外部 gear10.json 后回放原案。 2026-11-29 派工 C 交叉引用：焊接候选诊断措辞修复随 BUG-207 交付（`cbae7d97`，0.51.1 登记）。 |
| [BUG-105](work-items/BUG-105.md) | P1 | 已有修复但待验收 | 未排期 | 回滚成功保持 ready 已验；派发前零变更及 ack_no_mutation 恢复失败态仍未实机。 |
| [BUG-107](work-items/BUG-107.md) | P1 | 已有修复但待验收 | 未排期 | 0.11.4 已修复生成器的缺头构建错误。外部报告记载 Creo 10 SDK 上 0.21.0 官方包零补丁编译成功；Creo 9 SDK 与原案运行期验收仍待对应证据。 |
| [BUG-110](work-items/BUG-110.md) | P1 | 已有修复但待验收 | 未排期 | ack_failure 已实现；11/07 仍 guard_only，零件/装配成功确认分支未触发，待健康失败态夹具。 |
| [BUG-114](work-items/BUG-114.md) | P1 | 已有修复但待验收 | 未排期 | 0.16.1 在 Creo 12.4 已验新零件、新装配失败清理、同名复建及已保存件回滚。剩 Creo 10 原案中清理后的事务效果核对。 |
| [BUG-116](work-items/BUG-116.md) | P1 | 已有修复但待验收 | 未排期 | 0.19.3反馈P1/P5：draft 中性面示例改几何平面形式并说明两种解析语义，原生失败带 `failed_reference` 与候选数/ID；实机文案与建模效果未验。 |
| [BUG-117](work-items/BUG-117.md) | P2 | 已有修复但待验收 | 未排期 | 0.19.3反馈P4：targets 对象形式改单条可读拒绝并给合法示例，依赖列表加重提提示；自动基准面合并开关未设计与实现。 |
| [BUG-135](work-items/BUG-135.md) | P2 | 已有修复但待验收 | 0.33.0（候选） | 0.31.1 反馈：element_tree 路线 `create_code=0` 但 `ProFeatureElemtreeExtract` 返回 -18 时直接回滚。离线新增显式 `accept_unverified_completion`（默认未设置不改旧计划字节），仅在无边界条件/模板时按几何验证继续并标注 `completion_verified_by=geometry`；panel 路线与带条件计划仍拒绝。**2026-11-20 Creo 10 实测：该宿主无法补全**——`ProFeatureElemtreeCreate` 仍 -18、用创建树 redefine 返回 -1、`ProSolidRegenerate` 后 `feature_incomplete=true` 且 quilt 0，作业 `21535fea…` 以 `SURFACE_LOFT_ACCEPT_INCOMPLETE` 失败并清理新模型；Creo 10 只能走 resident_panel。剩：Creo 12.4 成功路径。 |
| [BUG-136](work-items/BUG-136.md) | P2 | 已有修复但待验收 | 0.33.0（候选） | 0.31.1 反馈：`mate_offset`/`align` 被当圆柱面要求、文案不写实际约束类型。离线按 mate/mate_offset/align/align_offset 要求平面、insert 要求圆柱、csys 跳过，并输出实际类型。**2026-11-20 本机 Creo 10 实机通过**：`test_t09_assembly_replay --live` 六类约束全通过（`mate_offset` 偏移 25→40 被观察到）；圆柱面 `mate_offset` 被拒并写 `mate_offset needs a real plane`（`7e748410…`）；平面 `insert` 仍要求 `PRO_SRF_CYL`（`d7ddf3cb…`）；`csys` succeeded + 保存重载 true（`54ab2895…`）。剩：Creo 12.4 与 Arm7 原模型 60 条配合全量。 |
| [DEV-096](work-items/DEV-096.md) | P2 | 已有修复但待验收 | 0.33.0（候选） | 发布记录门禁此前只校验 `previous_release_commit` 的 40-hex 形状。离线新增与 `RELEASE-<ver>.md`“上一版本”行提交号的交叉校验，并在存在 `.git` 时用 `rev-parse v<previous>^{commit}` 核对标签指向；剩对现存发布记录回归与负例复核。 |
| [FEAT-096](work-items/FEAT-096.md) | P1 | 已有修复但待验收 | 0.54.0（第二轮已交付）；剩余未排期 | 本轮 `near` 加入样条折线近点与未计距 ID，Creo 10 夹具和旧快照回填通过。2026-12-01 第二轮：新增只读工具 `creo_measure_edge_nearest`（`edge_nearest` 单通道作业，工具数 115→116），端点 / 弯曲处 / 同边双极小 / 跨边平局 / 直线自检五用例 Creo 10 通过，折线凹侧低估 0.004946 mm 已量化。剩原件 R177.8 交线、英寸实机、Creo 9 与 WorkBuddy 黑盒。 |
| [FEAT-103](work-items/FEAT-103.md) | P2 | 已有修复但待验收 | 0.54.0（已交付）；WorkBuddy 黑盒待验 | 模型列表按状态过滤，游标与状态绑定。失败记录清理沿现有 reconcile 安全流程，剩发布与 WorkBuddy 验收。 |
| [FEAT-104](work-items/FEAT-104.md) | P2 | 已有修复但待验收 | 0.54.0（已交付）；WorkBuddy 黑盒待验 | 组件移除接受显式 label，按同一组件引用执行。剩发布与 WorkBuddy 验收。 |
| [FEAT-097](work-items/FEAT-097.md) | P1 | 已有修复但待验收 | 0.52.0 | 0.52.0 交付 `geometry_selector` 的 `on_faces`/`length_range_mm`/`expected_count`（`f0c3b610`）与 `expected_count` 拒绝文案修正（`0d3ca7b3`）；Creo 10 实机 4/4（唯一交线 round 成功、长度筛选与旧面 ID 拒绝）、相交曲面样件 3/3（通孔顶/底圆边唯一命中并 round，体积 5214.6018→5185.2247 mm³×2）、四场景 12/12（一对面共享 10/16 mm 两段：默认与 expected_count=2 拒绝、长度筛选唯一命中并 round；孔壁缝分两半各命中一弧；两个同半径孔互不影响；Ø10→Ø16 改型后旧壁/旧圆边失效被拒、新 ids 重新解析成功）。剩：Creo 9/12.4、WorkBuddy 黑盒与单次选择多段（需多条 reference 或长度筛选）。 |

| [DEV-118](work-items/DEV-118.md) | P2 | 已有修复但待验收 | 0.61.1 | Phase 3 T3.1–T3.4 原生 46 TU 增量编译（单 TU 5.42 s，约 -68%）与 Python 核心模块按域拆分（`schema.py` 805 行、`operation_results.py` 149 行、`reconciliation.py` 94 行、`generic_bridge.py` 2,485 行、`capabilities.py` 1,001 行）；无 `.git` 独立源码树全量单测 5,157 项通过、Creo 10 `test_bug246_feat125_live.py` 4/4 保存重载通过；随 0.61.1 发版。 |
| [DEV-119](work-items/DEV-119.md) | P2 | 已有修复但待验收 | 0.61.1 | Phase 3 T3.3/T3.4 `server.py`（5,039→414 行，15 个 `server_parts/tools_*.py`）与 `bridge.py`（3,318→248 行，`bridge_parts/` 依赖注入边界与 `bridge_runtime` 组合根）均已拆分完毕；MCP 120 工具快照逐字节一致，无 `.git` 独立源码树全量单测 5,157 项通过；随 0.61.1 发版。 |
| [DEV-120](work-items/DEV-120.md) | P2 | 已有修复但待验收 | 0.61.1 | Phase 2 目录瘦身完成：127 个未被单测/门禁引用的历史实机脚本迁入 `tools/live_tests/`（68 个门禁/契约驱动留在 `tools/`），已关闭的 12 份工作卡经 `archive/pre-workitems-cleanup-v0.61.0` 归档，删除零引用 `docs/validation_install_fix.json`，并修复原生布局门禁对生成文件 `constants.inc` 的误判；随 0.61.1 发版。 |

## 观察中

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [BUG-214](work-items/BUG-214.md) | P1 | 观察中 | 0.61.1 | 2026-12-07 已验收：配置注入自动加载面板回调后，`resident_panel` 三连三轮 5 作业全 succeeded、23/23 断言、`saved_file_reloaded_and_verified=true`（800/400/400 mm²、加厚 1600 mm³），未再现 -11；本地作业需 `creo_worker_launch=direct`（测试环境差异）。剩：自然故障会话出现 -11 时确认重启指引。 |
| [BUG-220](work-items/BUG-220.md) | P1 | 观察中 | 0.61.1 | 2026-12-07 同型拒收实机复现并修复：槽形 `r=5.025` + `geometry_tolerance_mm=0.001` 触发 `GEOMETRY_DEVIATION_REJECTED` 后 worker 曾挂起 600 s；根因是正常路径释放选择句柄后未置空、catch 二次 `ProSelectionFree`。修复后拒收 job `50918d46…` 28.58 s failed，同标签重建 job `b25d7e8d…` 9.19 s 成功 revision 2。剩：A44 原始 82 mm 轮廓未复现，自然现场再观察。 |
| [BUG-005](work-items/BUG-005.md) | P1 | 观察中 | 未排期 | 新现场再查；依赖：新现场。 |
| [BUG-021](work-items/BUG-021.md) | P1 | 观察中 | 未排期 | 朋友新反馈再查；依赖：新现场。 |
| [BUG-088](work-items/BUG-088.md) | P2 | 观察中 | 未排期 | Creo 10 原案再查；依赖：原始日志。 |

## 其它 agent 处理范围

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [BUG-003](BACKLOG_COMPLETED.md#legacy-bug-003) | P1 | 其它 agent 处理范围 | 未排期 | 与 FEAT-010 及反馈批对账；依赖：实机/原件。 |
| [BUG-032](work-items/BUG-032.md) | P1 | 其它 agent 处理范围 | 未排期 | green/white 面距、外部差异；依赖：外部环境。 |
| [BUG-045](work-items/BUG-045.md) | P2 | 其它 agent 处理范围 | 未排期 | 内核阈值扫描、外部 -2；依赖：健康会话/原报文。 |
| [BUG-046](work-items/BUG-046.md) | P1 | 其它 agent 处理范围 | 未排期 | revolve 与一体增料路线；依赖：原生方案。 |
| [BUG-050](work-items/BUG-050.md) | P1 | 其它 agent 处理范围 | 未排期 | 原切线闭环/53 mm 混合轮廓；依赖：原输入。 |
| [BUG-051](work-items/BUG-051.md) | P1 | 其它 agent 处理范围 | 未排期 | 完整原案与 coordinates 对照；依赖：原输入/日志。 |
| [BUG-064](work-items/BUG-064.md) | P1 | 其它 agent 处理范围 | 未排期 | surface 引用、无第二参照、外部原案；依赖：原件/实机。 |
| [BUG-084](work-items/BUG-084.md) | P1 | 其它 agent 处理范围 | 未排期 | 三引用等价与外部原案；依赖：原件/实机。 |
| [BUG-095](work-items/BUG-095.md) | P2 | 其它 agent 处理范围 | 未排期 | 本机已验，待原负责人交付裁定；报告方同面/同模型仍缺 request.json；依赖：request.json。 |
| [BUG-103](work-items/BUG-103.md) | P1 | 其它 agent 处理范围 | 未排期 | 四壁矩阵、UI 对照、外部差异；依赖：Creo 10 环境。 |
| [BUG-113](work-items/BUG-113.md) | P1 | 其它 agent 处理范围 | 未排期 | 外部 Backup/回滚原案；依赖：MCP/job/native/检查点。2026-11-21 受控对照：干净会话连续 10 次保存成功、30 s 延迟仍失败、Restart Manager 无持有者、锁 latest/next/verify 均未复现 -1，判定与前一会话状态相关而非外部文件锁；新增失败瞬间可读性诊断（`source_checkpoint_readable`/`candidate_readability`），随 0.35.3 发布。 |
| [BUG-115](work-items/BUG-115.md) | P2 | 其它 agent 处理范围（已交付 0.18.4 H12 回执复验子项） | 0.18.4（H12 子项已交付）；剩余未排期 | 原生 -4 根因、其它组合；依赖：原生机制。0.19.3 B 批只补诊断：`ProFeatureGeomitemVisit` 失败时回执带 ProError 数值、标签与「引用原始 target 或用 quilt 几何 ID」的替代方式，未改解析语义。 |
| [DEV-054](work-items/DEV-054.md) | P2 | 其它 agent 处理范围 | 未排期 | 原负责人仍有本地维护记录未提交；分支/归档与发布状态核对由其继续，本批只对账。 |
| [DEV-067](work-items/DEV-067.md) | P2 | 其它 agent 处理范围 | 未排期 | A01/A03/B01/D02 已进入本地集成，A02 已交付；协调原负责人验收/发布，其它组未全实现。 |
| [DEV-069](work-items/DEV-069.md) | P1 | 其它 agent 处理范围 | 未排期 | chatgpt/0.17.1 反馈归原批负责人；保真、钣金增料/角部、原现场与发布后核对未闭环。 |
| [DEV-072](work-items/DEV-072.md) | P1 | 其它 agent 处理范围 | 未排期 | 代码及组合编译已有；原生诊断实机/保存重载、真实附件下载与 0.17.4 发布核对归原负责人。 |
| [FEAT-035](work-items/FEAT-035.md) | P2 | 其它 agent 处理范围 | 未排期 | 标准孔实现已进入本地集成；孔表/深度和扩展原生矩阵由原负责人收口。 |
| [FEAT-057](work-items/FEAT-057.md) | P2 | 部分交付 0.35.6 子项（装配路径与扫描证据）；缺材料/抑制/嵌套与混合密度真实质量、主惯量未排期 | 0.18.1（已发布）；0.35.6（装配路径已交付）；余项未排期 | 质量属性已随 0.18.0 集成；0.18.1 补 `mass_unavailable_reason` 回执契约与单位口径。2026-11-22 放开装配：体积/面积/几何重心与质量重心、只读 occurrence 扫描（缺材料/未解析/截断即拒绝质量）、有效平均密度标记；Creo 10 三实例装配体积 2200 mm³、面积 1680 mm²、重心与解析值一致。剩：缺材料组件、抑制/嵌套、混合密度真实质量（Creo 10 材料密度查询 -1）、主惯量。 |
| [FEAT-059](work-items/FEAT-059.md) | P2 | 其它 agent 处理范围（已交付 0.18.0 事务日志底座子项） | 未排期（剩余范围） | 事务日志底座随 0.18.0 集成；原生骨架创建、受管身份/依赖、完整多模型事务未实现，未排期。 |
| [FEAT-063](work-items/FEAT-063.md) | P2 | 其它 agent 处理范围 | 未排期 | 只读 box_frame 规划器软件完成并进入本地集成；模板原生/保存重载仍未验。 |

## 开发中

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |

## 部分交付，剩余待验收

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [FEAT-086](work-items/FEAT-086.md) | P1 | 部分交付，剩余待验收 | 0.55.0（离线预检与就绪诊断子项）；原生曲线链实机未排期 | 0.55.0 交付 `creo_surface_loft(mode="preflight_references")` 离线端点预检与混合草绘兼容，并关联 FEAT-029 就绪诊断；Creo 10 `bulb_bow_v2` 7 条曲线 ID 预检通过（7/7）。剩余：原生曲线链拾取、改型与保存重载及 Creo 9/12.4 实机。 |
| [DEV-002](work-items/DEV-002.md) | P2 | 部分交付，剩余待验收 | 0.45.2（第四、五批） | Python 服务包化、新旧 MCP 入口、离线协议和独立安装验收完成。第三批 T5 实机及其余测试布局仍开放。 |
| [DEV-077](work-items/DEV-077.md) | P1 | R01—R04 已随 0.19.2 交付；实机/黑盒/远端余项待接手 | 0.19.2 | 0.18.2四份反馈对比归档、RELEASING/POSTCHECK回填、台账计数门禁、质量属性诊断与阶段计时回退；R01可配rotation_tolerance、R02质量属性提示/get_job 300s/known_limitations/plan_examples已在0.19.1交付；0.19.2新增草图closure_tolerance/snap_endpoints/偏差断言、mirror feature引用与回执、session_health降级策略、quilt_merge消耗回执；余项见DEV-077-HANDOFF R01—R08。 |
| [DEV-100](work-items/DEV-100.md) | P1 | 部分交付，剩余待验收 | 0.44.0（子项已交付）；剩余未排期 | 0.44.0 已交付 BUG-186/FEAT-084/FEAT-085/草图闭合与旋转轴弧度等子项；剩余项及跨环境验收按各子卡跟踪。 |
| [DEV-091](work-items/DEV-091.md) | P1 | 部分交付，剩余待验收 | 未排期 | 四原件归档、源码对照与分批计划已完成；R/M1/A0/A1/G1 已实现，原生构建成功，M1/A0/A1 实机通过并保存重载。A2（61条）与 G1 原生选区仍待输入/查证，Arm2 完整装配未逐条对照。 |
| [BUG-193](work-items/BUG-193.md) | P1 | 部分交付 | 0.51.1 | 0.46.1 已交付提交前零锁预检并通过 Creo 10 保存重载；0.51.0 补 compact `runtime_callable` 与隐藏窗口 `hung_window_note`。剩余为 Creo 9/12.4 实机及本版提交后的 WorkBuddy 黑盒复验。 |
| [FEAT-078](work-items/FEAT-078.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.45.0 已交付实体面包围盒修正，Creo 10 已验三种零件及旋转装配。待外部原计划、Creo 9/12 与 WorkBuddy 复验。 |
| [DEV-076](work-items/DEV-076.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.19.1 已交付 H13/H15/H16，Creo 12.4 已验。H14 交线诊断、H17 原件、H18 同载荷与 H19 旧输入继续按工作卡跟踪。 |
| [BUG-076](work-items/BUG-076.md) | P1 | 部分交付 0.32.0（组件列表分页已实施；真实零件全链路复核仍待） | 未排期 | 0.32.0 已交付组件列表分页。待真实零件全链路及公开接口复核；阻断修复由 BUG-077 跟踪。 |
| [BUG-094](work-items/BUG-094.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.45.0 已交付有向轴角度约定并验证位置与重载。用同一有向轴对照两个历史 MCP 版本的结果。 |
| [BUG-119](work-items/BUG-119.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.23.1 已交付已有实体上的曲面放样修正，Creo 12.4 已验。待 Creo 9/10 原场景、非毫米单位及 WorkBuddy 复验。 |
| [BUG-134](work-items/BUG-134.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.33.0 已交付面板模型定位修正，Creo 10 主场景通过。待 Creo 12.4、PANEL_MODEL_UNAVAILABLE 失败路径和 WorkBuddy 黑盒。 |
| [DEV-095](work-items/DEV-095.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.33.0 已交付模型名、host_release 与 payload_sha256 披露，Creo 10 已验。待 Creo 12.4、运行中 DLL 与认证 payload 的绑定证明及 WorkBuddy 黑盒。 |
| [BUG-129](work-items/BUG-129.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.27.0 已交付宽度方向映射说明。取得 Arm2 原模型与 placement 输入，逐项核对装配位置，并在 Creo 12.4/10 复测。 |
| [BUG-102](work-items/BUG-102.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.45.0 已交付拔模方向修正。取得原倒角、圆角夹具，在 Creo 10 核实历史返回码 -1。 |
| [BUG-108](work-items/BUG-108.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.45.0 已交付默认草图保真修正。复验原长链的 0.004 mm 漂移，并采集显式 coordinates 模式下的 accepted_rigid 实例。 |
| [BUG-130](work-items/BUG-130.md) | P1 | 部分交付，剩余待验收 | 未排期 | 先复验旧样件 bulb_verified_03989988，再核对装配 STL、Creo 9／12.4 及完整曲面偏差上界。0.45.1 的精度结论限于已测样件的抽样。 |
| [BUG-191](work-items/BUG-191.md) | P1 | 部分交付，剩余待验收 | 0.45.0 | 交付保存前加料净体积保护，整单回滚、revision 和重载几何通过。原始摆杆同输入复现与定因待验。 |
| [FEAT-074](work-items/FEAT-074.md) | P2 | 部分交付，剩余待验收 | 0.36.0（选面、预览与回执）；面角色组待验收 | 同计划拔模按特征标签限定面，支持 JPEG 视图与像素规格，清理输入可复制，会报共享边与端点间隙。面角色组与原弧线仍无证据。 |
| [BUG-143](work-items/BUG-143.md) | P1 | 部分交付 0.35.6 子项；闭合锥面 trim 与其他非圆柱形态未排期 | 0.35.0（子项已交付）；0.35.2（镜像防护与标签实机已交付）；0.35.3（非圆柱链路与保存闭环证据已交付）；0.35.6（固体镜像根因与创建前拒绝已交付）；余项未排期 | 闭合锥面 trim 受面积测量限制；待验其他非圆柱形态及外部报告环境。 |
| [FEAT-071](work-items/FEAT-071.md) | P2 | 部分交付 0.35.0，剩余待验收 | 0.35.0（子项已交付）；剩余未排期 | `d1_d2` 与独立 `creo_chamfer` 契约已落地；Creo 10 实机 2/5 与 5/2 各去除 250 mm³，D1 落在非 `reference_surface` 相邻面，已随 v0.35.0 发布。剩：其他参考面组合、曲面边与其他 Creo 版本。 |
| [BUG-140](work-items/BUG-140.md) | P1 | 部分交付 0.35.0，剩余待验收 | 0.35.0（子项已交付）；剩余未排期 | legacy 候选惰性求值并设 8 依赖上限（10 依赖 0.415647 s/1024 → 1.8 µs/0），已随 v0.35.0 发布。剩：真实构建缓存端到端启动计时。 |
| [BUG-141](work-items/BUG-141.md) | P1 | 已交付 0.51.1 子项（force_new_session 具名，随 FEAT-072）；剩余待验收 | 0.35.0（子项已交付）；剩余未排期 | 仅忽略可确认退出的进程，`selection_required` 不再被 `force_ready` 绕过，已随 v0.35.0 发布。剩：真实僵尸进程现场。 |
| [BUG-139](work-items/BUG-139.md) | P1 | 部分交付 0.34.0，剩余待验收 | 0.34.0（子项已交付）；剩余未排期 | 启动协调器探测超时可配、成功探测循环外落地、`connecting` 相位、预算分段、recent-connected/`force_ready` 降级、身份归因与错误上下文已交付；26 项定向单测通过，本机 Creo 10 冷启动→ready→FEAT-070 建模及保存重载通过，已随 v0.34.0 发布。剩：`force_ready` 与失败路径文案的实机夹具，其他环境按反馈补录。 |
| [FEAT-070](work-items/FEAT-070.md) | P2 | 部分交付 0.34.0，剩余待验收 | 0.34.0（子项已交付）；剩余未排期 | `creo_redefine_solidify_body` 已公开（109→110），`strategy=new` 在本机 Creo 10 解除实体化主体自锁，redefine/regenerate=0、体积 55087038135.823044 mm³ 不变、保存重载 true；非实体化目标按 phase/原始码失败并回滚，已随 v0.34.0 发布。剩：`strategy=existing` 在该几何的 Creo 模态稳定性、本轮 quilt 142 G1 复测、真实船体非圆剖面与其他环境。 |
| [BUG-121](work-items/BUG-121.md) | P2 | 部分交付，剩余待验收 | 0.24.0（子项）；剩余未排期 | 只读型计划（`export`/`dump_tree`/`mass_properties`/`surface_group_measure`/`surface_curvature`/`udf_inspect`）在 Python 侧自动按只读准入并记 `readonly_source`，不再被 GUI 保存造成的基线漂移挡住；写计划的 `model_reconciliation_required` 失败消息追加 `creo_reconcile_model` 动作指引，原生原文保留在 `native_message`。离线 11 项单测通过；Creo 12.4 实机多轮导出均成功（最新 `...T160310` 作业 `7b7ec1450490427598a2dbe72b99941c`，`...T150422`/`...T145133` 同结论），`job.json` 记 `readonly=true`/`readonly_source=inspection_only_plan`；GUI 保存造成的漂移与 Creo 10 未验。 |
| [BUG-122](work-items/BUG-122.md) | P1 | 部分交付，剩余待验收 | 0.27.0（准入接线修复）；Creo 10 未验 | 2026-11-17离线修复：提交使用同worker实测观测的身份副本，与能力披露一致；真实parser/观测落盘/读取/submit回归通过，同worker已知-18在lock/job前拒绝，跨worker及supported/unknown不误拒。模板XML仍需Extract，不再作为免抽取建议。Creo10第二次拒绝无空壳、WorkBuddy黑盒待验；未来panel按路线准入仍随BUG-120推进。保护修复不等于成型。 |
| [FEAT-067](work-items/FEAT-067.md) | P2 | 部分交付，剩余待验收 | 0.24.0（子项）；剩余未排期 | 补验包围盒与总面积断言在装配、英寸或未知单位、空面及单面测量失败时的回执。 |
| [BUG-124](work-items/BUG-124.md) | P2 | 部分交付，剩余待验收 | 0.24.0（子项）；剩余未排期 | 补验 Creo 10 导入与重载、纯曲面样本、英寸模型回滚，以及导入面组能否用于合并或镜像。 |
| [DEV-027](work-items/DEV-027.md) | P2 | 部分交付，剩余待验收 | 未排期 | 真实世代回收、二进制可复现性及副本外部改动/登记不一致分支待验。 |
| [DEV-044](work-items/DEV-044.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.4.7 五组已有后续证据；保留 DEV-027 等整计划关联余项，避免按旧末段重复安排迁移。 |
| [DEV-051](work-items/DEV-051.md) | P1 | 部分交付，剩余待验收 | 未排期 | 历史离线批已交付；四壁后续、嵌套回导、原件缺项及公开预算契约按子卡对账。 |
| [DEV-053](work-items/DEV-053.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.11.1 已完成 Q01 对 P07/P08/P11 的实机覆盖。P13 性能后续按新问题启动，P16 原 TXT 完整场景与缺件验收仍开放。 |
| [DEV-070](work-items/DEV-070.md) | P2 | 部分交付，剩余待验收 | 未排期 | 四附件校验及 API 回退已写；真实远端回退和旧附件/摘要冲突外置核对待原负责人完成。 |
| [DEV-071](work-items/DEV-071.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.17.3 离线修复已合主干；原生阶段码/miter 回执实机观察待补，53mm 根因归 BUG-050/051。 |
| [DEV-083](work-items/DEV-083.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.23.1/0.23.2 记录/状态/链接门禁已交付；0.25.0 续项已随 0.26.0 交付（部分子项）：交付快照与ID完备性、交付版本/实际Release列、差异说明收窄、完成档案覆盖、发布前后证据与前版基线、审定TXT白名单；专项单测通过，未实机。 |
| [DEV-074](work-items/DEV-074.md) | P1 | 已交付 0.18.3/0.18.4/0.19.0 子项；Creo 9/10 未排期 | 0.19.0（子项已交付） | 0.19.0 交付 H03 `creo_quilt_merge` 公开（两片 400→800 mm²）、H08 `creo_surface_round` 与 `creo_measure_surface_curvature` 实机、H10 五爪整瓶整链 63 项检查；H05 钣金附着增料、H07 独立 quilt 偏置、钣金成形类与任意非平面 fill 为不可用或未取证，门禁保持；仍开放：百叶/格栅/凸台/铰链/耳、格栅 cut 定因、Creo 9/10 与 WorkBuddy。 |
| [FEAT-004](work-items/FEAT-004.md) | P2 | 部分交付，剩余待验收 | 未排期 | rebase 后 18/18 实机已补；装配/骨架/族表尺寸、分类和同计划先后语义仍未验。 |
| [FEAT-005](BACKLOG_COMPLETED.md#legacy-feat-005) | P2 | 部分交付，剩余待验收 | 未排期 | 过期 revision 错误上下文已实现；公开 stdio 验收未记录，继续保持入队前拒绝。 |
| [FEAT-006](work-items/FEAT-006.md) | P2 | 部分交付，剩余待验收 | 未排期 | 接管/收养主线已验；卡内既有剩余范围继续保留，异常所有权不以健康夹具替代。 |
| [FEAT-007](work-items/FEAT-007.md) | P2 | 部分交付，剩余待验收 | 未排期 | 长轮询已实现且实机六项通过；真实长任务/stdin 取消与公开进度细分仍开放。 |
| [FEAT-008](work-items/FEAT-008.md) | P2 | 部分交付 0.32.0（边与面引用槽位预检已实施；首批其余范围仍缺） | 0.32.0（子项已交付） | entity_ids/中心线计数及重建配套已验；其余首批范围与真多中心线原件仍缺。 |
| [FEAT-012](work-items/FEAT-012.md) | P2 | 部分交付 0.30.0，剩余待验收 | 未排期 | 矩阵放置已验；显式源件更新/嵌套及内核精度扫描待补，阈值不改。 |
| [FEAT-014](work-items/FEAT-014.md) | P2 | 已交付 0.18.4/0.19.0 反证子项（附着增料与成形类均不可用，门禁保持）；其余未排期 | 0.19.0（反证子项已交付） | 四壁基础/origin/选边已有；附着增料经 Creo 12.4 反证不可用（直接 add −1、union 吞并钣金体）；成形类 corner relief/草图成形 create 失败或再生失败，hem/jog 无 API，格栅 cut 未取证；连续多边折边、格栅孔、凸台/铰链/耳未排期。 2026-11-29 派工 D：H05 融合限制 Creo 10 实测补齐（job `8dd611c8`）；0.51.1 登记。 |
| [FEAT-018](work-items/FEAT-018.md) | P1 | 部分交付，剩余待验收 | 未排期 | 补四动作的 revision、凭证/过期、幂等、owner、再次中断与后续编辑矩阵。0.19.3 B 批新增只读 `completion_review`（五档 verdict + signals，明确不授权重放/改 revision）；恢复状态机与令牌未改。 |
| [FEAT-020](work-items/FEAT-020.md) | P2 | 部分交付，剩余待验收 | 未排期 | 更新预算/force 已实现；真实断网/限流及失败期间继续建模待验。 |
| [FEAT-022](work-items/FEAT-022.md) | P2 | 部分交付，剩余待验收 | 未排期 | 真实连接器升级前后核对路径、启动身份和工具版本；本地部署指纹已实现。 |
| [FEAT-023](work-items/FEAT-023.md) | P2 | 部分交付 0.32.0；0.60.0 子项已交付（精简回执、组件列表分页与 `detail="poll"` 轻量轮询已实施；真实 stdio 字节未验） | 0.60.0 | BUG-242/#6 已补组件位姿四字段投影实机 38/38 一页 10,625 B 与 `creo_get_job(detail="poll")` 同记录缩小实测；剩余 jobs 日志、复杂请求/union 错误体量及规范化回执实机；capabilities 分页已闭环。 |
| [FEAT-029](work-items/FEAT-029.md) | P1 | 部分交付，剩余待验收 | 0.55.0（放样前会话就绪诊断子项）；跨代升级/多目录未排期 | 0.55.0 补充放样前会话就绪诊断与断连失效撤销；剩余跨代兼容升级/回退、多目录与公开验收，自动注册/签名另评估。 |
| [FEAT-030](work-items/FEAT-030.md) | P2 | 部分交付，剩余待验收 | 0.54.0（预检部分已交付）；Creo 9 加载未排期 | 15+2 种子本机矩阵已验；预检新增文件头版本和同哈希历史，选种至作业快照须哈希一致。剩 Creo 9 原生加载/重生。 |
| [FEAT-031](work-items/FEAT-031.md) | P2 | 部分交付，剩余待验收 | 未排期 | 两件装配导出/隔离回导已验；嵌套、外部引用与跨机重建边界仍开放。 |
| [FEAT-036](work-items/FEAT-036.md) | P2 | 部分交付，剩余待验收 | 未排期 | delete/suppress/resume 主线已验；组/阵列头随动仍未闭环。 |
| [FEAT-042](work-items/FEAT-042.md) | P1 | 部分交付，剩余待验收 | 未排期 | 接管、同模型并发编辑、真实再生失败及钣金语义仍需证据；通道 busy 不代替。 |
| [FEAT-043](work-items/FEAT-043.md) | P2 | 部分交付，剩余待验收 | 未排期 | 会话枚举主线已验；unknown、其它类型及真实并发枚举待补。 |
| [FEAT-044](work-items/FEAT-044.md) | P1 | 部分交付，剩余待验收 | 未排期 | 0.4.6 外部 Creo 10 已验证清场后打开 asm_mx.asm.16 并加载 8 个组件。显示失败、unknown、真实并发与新增字段的 WorkBuddy 专项复核仍待验。 |
| [FEAT-045](work-items/FEAT-045.md) | P2 | 部分交付，剩余待验收 | 未排期 | 只读装配检查主线已验；受限场景/外部原环境与公开黑盒保留。2026-11-19 DEV-092/T3 已完成 SDK 测量语义查证（member→owner 而非 root、outline 需排除基准、面积走 contour），逐实例 `bbox_world_mm` 与逐面面积字段尚未实现。 |
| [FEAT-046](work-items/FEAT-046.md) | P1 | 部分交付，剩余待验收 | 未排期 | erase 主线已有外部证据；本机矩阵、阻断分支与公开黑盒仍未齐。 |
| [FEAT-047](work-items/FEAT-047.md) | P1 | 部分交付，剩余待验收 | 未排期 | health 正常/异常分页主线已验；外部异常数据还原及原始响应字节核对按卡保留。 |
| [FEAT-048](work-items/FEAT-048.md) | P1 | 部分交付，剩余待验收 | 未排期 | 按路径/批量收养已有实机；准入分支泛化及卡内保留项待补，不重做首批。 |
| [FEAT-051](work-items/FEAT-051.md) | P2 | 部分交付 0.32.0（切除体积变化分型已实施；外部 -1 定因与实机矩阵仍缺） | 0.32.0（子项已交付） | requested/effective_flip 与 draft_failure 当前代码已有；外部 -1 定因、单位实机矩阵及回执补证仍开放。 |
| [FEAT-052](work-items/FEAT-052.md) | P2 | 部分交付，剩余待验收 | 未排期 | 分族上色主线已实机通过；真实 busy 并发与其余卡内矩阵未验，random/标签键归 FEAT-056。 |
| [FEAT-053](work-items/FEAT-053.md) | P2 | 部分交付，剩余待验收 | 未排期 | 三点定面与斜面草图已验；约束引用逐条核对未验证，关联 BUG-098 保留。 |
| [FEAT-058](work-items/FEAT-058.md) | P2 | 已交付 0.12.0/0.15.0/0.16.1/0.17.0/0.18.3 子项；坐标换参/扩展 frame 未排期 | 0.18.3（子项已交付） | H01 非零 `origin` 大跨度 resize 已修复（Creo 12.4 实机 14/14）；坐标换参、板厚回执新诊断、扩展 frame 与非矩形截面留原批未排期。 |
| [BUG-241](work-items/BUG-241.md) | P2 | 部分交付，剩余待验收 | 0.59.0 | 三点圆弧、失败偏差摘要、装配 near 拒绝、端点归一化与共圆吸附已交付并通过 Creo 10 实机；剩 Creo 12.4 复测与 WorkBuddy 黑盒。 |

## 部分交付，剩余待规划

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [DEV-116](work-items/DEV-116.md) | P2 | 部分交付，剩余待规划 | 0.61.0（主干瘦身与缓存清理已交付）；可选清理未排期 | 已随 0.61.0 交付主干历史文档裁剪（`archive/pre-docs-cleanup-v0.60.1` 标签留存完整历史）、门禁解耦与本地缓存清理（约 8.60 GB）；可选后续：人工盘点清理 `models/`、`tools/` 一次性旧脚本及遗留分支 `codex/bug-243-nested-link-gate`。 |
| [FEAT-101](work-items/FEAT-101.md) | P1 | 部分交付，剩余待规划 | 0.53.0（3A/3B）；0.58.0（离线网格、G2 与接缝配对）；其余未排期 | 已交付导线与截面采样折线的交点及顺序检查、双边接缝采样 G2 和自动配对。3C 面板相切原型未通过，3D 原生树与宿主验收、WorkBuddy 黑盒仍开放。 |
| [FEAT-102](work-items/FEAT-102.md) | P1 | 部分交付，剩余待规划（步骤 1、2、3a 已交付并实机验收；步骤 3b API 已交付、交切结果被内核阻断） | 0.53.0（步骤 1、2、3a 与 3b API 已交付）；交切结果实机未排期 | 按点保留 `keep_near_point` 与交切 schema/回执已交付；交切结果在 Creo 10 被内核阻断；待内核升级或面-面交线刀具路线。 |
| [FEAT-094](work-items/FEAT-094.md) | P2 | 部分交付，剩余待规划 | 0.50.0（范围边界与前置拦截）；剩余未排期 | 已界定 `creo_new_loft_part`（`new_part_only`）与已有零件 `creo_loft`（需已加载常驻回调）的契约边界；2026-11-28 已完成同 `model_id` 追加 loft 实机（revision 3→4、双特征保留、saved/reload）；剩：免回调追加与 7 截面/导线能力后续规划。 |
| [DEV-080](work-items/DEV-080.md) | P1 | 首批离线收口已随 0.19.3 交付；原生/实机余项待接手 | 0.19.3 | 接手0.19.0三份报告复核后仍未闭环的H01—H09及未编号缺口；首批交付手写TU头门控契约测试、COMPATIBILITY缺头降级说明、计数自检进CI；原生解耦/等价元素树、开放弧trim、残留quilt、原生截面面积、大作业compact、连续顶边选边、entities_file、native_bundle、负origin resize待Creo10 SDK或实机；解压单测发布前阻断与verify_stages优先留后续。 |
| [DEV-082](work-items/DEV-082.md) | P1 | 部分交付，剩余待规划 | 0.23.0（门禁已交付）；H01 未排期 | 0.19.3反馈P1-1/P1-2 的跨TU符号门控已交付；0.21.0反馈P1 把 `surface_loft`/`surface_boundary_fill` 从 `__has_include(<Probbl.h>)` 改为 `MECHDOG_HAS_BNBLN_TREE`（`ProElemId.h` 五个 `PRO_E_BNBLN_*`），worker/能力文案同步，随 0.23.0 发布，Creo 12.4 实机放样回归全 PASS。H01抽 `element_tree_json.h`、单一真值源、真实Creo10 SDK整包编译与运行期元素树再生仍开放。 |
| [DEV-101](work-items/DEV-101.md) | P1 | 部分交付，剩余待规划 | 0.44.0/0.47.1（已交付子项）；剩余未排期 | BUG-187..190、FEAT-088/089 已交付；剩余 FEAT-086/FEAT-087/DEV-092 待规划及跨环境验收。 |
| [DEV-030](work-items/DEV-030.md) | P1 | 部分交付，剩余待规划 | 未排期 | 推进 G2 底板/编辑、G3 履带/性能、G4 阵列；`vcvars64_env` 已随 0.4.4 交付，已放宽三键不重复调查。 |
| [FEAT-010](work-items/FEAT-010.md) | P2 | 部分交付，剩余待规划 | 0.11.1/0.17.3（子项已交付）；剩余未排期 | Right ±Z 与显式容差已交付；倾斜 frame、保真/原53mm输入、编辑重载和投影驱动仍开放。 |
| [DEV-046](work-items/DEV-046.md) | P1 | 部分交付，剩余待规划 | 未排期 | 前两批随 0.5.2、0.6.0 交付。第三批 FEAT-049 约束克隆、FEAT-050 结果比对待规划；源件更新/嵌套与世代回收仍见 FEAT-012、DEV-027。 |
| [FEAT-039](work-items/FEAT-039.md) | P1 | 部分交付，剩余待规划 | 未排期 | 0.32.0 已交付焊接准入判据，已支持的多截面放样见 FEAT-065。其余边界混合、独立 quilt 偏置、任意非平面 fill、trim 偏置语义与真实交线诊断仍待规划。H17/H18 原始输入及对照沿 DEV-076 跟踪。 |
| [BUG-123](work-items/BUG-123.md) | P1 | 部分交付，剩余待规划 | 0.24.0（子项）；剩余未排期 | 在 Creo 10 复测模板解析、创建后提取（原码 -18）；当前仅覆盖 3 截面＋3 导线。 |
| [FEAT-027](BACKLOG_COMPLETED.md#legacy-feat-027) | P3 | 部分交付，剩余待规划 | 未排期 | 墓碑与旧别名拒绝已交付；显式释放/重绑定接口和跨版本历史核对待规划。 |
| [DEV-066](work-items/DEV-066.md) | P2 | 部分交付，剩余待规划 | 未排期 | 来源降级子项已随 0.18.2 交付；其余 Git 读取、报告字段、负例捕获与 runtime 日志取消跟踪的余项，以及实机/升级/历史锁边界，见工作卡。 |
| [FEAT-033](work-items/FEAT-033.md) | P1 | 部分交付，剩余待规划 | 未排期（0.19.3 B 批 opt-in 已交付） | small/large 基准已有；`execute_plan(timeout_seconds)` 受控覆盖（60—7200，默认=服务配置）与 job 回执 `timeout_seconds`/`timeout_source`、看门狗按作业预算判定已交付；自动预算公式、阶段耗时公开契约与到期动作仍待规划，不以取消保存重载缩时。 |
| [FEAT-066](work-items/FEAT-066.md) | P1 | 部分交付，剩余待规划 | 0.23.0（已交付子项） | `b_spline` 精确 NURBS 实体随 0.23.0 发布，Creo 12.4 实机控制点回读偏差 2.6e-31 mm、两截面面积 1058.017278 mm² 对齐独立 de Boor oracle、保存重载一致，`surface_loft` 回归 PASS。剩余 `closed`、`dimensioning="coordinates"`、页面编辑未排期；Creo 10 运行期未验。 |
| [BUG-120](work-items/BUG-120.md) | P1 | 部分交付 0.31.0（任务 1–4 已交付，任务 5 接缝几何已验） | 0.31.0（本版子项） | 接缝 G1 已达标；实体化主体引用失效，健康相切实体尚未保存。Creo 10 单特征“末端点＋导线”再生失败，真实非圆船体截面映射待验。 |
| [FEAT-119](work-items/FEAT-119.md) | P2 | 部分交付，剩余待验收（P08/P09 实机闭环；P10-01/02/03 已直接修复） | 0.59.0 | 已交付 `sheetmetal_bend`/`rip`/`split_area`/端让空/`flange_profile` 及 P08/P09/P10-01~03 实机修复（`auto_relief`、`bend.height`、`sheetmetal_attached_wall`）；P10 下游切除/草图求解失败、FEAT-014 角部让空、Creo 12.4 与 WorkBuddy 黑盒仍开放。 |

<a id="未来能力候选"></a>
<a id="当前优先功能"></a>
| [DEV-081](work-items/DEV-081.md) | P1 | B1/B2/B3/B4 已随 0.20.0 实机验收交付；B5/B6 与 C 批黑盒待做 | 0.20.0 | B5 着色预览、B6 锥台/拔模及 WorkBuddy C0—C5 待做；前置条件、各批证据与黑盒提示词见卡。 |
| [FEAT-001](work-items/FEAT-001.md) | P1 | 已交付 0.51.1 子项（connect -4 重提交指引与 force_new_session 具名，随 FEAT-072）；剩余待规划 | 未排期 | 启动/重连/多会话状态检测及普通 retry、损坏通道恢复完整验收仍开放。 |
| [FEAT-009](work-items/FEAT-009.md) | P2 | 已交付 0.18.3 子项；动态准入已补；多截面/导线已由 FEAT-065 M1/M2 随 0.21.0 交付；闭合/连续性/非平面未排期 | 0.18.3（子项已交付） | 两截面直纹 `surface_loft` 0.18.3 已交付并实机；多截面/导线由 FEAT-065 M1/M2 0.21.0 交付；闭合/连续性/非平面/Creo 9/10 未验。 |
| [FEAT-124](work-items/FEAT-124.md) | P2 | 部分交付，剩余待规划 | 0.63.0（已交付子项）；剩余未排期 | `extrude` 双向 `to_surface`（`PRO_EXT_DEPTH_TO_REF`/`PRO_EXT_DEPTH_FROM_REF`、`to_surface_ref`/`depth2_surface_ref` 与特征树回读）已通过 Creo 10 实机与 WorkBuddy 黑盒；剩：大装配同源零件冻结快照复用待规划，Creo 9/12.4 待验。 |
| [FEAT-123](work-items/FEAT-123.md) | P2 | 部分交付，剩余待规划 | 0.63.0（已交付子项）；剩余未排期 | `helical_sweep`（3D 螺旋轨迹 + 原生 `sweep`，含 `spatial_curve.cpp` 标签登记修复）已通过 Creo 10 实机与 WorkBuddy 黑盒；剩：独立 `cosmetic_thread`（`PRO_FEAT_THREAD`）待 GUI 参照树取样，已在 `UNAVAILABLE_OPERATIONS` 门控。 |
| [FEAT-032](work-items/FEAT-032.md) | P2 | 部分交付，剩余待规划 | 0.63.0（已交付子项）；剩余未排期 | `curve_array_extrude`（任意 2D 开放/闭合路径按弧长切向对齐阵列 + `skip_instances` 跳站，逐站拉伸兼容空白零件与底座）与 2D `linear_pattern`（双方向网格）已通过 Creo 10 实机与 WorkBuddy 黑盒；剩：原生 `curve_pattern`（`PRO_GENPAT_CRV_DRIVEN`）待 GUI 参照树取样。 |
| [FEAT-135](work-items/FEAT-135.md) | P2 | 部分交付，剩余待规划 | 0.63.0（已交付子项）；剩余未排期 | `LoftOp` 与 `creo_loft` 新增 `reverse_sections` 与 `start_vertex_indices` 确定性反转闭合绕向/循环移位起点并单测通过；剩：原生相切控制与两节桨叶实机取样。 |
| [FEAT-136](work-items/FEAT-136.md) | P2 | 部分交付，剩余待规划 | 0.63.0（已交付子项）；剩余未排期 | `edge_filter` 新增 `feature` 按特征取边（`ProFeatureGeomitemVisit`），已通过 Creo 10 实机与 WorkBuddy 黑盒；剩：变半径与终止条件 `stop_at`。 |
| [BUG-164](work-items/BUG-164.md) | P2 | 部分交付，剩余待规划 | 0.63.0（已交付子项）；剩余未排期 | 新增 `assembly_pattern`、`replace_component`（支持省略 `label` 自动派生 `_rep`）、`body_pattern`、`composite_curve`、`check_interference`（`ProFit` + 世界 AABB 回退）、`set_material`（`ProMaterialCreate` 原生密度赋值）与 `angle`/`tangent`/`perpendicular` 约束，已通过 Creo 10 实机与 WorkBuddy 黑盒；剩：Creo 原生刚性组阵列。 |
| [FEAT-055](work-items/FEAT-055.md) | P2 | 已交付 0.18.4/0.19.0 子项（H08 曲面边圆角与数值曲率/G1 已公开并实机）；其余未排期 | 0.19.0（H08 子项已交付）；剩余未排期 | `creo_surface_round` 与 `creo_measure_surface_curvature` 已公开，公开工具 107；edge-chain、变半径/过渡、斑马/曲率梳图像无 API；重拟曲面操作链、merge/放样及原生查询补证未排期。 |

## 待规划

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [FEAT-181](work-items/FEAT-181.md) | P3 | 待规划 | 未排期 | 评估原生 `PRO_E_HELICAL_SWEEP` 连续解析螺旋特征（2026-12-17 反馈 §二.5）：SDK 元素树查证与参照取样，量化细牙长螺纹精度/耗时收益后决定是否实施；现有 `helical_sweep` 已稳定（ΔV=+0.14%），不阻塞当前批次。 |
| [FEAT-137](work-items/FEAT-137.md) | P2 | 待规划 | 未排期 | `creo_capabilities` 分页同时接受 cursor 与 `offset:limit` 字符串（2026-12-10 反馈 B6）；对齐 `next_page` 与 `creo_get_job` 契约。 |
| [FEAT-114](work-items/FEAT-114.md) | P2 | 待规划 | 未排期 | 同草图相切/相交轮廓 2D 布尔外环合并（`contours="union"`）、`feature_state delete` 伴随系统基准面自动策略与独立 `creo_linear_pattern` 工具（2026-12-02 护卫舰 9 项反馈问题 6/7/8a；换版组件已见 `BUG-167`，免回调追加放样已见 `FEAT-094`）。 |
| [FEAT-113](work-items/FEAT-113.md) | P3 | 待规划 | 未排期 | `creo_list_jobs` 17.1 s / `creo_list_models` 7.4 s / `creo_get_mass_properties` 8.2–9.1 s 偏慢（2026-12-02 娃娃机反馈问题 5）；先计时分解（文件扫描/JSON 解析/Toolkit 往返）再定缓存或索引策略，本轮不实施。 |
| [BUG-162](work-items/BUG-162.md) | P1 | 待规划 | 未排期 | 显式 `orthonormalize` 修正六位小数旋转矩阵，默认仍严格 1e-7。 |
| [BUG-163](work-items/BUG-163.md) | P2 | 待规划 | 未排期 | 圆角前置读取引用边弧半径，`size >= radius` 时给出排除建议。 |
| [BUG-165](work-items/BUG-165.md) | P1 | 待规划 | 未排期 | 多实体 B 样条共享顶点或合并，解决内核判未闭合。 |
| [BUG-167](work-items/BUG-167.md) | P1 | 待规划 | 未排期 | 新增 `creo_replace_component`，换版保留约束并核验体积/重载。 |
| [BUG-168](work-items/BUG-168.md) | P1 | 待规划 | 未排期 | 统一会话真相源、`open_file` 冲突出口、只读导出不占写锁。 |
| [FEAT-072](work-items/FEAT-072.md) | P1 | 已交付 0.51.1 子项（force_new_session 具名与 connect -4 重提交指引）；真实 ID A→A 与 Creo 9/12 未排期 | 0.35.6（选定与候选列表已交付）；余项未排期 | 只读候选列表、`session_id` 选定、`force_new_session` 与 connect -4 重提交回执已交付；剩真实 ID A→A、-36 点名 pid 实机与 Creo 9/12。 |
| [FEAT-073](work-items/FEAT-073.md) | P2 | 已交付 0.35.6 | 0.35.6（已交付）；WorkBuddy 黑盒与 Creo 9/12 未排期 | 有界批量只读质量属性，沿用单通道。2026-11-22 新增 `creo_get_mass_properties_batch`（工具 110→111）：1–16 模型、10–600 s 预算、逐项回执与 `error_kind`、坏 id/查询失败不吞掉其它项、busy/超时停止后续项；Creo 10 实机 15/15（两件 4000/1000 mm³ 一次批量、混入两个坏 id 仍保留两个好读数、17 项与重复项提交前拒绝、what-if 31.4/7.85 g、revision 不变），补验 11/11（16 项满批 131.188 s/180 s、真实 `toolkit_busy`、真实在飞超时且作业随后自行完成）。剩：120 s 全窗口超时、WorkBuddy 黑盒、Creo 9/12。 |
| [DEV-094](work-items/DEV-094.md) | P1 | 部分交付 0.32.0（六项离线子项与 `revolve_axis_plane_relation` 已实施；同圆多弧段、容差对照、双 R20 与回转轴四档已实机回归） | 0.32.0（子项已交付） | 其余实机回归、圆弧保形、Arm7 区域切除、G2 几何证据、实体边链与嵌套子装配 |
| [DEV-092](work-items/DEV-092.md) | P1 | 部分交付 0.30.0（T0/T1/T2/T4 软件层完成；T3 查证；T5 待输入） | 未排期 | Creo 13.4/0.26.0 装配反馈已对照 0.27.0；SDK 原包/433 头文件逐项校验通过。T1 容差贯通（见 BUG-133）、T2 列约定、T4 约束整组替换说明与阶段化诊断已实现并通过离线回归。剩：T3 逐实例 bbox/逐面面积需实现并实机测量；T5 缺说明书 8.2/8.5、9 件模型与 22 条引用；产品执行器构建与 Creo 实机均未授权。 |
| [DEV-090](work-items/DEV-090.md) | P1 | 部分交付，剩余待验收 | 0.27.0（G2 实机子项）；其余未排期 | 0.25.0 已交付T1/T2/T3组合首壁/T4/T5/T6a/T6b/T8与T7诊断措辞；新反馈的方向偏差、锚点与选区分别归BUG-129、FEAT-068/069（签名已补，完整草图/API未核）。本卡续多约束求解/保存重载、parallel/distance、T7实测及黑盒，见DEV-091计划；G2 已实机验证（2026-11-17 本机 Creo 12.4：R5 圆弧 `107.3015`→G2 `80.0793 mm³`，R30 `3862.8331`→`2883.2442 mm³`，四条均 `committed` 且保存重载通过，G2 表面非圆柱、相对圆弧少 25.37%，排除静默退化），`RoundOp` 增可选 `curvature_continuous`；曲率连续性未测，Arm7 实体边与 Creo10/9 未验，Creo10不外推。 |
| [FEAT-068](work-items/FEAT-068.md) | P1 | 部分交付 0.32.0（同圆多弧段文案与判据已实机验收；倒角邻面与多约束组合仍待验收） | 0.32.0（子项已交付） | 已接通单点直边、圆边（含角度过滤）、装配选择器与解析后平面/圆柱校验；实机直边/圆边圆角、coincident+concentric 与保存重载通过。倒角邻面、61条可解性与多约束组合仍待验收。 |
| [FEAT-065](work-items/FEAT-065.md) | P1 | 已交付 0.21.0（M1/M2）、0.22.0（M3/M4）与 0.23.1（补充）子项；剩余未排期 | 未排期 | `curvature`、`normal` 及导线边界仍拒绝。待查 `ADV_VIA_CRV` 和 compact 裁剪，补验非平面邻面、两端异向相切、Creo 9/10 及 WorkBuddy 黑盒。球鼻艏外形与接船体见卡。 |
| [DEV-003](BACKLOG_COMPLETED.md#legacy-dev-003) | P2 | 开发中（未发版；P1 执行上下文已落地） | 未排期 | 已新增 `native/worker_core.h` 承载共享声明，`utf8`/`wide`/`connect_creo`/投递包装/只读 constants 接口统一；剩余：分派器与共享状态继续收口，原生测试目录整理（计划见 `.trae/documents/拆分上帝文件与增量编译计划.md`）。 |
| [DEV-004](BACKLOG_COMPLETED.md#legacy-dev-004) | P2 | 开发中（未发版；P3 文件拆分与实机验收已完成） | 未排期 | worker/geometry/generic/drawing 等已拆独立 TU，接入 PCH/增量编译与显式 obj 链接；布局门禁完成；剩余原生测试目录整理。详见完成档案与历史记录。 |
| [DEV-005](BACKLOG_COMPLETED.md#legacy-dev-005) | P2 | 待规划 | 未排期 | 按工具和参数用法记录本机哪些测过、哪些没测，并注明真实环境，同步安装和能力说明。其他环境收到具体反馈再补；不要求双版本验收，也不能拿“82 工具测过”的汇总代替每种用法的兼容性测试。 |
| [DEV-006](BACKLOG_COMPLETED.md#legacy-dev-006) | P2 | 待规划 | 未排期 | 按工具分支补成功/非法输入、真并发与保存重载；需对应 SDK/种子/UDF 环境，黑盒单列。 |
| [DEV-007](BACKLOG_COMPLETED.md#legacy-dev-007) | P2 | 待规划 | 未排期 | 复用 DEV-006 的发布回归清单，按环境记录；模拟/本地直调不代替公开 MCP。 |
| [DEV-008](BACKLOG_COMPLETED.md#legacy-dev-008) | P3 | 待规划 | 未排期 | 查清旧清单第 5/6/7/9 项分别来自哪里、现在归哪个任务，补上对照关系。来源是 NEXT_STEPS_025 的“完善建议 5”。 |
| [DEV-009](BACKLOG_COMPLETED.md#legacy-dev-009) | P2 | 待规划 | 未排期 | 按模块分别整理代码格式，每批完成后做回归检查，不自动增加历史问题的豁免项。2026-10-14 的历史统计为 67 条 Ruff 问题、36 个 Python 和 14 个 C++ 文件，见历史记录。 |
| [DEV-031](work-items/DEV-031.md) | P2 | 待规划 | 未排期 | 先澄清履带TXT的相位、闭合、近似与容差，再分步安排63站/90凸台、性能和恢复；报告−1.46%偏差仍未满足±1%，本条不直接建模。 |
| [DEV-056](work-items/DEV-056.md) | P2 | 待规划 | 未排期 | job/驱动统一记录 worker SHA256 与 build stamp；已有 service/loader 指纹不重复开发。 |
| [DEV-057](work-items/DEV-057.md) | P3 | 待规划 | 未排期 | 原 BCG 输入仍缺；凹圆棱替代例已验，补原案及超薄几何规则裁定。 |
| [DEV-058](work-items/DEV-058.md) | P3 | 待规划 | 未排期 | WorkBuddy 提示词需按当前契约更新，公开 MCP 黑盒尚未执行；不以开发者证据替代。 |
| [DEV-059](work-items/DEV-059.md) | P3 | 待规划 | 未排期 | 核实旧 22 项环境 errors 是否仍存在；余下统计校验与计划状态规范，历史清理已完成。 |
| [DEV-063](work-items/DEV-063.md) | P3 | 待规划 | 未排期 | compact erase 摘要和预览矩阵 false 的说明待补；full 字段不裁剪。 |
| [FEAT-002](BACKLOG_COMPLETED.md#legacy-feat-002) | P2 | 待规划 | 未排期 | 遇到 DLL 提示等需要人工处理的情况时，说明正在等什么。测试等待超时后，任务上下文是否保留、相关模块能否清理。 |
| [FEAT-003](BACKLOG_COMPLETED.md#legacy-feat-003) | P2 | 待规划 | 未排期 | 支持并测试带单位的关系式，例如 `8[mm]`。确认它能真实驱动尺寸、带动相关参数变化，并保留用户对单位的检查设置。 |
| [FEAT-011](BACKLOG_COMPLETED.md#legacy-feat-011) | P2 | 待规划 | 未排期 | 增加复合轨迹、可变截面和螺旋扫掠，分别明确范围并测试。 |
| [FEAT-013](BACKLOG_COMPLETED.md#legacy-feat-013) | P2 | 待规划 | 未排期 | 增加剖视、局部放大、装配图和 BOM（物料清单），逐项检查模型变化后图纸能否同步更新。 |
| [FEAT-015](BACKLOG_COMPLETED.md#legacy-feat-015) | P3 | 待规划 | 未排期 | 评估模具、NC 加工和仿真能力，先选一个最小场景做完整流程，暂不承诺支持全部模块。 |
| [FEAT-016](BACKLOG_COMPLETED.md#legacy-feat-016) | P2 | 待规划 | 未排期 | 增加翼型凸度和 NACA 四位数系列，检查能否通过原生参数编辑，并验证实际几何。 |
| [FEAT-017](BACKLOG_COMPLETED.md#legacy-feat-017) | P2 | 待规划 | 未排期 | 分别复现并测试布尔、曲面和拔模中尚未测过的用法，再决定扩大哪些支持范围。 |
| [FEAT-021](BACKLOG_COMPLETED.md#legacy-feat-021) | P1 | 待规划 | 未排期 | 设计受控取消任务，先说明 queued、running、unknown_outcome 各能否取消，再检查执行器和模型状态。不能安全中断时说明原因。取消后要检查最终状态、保存点、revision、锁和下一次任务是否正常；不能把杀 worker 或清 pending_job 当作取消成功。与未知结果恢复分别验收，任务状态名称不表示当前已有排队能力。 |
| [FEAT-024](BACKLOG_COMPLETED.md#legacy-feat-024) | P3 | 待规划 | 未排期 | lookup_constants 没找到结果时，说明没有匹配，并提示可用前缀。测试不存在的前缀、空条件、合法前缀及旧返回规则；保留正常命中的行为。当前按体验改进处理，不直接把空字典认定为缺陷。 |
| [FEAT-025](BACKLOG_COMPLETED.md#legacy-feat-025) | P2 | 待规划 | 未排期 | 评估 creo_loft 在回调未就绪时，能否用 2～6 截面种子完成部分操作。先说明支持哪些截面和模式、怎样保留模型身份，再检查已有特征、编辑、revision、保存重载和失败恢复。种子能新建零件，不代表能追加到已有零件；不自动加载 DLL 或改变策略，也不预先承诺实现成本低。 |
| [FEAT-026](BACKLOG_COMPLETED.md#legacy-feat-026) | P3 | 待规划 | 未排期 | 提供 create_feature_tree 能运行的最小 dict 示例，说明 dump XML 能否转换或导入。先让示例建模、参数、几何和重载通过，非法树能指出问题元素，再评估导出后重新导入。无效示例失败不能证明工具不可用。 |
| [FEAT-028](BACKLOG_COMPLETED.md#legacy-feat-028) | P3 | 待规划 | 未排期 | 评估一次性 create_plate 的注册/后续编辑范围；不能把无 model_id 产物当受管源件。 |
| [FEAT-037](work-items/FEAT-037.md) | P3 | 待规划 | 未排期 | 先补参数误写的最小输入，再明确模型/特征参数目标与同名规则，评估少量建议；不自动猜改，验证关系、revision及重载。 |
| [FEAT-038](BACKLOG_COMPLETED.md#legacy-feat-038) | P2 | 待规划 | 未排期 | 提供不建立 Toolkit 连接的安装自检路径：校验部署产物与配置一致性（常量表、执行器与源码指纹、种子哈希与清单、protk/loader 注册文件），让按约束停止 Toolkit 连接的受限环境也能确认安装正确性，不必冒卡死风险连 Creo。先确定自检覆盖哪些项、怎样判定"一致"，以及自检通过与实机就绪的关系（自检通过不等于通道可用）。来源见Creo 10 反馈，关联 FEAT-022。 |
| [FEAT-040](work-items/FEAT-040.md) | P2 | 待规划 | 未排期 | 核对SDK后评估变半径表与收尾控制，补真实冲突边/可行半径诊断；恒定半径行为及回滚保持，与 FEAT-039 联动。 |
| [FEAT-041](work-items/FEAT-041.md) | P3 | 待规划 | 未排期 | 评估可选输出目录与预览/导出视角、正交投影；保持默认行为，输出目录不开放任意写路径。 |
| [FEAT-049](work-items/FEAT-049.md) | P1 | 待规划 | 未排期 | 显式目标参考约束克隆；核现有六类回放，不重复实现；完整快照/映射尚未交付。 |
| [FEAT-050](work-items/FEAT-050.md) | P2 | 待规划 | 未排期 | 冻结基准和显式映射后比对组件集、位姿、约束、包络/体积，缺数据标未验证。 |
| [FEAT-054](work-items/FEAT-054.md) | P2 | 待规划 | 未排期 | 待裁定四带几何偏差与求解路线，再推进全叶片/轮毂阵列；缺原始四带输入。 |
| [FEAT-060](work-items/FEAT-060.md) | P2 | 待规划 | 未排期 | 骨架驱动首壁参数；依赖 FEAT-059 真实骨架，先冻结日志/依赖闭包与 revision 契约。 |
| [FEAT-061](work-items/FEAT-061.md) | P2 | 待规划 | 未排期 | 单层受管装配配置切换/抑制恢复；保留身份、约束和位姿，尚未实施。 |
| [FEAT-062](work-items/FEAT-062.md) | P2 | 待规划 | 未排期 | 独立零件 rename/derive；统一名称冲突、身份与检查点恢复，尚未实施。 |
| [FEAT-064](work-items/FEAT-064.md) | P3 | 待规划 | 未排期 | 受管世代清理 inspect/apply；冻结证据/幂等与引用保护后实施，不自动删除。 |
| [FEAT-087](work-items/FEAT-087.md) | P1 | 待规划 | 未排期 | 按重建镜像特征的一等操作，公开反射帧规则；保留 `PRO_FEATURE` 挂死拒绝。 |
| [FEAT-098](work-items/FEAT-098.md) | P1 | 待规划 | 未排期 | 关联式 Mirror（改阵列间距后另一侧跟随更新），以“改间距、再生、重载、两侧同步”验收。 |
| [FEAT-111](work-items/FEAT-111.md) | P2 | 待规划 | 未排期 | 增强 `creo_surface_loft(mode="preflight_references")` 支持按草绘 `label` 声明端点快照与 `resident_panel` 表单联动；补充 `ExtrudeOp.draft_angle` 圆角退化诊断提示与 `creo_export_model(view_matrix)` 行/列向量示例说明。 |
| [FEAT-121](work-items/FEAT-121.md) | P2 | 部分交付，剩余待规划 | 0.59.0 | 作业内局部 checkpoint 与逐轮廓试建（缺口文档 5.3）：`creo_execute_plan` 当前单作业单 checkpoint，复杂轮廓失败即整批回滚。2026-12-04 已评估并冻结边界：替代路线是拆小作业 + `expected_revision` + `restore_baseline`，单草图可先单独提交；作业内多 checkpoint 需原生保存/回滚语义，未冻结前不实施，不改变单通道与版本保护契约。另已交付安全收口：`validate_save_position()` 在作业创建前拒绝 mid-plan `save`（中间 save 是静默 no-op），错误给出拆作业/恢复路线并声明 `No job was created`；单测 4 项。 |

## 近期动态

- 2026-12-17：在 `codex/DEV-136-blackbox-regression` 完成 P0“清偿验收债”首期建设（DEV-136、DEV-137）：新增仅经公开 MCP stdio 协议执行的黑盒回归代理 `tools/blackbox/` 与 24 个金标场景（Creo 10 实机 `9a0af9` 24/24 通过、覆盖 44 个台账条目），以及只读分诊工具 `tools/triage_acceptance.py`（354 项待验收全部入桶并输出 Rule 1/1b/2/3 候选清单）。

- 2026-12-17：按当日机械爪反馈（`2026-12-17_CREO_0.86.0_…`）完成 5 项修复/整理并登记 FEAT-181 评估卡（目标 0.87.0）：BUG-306 只读作业不再打断 `creo_inspect_model` 翻页游标（快照指纹只覆盖已保存快照本体）、FEAT-179 `check_interference` 干涉对直出业务身份、FEAT-180 倒角共面分离面按边邻接消歧 + `creo_capabilities` 边界高亮/字段描述检索、BUG-307 字段别名与 compact 重复摘要去重、DEV-135 `creo-modeling` Skill 同步 0.87.0；离线单测与门禁全绿，Creo 10 实机验收与发版随后续提交。
- 2026-12-16（晚）：按当日两份反馈完成 9 项修复/整理并实机取证（目标 0.85.0）：BUG-302 compact golden 描述指纹环境漂移（20/20 静态化）、BUG-303 三位小数圆弧闭合默认拒绝（判定镜像执行链 auto-weld，端点形/角度形均默认通过）、FEAT-177 `chamfer(d1_d2)` per-set 参考面（单 op 与拆两 op V/A 逐位一致）、BUG-304 圆柱包络少报降级提示、FEAT-178 `near_point_mm` 自动 closest、BUG-305 失败回执 `cleanup_compensated` 语义、DEV-130 打包冒烟门禁（篡改 golden 负例红）、DEV-131 Arc `dir`/cut_tip 文档澄清、DEV-132 本地 `work/` 草稿风格排除；Creo 10 实机 `tools/live_tests/test_bug303_feat177_feat178_bug304_live.py` 4/4 CASE_PASS。
- 2026-12-16：v0.84.1（BUG-301）worker daemon 单测隔离本机 `config.json`，补 `bridge.native_environment` 桩后恢复 CI 全绿（style + offline + 全量单测）。
- 2026-12-16：v0.84.0（FEAT-176、DEV-128、DEV-129、BUG-300）静态几何/拓扑预检前置与 IR 自愈回执、终态大作业 `detail='full'` 翻页游标只覆盖持久化记录、`dev_check` 门禁不再短路（CI `unit_tests` 不再 `not_run`）、草图稳定性驱动分页/侧车读回与刚性求解契约适配。
- 2026-12-16：v0.83.0（DEV-127、FEAT-175）声明式响应字段分级注册表与 `verbose->diagnostic` 阶梯裁剪，`compact` 20 工具 `tools/list` 瘦身与 `creo_capabilities(keyword=)` 按需检索。
- 2026-12-16：v0.82.1（BUG-299、DEV-126）修复 compact 结果提前丢弃受保护字段，并新增离线契约与预算裁剪回归。
- 2026-12-16：v0.82.0（BUG-297、BUG-298、FEAT-173、FEAT-174）零扭转螺旋扫掠、轴阵列自动前置与 bbox/诊断修复。
- 2026-12-15：v0.81.0（BUG-294–296、FEAT-170–172）倾斜解析平面刚性求解、通道健康刷新与多项诊断修复。
- 2026-11-27（0.48.2 PATCH）：DEV-107 历史摘要（Windows CI UTF-8 与离线检查）；全文见 Git 历史。
- 2026-11-26（0.46.1 PATCH）：历史摘要已归档，见 Git 历史（提交 `27c06622` 之前）。
- 2026-11-25：登记 [BUG-191](work-items/BUG-191.md)（历史摘要，见 Git 历史）。
- 2026-11-24 及更早历史动态已归档至 Git 历史。

更早的逐日开发动态已归档至 Git 历史（提交 `27c06622` 之前）；各版本完整摘要见 [版本说明](release-notes/) 与 [发布流程](development/RELEASING.md) 的版本约定。

## 历史资料

<a id="workbuddy-030-全量实测问题映射"></a>

[完成档案与来源索引](BACKLOG_COMPLETED.md)、[开发规则](DEVELOPMENT.md)。历史版本说明与验收原件按次版本线归档，规则见 [docs/README.md](README.md)；日期交接快照不承担当前待办维护。
