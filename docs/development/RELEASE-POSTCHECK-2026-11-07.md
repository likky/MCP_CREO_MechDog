# 发布后附件核对记录（2026-11-07）

本文件补记 DEV-075 指出的缺口：`RELEASING.md` 第 7 步要求「发布后用 `gh release view` 或 `tools/check_release_assets.py --tag <tag>` 核对远端恰有四个附件、两个 sidecar 与对应远端 ZIP 摘要一致，核对结果写入发布记录」，但此前只在各版 `RELEASE-*.md` 里记结论，没有可复核的发布后留存。原有小节记录**发布之后**对远端实际对象的重新下载与重算结果；2026-11-08新增小节另标历史索引、外部元数据和未核验事实；发布前的本地打包、CI 与验收结论仍以各版版本说明和发布记录为准。

### v0.87.1 发布后核对

2026-12-17（UTC `2026-12-17T06:03:17Z` / 北京时间 `2026-12-17T14:03:17+08:00`）核对 GitHub Release（Release `485907229`，发布于 `2026-12-17T06:02:20Z`，非草稿、非 Pre-release；附注标签 `v0.87.1` 解引用为目标提交 `0dc10af4488263e6dfdf5dcaa4356e6324bf8ad1`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.87.1` 从远端逐个下载复核并退出码 0，输出 `v0.87.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.87.1-source.zip` | 6,672,097 | `45192c7e97ed86ae8a046fca719f5d5fb89488aa7873ffafa70c8dfffef394d3` |
| `MCP_CREO_MechDog-0.87.1-source.zip.sha256` | 101 | `8b8569f47a0377b3b99b54ecf1587d0deea085425b8f3b38b6ec73464ab07aa8` |
| `MCP_CREO_MechDog-0.87.1-seed-library.zip` | 672,494 | `cbaa6b6130b4ffcac225714ee8fcb29a7e4c793805549e3979227d03d9b0bc7c` |
| `MCP_CREO_MechDog-0.87.1-seed-library.zip.sha256` | 107 | `dcfaa291f06cc24f6731ef5a1d2321aa43f6e1b5700a86fcd8c46cef560ef030` |

发布提交 `0dc10af4488263e6dfdf5dcaa4356e6324bf8ad1` 上运行 `tools/test_unit.py`（run_id `4ff8610a6b3b4a5c81fd09aee78db086`）共登记 5689 项，其中 14 项跳过，失败与错误均为 0；DEV-130 解压冒烟在 `tools/package.py` 内实跑（4 个 golden 快照套件从源码 ZIP 解压后通过）。`tools/check_release_records.py --version 0.87.1` 与 `--post-release` 均通过。

### v0.87.0 发布后核对

2026-12-17（UTC `2026-12-17T05:17:40Z` / 北京时间 `2026-12-17T13:17:40+08:00`）核对 GitHub Release（Release `485872609`，发布于 `2026-12-17T05:16:19Z`，非草稿、非 Pre-release；附注标签 `v0.87.0` 解引用为目标提交 `bd000f23adc2a1b6385f1c857b5f4dbc64d21fc7`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.87.0` 从远端逐个下载复核并退出码 0，输出 `v0.87.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.87.0-source.zip` | 6,666,529 | `9d3eaaeb14bc0a37eefb8d8d8a5637c17403f11e3b497b7872139bffe3707518` |
| `MCP_CREO_MechDog-0.87.0-source.zip.sha256` | 101 | `d93d5aeda6a8f77ecae63e4f83badd38eb356198c6aa1606a013efa4e0901d9a` |
| `MCP_CREO_MechDog-0.87.0-seed-library.zip` | 672,494 | `8407784a29698f55ef1252831073e4f25e8bcffaef0cf6f4e8315eee8d73e351` |
| `MCP_CREO_MechDog-0.87.0-seed-library.zip.sha256` | 107 | `7cc409e92f1eefe9d064c7913f380b0a8c40acdaedcb158fb0e1ba932be2ca54` |

