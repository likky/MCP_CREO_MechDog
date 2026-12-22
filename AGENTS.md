# Repository Guidelines

## 项目结构与模块职责

新业务放在 `src/creo_mechdog/`，根级 Python 入口只转发或启动 CLI。服务 stdout 仅承载 MCP 协议。原生执行器采用 C++17；模块分工与进程链见[架构](docs/development/ARCHITECTURE.md)。

`.venv/`、`build/`、`jobs/`、`models/`、根 `seed_registry.json`、`toolkit.lock` 及下文列出的本机配置与生成物不得进入源码包或发布附件。

## 运行时边界与开发准入

- **Toolkit 单通道**：通道忙碌时立即拒绝新提交（`isError=true`、`status="busy"`，携带 `blocking_job_id`/`blocking_model_id`/`blocking_operation` 与重试指引），不排队、不自动重试；已接受任务只轮询 `creo_get_job`。未新增队列前（参见 BUG-009）不要假设 FIFO 或容量保证。
- **台账与能力地图**：以 [开发入口](docs/DEVELOPMENT.md) 为流程入口、[功能能力地图](docs/CAPABILITY_MATRIX.md) 为 9 大建模域能力全景、[统一台账](docs/BACKLOG.md) 为轻量活跃待办（按功能域分组）；日常小缺陷/小改进直接记一行（不强迫建独立 `docs/work-items/<ID>.md`），仅复杂跨模块任务按需使用[工作卡模板](docs/templates/WORK_ITEM.md)。Toolkit API 查证见 [中文开发指南](docs/development/CREO_TOOLKIT_GUIDE.md) 与 `.agents/skills/creo-mechdog-dev/SKILL.md`。
- **文档规范**：历史演进与背景说明见 [GOVERNANCE_HISTORY.md](docs/development/GOVERNANCE_HISTORY.md)；文档归档与防膨胀规则见 [docs/README.md](docs/README.md)。
- **复杂自由曲面按需路由**：遇到复杂自由曲面需求（边界混合、可变截面扫描、曲面合并实体化等）时，先按需读取 `src/creo_mechdog/recipes/`（或 `creo://recipes/{topic}` / `creo_get_recipe`）对应配方，或调用 `creo_capabilities(category="surface")` 获取操作参数语法与版本边界。

## 构建、测试与开发命令

按改动类型选择[开发命令与检查](docs/DEVELOPMENT.md#命令与检查)。

服务标识统一为 `MCP_CREO_MechDog`；当前本机 Git 主检出目录为 `D:\my\MCP_CREO_MechDog`（原 `E:\Projects\MCP_CREO_MechDog` 路径已不存在）。本机开发联调若使用独立调试项 `MCP_CREO_MechDog_dev`（或直接配置 `MCP_CREO_MechDog`），应指向 `D:\my\MCP_CREO_MechDog` 并禁用旧 C 盘副本和 test 项；不得擅自改动其他 agent 正在使用的客户端配置或会话。核查当前服务实际加载目录与入口的只读方法：1) 查看客户端 MCP 配置的 `command`/`args`/`cwd`（如 `C:\Users\Administrator\.workbuddy\mcp.json`、`C:\Users\Administrator\.codex\config.toml`）；2) 用 `Get-CimInstance Win32_Process` 查看运行中 Python MCP 进程命令行；3) 调用 MCP 工具 `creo_capabilities(detail="full", section="runtime")` 或 `creo_server_info` 核对 `code_root`、`server_entry`、`python_executable` 与 `source_changed_since_startup`。

## 代码风格、单位与测试约定

- **代码风格**：Python 4 空格缩进（`snake_case` / `PascalCase`，Ruff 配置见 `pyproject.toml`）；C++17 与 Toolkit 命名（`.clang-format`）；详见 `docs/development/CODING_STANDARD.md`。`docs/development/style-baseline.json` 仅记录历史存量，禁止新增诊断或自动重建；`docs/validation/` 历史反馈原件保持逐字节一致（已在 Ruff 排除）。
- **单位与标签**：长度 mm，角度度；特征标签以小写字母开头，仅含小写字母、数字和下划线，最多 28 字符。
- **单元测试与验收口径（DEV-140）**：`tests/unit/test_*.py`，修改校验或保护逻辑时补充回归用例；修改原生代码或建模逻辑后运行对应 `tools/test_*.py` 或 `tools/blackbox/` 公开 MCP 黑盒场景，确认 `saved_file_reloaded_and_verified=true`。**取消 WorkBuddy 人工黑盒抽检与 Creo 9/12.4 跨版本对照门槛**：本机自动化门禁（`tools/dev_check.py` + `tools/blackbox/` / Creo 10 实机）与 AI Agent 实际建新模型视觉/几何合理即可闭环结项，其他环境收到具体真实反馈再新开缺陷跟踪。

## 沟通与汇报风格（白话总结优先）

每次完成功能开发、缺陷修复、排查或整理后，回复用户必须遵循“先白话、后追溯、明边界”的三段式结构（细则见 [白话改动说明](docs/development/CREO_CHANGE_EXPLANATION.md)）：

