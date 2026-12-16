# Creo 兼容与验收矩阵

当前 Creo 版本、Toolkit SDK 与工具能力的兼容边界以本文矩阵和近期分节为准；更早的逐版本记录已归档至 Git 历史与发布记录。

## 2026-11-21：DEV-098 诊断语义与文档契约（离线，本机未实机复验）

本节只收口回执语义，不改变任何原生能力、公开工具数或通道/revision 边界。详细 JSON
形状见 [REFERENCE_SYNTAX](REFERENCE_SYNTAX.md)。

- **b_spline 的 `profile` 是下界**：草图的 `profile` 由 Python 按输入坐标分析
  （`method="analytic-input"`），只展开 line/arc/circle/rectangle/polyline；
  `b_spline`/`spline`/`ellipse` 记入 `categories.unsupported` 并令
  `analysis="partial"`。两条闭合 `b_spline` 可同时报 `profile.entity_count=0` 与
  `native_section.entities=2`，不是内核丢轮廓。闭合与数量以 `native_section`
  （`closed_contours`/`open_ends`）或 `creo_measure_surface_group` 为准；
  `creo_mechdog.diagnostic_semantics.describe_profile_consistency()` 在 `partial`
  时返回 `consistent=null`，不做 true/false 折算。
- **`dimensioning="coordinates"` 仍不含 `b_spline`**：坐标尺寸只支持
  line/centerline/rectangle/polyline/circle/arc，`b_spline`（以及 spline/ellipse）走
  autodim；`sketch_dimensioning.limits` 已显式点名 `b_spline`。
- **quilt `closure` 三态不是可实体化判据**：`available=true`（返回体积）、
  `quilt_is_open`（内核判定开放）、`quilt_volume_eval_failed`（求值失败，外部
  Creo 10 实测 `-62`）。记录过的反例：`-62` 的 3 面壳体单步 `solidify` 仍
  `committed`；单片封盖报表 `closed: true`。拓扑闭合看
  `creo_measure_surface_group.boundary_closed`/`open_edge_records`，能否实体化只看
  `solidify` 的 `execution_status`/`effect_status`；未知保持 `null`。
- **隐藏窗口与 hung 标记**：`creo_process_snapshot` 中 `windows.state="hidden_only"`
  且 `visible_count=0` 时的 `hung_window_observed=true` 只说明某个**隐藏**顶层窗口不
  响应（例如 launcher），`visible_hung_window_observed=false`。它不证明可见主窗口
  卡死、不证明 Creo 不可用，也不构成结束进程的理由；同一次快照里 `xtop.exe` 可能
  仍是 `visible`。`hung_implies_modal` 恒为 false：hung 窗口与 Dashboard/模态对话框
  是不同条件，`connection_guidance()` 已按可见/隐藏分别解释。
- **零匹配边选择器**：通用 `geometry_selector` 零匹配时，失败回执的
  `geometry_selector_diagnostic.nearest_edges` 列出最多 5 条最近的可匹配边（直线给端点与
  误差，圆给圆心/半径与误差），只作诊断、不自动选中；多匹配仍只给
  `candidate_count`/`matched_ids`。`sheetmetal_flange` 旧 `edge_geometry` 路径继续使用
  `edge_geometry_diagnostic`，两种通道见 REFERENCE_SYNTAX「零匹配边选择器的诊断范围」。
- **零匹配面选择器与装配坐标**：`target="surface"` 零匹配时
  `geometry_selector_diagnostic.nearest_surfaces` 列出最多 5 条可命名的平面/圆柱面
  （方向误差、半径误差、圆心到轴距离等），同样是诊断、不自动选中；
  `coordinate_space="assembly"` 的选择器换算到组件模型坐标后，失败回执额外保留
  `requested_coordinate_space="assembly"`，避免把模型坐标读数当成装配坐标。2026-11-21
  本机 Creo 10 装配实机（基板固定于装配 x=100，装配锚点 `(1000,1000,1000)` 零匹配）：
  最近面 `origin_mm` 的 x 为 `0`/`60` 而非 `100`/`160`，最近 `points_offset_mm=840`
  与换算后的 `(900,1000,1000)` 到 x=60 面一致（平移不改变距离，帧别以 `origin_mm`
  判定），证明候选在组件帧测量；其他版本与其他选择器形态未复测。