发布提交 `bd000f23adc2a1b6385f1c857b5f4dbc64d21fc7` 上运行 `tools/test_unit.py`（run_id `b21b06003810435f93420f0b7072d045`）共登记 5689 项，其中 14 项跳过，失败与错误均为 0；DEV-130 解压冒烟在 `tools/package.py` 内实跑（4 个 golden 快照套件从源码 ZIP 解压后通过）。`tools/check_release_records.py --version 0.87.0` 与 `--post-release` 均通过。

### v0.86.0 发布后核对

2026-12-17（UTC `2026-12-17T02:18:15Z` / 北京时间 `2026-12-17T10:18:15+08:00`）核对 GitHub Release（Release `485735042`，发布于 `2026-12-17T02:17:56Z`，非草稿、非 Pre-release；附注标签 `v0.86.0` 解引用为目标提交 `dc986c12212d593b691cbce0583a15db614fcc83`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.86.0` 从远端逐个下载复核并退出码 0，输出 `v0.86.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.86.0-source.zip` | 6,625,506 | `10d2fd39b741078526601f5bc241e9157ada51e8204214612f49ca01a8612de2` |
| `MCP_CREO_MechDog-0.86.0-source.zip.sha256` | 101 | `e9df557217b739e8675d699974b178f255e440f552158a083f2fe048a6904248` |
| `MCP_CREO_MechDog-0.86.0-seed-library.zip` | 672,494 | `5a531d47b4af593c54d8c5f2e407a12ce91a93872d88d7a8a83ac061b6e9bf65` |
| `MCP_CREO_MechDog-0.86.0-seed-library.zip.sha256` | 107 | `b0f21497436b52162370f412f9e90900a937718b0033b172afe8793437ba3e13` |

发布提交 `dc986c12212d593b691cbce0583a15db614fcc83` 上运行 `tools/test_unit.py`（run_id `5cf29023dee14a4fa04d1dacb8a422ef`）共登记 5663 项，其中 14 项跳过，失败与错误均为 0；DEV-130 解压冒烟在 `tools/package.py` 内实跑（4 个 golden 快照套件从源码 ZIP 解压后通过）。`tools/check_release_records.py --version 0.86.0` 与 `--post-release` 均通过。

## v0.87.1（2026-12-17，打包时点）

交付 1 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：修复 `v0.87.0` 新增实机测试脚本 `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` 的 2 处 Ruff 导入排序与格式回归，恢复全库风格 0 回归与 CI 全绿。[版本说明](../release-notes/RELEASE_NOTES_0.87.1.md) · [发布记录](../validation/RELEASE-0.87.1.md)

- `MCP_CREO_MechDog-0.87.1-source.zip`
- `MCP_CREO_MechDog-0.87.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.87.1-seed-library.zip`
- `MCP_CREO_MechDog-0.87.1-seed-library.zip.sha256`

种子包 SHA256 为 `cbaa6b6130b4ffcac225714ee8fcb29a7e4c793805549e3979227d03d9b0bc7c`（种子库内容未变更，仅种子清单版本随 0.87.1 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.87.1)

## v0.87.0（2026-12-17，打包时点）

交付 5 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：只读查询不再打断 `creo_inspect_model` 翻页游标、`check_interference` 干涉对直出业务身份、倒角共面分离面按边邻接消歧（单 op 成解）并补齐能力检索高亮与字段描述、`center_of_gravity_mm`/`radius_mm` 别名与 compact 重复摘要去重、`creo-modeling` Skill 同步 0.87.0。[版本说明](../release-notes/RELEASE_NOTES_0.87.0.md) · [发布记录](../validation/RELEASE-0.87.0.md)

- `MCP_CREO_MechDog-0.87.0-source.zip`
- `MCP_CREO_MechDog-0.87.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.87.0-seed-library.zip`
- `MCP_CREO_MechDog-0.87.0-seed-library.zip.sha256`

种子包 SHA256 为 `8407784a29698f55ef1252831073e4f25e8bcffaef0cf6f4e8315eee8d73e351`（种子库内容未变更，仅种子清单版本随 0.87.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.87.0)

## v0.86.0（2026-12-17，打包时点）

交付 2 张工程整理工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：新增 `creo-mechdog` 控制台入口与 7 个根垫片 import 时弃用提示，统一 native Toolkit RAII 守卫并迁移 18 个 Worker 原生源码文件，同步迁移/架构文档。[版本说明](../release-notes/RELEASE_NOTES_0.86.0.md) · [发布记录](../validation/RELEASE-0.86.0.md)

- `MCP_CREO_MechDog-0.86.0-source.zip`
- `MCP_CREO_MechDog-0.86.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.86.0-seed-library.zip`
- `MCP_CREO_MechDog-0.86.0-seed-library.zip.sha256`

种子包 SHA256 为 `5a531d47b4af593c54d8c5f2e407a12ce91a93872d88d7a8a83ac061b6e9bf65`（种子库内容未变更，仅种子清单版本随 0.86.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.86.0)

## v0.85.0（2026-12-16，打包时点）

交付 9 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：按当日两份反馈修复 compact 工具面 golden 描述指纹环境漂移（20/20 静态化，官方包单测不再自败）、三位小数圆弧闭合默认拒绝（闭合判定镜像执行链 auto-weld，端点形/角度形圆弧均默认可用）、圆柱包络少报降级提示、失败回执补偿语义，新增 `chamfer(d1_d2)` per-set 参考面与 `near_point_mm` 自动 closest，发布门禁增加解压冒烟并补 Arc `dir`/cut_tip 文档。[版本说明](../release-notes/RELEASE_NOTES_0.85.0.md) · [发布记录](../validation/RELEASE-0.85.0.md)

- `MCP_CREO_MechDog-0.85.0-source.zip`
- `MCP_CREO_MechDog-0.85.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.85.0-seed-library.zip`
- `MCP_CREO_MechDog-0.85.0-seed-library.zip.sha256`

种子包 SHA256 为 `eaea5eb52eac09416a294d2e3f5051926d57f4fea554bfc2591bd0b540c6af35`（种子库内容未变更，仅种子清单版本随 0.85.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.85.0)

### v0.85.0 发布后核对

2026-12-17（UTC `2026-12-16T18:25:57Z` / 北京时间 `2026-12-17T02:25:57+08:00`）核对 GitHub Release（Release `485264607`，发布于 `2026-12-16T18:25:57Z`，非草稿、非 Pre-release；标签 `v0.85.0` 指向目标提交 `3b6f61ba1e663f50ea4c989388a74edb3c022147`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.85.0` 从远端逐个下载复核并退出码 0，输出 `v0.85.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.85.0-source.zip` | 6,649,203 | `1273fd603957ce2e8662ecf98aa5ff68cb01928144baf188839dc0fabd3b1c80` |
| `MCP_CREO_MechDog-0.85.0-source.zip.sha256` | 101 | `4c80fc51580d7d19940f61b501d46c61f0612caaa23fa48ff08f39597ef4ebff` |
| `MCP_CREO_MechDog-0.85.0-seed-library.zip` | 672,494 | `eaea5eb52eac09416a294d2e3f5051926d57f4fea554bfc2591bd0b540c6af35` |
| `MCP_CREO_MechDog-0.85.0-seed-library.zip.sha256` | 107 | `c95d765f3c97d8712416f58a0af927501a630a8fe98a7bbab195c363a0c661c2` |