1. **一、白话改动摘要**：默认读者熟悉软件工程但不熟悉机械/Creo 术语；按条用「**之前** → **现在** → **实测效果**」讲清改了什么、解决了什么痛点、为什么有效，首次提到必要 Creo/几何术语时顺手解释。
2. **二、主要改动文件与台账追溯**：列出关键代码/配置/测试文件及对应工作卡 ID（`BUG-xxx` / `FEAT-xxx` / `DEV-xxx`）。
3. **三、验证证据与未测范围**：明确写出源码基线（commit / dirty / 源码指纹）、实机与离线门禁结果，并诚实单列未测范围与当前是否已提交/发版。

## 提交、合入 main 与 Release（项目全局）

- 开发使用 `codex/<条目>-<主题>` 短分支，提交标题指明条目 ID 与变更。能力变化同步更新文档。
- 合入或直接提交 `main` 的代码、工程配置与门禁消费的元数据（`version.py`、`docs/releases/*.json`、`docs/seed_package.json`、`docs/seed_manifest.json` / `seed_library/seed_manifest.json`、发布说明/记录、README 当前版本段）必须同流程发布新版本 GitHub Release，守住四道硬安全门禁（版本元数据一致、种子 SHA256 与四附件、全量单测报告绑定、源码包解压 golden 冒烟，不再强制独立工作卡文件与字面主台账单元格同步）；纯叙述文档满足[文档直通](docs/development/RELEASING.md)条件的可直接提交 `main` 不发版。版本以 `version.py` 为准；准备、验收及收尾见[发布流程](docs/development/RELEASING.md)。

## 配置、许可与本机实机常设授权

- `config.json`、`client-config.json`、`native/constants.inc`（由 `tools/generate_constants.py` 生成）不得提交或进入发布包；保留第三方许可，不提交 PTC SDK/许可数据（DEV-092 `references/creo13.4.0.0-sdk/` 仅作本地查证例外，见 [GOVERNANCE_HISTORY.md](docs/development/GOVERNANCE_HISTORY.md)）。
- **本机实机常设授权（2026-11-19）**：无需逐次确认，即可新建 Toolkit 连接、启动/重启 Creo 与 nmsd、结束卡死或异常 Creo/worker 进程（先确认无残留 worker 并记录原因）、清理残留 `toolkit.lock` 与 `unknown` 保护状态、编译执行器、建模、GUI 操作及几何/保存重载验收；不得删除或改写用户模型与已发布远端产物（Git Tag / GitHub Release）。工作区主干仅保留当前正式版的发布记录与极简工作卡，历史版本卡、`0.87.0` 及以前记录均通过 Git 标签 `archive/pre-feature-ledger-v0.87.1`（更早 `archive/pre-docs-cleanup-v0.82.1`、`archive/pre-docs-cleanup-v0.60.1`）与对应 Release 追溯。

## 本机说明（本地新增；同步上游时保留）

**远端与同步**：`origin` = 公开 fork `likky/MCP_CREO_MechDog`（推送目标）；`upstream` = `wudahua/MCP_CREO_MechDog`（push 已禁用为 `DISABLED`）。同步三步：`git fetch upstream` → `git rebase upstream/main` → `git push --force-with-lease origin main`；禁用 `--force`，不丢本地提交。

**编号与归档**：同步前用 `git grep -ho "BUG-[0-9]\+" -- docs` 取全仓最大 BUG 编号，本地新卡取「最大 + 1」。上游会占用本地编号（已历 `BUG-194 → 196 → 210 → 326 → 341`）；**上游同名卡片必须原样保留**（曾被误覆盖两次）。新文档放 `docs/archive/<主题>-<年月>/`；本机文档在 `docs/archive/creo11-2026-11/`；`backup/*` 标签只作回退、不推送。

**本机检出**：`D:\Projects\MCP_CREO_MechDog`（0.103.0 基线，Creo 11，`config.json` 指向 `D:\Creo11\Creo 11.0.0.0`）；旧 0.52.0 目录与 `MCP_CREO_MechDog2` 中间目录已删。

**必须保留的本地改动（勿在同步时丢弃）**：
- `src/creo_mechdog/bridge_parts/environment.py::windows_process_environment()` 白名单含 `PTCNMSPORT`、`PRO_DIRECTORY`（Creo 11 异步连接缺 `PTCNMSPORT` 时报 `-4`）。**不要**加 `PTC_D_LICENSE_FILE`（只由 `resolve_license_environment()` 授予，`tests/test_creo_startup.py` 有对应用例）。
- `src/creo_mechdog/job_pages.py::INLINE_WHOLE_BUDGET = 64 KiB`：只放宽 `creo_get_job` 整份内联门槛；`RESPONSE_BUDGET` 与分页单页仍 32 KiB。
- 不要恢复：探测超时 `2→10`（已改为 `creo_probe_timeout_seconds`，默认 15）、`CURSOR_RESERVE`（被 FEAT-023 裁剪循环取代）。
- 钣金演示 `tools/demo_bend_box.py`、`tools/demo_cable_tray.py`、示例 `examples/sheetmetal_bend_u.json`、条目 `docs/work-items/BUG-341.md`；`demo_chassis.py` 已按用户要求删除，勿加回。

**Creo 11 实测要点**：见 [BUG-341](docs/work-items/BUG-341.md) 末尾（分页取全、半圆弧/半圆柱引用、草图轴向、尺寸语义消歧、工程图字体与尺寸限制、钣金 `miter_cuts`）。