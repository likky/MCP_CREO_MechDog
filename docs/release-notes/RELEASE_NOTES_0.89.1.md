# MCP_CREO_MechDog 0.89.1 发布说明

上一版本：0.89.0（`v0.89.0`，提交 `1de202e4`）。

- **适用场景**：修复 `v0.89.0` 官方源码包在普通 Windows 环境下运行 `FEAT-113` 查询索引 500 条目基准单测时确定性失败的问题，加固源码包解压冒烟门禁，并同步开发/建模 skill 至 `0.89.0` 基线。
- **缺陷修复**：
  - `BUG-311`：将 `tests/unit/test_feat113_query_index.py::test_500_entries_benchmark_models_and_jobs` 默认断言由依赖宿主磁盘/杀软的墙钟耗时 `<0.5x` 改为确定性机制断言（结果严格等价、未索引全量读盘 `500`/`50` 次、磁盘索引命中零读盘且仅 `1` 次索引解析、内存命中零读盘且 `0` 次索引解析），新增 `CREO_MCP_ENFORCE_PERF_BENCH` / `CREO_MCP_SKIP_PERF_BENCH` 开关与慢 `os.stat` 确定性回归用例；并优化 `src/creo_mechdog/query_index.py::_scan_target_files` 延迟构造 `Path` 对象。
- **发布门禁与 Skill 同步**：
  - 在 `tools/package.py` 新增 `CLEAN_TREE_SMOKE_MODULES`（在 4 个 golden 快照套件基础上纳入 `tests.unit.test_feat113_query_index`），并在 `docs/development/RELEASING.md` 与 `.agents/skills/creo-mechdog-dev/SKILL.md` 固化“离线单测默认不写死墙钟倍数门槛”规则；同步 `.agents/skills/creo-modeling/` 基线至 `0.89.0`（补充 `FEAT-113`/`FEAT-137`/`FEAT-182`/`DEV-141` `flight_timeline` 说明）。
- **验证证据**：`ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 通过（风格 0 回归、离线验收 3/3 通过）；`test_feat113_query_index` 连续 6 轮与环境变量开关均通过；全量单元测试 0 失败（报告绑定 `tools/package.py`）；5 套件干净树解压冒烟通过。详见[发布记录](../validation/RELEASE-0.89.1.md)。
- **兼容性与升级说明**：纯 Python / 单测 / 门禁 / Skill 补丁，未改动任何 C++ 源码或公开 MCP 工具协议；`0.89.0` 用户直接升级无需重新编译 `creo_worker.exe` 或回调 DLL。
- **未测范围**：本轮未改动原生 C++ 代码与建模协议，未建立 Creo 实机连接与重跑 `tools/blackbox`，实机与几何行为沿用 `0.89.0` Creo 10.0.0.0 全量 56/56 黑盒验证结论。