发布提交 `3b6f61ba1e663f50ea4c989388a74edb3c022147` 上运行 `tools/test_unit.py`（run_id `c0baf86e4bd3441c91b57bc40d1d0195`）共登记 5659 项，其中 14 项跳过，失败与错误均为 0；DEV-130 解压冒烟在 `tools/package.py` 内实跑（4 个 golden 快照套件从源码 ZIP 解压后通过）。GitHub Actions Development checks（run `49871337086`，提交 `3b6f61ba`）全绿：`Check backlog ID counts`、`Check active documentation links and anchors`、`Check style regressions and run unit validation` 三步均通过（job `windows-unit-and-style` 6m4s），确认 BUG-302 golden 快照静态化后官方包单测与运行环境解绑，0.85.0 的默认自动焊（BUG-303）、per-set 倒角参考面（FEAT-177）与 `near_point_mm` 自动 closest（FEAT-178）契约在 CI 全环境通过。

## v0.84.1（2026-12-16，打包时点）

交付 1 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：修复 worker daemon 单测直连本机 `config.json`（经 `bridge.native_environment`）在无本机配置的 CI 上抛 `Missing config.json` 使全量单测报错的问题（此前被 `dev_check` 风格回归短路掩盖，单测从未在 CI 执行到），补 `bridge.native_environment` 桩后单测全环境自洽，恢复 CI 全绿。[版本说明](../release-notes/RELEASE_NOTES_0.84.1.md) · [发布记录](../validation/RELEASE-0.84.1.md)

