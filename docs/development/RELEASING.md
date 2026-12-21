# 分支、版本与源码发布

`main` 保持可交付，开发使用 `codex/<条目>-<主题>` 短分支。提交标题指明 ID 和具体改变，例如 `BUG-002: retry atomic registry replacement`；无需引入复杂的长期分支或强制 Conventional Commits。

## 合入 main 必须同步发布

自 2026-10-16 起，每次将变更合入或直接提交到 `main`，必须在同一次交付流程中生成并发布对应版本的 GitHub Release。功能、修复、文档和工程配置变更均适用；开发分支上的普通提交不要求发布。

1. 合入前确定尚未发布的目标版本，按下述版本约定同步 `version.py`、相关版本元数据和版本说明；已有版本已发布时必须递增版本号，不能复用旧版本承载新的主干变更。
2. 合入前完成下述适用发布门槛和附件准备；合入后，以本次变更对应的实际主干提交建立 `v<版本号>` 标签，版本号必须与该提交的 `version.py` 一致。最终附件必须由该提交源码生成。
3. 发布同名版本的 GitHub Release，附版本说明、验收摘要、实际环境、未测范围、源码包、种子包及各自 SHA256。Pre-release 按项目成熟度设置；草稿不算已发布。
4. 核对远端主干提交、标签指向、Release 版本及附件校验和，在 POSTCHECK 对应版本段回填提交号、版本号、Release 链接和附件校验结果。

仅完成合并、推送或标签不能视为交付完成。Release 发布失败或附件缺失时，记录原因并继续补齐；完成报告必须明确尚未交付，不能将发布另列为可选后续工作。历史发布与验收记录保留原日期和实际范围。

### 0.53.0 起：文档直通（纯叙述文档可直接提交 main）

上述「合入 main 必须发版」针对的是会影响发布包身份或门禁结论的内容。纯叙述文档按下表与条件走直通，不触发新版本：

| 类别 | 范围 | 处理 |
| --- | --- | --- |
| 门禁消费的元数据与版本标识 | `version.py`；`docs/releases/*.json`；`docs/seed_package.json`；`docs/seed_manifest.json` 与 `seed_library/seed_manifest.json`；主台账行的状态与目标版本单元格；工作卡首页 `分类：`/目标版本行；README 标题、badge 与当前版本段；本文件「版本约定」的当前版本行；随包模板与示例配置 | 必须随版本发布 |
| 纯叙述文档 | 本文件其余段落、`AGENTS.md`、`GOVERNANCE_HISTORY.md`、`ARCHITECTURE.md`、`CODING_STANDARD.md`、`CREO_TOOLKIT_GUIDE.md`、教程与指南、`RELEASE-POSTCHECK-*.md` 历史段、工作卡正文（首页状态行以外）、主台账「近期动态」段落、历史版本说明 | 可直接提交 `main` |

直通条件，缺一不可；任何一条不满足即回到完整发布流程：

1. `git diff --name-only <最新标签>..main` 只含 `.md`，且不触及上表第一类；当前版本发布后回填按第 4 步写入的 `docs/releases/<当前版本>.json`、POSTCHECK 与发布记录属于发布流程本身，不计入直通；
2. 提交标题以 `docs:` 开头，正文写明所属 ID 或「发布复盘」；
3. 提交后在 `main` 运行 `tools/check_release_records.py --version <当前版本> --post-release` 与 `tools/check_backlog_counts.py` 均通过——这两道门禁守着台账单元格、卡首页与 releases 记录，越界改动会在此被拦下；改动了链接的再跑 `tests/unit/test_doc_links*.py`；
4. 不改动任何版本标识。下一次发版时这些文档随源码包自然带出，无需额外动作。

已发布 Release、标签与附件保持原样；直通只影响 `main` 上的文档，不回填旧版本。

## 版本约定

当前版本为 0.96.1（2026-12-21 PATCH，公开工具 130 / 默认 compact 20，内置种子 12 枚，无 C++ 原生变更）。交付 `BUG-330`、`FEAT-208`、`FEAT-209`：基于火星车结构原型（TXT v1.5，17 零件 + 4 装配）在 `0.96.0` 上的端到端 TXT-only 实机建模反馈，修复 `helical_sweep(frame_mode="constant_normal_follow_axis")` 实体/切除多段内部接缝共面再生失败并输出 `profile_frame_base_*`/`profile_frame_source`/`segment_overlap_mm` 回执，在 `creo_capabilities` 补齐高频嵌套字段最小合法示例，并同步更新 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.96.1.md) · [发布记录](../validation/RELEASE-0.96.1.md)