- **分步曲面路径**：`surface_boundary_fill` 不可用时的封口绕行（闭合双 `b_spline`
  草图 + `surface_fill` + `quilt_merge` + `solidify`，六步独立作业）已按 0.32.0
  外部 Creo 10 报告写入 REFERENCE_SYNTAX；那是外部历史证据，本机本批未复验。

## 2026-11-13：Creo 13.4.0.0 编译层实测与无图形启动（随 0.24.1 披露）

- **编译证据**：报告环境 Creo 13.4.0.0（`release_numeric=45`）用 13.4 Toolkit SDK 一次编译通过，`creo_worker.exe constants` 自检 rc=0，`native/constants.inc` 正常生成。本机无 Creo 13.4 SDK，未复现。
- **运行期未验收**：该环境 worker 直连返回 `toolkit_code=-4`（`PRO_TK_BAD_CONTEXT`），建模未完成；0.24.1 提供 `creo_worker_launch="desktop"` 复核路径（BUG-127），报告宿主是否因此恢复仍未验证。
- **无图形启动**：本机 Creo 12.4.0.0 实测 `-g:no_graphics` + `-i:rpc_input` 下 `xtop.exe` 带同名参数且无界面，连接 `toolkit_code=0`，板件建模成功（`window_activate_code=-8` 仅记录），见 BUG-125/BUG-126。
- **不支持声明**：以上不构成 Creo 13 支持声明；Creo 9/10 运行期状态不变，Creo 10 仍按下方 0.23.2 分节处理。

## 2026-11-19：Creo 10 resident_panel 边界混合路线实机通过（BUG-120 D7/T-D/T-E）

- **认证路线**：Creo 10.0.0.0 / `release_numeric=42`，panel callback protocol 4 / loader ABI 2。0.28.0 发布时为认证 profile `creo10-bbl-candidate-2`，公开能力 **2—8 个 MCP 自有草图标签**（每个一条开放非复合曲线，2 截面直纹、3+ 截面 smooth）。2026-11-19 的 candidate-3 认证（0.28.0 之后）把它扩为：首/末单点、可选 2—8 条第二方向导线、单次最多 11 个位置；仍不接受边界条件或模板。WorkBuddy 黑盒两轮均通过：两次面板放样、quilt 查询、4 边测量、保存重载、旧 revision 拒绝/当前 revision 成功；半圆柱壳镜像/合并/两端封口/实体化，体积 6283.1853 mm³、质心 [10,0,0]。
- **已认证的扩展范围（candidate-3）**：2 截面 + 2/3 导线、2 截面 + 末端点、7 曲线 + 点、7 曲线 + 3 导线（10 位置）均已实机通过；两段式球鼻艏演示体完成镜像/合并/后盖/实体化（体积 167543.67 mm³）。**11 位置“7 曲线 + 点 + 3 导线”与 10 位置“7 曲线 + 点 + 2 导线”单特征仍在 Creo 10 再生失败**，边界是“末端基准点 + 任意第二方向导线”同时存在；认证记录明确不覆盖该单特征组合，点收敛段应作为共享末截面的第二个放样。真实船体非圆剖面与真实导线拼合未验证。
- **与元素树路线区分**：下方 2026-11-13 的 `ProFeatureElemtreeExtract=-18` 结论仍适用于 `creation_route="element_tree"`；resident_panel 不依赖 Extract，是独立的 Creo 10 路线。Creo 9 仍只有编译探测，无运行期证据；其他 Creo 版本未因本轮结果改变支持声明。

## 2026-11-20：本机实为 Creo 10.0.0.0（release 42）的实机验收

- **环境更正**：本机安装为 `D:\Program Files\PTC\Creo 10.0.0.0`，
  `creo_release_numeric=42`，与 0.31.1 反馈环境一致；此前文档写的“本机 Creo 12.4”
  是旧描述，Creo 12.4 未在本轮复测。执行器由本机 Creo 10 SDK 编译。