- `MCP_CREO_MechDog-0.84.1-source.zip`
- `MCP_CREO_MechDog-0.84.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.84.1-seed-library.zip`
- `MCP_CREO_MechDog-0.84.1-seed-library.zip.sha256`

种子包 SHA256 为 `2f8e36d628e10b07d04ad65909598b617c4c5abbd1972a7c739ea19009c04084`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.84.1)

### v0.84.1 发布后核对

2026-12-16（UTC `2026-12-16T15:15:11Z` / 北京时间 `2026-12-16T23:15:11+08:00`）核对 GitHub Release（Release `485004399`，发布于 `2026-12-16T15:15:11Z`，非草稿、非 Pre-release；附注标签 `v0.84.1` 指向目标提交 `7fb2c8bb4c63bf45080ab4c7df640d6d31109628`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.84.1` 从远端逐个下载复核并退出码 0，输出 `v0.84.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.84.1-source.zip` | 6,597,558 | `00510613023b62e9c45ef6f802ca80a60fdb1b21b439c8721dcf69fb33848617` |
| `MCP_CREO_MechDog-0.84.1-source.zip.sha256` | 101 | `0223633f68568e5a1e28a4f51dfc476fafb096d164b323cc07b4e73074d49811` |
| `MCP_CREO_MechDog-0.84.1-seed-library.zip` | 672,494 | `2f8e36d628e10b07d04ad65909598b617c4c5abbd1972a7c739ea19009c04084` |
| `MCP_CREO_MechDog-0.84.1-seed-library.zip.sha256` | 107 | `6945296f5bb43f58f8b3d758362c74181cc221890c0219c97fec0193f6d8c9db` |

发布提交 `7fb2c8bb4c63bf45080ab4c7df640d6d31109628` 上运行 `tools/test_unit.py`（run_id `b7716d141174418a9494b8ecd84f1b2d`）共登记 5615 项，其中 14 项跳过，失败与错误均为 0。GitHub Actions Development checks（run `49829971493`，提交 `7fb2c8bb`）全绿：`Check backlog ID counts`、`Check active documentation links and anchors`、`Check style regressions and run unit validation` 三步均通过，`development_check.json` 记录 `success=True`、`unit_tests=passed`（非 `not_run`）、`style_regressions=False`，确认 BUG-301 修复后单测在无本机配置的 CI 上全环境自洽、DEV-129 门禁汇总使 `unit_tests` 不再被风格回归短路。

## v0.84.0（2026-12-16，打包时点）

交付 4 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：补齐 Python 端静态几何/拓扑预检前置与 IR 结构化自愈回执（`label`/`reason`/`suggested_fix`，`native_called=false`）并实机核查 `verify_mode` 延迟磁盘重载；修复终态大作业 `detail='full'` 翻页被逐读装饰字段锁死（游标快照只覆盖持久化作业记录）与 `dev_check` 门禁短路（风格回归不再吞掉离线验收与全量单测，CI `unit_tests` 不再 `not_run`），适配实机草图稳定性驱动的分页/侧车读回与刚性求解剖面契约。[版本说明](../release-notes/RELEASE_NOTES_0.84.0.md) · [发布记录](../validation/RELEASE-0.84.0.md)

- `MCP_CREO_MechDog-0.84.0-source.zip`
- `MCP_CREO_MechDog-0.84.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.84.0-seed-library.zip`
- `MCP_CREO_MechDog-0.84.0-seed-library.zip.sha256`

种子包 SHA256 为 `e76c6b62bf69433c785df6c489651045935483c956ad95bbcd9a05820e362988`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.84.0)

### v0.84.0 发布后核对

2026-12-16（UTC `2026-12-16T14:33:04Z` / 北京时间 `2026-12-16T22:33:04+08:00`）核对 GitHub Release（Release `484939808`，发布于 `2026-12-16T14:33:04Z`，非草稿、非 Pre-release；附注标签 `v0.84.0` 解引用为目标提交 `3514c14888591be53e26e68b006cdedf50825e04`，远端 `main` tip `82ef8f39d9d0530ea92683f1b1e632cb69f5925f` 为其合并后继）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.84.0` 从远端逐个下载复核并退出码 0，输出 `v0.84.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.84.0-source.zip` | 6,654,026 | `c75890f1a9b8cc7d20fd3b4ff65417f2860ebb8a7aa4f8a9349599ae03b39ce5` |
| `MCP_CREO_MechDog-0.84.0-source.zip.sha256` | 101 | `6dc0263b08cfc8211f17dac05465436df4eb196bbfd4667f64a906bbf1623e48` |
| `MCP_CREO_MechDog-0.84.0-seed-library.zip` | 672,494 | `e76c6b62bf69433c785df6c489651045935483c956ad95bbcd9a05820e362988` |
| `MCP_CREO_MechDog-0.84.0-seed-library.zip.sha256` | 107 | `85fe56a0e9473154296fa81f2b4fac3fd01e93f90e7e0142d27f877e1d8542af` |