此前的 0.96.0（2026-12-20 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）。交付 `BUG-328`–`BUG-329`、`FEAT-205`–`FEAT-207`：基于火星车结构原型（TXT v1.5，17 零件 + 4 装配）在 `0.95.0` 上的端到端实机建模反馈，新增 `helical_sweep(frame_mode="constant_normal_follow_axis", twist_segments=...)` 随螺旋绕轴旋转扫掠、`helical_sweep.start_direction` 与局部基/起终点回执、打通同计划 `mirror` 展开 `helical_sweep` 及其 `axis_pattern` 并更新过期报错文案、首特征 `sweep` 自动清理 `without_material` 孤立空体，并同步更新 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.96.0.md) · [发布记录](../validation/RELEASE-0.96.0.md)

此前的 0.95.0（2026-12-20 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）。交付 `BUG-326`–`BUG-327`、`FEAT-199`–`FEAT-204`：基于 `0.94.0` 验收报告反馈，新增多会话 `session_groups` 分组与 `Not Responding` 告警及 `close_unresponsive_sessions=true` 受控收敛、`mirror` 完整 `expansion_map` 回执、`creo_callback_status(enable_autostart=true)` 一键配置 autostart 与 `loft` 不可用替代提示、`creo_capabilities(section="operations_index")` 全量 op 速查、`creo_execute_plan(replay_from_model_id=...)` 历史 plan 跨版本重放重建、`cross_cad_surface_summary` 跨 CAD 面型别名映射、`sweep_geometry` 圆弧/样条世界坐标采样与 Front 平面示例，以及 5 微米草图退化微段自动清理与多实体桥接。[版本说明](../release-notes/RELEASE_NOTES_0.95.0.md) · [发布记录](../validation/RELEASE-0.95.0.md)

此前的 0.94.0（2026-12-20 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）。交付 `BUG-323`–`BUG-325`、`FEAT-195`–`FEAT-198`：基于火星车结构原型（TXT v1.5，P17 轮胎）0.93.0 实机验收反馈，扩展 `mirror` 支持 `sweep`/`axis_pattern` 同计划与跨计划特征级镜像回放，显式输出 `sweep_geometry.profile_point_to_world_mapping` 与样本 3D 顶点，统一 `helical_sweep` 与 `sweep` schema，`feature_state(delete)` 默认自动清理 `without_material` 孤立空体，修复 `force_new_session` 双进程识别与 `-36` 指引，草图自动清理近零长度退化线段，并补充 `unusable_reason` 与更新 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.94.0.md) · [发布记录](../validation/RELEASE-0.94.0.md)

此前的 0.93.0（2026-12-20 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）。交付 `BUG-321`、`BUG-322`、`FEAT-193`、`FEAT-194`：基于简易单级齿轮泵实机复建反馈，修复 `round(dry_run=true)` 断开同圆弧段误报 `duplicate_circle_pairs`，新增凸圆弧等径圆角退化预警 `round_size_reaches_arc_radius`，`edge_filter` 新增 `convexity: "convex" | "concave"` 并支持 `exclude_tangent_edges`/`exclude_coplanar_edges` 独立准入，并同步更新 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.93.0.md) · [发布记录](../validation/RELEASE-0.93.0.md)

此前的 0.92.0（2026-12-19 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）。交付 `BUG-317`–`BUG-320`、`FEAT-190`–`FEAT-192`：基于火星车结构原型与简易单级齿轮泵 0.90.0 实机反馈，新增 `sweep.constant_normal_direction`（`PRO_FRAME_CONST_Z_DIR`）与 `helical_sweep(frame_mode="constant_normal", trajectory=...)`，修复 `Arc` 二次校验误报与 `transform_entity_2d`/`reflect_entity_v` 圆弧角旋转缺陷，增强 `hole point_on_face` 候选平面与反向外法向诊断、会话能力验证升级与 `submittable_family_count`、`startup_status` 检查期准入提示，支持 `Rectangle(center/width/height)`、`arc_reseat` 推荐 `three_points` 中点与跨计划 `revolve` 镜像回放。[版本说明](../release-notes/RELEASE_NOTES_0.92.0.md) · [发布记录](../validation/RELEASE-0.92.0.md)