- **element_tree 路线仍不可用**：`ProFeatureWithoptionsCreate` 返回 0 后
  `ProFeatureElemtreeExtract` 返回 `-18`（`PRO_TK_INVALID_TYPE`，文档写明该特征
  类型不支持提取）；补 `ProFeatureElemtreeCreate` 回退同样 -18。显式
  `accept_unverified_completion=true` 时会再尝试用创建树 `ProFeatureWithoptionsRedefine`
  （返回 -1）与 `ProSolidRegenerate`（返回 0），`ProFeatureIsIncomplete` 仍为 true、
  quilt 0，作业以 `SURFACE_LOFT_ACCEPT_INCOMPLETE` 失败并清理新模型，不再把空特征
  当成功。见 [BUG-135](work-items/BUG-135.md)。
- **resident_panel 路线可用**：同一宿主上真实界面回放成功（作业
  `7bb73fa98a764818843e85c2e9220b3a`，模型 `acc_panel_20261120g`，rev 1，quilt 60 /
  feature 54，面积 1052.4223235864151 mm²，单面，`saved_file_reloaded_and_verified=true`，
  `exit_observation.closed=true`）；`blend_model_display`/`blend_window_get`/
  `blend_window_current_set`/`blend_window_activate` 与 `ProMdlCurrentGet` 均为 0，
  不再出现 -8。见 [BUG-134](work-items/BUG-134.md)。
- **装配约束文案**：`mate_offset` 用圆柱面被拒且文案写 `mate_offset needs a real
  plane`；`insert` 用平面仍被拒并要求 `PRO_SRF_CYL`；`csys` 不受该检查影响。见
  [BUG-136](work-items/BUG-136.md)。
- **未验证**：Creo 12.4 复测、Creo 9 运行期、element_tree 成功路径（任何宿主）、
  Arm7 原模型。

## 2026-11-13：Creo 10 运行期边界混合不可提取（随 0.23.2 披露）

- **编译证据**：0.21.0—0.23.1 四份报告均记录 Creo 10.0.0.0 + 匹配 Toolkit SDK
  零补丁整包编译通过；本节写于当时“本机为 Creo 12.4”的认识下，2026-11-20 已更正
  本机就是 Creo 10.0.0.0（见上节）。
- **运行期边界**：`surface_loft` 在 Creo 10 上 `ProFeatureWithoptionsCreate`
  返回 0，但 `ProFeatureElemtreeExtract` 返回 `-18`、`feature_incomplete=true`；
  两个提取器均拒绝，`ProElemtreeVerify=-2`，GUI 手工创建同类特征同样失败。
  这不属于 Python 计划、曲线引用或门禁编译问题，该宿主内核不支持回读，**不得
  据此宣称 Creo 10 运行期可用**。见 [BUG-120](work-items/BUG-120.md)。
- **0.23.2 披露口径**：失败回执新增 `extract_unsupported`、
  `kernel_completion="unsupported"`、`kernel_evidence`（`release_numeric`、
  `create_code`、`extract_code`、`feature_incomplete`）与
  `SURFACE_LOFT_EXTRACT_UNSUPPORTED` 文案；成功回执为
  `kernel_completion="supported"`。`creo_session_status` 与 `creo_capabilities`
  的 `worker_build_identity.features.surface_loft` 按 worker SHA 披露最近观测，
  无观测或 worker 不匹配时为 `unknown`；不改变 `available`/`enabled`，也不预拒绝。
- **未验证**：Creo 10 成功路径、模板 XML/`FromXMLCreate`、STEP/IGES 导入；
  Creo 9 仍只有编译探测，无运行期证据。

## 2026-11-12：boundary-blend 门禁改为元素 ID（随 0.23.0 发布）

- **反馈方证据**：0.21.0 报告称官方包在 Creo 10.0.0.0 + 匹配 Toolkit SDK 上
  零补丁编译通过，`PRO_E_BNBLN_CURVES`/`1DIR`/`2DIR`/`DIR_CURVES`/`TAN_COND`
  均在 `ProElemId.h`。该结论由报告方实测，本轮未在本机复现（本机无 Creo 10 SDK）。