发布提交 `3514c14888591be53e26e68b006cdedf50825e04` 上运行 `tools/test_unit.py`（run_id `f687038c88af4606a5589c14cb226433`）共登记 5615 项，其中 14 项跳过，失败与错误均为 0。CI 层面另据实记录：GitHub Actions Development checks 在合并后继 `82ef8f39`（run `49820800785`）上风格门禁全清（`unformatted_files:0`，clang-format 回归已修、`dev_check` 门禁不再短路），但全量单测首次在 CI 执行即暴露 BUG-301（`test_worker_daemon` 两用例读本机 `config.json` 报 `Missing config.json`），已由 v0.84.1 修复；本条为 v0.84.0 附件与正文的核对结论，其 CI 事实不影响四附件下载复核与正文自证通过。

## v0.83.0（2026-12-16，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：建立声明式响应字段分级注册表（`essential`/`diagnostic`/`verbose`）并接入 `enforce_compact_budget` 的 `verbose -> diagnostic` 阶梯降级与 `creo_inspect_model` 紧凑摘要预算保护；compact 20 工具 `tools/list` 瘦身至 23,368 字节（≤ 40 KiB，全量不变），`creo_capabilities(keyword=...)` 新增按需检索与隐藏工具路由并同步 `creo-modeling` Skill。[版本说明](../release-notes/RELEASE_NOTES_0.83.0.md) · [发布记录](../validation/RELEASE-0.83.0.md)

- `MCP_CREO_MechDog-0.83.0-source.zip`
- `MCP_CREO_MechDog-0.83.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.83.0-seed-library.zip`
- `MCP_CREO_MechDog-0.83.0-seed-library.zip.sha256`

种子包 SHA256 为 `02b9bb9a74280b7a1bd45219367cb399ee24793a8030b07d0f054137d56e1f1d`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.83.0)

### v0.83.0 发布后核对