此前的 0.91.0（2026-12-19 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）。交付 `BUG-313`–`BUG-316`、`FEAT-187`–`FEAT-189`：基于四旋翼与 H-845 斯图尔特平台 0.90.0 实机反馈，强化零去料诊断，修复圆角/内凹倒角预检符号、环形台阶径向宽度与超宽内凹倒角警告、`skip_failed` 跳过零匹配 `edge_filter` 及 `sequential` 去重对账，新增 `distance_angle` 倒角 `auto_planar_neighbor`/逐边 `angle_reference`、`edges` 统一 `type_name`/`midpoint_mm`、`creo_inspect_model` `fields` 投影与 Creo 10 预览隐藏坐标系，清理 `creo_capabilities` 类型泄露并修正 `server.py`/`JpegOptions`/`summary_job` 与 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.91.0.md) · [发布记录](../validation/RELEASE-0.91.0.md)

此前的 0.90.0（2026-12-19 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。交付 `BUG-312`、`FEAT-183`–`FEAT-186`：基于 23 份跨软件三维建模说明书的系统对照，修复 `assembly_pattern` SO(3) 旋转合成并支持 `full_circle`/`total_angle_deg`/`skip_instances`，新增 `transform_13` 13 元组位姿直传与 `CHIRAL_MIRROR_TRANSFORM` 手性诊断、`arc_slot`、`extrude.start_offset`、`axis_pattern.full_circle`、同计划 `revolve` 镜像、`creo_inspect_model` 按面型汇总 `surface_type_summary`，以及 3 篇新配方（共 14 篇）与建模 skill 三篇参考手册。[版本说明](../release-notes/RELEASE_NOTES_0.90.0.md) · [发布记录](../validation/RELEASE-0.90.0.md)

此前的 0.89.1（2026-12-18 PATCH，公开工具 130 / 默认 compact 20，内置种子 12 枚）。交付 `BUG-311`：修复 0.89.0 `FEAT-113` 500 条目查询索引基准单测在普通 Windows 下的确定性耗时断言失败（改为读盘/索引解析计数确定性断言并增加 `CREO_MCP_ENFORCE_PERF_BENCH`/`CREO_MCP_SKIP_PERF_BENCH` 开关），优化 `query_index._scan_target_files` 延迟构造 `Path`，将 `test_feat113_query_index` 纳入 `CLEAN_TREE_SMOKE_MODULES` 解压冒烟，并同步开发/建模 skill。[版本说明](../release-notes/RELEASE_NOTES_0.89.1.md) · [发布记录](../validation/RELEASE-0.89.1.md)

此前的 0.89.0（2026-12-17 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。交付 5 篇机械零件族配方与视觉自检闭环（`FEAT-182`）、`creo_capabilities` `offset:limit` 分页（`FEAT-137`）、`list_jobs`/`list_models` 增量索引缓存（`FEAT-113`），以及飞行记录器、统一声明式 `ResultProjector` 与 C++ `generic_dispatch.cpp` 静态分派注册表（`DEV-141`）。[版本说明](../release-notes/RELEASE_NOTES_0.89.0.md) · [发布记录](../validation/RELEASE-0.89.0.md)

此前的 0.88.0（2026-12-17 MINOR，公开工具 130 / 默认 compact 20，内置种子 12 枚）。交付公开 MCP stdio 56 场景自动化黑盒回归框架、按 9 大功能域构建的[功能能力地图](../CAPABILITY_MATRIX.md)与轻量化研发流程（废止 WorkBuddy/多 Creo 人工前置门槛并瘦身发布门禁），并修复 `creo_execute_ir` 二次校验拒绝（`BUG-309`）与已核验发布事后归档门禁误拒（`BUG-310`）。[DEV-136](../work-items/DEV-136.md)、[DEV-139](../work-items/DEV-139.md)、[DEV-140](../work-items/DEV-140.md)、[BUG-309](../work-items/BUG-309.md)、[BUG-310](../work-items/BUG-310.md) · [版本说明](../release-notes/RELEASE_NOTES_0.88.0.md) · [发布记录](../validation/RELEASE-0.88.0.md)