- **本轮核对**：本机 Creo 12.4.0.0 的 `Probbl.h` 全文只有注释和
  `PRO_E_DTM_SRF_TYPE_BND_BLEND 11`，boundary-blend 元素 ID 确实来自
  `ProElemId.h`。因此 `surface_loft` / `surface_boundary_fill` 的门禁从
  `__has_include(<Probbl.h>)` 改为 `MECHDOG_HAS_BNBLN_TREE`（五个元素 ID 必须
  同时存在）；缺 `Probbl.h` 时用文档值 11 兜底
  `PRO_E_DTM_SRF_TYPE_BND_BLEND`。见 [DEV-082](work-items/DEV-082.md)。
- **支持/未验证**：Creo 12.4 上 `bridge.py build` 成功，`surface_loft` 仍报
  `compiled`，`tools/live_tests/test_surface_loft_guides.py --live` 全 PASS。Creo 10 的
  **运行期**元素树再生、`surface_boundary_fill` 回执与非平面边界仍未经本机
  验证；门禁改动不改变单通道、busy 拒绝与 revision 保护。
- **b_spline（FEAT-066，随 0.23.0 发布）**：`creo_create_sketch` 新增
  `type="b_spline"`，按 `degree`、控制点、clamped `knots`、可选 `weights`
  映射 `Pro2dBSplinedef`。Creo 12.4 实机控制点
  回读偏差 2.6e-31 mm，两截面放样面积 1058.017278 mm² 对齐独立 de Boor oracle
  1058.017814 mm²。`closed`、`dimensioning="coordinates"`、页面编辑不开放；
  Creo 9/10 未验证。
- **对下方 0.21.x 段落的修订**：该段「SDK 缺 `Probbl.h` 时该操作不可用」已被
  0.23.0 门禁修复取代；现在按 `ProElemId.h` 的 `PRO_E_BNBLN_*` 判定。

## 当前验收规则（2026-10-15）

按用户要求取消全项目 Creo 10 独立复测、双版本验收及正式基线门槛。当前开发、合入和发布按本机 Windows x64 / Creo 12.4.0.0 / 匹配 Toolkit SDK 的实际改动范围验收；朋友反馈具体问题后再登记或沿用 ID 跟进。历史测试环境和未测事实保留，旧复测安排不再作为当前任务的前置条件，也不表示 Creo 10 新增了通过证据。条目见 DEV-018。

## 已有证据与历史范围

2026-10-15 BUG-022追加验证：Creo12.4及匹配SDK下复现边参考孔定位侧不稳定、板外孔无去料却成功；显式选择点及无去料保护的修复，按独立记录完成开发验证，用户随后确认WorkBuddy四场景全部通过。本环境边参考修复验收完成；原Creo10来源及公开接口未提供的构建/失败文件哈希仍保留验证边界，不据此改变公开0.3.0附件或其他环境的支持范围。

历史记录日期：2026-10-14，服务源码版本 0.3.0。可使用 Creo 9、10 或 Creo 12；Creo 12 已验证可用，已记录的实机版本为 12.4.0.0，具体功能按下表的已测范围声明。Creo 9 与匹配 Toolkit 9 按 2026-10-16 决定纳入支持/要求范围，BUG-033 编译探测修复现已实现；本机无 Creo 9 SDK，实机编译和建模运行时均未验收。

本次按用户确认补充 Creo 12 可用性说明，文档条目见 DEV-012。这次文档修订未执行新的实机测试；以下历史测试与 0.2.6 发布复测各自保留原日期和结果。

后续BUG-007开发验证单列：Creo12.4 / release=44下复现600秒DLL确认等待；65ccf3e移除建模中的DLL加载。常驻初始化后两/三截面straight/smooth、三轮串行、已有底座追加、标签/ID引用、计划入口、原特征/revision/失败回滚和保存重载通过；未初始化及非XY拒绝、后续小件、两/三截面straight种子编辑回归通过。WorkBuddy最终本环境标签放样核心已通过，整数公开引用失败独立为BUG-028；Creo10、外部模态及NEVER/ALWAYS实际场景未测。详细源码身份和实测范围见 本项记录，不外推到历史发布或所有参数分支。