2026-12-16（UTC `2026-12-16T09:07:32Z` / 北京时间 `2026-12-16T17:07:32+08:00`）核对 GitHub Release（Release `484516569`，发布于 `2026-12-16T09:07:23Z`，非草稿、非 Pre-release，远端附注标签 `f64774510b9058e09596602025985d2ba4027612` 解引用为目标提交 `f7c511be764b904f40338bae27cded5b8f6c7725`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.83.0` 从远端逐个下载复核并退出码 0，输出 `v0.83.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.83.0-source.zip` | 6,610,322 | `ec4f9587b8e4e77d8d66bfa28a70a6d5ad4df64a309732a8d17d6baa627bd3c7` |
| `MCP_CREO_MechDog-0.83.0-source.zip.sha256` | 101 | `594a1c22c926e996c9573350c617e2de5ffd18b30f9248eacbfdeac2d1f14d0b` |
| `MCP_CREO_MechDog-0.83.0-seed-library.zip` | 672,494 | `02b9bb9a74280b7a1bd45219367cb399ee24793a8030b07d0f054137d56e1f1d` |
| `MCP_CREO_MechDog-0.83.0-seed-library.zip.sha256` | 107 | `0bea9cfbff71bebaa759a762d78d74649737b2f4ad4235398761e363df8ae017` |

发布提交 `f7c511be` 上运行 `tools/test_unit.py`（run_id `12afbce169b6423a8668d5f04fa5afb3`）共登记 5578 项，其中 14 项跳过，失败与错误均为 0。独立解压源码包（无 Git 元数据；在解压目录提供本机 `config.json`，该文件不随包分发）运行 `tools/test_unit.py`（run_id `ad8aeaa768cf4222b2f9e8fedab98e0b`）共登记 5578 项，其中 17 项跳过，失败与错误均为 0。

## v0.82.1（2026-12-16，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：修复 `compact_operation`/`compact_job` 在 32 KiB 预算裁剪前提前丢弃 9 项受保护结果字段及 `sheetmetal_planar_wall` 操作摘要，补齐 `edge_filter_matches` 原生字段与 `matched_edge_summaries_count` 并去重 `feature_level_mirror`；新增离线 IR / 结果投影 golden 快照与预算裁剪全链路回归防线。[版本说明](../release-notes/RELEASE_NOTES_0.82.1.md) · [发布记录](../validation/RELEASE-0.82.1.md)

- `MCP_CREO_MechDog-0.82.1-source.zip`
- `MCP_CREO_MechDog-0.82.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.82.1-seed-library.zip`
- `MCP_CREO_MechDog-0.82.1-seed-library.zip.sha256`

种子包 SHA256 为 `5dfcc136f1238344f789da977a95fb81e1dc05f91efbc50ea9ef14e8630f8c2f`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.82.1)

### v0.82.1 发布后核对

2026-12-16（UTC `2026-12-16T06:52:54Z` / 北京时间 `2026-12-16T14:52:54+08:00`）核对 GitHub Release（Release `484377878`，发布于 `2026-12-16T06:52:22Z`，非草稿、非 Pre-release，远端附注标签 `74e48659f5560853461f304c593d57fe01e5e34c` 解引用为目标提交 `8dd97ea120aff409fa8283184ae48169b73f53df`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.82.1` 从远端逐个下载复核并退出码 0，输出 `v0.82.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.82.1-source.zip` | 7,544,963 | `9b96f5f1848e7e002f19d509b1a1f182146b062b670198d796fe9f26447fa430` |
| `MCP_CREO_MechDog-0.82.1-source.zip.sha256` | 101 | `ccd624dabd4fd83228ef820aed25c127306ca06314286ced4669ba0a8fee74dd` |
| `MCP_CREO_MechDog-0.82.1-seed-library.zip` | 672,494 | `5dfcc136f1238344f789da977a95fb81e1dc05f91efbc50ea9ef14e8630f8c2f` |
| `MCP_CREO_MechDog-0.82.1-seed-library.zip.sha256` | 107 | `35352d489a89183f640473a7ba48ef546cb4ecad5315da920e8525b3ab133610` |