此前的 0.87.1（2026-12-17 PATCH，公开工具 130 / 默认 compact 20，内置种子 12 枚）。修复 `v0.87.0` 新增实机测试脚本 `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` 的 2 处 Ruff 导入排序与格式回归，恢复全库风格 0 回归与 GitHub Actions `Development checks` 全绿；工具面、原生二进制与模型语义与 `0.87.0` 完全一致。BUG-308 · [版本说明](../release-notes/RELEASE_NOTES_0.87.1.md) · [发布记录](../validation/RELEASE-0.87.1.md)

更早版本（`0.87.0` 及以前）的版本说明、交付快照与验收记录已随 `DEV-140` 轻量化治理从工作区主干裁剪，完整历史保留在 Git 标签 `archive/pre-feature-ledger-v0.87.1`（更早保留在 `archive/pre-docs-cleanup-v0.82.1` 与 `archive/pre-docs-cleanup-v0.60.1`）及对应版本的 GitHub Release。

## 发布门槛

1. 明确本版条目、验收范围及未完成项；完成条目链接本次证据。记录受测提交和源码指纹，工作区有修改时不得仅用提交号代表源码。
2. 运行 `tools/dev_check.py`，检查所有适用单元回归。存量风格基线需显式说明，不宣称全库严格格式通过。
3. 在本机 Windows x64 / Creo 12.4.0.0 / 匹配 SDK 和编译器环境运行原生发布回归。根据改动影响选择当前和历史套件，逐项记录命令、几何断言、参数编辑、保存擦除重载与适用回滚结果。完整回归未执行时列出具体未测模块，不把旧版本通过数改标为本版通过数。
4. 核对工具列表与 `capabilities.py`、`creo_capabilities` compact/full 的支持摘要、32 KiB 分页预算、文档、版本、种子数、种子指纹及兼容矩阵。本地 `release_status` 应符合 `version.py` 的候选后缀，完整覆盖声明与远端 `update.is_prerelease` 分开核对。新增单位相关接口应列出毫米、英寸、混合和未知单位证据，保留实际单位名、换算、原始查询码；未知为 null，不把未执行查询填成成功。按用户 2026-10-15 要求，Creo 10 独立复测和双版本验收不作为发布门槛；其他环境收到具体反馈后再登记跟进。Creo 9 与匹配 Toolkit 9 已按 2026-10-16 决定纳入支持/要求范围，BUG-033 编译探测修复已实现；本机无 Creo 9 SDK，实机编译与运行时均未验收；发布说明须如实标注该状态。已有不同版本的测试事实分别保留，不跨环境外推通过。
5. 使用 `tools/package.py` 与 `tools/package_seeds.py` 制作源码和种子附件；检查分发白名单、第三方许可、配置模板、开发配置、种子及 SHA256。两个打包脚本各自在 ZIP 同目录生成 `<zip>.sha256`（内容为 `<完整 SHA256>  <文件名>` 一行），该文件是发布附件的一部分，不是本地临时产物。种子附件与源码包必须成对发布，顺序固定：先用 `tools/package_seeds.py --output <new-seed.zip>` 确定性构建种子包，把实测 SHA256 显式回填到 `docs/seed_package.json` 的 `seed_archive_sha256`（同时写 `compatible_server_version`），再重建一次确认哈希不变，最后用 `tools/package.py --seed-archive <new-seed.zip> --output <new-source.zip>` 制作源码包。**DEV-061 起 `tools/package_seeds.py` 构包后默认校验 `docs/seed_package.json`**：未回填或版本不符时保留归档、打印应回填的摘要并以非零退出（`--allow-record-mismatch` 只能用于准备回填，不得用于发布）；`tests/unit/test_seed_record_gate.py` 也在单元阶段守同一件事。`tools/package.py` 的 `--seed-archive` 是必填项：缺参、摘要不符、版本不符、两份种子清单不一致或 README 当前版本段滞后都在写出任何源码包或 stage 文件之前失败（exit 非零）。旧调用不静默猜选父目录 ZIP，须补该显式参数；从新目录解压并运行适用检查，随后在具备 SDK 的环境验收安装和建模。**DEV-075 起把「官方 `source.zip` 解压后跑全量单测」作为独立门禁**：解压目录没有 `.git/`，`local_provenance()` 等工作树来源记录允许降级为目录遍历并标记 `git_unavailable`，但测试结论必须与 git 工作树结果分开记录，不能用工作树的通过数代替源码包结论。运行方式（0.53.0 复盘，DEV-075）：新建独立 venv 后**必须在解压根目录内**执行 `python -m pip install -r requirements-dev.txt`——该文件的 `-e .` 按当前目录解析，在仓库根目录执行会把 editable 装到主检出；安装后先核对 `python -c "import creo_mechdog; print(creo_mechdog.__file__)"` 位于解压目录，再运行 `python tools/test_unit.py`。不得直接用仓库 `.venv` 跑解压树：其 editable 指向主检出，`require_entry_checkout` 会按设计拒绝（表现为大量导入失败），属于运行方式错误，不是源码包缺陷。
6. 核对实际验收源码与本次变更对应的 `main` 提交一致，从该提交建立版本标签并发布 GitHub Release，附版本说明、验收摘要、环境与范围限制。核对附件及校验和，并回填 Release 链接。发布平台标记 Pre-release 与项目成熟度一致。
7. **Release body 必须直接列出源码包与种子包的文件名及完整 SHA256，Release 附件必须固定为四个文件**（DEV-045：0.4.1～0.4.3 的好做法在 0.4.4 漏写，升级者只能去主干 `docs/validation/RELEASE-*.md` 另找一步；DEV-045/C01：0.11.7 与 0.12.0 只上传两个 ZIP，漏传两个 `.zip.sha256` sidecar）。四个附件是 `MCP_CREO_MechDog-<版本>-source.zip`、同名的 `.zip.sha256`、`MCP_CREO_MechDog-<版本>-seed-library.zip` 与同名的 `.zip.sha256`；sidecar 由打包脚本生成，文件名必须是 `<zip 文件名>.sha256`。上传命令须逐个列出四个文件，例如 `gh release create v<版本> <source.zip> <source.zip.sha256> <seed-library.zip> <seed-library.zip.sha256> --title ... --notes-file ...`；不要用 `*.zip` 通配代替清单（通配会漏掉 sidecar）。发布后用 `gh release view <tag> --json assets` 或 `tools/check_release_assets.py --tag <tag>` 核对远端恰有这四个附件、两个 sidecar 的哈希与对应远端 ZIP 摘要一致，再报告交付完成；核对结果写入发布记录。已发布 Release 与附件保持原样，不回填旧版本。**Release body 中只能出现两个 ZIP 的 SHA256（DEV-097）**：`tools/check_release_assets.py` 的 body 自证会把 body 里每个 64 位十六进制值与 sidecar 比对，证据 JSON 等非附件摘要写进 body 即判失败。版本说明若带证据摘要，发布时另组 body（`build/release-<版本>/release-body.md`：版本说明正文去掉非附件摘要 + `## 附件与 SHA256` 四条），把证据摘要改为指向仓库 `docs/validation/RELEASE-<版本>.md`，再以 `--notes-file` 上传；仓库内版本说明不受此限。
8. 文档与状态一致性核对（DEV-140 轻量化门槛）：保持四道核心安全门禁——`version.py`、版本说明/发布记录、`docs/releases/<version>.json` 交付集合、`BACKLOG.md`/`BACKLOG_COMPLETED.md` 条目存在性以及全量单测报告与源码包解压 golden 冒烟一致。**不再强制要求独立 `docs/work-items/<ID>.md` 文件、卡片前 12 行状态对齐与 `主台账` 单元格字面复制**，也不要求 WorkBuddy 人工黑盒或 Creo 9/12.4 跨版本对照。日常小问题直接在 `BACKLOG.md` 对应功能域登记并在 `RELEASE-*.md` 列出 ID 即可；已发布的交付 ID 移入 `BACKLOG_COMPLETED.md`（含历史批次归档行）后继续视为有效来源。`tools/check_backlog_counts.py` 只自检台账声明/功能域表计数一致。
9. 相对上一正式包的身份核对：以最近一个已发布版本的正式源码包为基准，比较 `native/third_party/**` 原字节（至少含 `json.hpp` 与第三方许可）、回调指纹（沿用 `sha256-repo-lf-v1` 的 CRLF→LF 归一化算法，不因比较而改算法）、DLL 身份（loader／callback／worker 的 SHA256）与注册路径（`protk.dat`、实际注册表项及安装目录）。哈希相同只说明字节未变；内容确有变更时，按实际影响说明是否需要重新注册、迁移或重启，不以"所有哈希必须永远相同"阻止合理更新。本项同样为人工核对，不新增发布工具，不把外部报告中的字节数当作本机受测指纹。