| 环境 | 支持定位 | 证据与范围 | 本轮状态 |
| --- | --- | --- | --- |
| Windows x64 / Creo 10.0.0.0 / Python 3.12 / VS 2022 | 历史实测环境；功能按已有范围声明，后续按反馈跟进 | 0.2.5 逐项记录、[增量证据](validation_increment_025.json)、`capabilities.py` 中的限制；历史其他套件各自保留日期 | DEV-001 仅验证开发检查与单元，未重跑原生套件；不作为当前验收门槛 |
| Windows x64 / Creo 12.4.0.0 / 匹配 SDK | 已验证可用，功能按已测范围声明 | BUG-002 验证：登记并发轮询下新建、参数修改、保存重载、失败回滚和 stale revision；FEAT-019 WorkBuddy 报告：自动启动、Toolkit 就绪、草图/拉伸、尺寸驱动、倒角、保存重载与导出 | 上述专项实测通过；发布时另一次冷启动复测失败，保留 BUG-005；两截面种子等其他分支仍由 BUG-004、DEV-005、DEV-006 核实 |
| Windows x64 / Creo 12 其他维护版本 / 匹配 SDK | 需目标机验证 | 当前成功记录限定 12.4.0.0，其他维护版本没有独立实机证据 | 未逐版验收 |
| Windows x64 / Creo 9.0.0.0 / 匹配 Toolkit 9 | 已纳入支持/要求范围，编译探测已支持 | BUG-033 的常量存在/缺失夹具已通过，修复与安装闭环见 DEV-028；第三方 Creo 9 SDK 编译反馈 与 0.3.2 报告 保留原环境结论 | 本机无 Creo 9 SDK；0.3.5 外部环境编译与安装已通过（见 2026-10-18 补录），其中 1 个单元测试失败登记 [BUG-057](work-items/BUG-057.md)；建模运行时仍未验收，不外推为已通过 |
| 其他 Creo、SDK 或操作系统 | 尚未承诺 | 单元检查与安装成功不能推导原生兼容 | 未验收 |

安装要求保留匹配 SDK、公制模板、MSVC x64 和许可。升级 SDK 或维护版本后要按本机环境重新构建与验证。后续矩阵按工具家族、具体参数分支、环境、源码、命令和结果细化；“接口存在”“已测代表用例”和“全部参数覆盖”分别记录。

BUG-008（2026-10-15～16）：按本机 Creo 12.4 / 匹配 SDK 已验证范围完成，见 关闭复核。分层证据包含原生断开/结果交付受控回归、246 项单元、同实现真实冷态自动归档旧 NUL 记录/重建/单次启动，以及新 WorkBuddy 单次/重叠 retry、120 mm³ 新件/参数/保存重载和 unknown 保护通过。同次开机损坏或证据不确定仍保留人工处理分支；WorkBuddy 冷态及异常环境、历史完整挂死链和其他环境未验证，不外推为所有受损 Creo 已自动恢复，也不把开发者冷态结果写成 WorkBuddy 通过。

FEAT-019 专项（2026-10-13）：Creo 12.4 / 匹配 SDK 已构建，121 项 Windows 单元与语言检查通过。用户接受 WorkBuddy 最终 MCP 实测：自动启动、Toolkit 就绪、草图/拉伸、尺寸驱动、倒角、保存重载和导出通过；Codex 通过开发版 MCP 只读复核 6 个成功任务与最终模型。该结果支持 Creo 12.4 在所列范围内可用；该专项未取得 Creo 10 实测结果，真实多客户端并发启动和全部客户端退出后的成功重连未验证。Codex 新一轮冷启动连接失败单列 [BUG-005](work-items/BUG-005.md)，不能单凭错误码归因为许可或版本。原报告中的“实验兼容”保留其当时定位，见 原记录。

0.2.6 发布候选：合并上述实现，保留历史实机日期；本轮 Windows、包验证和连接结果见 发布验收。Creo 10 尚未复测，BUG-005 未修复。

FEAT-020 专项（2026-10-14）：Windows / Python 3.12 的版本、缓存、网络分支及 stdio MCP 更新接口已验证；当时本机没有 Creo 10 环境，Creo 12.4 的联网失败下原生建模仍待实际 Toolkit 就绪验证。新功能不修改 C++，但历史原生成功不能替代本项集成验收；最终状态见 本次证据。