发布提交 `8dd97ea1` 上运行 `tools/test_unit.py`（run_id `a69e0cd2be3743218548c02f854baac6`）共登记 5561 项，其中 14 项跳过，失败与错误均为 0。独立解压源码包（无 Git 元数据；按安装流程在解压目录提供本机 `config.json`，该文件不随包分发）运行 `tools/test_unit.py`（run_id `abdc1c198dc04e629e3e732b4590c1e8`）共登记 5561 项，其中 17 项跳过，失败与错误均为 0。

## v0.82.0（2026-12-16，打包时点）

交付 4 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：`sweep`/`helical_sweep` 原生 `PRO_FRAME_PIVOT_DIR`+`PRO_FRAME_CONSTANT` 零扭转框架与 `profile_frame` 确定性 2×2 对齐消除 `u_axis` 反号及多圈扭转、默认 `auto_chunk` 自动分块与 `compact` 强制保留采样回执、`axis_pattern` 自动前置独立 `datum_axis` 与不可前移拒绝回滚、`before_save_geometry.bbox_mm` 统一网格口径、`summary` 顶层 `center_of_gravity_mm`、澄清种子放样零件可继续追加非放样特征并同步无回调回转替代与 `creo-modeling` Skill。[版本说明](../release-notes/RELEASE_NOTES_0.82.0.md) · [发布记录](../validation/RELEASE-0.82.0.md)

- `MCP_CREO_MechDog-0.82.0-source.zip`
- `MCP_CREO_MechDog-0.82.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.82.0-seed-library.zip`
- `MCP_CREO_MechDog-0.82.0-seed-library.zip.sha256`

种子包 SHA256 为 `d36de6a1cf99f5fb61cad848058129f21f4e4ef240dee8337a8da1bb301e32ab`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.82.0)

### v0.82.0 发布后核对

2026-12-16（UTC `2026-12-16T04:30:55Z` / 北京时间 `2026-12-16T12:30:55+08:00`）核对 GitHub Release（Release `484266079`，发布于 `2026-12-16T04:30:48Z`，非草稿、非 Pre-release，远端附注标签 `ad4a2240a50c9c8a7e01eac8f8b07e8b4960b8b6` 解引用为目标提交 `9a24a5db7fd9599705736e11197396d8956019e3`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.82.0` 从远端逐个下载复核并退出码 0，输出 `v0.82.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.82.0-source.zip` | 7,451,434 | `ecea46b59cb90e87a7fc3ef880aff9da1620d64c8c47b1c95182d993256c7b9c` |
| `MCP_CREO_MechDog-0.82.0-source.zip.sha256` | 101 | `2cd34cae9470216e7b46f6eac05a49ad07573a97e8508c826cb84d10a0efb771` |
| `MCP_CREO_MechDog-0.82.0-seed-library.zip` | 672,494 | `d36de6a1cf99f5fb61cad848058129f21f4e4ef240dee8337a8da1bb301e32ab` |
| `MCP_CREO_MechDog-0.82.0-seed-library.zip.sha256` | 107 | `1ec12fea613020bf7dba13b71d158d82d135bd15258a3f3ebd0261c0f33ebd5a` |

发布提交 `9a24a5db` 上运行 `tools/test_unit.py`（run_id `f09977c498784cd994c936150e60c7fd`）共登记 5532 项，其中 15 项跳过，失败与错误均为 0。独立解压源码包（无 Git 元数据）运行 `tools/test_unit.py`（run_id `26c6f0abe39b467f8aed413efd192588`）共登记 5532 项，其中 17 项跳过，失败与错误均为 0。

## 历史版本归档说明

`v0.81.0` 及更早版本的发布后核对记录已从工作区主干移出，完整历史保留在 Git 标签 `archive/pre-docs-cleanup-v0.82.1`（更早裁剪保留在 `archive/pre-docs-cleanup-v0.60.1`）及对应版本的 GitHub Release。