### DEV-072：逐 ID 回填与发布后证据

第 8 步沿用人工清单，但必须逐行填值，不能仅写“文档已同步”。对本版涉及的每个 ID，读取主台账该行第 3 列（状态）、第 4 列（目标版本）及卡首页的状态/目标版本；在下表记录字面值与开放范围。已交付子项而整卡仍有余项时，主台账写“已交付 <版本> 子项；<具体余项> 未排期”。卡或台账仍把已发布实现写成“未实现/待规划”、已实机范围写成“未实机”，均不通过。候选态与发布后各核一次。

逐 ID 表的现行填写示例见当前版本发布记录（`docs/validation/RELEASE-<当前版本>.md` 的「逐 ID 状态核对」）；早期版本留下的示例表已归档至 Git 历史。

第 7 步的发布后核对必须执行 `python tools/check_release_assets.py --tag v<版本>`；`gh` 不可用或失败时，工具使用 GitHub API 精确 tag 的下载备用路线。自动下载未成功时，人工下载四附件并用 `--dir` 检查，只能记“本地下载目录已校验”，远端发布元数据和 Release body 另行核对。

核对结果写入[唯一发布后核对入口与收尾](#dev-076唯一发布后核对入口与收尾)指定的版本段。PR 和 Release 可引用该段。

发布后标签与同名附件冻结；发现已上传内容不一致时保留原物和已知旧/新摘要、大小、取值方式与时间，并在该版本核对段说明事实和未确认处。修复通过新版本发布；不能删除重传同名附件或移动旧 tag。缺少取值时间的历史 API 摘要，不得推断其必定对应某个替换前包。

### 0.23.1 起：回填前移（DEV-083）

0.22.0 与 0.23.0 都是先打标签、后回填 POSTCHECK，已发布的 `source.zip` 内因此留下准备态记录。从 0.23.1 起按以下顺序执行，任何一步不通过都不得发布：

1. 提交版本、版本说明、发布记录与 POSTCHECK 段。预发布阶段就要写满：版本、范围、验证命令与结果、四个附件名、种子包 SHA256、两份 sidecar 是各自 ZIP 摘要的说明、Release URL 模板。包内不写 `source.zip` 自身 SHA256（ZIP 不能包含自身摘要），也不写打包时还不存在的 Release id/发布时间。**0.23.2 起这三份文档的本地相对链接必须可解析**：门禁同时检查工作树与源码 ZIP 内的同一批链接，外链、纯锚点和站点绝对路径跳过，`..` 逃出包根的链接直接判失败。
2. `tools/package_seeds.py --output <new-seed.zip>` → 把实测摘要回填 `docs/seed_package.json` → 再构建一次确认哈希不变 → `tools/package.py --seed-archive <new-seed.zip> --output <new-source.zip>`。`package.py` 写出源码 ZIP 和 stage 前检查当前源码的发布记录及适用的单测证据，写出后复核四附件及 ZIP 内记录。**DEV-130 起**：ZIP 写出后还会把它解压到临时目录跑 golden 快照类单测（`GOLDEN_SMOKE_MODULES`：compact 工具面/字段分级/结果投影/IR 契约四个快照套件）；**BUG-311 起**扩展为 `CLEAN_TREE_SMOKE_MODULES`（在 4 个 golden 套件基础上纳入 `test_feat113_query_index`），任一失败即门禁红并要求删除 ZIP 重建——0.83.0 的「包内测试基准与代码不同步」与 0.89.0 的「依赖特定磁盘环境的默认耗时断言」不得流入 Release。默认离线单测必须断言确定性机制指标（如读盘/索引解析次数与结果等价），可选的墙钟耗时基准门槛仅通过 `CREO_MCP_ENFORCE_PERF_BENCH=1` 开启（同时尊重 `CREO_MCP_SKIP_PERF_BENCH=1`）。
3. 打标签、发布、逐个上传四个附件；**不重传、不改 tag**。
4. `tools/check_release_assets.py --tag vX.Y.Z` 必须 exit 0；版本 ≥ 0.23.1 时该命令会解压源码包并再次运行记录门禁。Release id 与发布时间只回填到 `main` 的 POSTCHECK，不要求进入已冻结的包。发布并完成回填后，在 `main` 上运行 `tools/check_release_records.py --version X.Y.Z --post-release`（DEV-105），确认 `docs/releases/X.Y.Z.json` 已更新为 `"verified"` 且 `### vX.Y.Z 发布后核对` 已完整写入并推送远端 `main`。
5. 发布说明或发布记录声明全量单测通过时，先运行 `tools/test_unit.py --report <本轮新路径>`，再将同一路径作为 `--unit-report` 传给 `tools/package.py` 和可选预检 `tools/check_release_records.py --version X.Y.Z`。每次尝试使用一个新报告路径；测试中断时报告保持 `running`，重新运行会拒绝覆盖旧报告。门禁核对完成状态、统计、版本、提交和受测源码指纹。常规 `build/unit_test_report.json` 继续提供开发诊断。只校验远端附件时，源码 ZIP 不包含本机报告，仍按包内记录和四附件检查。版本低于 0.23.1 时记录门禁跳过。

### 打包调用迁移（DEV-053 P04 / BUG-089 防复发）

`tools/package.py` 新增必填 `--seed-archive`，源码包不再在缺少种子附件时生成：

| 旧调用 | 新调用 |
| --- | --- |
| `python tools/package.py --output <new-source.zip>` | `python tools/package.py --seed-archive <new-seed.zip> --output <new-source.zip>` |
| `python tools/package.py --output <new-source.zip> --stage <dir>` | `python tools/package.py --seed-archive <new-seed.zip> --output <new-source.zip> --stage <dir>` |

`--seed-archive` 接受本地 ZIP 路径。校验不通过时命令 exit 非零，不创建源码 ZIP、不写 stage 目录，也不回退为警告继续；既有"拒绝覆盖既有输出"和"stage 目录必须为空且与工程分离"的保护保持不变。

## 发布回归记录模板

每个发布候选在 `docs/validation/` 保存可审查摘要，完整机器日志保留在忽略的 `build/`。

```text
版本与条目：
提交、dirty 标志、受测源码指纹：
日期与 Windows/Python/Creo/SDK/MSVC 环境：
命令及结果（单元 / 原生 / 安装 / 源码包）：
原生修改保存重载、参数编辑、回滚证据：
未测模块、失败用例、兼容限制：
源码包及种子包 SHA256（文件名与完整哈希，写入 Release body）：
Release 附件清单（四个：两个 ZIP 及各自的 `.zip.sha256`；逐个记录远端名称与存在性）：
发布候选验收结论：
合入 main 的提交、版本标签及指向：
GitHub Release 链接与发布状态：
远端附件与 SHA256 核对结果（四个附件逐项一致，含 sidecar 内容与对应 ZIP 摘要）：

逐 ID 状态核对（候选态 / 发布后各一次）：
| ID | 技术状态 | 交付版本 | 剩余范围 | 卡首页 | 主台账 | 差异说明 | 版本说明 | 开发入口 | 实际 Release |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

发布说明、发布记录与 POSTCHECK 的本地相对链接核对（0.23.2 起，必须全部可解析；外链与纯锚点跳过，逃出包根的链接直接判失败）：
相对上一正式包核对（上一版本：____）：
| 项目 | 上一版 | 本版 | 结论 / 注册影响 |
| --- | --- | --- | --- |
| native/third_party 原字节（含 json.hpp、第三方许可） | | | |
| 回调指纹（sha256-repo-lf-v1） | | | |
| loader DLL SHA256 | | | |
| callback DLL SHA256 | | | |
| worker SHA256 | | | |
| protk.dat / 注册表路径 | | | |
| 实际注册影响（未变 / 需重新注册 / 需迁移 / 需重启） | — | — | |
```

## DEV-076：唯一发布后核对入口与收尾

发布后核对唯一入口为[RELEASE-POSTCHECK-2026-11-07.md](RELEASE-POSTCHECK-2026-11-07.md)。分散在validation的旧核对原件保持字节不变，在入口逐版链接实证；不能只留“见发布记录/待回填”。每版分别记录来源和实际检查时间（UTC及+08:00）、本地/远端标签与提交、四件名称/大小/API digest/实算SHA256/sidecar/body、命令和退出码；本地标签与报告方陈述不能充当本轮远端核对。**0.23.1 起，包内 POSTCHECK 与发布记录是打包时点快照**：已冻结包内的同版本段落不再回改，完整结论与后续补记以 `main` 上的同名段为准；新增证据只追加到 `main`，不重传或覆盖已发布附件。

交付ID核对同时包含FEAT能力卡、DEV工程卡和BUG修复卡，逐卡检查首页状态/已交付版本/开放余项与完成档案。核对时间未知时明确unknown，不把准备时间或近似00:5x改写成虚构的发布后时刻。exit0后必须将结果和来源加入上述入口并消除当前收尾记录占位，才能报告交付完成。历史发布前模板保留原貌，用入口所链的新勘误补记，不回写已发布tag或附件。

## 0.26.0 起：交付快照、审定 TXT 与发布前后证据

本节规则从首次采用交付快照的版本生效；没有 `docs/releases/<version>.json` 的历史版本继续按 0.23.1—0.25.0 的旧检查核验，不回补、不重打包。

### 交付范围快照

- 打包前由人/开发 AI 从本次实际变更、`docs/BACKLOG.md`（或完成档案）和工作卡冻结 `docs/releases/<version>.json`：`schema_version=1`、`version`、`previous_version`、`previous_release_tag`、`previous_release_commit`、`remote_verification`、无重复的 `delivery_ids`。
- 快照是发布范围记录，**不得**从待检查的逐 ID 表自行推导；它也不取代 BACKLOG 的当前状态。
- 门禁要求逐 ID 表的 ID 集合与快照完全相等，`交付版本` 列必须精确等于本版，`实际 Release` 列必须为 `v<version>`，且所有 ID 须出现在 `BACKLOG.md` 或 `BACKLOG_COMPLETED.md`（未保留 `developing`/`unplanned` 冲突）；已归档 ID 须为已交付/部分交付类（含历史批次归档行），不再强迫保留独立工作卡文件或主台账字面同步。

### 上一版本基线

- `previous_version/tag/commit` 在冻结时显式审核；`previous_release_tag` 必须为 `v<previous_version>`，`previous_release_commit` 为 40 位提交号。
- 版本说明与发布记录中的每个 `上一版本：X` 都必须等于快照的前版；`main` 上要保留「与直接前版」和「跨版功能对照」的区别，不能只改标题而沿用不相符的 worker 摘要。

### 发布前后证据

- 冻结包的 `remote_verification` 为 `pending`，发布记录必须写「发布后执行，当前未验证」；包内不得出现 `--tag … exit 0`、「four assets downloaded and verified」等远端已验措辞，也不得虚构 Release id/时间。
- 发布后把真实列表、标签指向、附件摘要和 `exit 0` 结果追加到 `main` 的 POSTCHECK；冻结包内快照不回写。发布后检查按「打包阶段快照 + 远端独立证据」两段记录，避免流程互锁。

### 审定 TXT 分发

- `docs/distribution_evidence.json` 是 TXT 的唯一白名单，每项记录 `path`、`bytes`、`sha256`；路径必须位于 `docs/` 下、以 `.txt` 结尾、不得逃根或指向符号链接。
- `tools/package.py` 在打包前逐文件校验字节与摘要；缺失或变更即拒绝。未列入的 TXT 一律不入包，仍不扩大到配置、日志、用户模型、SDK/许可数据。
- 新增证据只追加清单，不改写历史 manifest；已发布包的附件不重传。