0.3.0（2026-10-14）：BUG-006 N1 按用户确认的 WorkBuddy 测试记为通过，未提供详细新报告；FEAT-020 的 WorkBuddy 原报告 在 Creo 12.4 / 0.2.6 开发服务验证更新接口、缓存、实际并发和联网条件下板件保存重载，高版本及断网场景未测。原 C++ 未变，本次没有全量原生回归；当时另列的 Creo 10 外部复测未补录，该安排现已取消。DEV-002 第一批仅迁移 Python 更新模块与测试；整体继续开发。发布源码及分发检查见 0.3.0 记录，BUG-005 仍待核实。

2026-10-14 P1联合开发验证：Windows/Python3.12.14/Creo12.4安装及匹配SDK，公开release_numeric=44；引用兼容、简单/含放样件尺寸关系及回滚、基准面/边参考孔、合法原生筋、真实inspection与查询分页通过。原始Creo10尺寸/关系及合法基准面孔失败未在本机复现，保留历史来源；当时尚待最终WorkBuddy，后续验收与收尾以[主台账](BACKLOG.md)为准。逐轮源码/构建身份、dirty及未测范围见联合证据，不外推到公开0.3.0附件。

## 2026-11-22：初始实体的切除作用域（BUG-150，0.35.8）

Creo 10.0.0.0 / release 42 的初始实体可返回 `id=-5778`。拉伸切除的 `scope.body_ids` 支持当前零件内的该活动实体。单体有无作用域均实测去料 800 mm³，双体的非目标体保持，重载后元素树保留 `PRO_BODY/-5778`。正 ID 的原有功能实测通过。其余版本及原护卫舰无作用域失败待复现。[BUG-150 验收](work-items/BUG-150.md#修复后实机验收)

## 2026-11-10：选择性切除作用域（DEV-081/F08，0.20.0）

**支持**：多实体零件的 blind `cut` 只作用于一个实体（`extrude(..., scope={"kind": "bodies", "body_ids": [N]})`）。本机 Creo 12.4.0.0 实机：两实体（60×40×10 板 body 52、40×40×10 块 body 90）只切 body 52 的 ⌀10 深 10 孔，body 52 面数 6→8、body 90 面数与包围盒不变、总体积 39214.6018 mm³ = 40000 − 250π，`saved_file_reloaded_and_verified=true`；回执 `scope_applied` 的 `applied_body_ids` 由创建后的特征树回读，`non_target_bodies_unchanged=true`。

**准入拒绝（提交前，不产生作业）**：多个实体 ID、`kind` 不是 `bodies`、非 `cut`、`depth_type="through_all"`、`new_body=true`、`revolve` 带 scope。

**运行期失败并回滚**：实体不存在或无料、特征未携带所请求作用域 → `F08_SCOPE_RESOLVE_FAILED`；非目标实体面数或包围盒变化 → `F08_SCOPE_NON_TARGET_CHANGED`。

**未验证**：装配内切除、三个以上实体、非目标实体新增或消失、查询不完整导致 `non_target_bodies_unchanged=null` 的真实路径、回读不匹配路径，以及 compact 32 KiB 预算下 `scope_applied` 是否被裁；Creo 9/10 未复测。证据见 [DEV-081](work-items/DEV-081.md)。

## 历史版本边界（摘要）

更早的 0.3–0.22 按版本分节记录、逐日实机证据和 2026-10 的旧验收分节已归档至 Git 历史（提交 `27c06622` 之前）与各版本发布记录；现行兼容边界以本文件上方矩阵和近期分节为准。

- 0.11.6 的稳定性与失败闭环结论保留原口径：本段为 0.11.6 的历史结论（`verify_model` 子阶段、刚性平移判据、装配失败恢复、旋转范围限制 -180..180 度）；完整原文见归档。
- 0.19.0–0.22.0 的曲面/钣金/放样能力结论见对应工作卡与 `docs/validation/RELEASE-*.md` 历史记录；0.82.x 当前发布边界见近期记录和 [REFERENCE_SYNTAX](REFERENCE_SYNTAX.md)。
