# 换电脑、换 Agent 与升级

## 升级到当前版本

停止 MCP 客户端中的服务并等待正在运行的建模任务结束（已受理作业只轮询、不重新提交）。保留 `config.json`、`models/`、`jobs/`、`open_file/`、`session_erase/` 与 `session_activity.json`，用目标 Release 的公开源码更新代码与文档，重跑 `setup.ps1`，再重启客户端中的 MCP 服务。不要手工删除 `native/constants.inc`，构建会按本机 SDK 重新生成。

升级后通过 `creo_capabilities` 核对 `version` 与所装 Release 标签及 `version.py` 一致、runtime 路径与源码指纹正确、工具数与清单符合该版本说明；再调用 `creo_list_seeds` 核对种子数量。旧版种子压缩包和旧版容错请求不要混用；不兼容请求的边界以当前版本说明与 [兼容矩阵](COMPATIBILITY.md) 为准。

## 同一电脑换 Agent

在另一个支持启动本地 stdio MCP 的客户端中，使用同一安装目录下的 Python，按 `client-config.json` 配置启动参数。以下为当前安装器生成的格式。已有客户端可以继续使用原来的 `server.py` 路径。

```json
{
  "mcpServers": {
    "MCP_CREO_MechDog": {
      "command": "C:\\MCP_CREO_MechDog\\.venv\\Scripts\\python.exe",
      "args": ["-m", "creo_mechdog"]
    }
  }
}
```

多个客户端可共用同一安装目录和种子库。同目录的 `models/`、`jobs/` 保存受管模型及任务；继续修改时调用 `creo_list_models` / `creo_inspect_model` 查询最新模型 ID 和 revision，再顺序提交。不要沿用旧聊天里可能过期的 revision。打开一个 Creo 会话，确认 `creo_session_status.connected == true`。

### 自动化脚本的兼容性

- **通过 MCP 调用。** 现有提示词、工具名、输入参数和 `creo_get_job` 轮询方式可以沿用。新旧入口使用同一安装目录时，读取同一份模型和任务数据。
- **校验启动路径。** `creo_capabilities` 的 runtime 分区中，`server_entry` 会随实际启动方式报告安装根的 `server.py` 或 `src/creo_mechdog/__main__.py`。如果脚本写死了入口文件名，改为接受预期安装根下的两个入口。
- **直接使用 Python 导入。** 维护直接导入内部模块的脚本时，将原来的顶层 `generic_bridge`、`creo_startup` 或 `desktop_worker` 导入改为 `creo_mechdog` 包下的同名模块，例如 `from creo_mechdog import generic_bridge`。
- **控制台命令与弃用提示。** 可编辑安装同时注册 `creo-mechdog` 命令（`.venv\Scripts\creo-mechdog.exe`），与 `python -m creo_mechdog` 等价。根目录 `airfoil.py`、`profile_checks.py`、`schema.py`、`capabilities.py`、`seeds.py`、`bridge.py`、`server.py` 作为库被 import 时会发出标准 `DeprecationWarning` 并指向 `creo_mechdog` 包内模块；以脚本或 MCP 入口直接执行（`__main__`）时保持静默与原行为，现有客户端配置无需改动。

## 换到另一台电脑

1. 在目标 Windows x64 电脑准备 Creo 9、10 或 12、匹配 Toolkit SDK、MSVC x64 / Windows SDK、Python 3.12+ x64 和可用的 Toolkit 运行许可。当前开发与发布按本机 Creo 12.4.0.0 的改动范围验收；Creo 9 与匹配 Toolkit 9 已纳入支持范围，其他环境的实测范围见 [兼容矩阵](COMPATIBILITY.md)。
2. 下载当前 Release 源码包（内附 `seed_library/`），解压到较短可写目录（例如 `C:\MCP_CREO_MechDog`），在 PowerShell 中执行：

   ```powershell
   .\setup.ps1 -CreoRoot 'C:\Program Files\PTC\Creo 10.0.0.0'
   ```

   填写目标机真实的 Creo 路径；Creo 12.4 可使用 `-CreoRoot 'C:\Program Files\PTC\Creo 12.4.0.0'`，其他程序路径选项见 [INSTALL.md](INSTALL.md)。重新生成本机环境、执行器和客户端配置，不直接复制原电脑的 `.venv`、二进制、`config.json` 或会话 ID。
3. 安装器自动验证并注册随源码的种子库。调用 `creo_list_seeds` 确认可用数量与随包清单一致（当前 12 枚）；若另有原始库目录，可用 `creo_install_seed_library(directory=...)` 注册，无需向 Agent 提供种子内部 ID。步骤见 [SEED_LIBRARY.md](SEED_LIBRARY.md)。
4. 将新生成的 `client-config.json` 配置到目标 Agent，打开一个 Creo 会话。
5. 调用 `creo_capabilities` 确认 `version` 与已装 Release 一致，检查 `creo_check_environment` 和 `creo_session_status`；再创建一个小零件，核对任务成功、原生特征树和保存重载。

新 Agent 可以使用如下提示词，方括号内容必须替换为本机实际位置：

> 使用 MCP_CREO_MechDog。先检查能力、环境及 Creo 会话，调用 creo_list_seeds 确认自动种子库。需要五截面平滑翼型时使用 creo_new_airfoil_blade，截面数量和模式由本机库自动匹配。只提交一次，查询到完成，再修改一个截面的弦长及扭转，核对原生混合保留和保存重载。

Agent 通过上述 MCP 工具即可查询和使用随包种子，无需读取本机文件或执行解析脚本。自动搜索配置目录、随包目录和已注册目录，不扫描整个硬盘。

## 云端 Agent 与既有模型

纯云端 Agent 需要能在目标 Windows 电脑执行工具的本地执行端；仅填写 GitHub 仓库 URL 无法连接本地 Creo。远程 HTTP 网关尚未封装。

受管模型记录含本机绝对路径。将原生 PRT 复制到新电脑可以用 Creo 打开，但不能直接沿用旧电脑的 `model_id` 当作已注册模型。完整的模型记录导入、路径重定位和外部 PRT 纳管尚未封装；上述流程用于在新电脑创建新模型。同机同安装目录的 Agent 可继续使用已保存的受管模型。

## 升级提醒与回调注册

首次使用时查询 `creo_check_update`；发现新版本后由客户端提醒，同一会话对同一版本只提醒一次。升级前等待任务完成并停止 MCP 服务，保留本机配置、模型、任务和种子登记，更新源码并使用目标 Creo 对应 SDK 重跑安装，再重启服务并核对工具和 runtime 指纹。旧安装需要先手动升级到包含此功能的版本；网络失败不影响启动或建模，也不代表已是最新版。详见 [版本检查说明](UPDATE_CHECK.md)。

回调注册首次注册及旧 protocol 2 迁移需一次正式注册；将生成的 `blend_callback.config.pro` 片段合入实际加载的 `config.pro`，`delay_start true` 时仍需手动启动。`build/blend_callback_protk.dat` 指向不可变引导与部署载荷，不代表 Creo 已注册或加载。详见 [生命周期说明](CALLBACK_LIFECYCLE.md)。
