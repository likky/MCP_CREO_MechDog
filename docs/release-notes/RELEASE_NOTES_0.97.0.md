# MCP_CREO_MechDog 0.97.0 发布说明

上一版本：0.96.1（`v0.96.1`，提交 `0ad6a351`）。

- **适用场景**：面向 AI Coding 与工程长期可维护性的仓库瘦身与结构治理（`DEV-142`），不改变任何公开 MCP 工具签名、参数语义或几何建模行为。
- **工程治理与架构优化（`DEV-142`）**：
  - **文档滚动裁剪与分域拆分**：先打归档标签 `archive/pre-docs-cleanup-v0.96.1` 保留完整历史，随后从主干滚动裁剪 `v0.87.1`–`v0.95.0` 发布记录、过期 `OPTIMIZATION_PLAN.md` 与 8 份已结项工作卡；将 115.5 KB 的 `docs/REFERENCE_SYNTAX.md` 拆分为 `docs/reference/` 下 7 份分域专题文档；将 `.agents/skills/creo-modeling/references/lessons.md`（44.6 KB → 3.7 KB）与 `docs/BACKLOG_COMPLETED.md`（92.9 KB → 15.9 KB）大幅压缩；`docs/` Markdown 总量降至 <500 KB。
  - **配方单一数据源与搜索降噪**：合并漂移配方并移除 `templates/recipes/`，统一以 `src/creo_mechdog/recipes/` 为唯一来源；删除 134 个无引用历史 `tools/live_tests/*.py` 脚本（保留 19 个被引用脚本，删减近 4.9 万行噪声）；新增 `.ignore` 隔离 `references/` 等检索噪声；通过 `.gitattributes` 统一 Markdown/JSON 为 LF 行尾（不改动 `seed_library/` 哈希锁定资产）。
  - **原生 C++ 与 Python 热点拆分**：将 4 个贴近 2,000 行上限的 C++ TU（`generic_round.cpp`、`generic_solid.cpp`、`generic_sketch.cpp`、`geometry_selectors.cpp`）及 2,173 行头文件 `stl_export.h` 拆分为职责清晰的小模块（全部 <1,500 行），并将 `stl_export.h` 从 `generic_internal.h` 解耦；将 4 个 2,000+ 行 Python 模块（`generic_bridge.py`、`model_queries.py`、`creo_startup.py`、`results/annotations.py`）按域拆入现有子包并保持门面 100% 兼容（全仓 0 个 >2,000 行 Python 文件）。
  - **消除手工清单与新增文档漂移检查**：`bridge_parts/native_build.py` 的 `NATIVE_TUS`、`server.py` 的 `_SOURCE_NAMES` 与 `tools/native_code.py` 的 `GENERIC_SPLIT` 均升级为目录自动发现；将 `server_parts/capabilities.py` 依赖的 6 份历史 `docs/validation_*.json` 浓缩为 1.47 KB 的 `src/creo_mechdog/contracts/evidence_summary.json`；新增 `tools/check_doc_drift.py` 与单元测试自动检测文档/配方/Skill 中的操作名漂移。
- **验证证据**：重编 `creo_worker.exe` 成功（详见[发布记录](../validation/RELEASE-0.97.0.md)）；`ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --work-item DEV-142`（风格基线 + 离线契约 + 全量单元测试）全绿；`check_doc_links` / `check_backlog_counts` / `check_doc_drift` / `check_native_layout` 0 问题；5 套件干净树解压冒烟通过；Creo 10.0.0.0 公开 MCP 黑盒 8/8（`run_id=a2992a`，覆盖草图、拉伸/回转、壳体、导出、圆角预检/倒角、选边过滤与配方分页）全部通过。
- **兼容性与升级说明**：C++ 翻译单元已重排并重编 `creo_worker.exe`（回调 DLL 与 `protk.dat` 无需变更），升级后需重启 MCP 服务并允许首次自动重编/复用 `creo_worker.exe`。公开工具仍为 130（默认 `compact` 暴露 20，工具面与黄金快照零破坏）。
- **未测范围**：未重跑 `tools/blackbox` 其余 48 个场景与 Creo 9/12.4 实机对照。
