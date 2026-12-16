# 发布后附件核对记录（2026-11-07）

本文件补记 DEV-075 指出的缺口：`RELEASING.md` 第 7 步要求「发布后用 `gh release view` 或 `tools/check_release_assets.py --tag <tag>` 核对远端恰有四个附件、两个 sidecar 与对应远端 ZIP 摘要一致，核对结果写入发布记录」，但此前只在各版 `RELEASE-*.md` 里记结论，没有可复核的发布后留存。原有小节记录**发布之后**对远端实际对象的重新下载与重算结果；2026-11-08新增小节另标历史索引、外部元数据和未核验事实；发布前的本地打包、CI 与验收结论仍以各版版本说明和发布记录为准。

## v0.82.1（2026-12-16，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：修复 `compact_operation`/`compact_job` 在 32 KiB 预算裁剪前提前丢弃 9 项受保护结果字段及 `sheetmetal_planar_wall` 操作摘要，补齐 `edge_filter_matches` 原生字段与 `matched_edge_summaries_count` 并去重 `feature_level_mirror`；新增离线 IR / 结果投影 golden 快照与预算裁剪全链路回归防线。[版本说明](../release-notes/RELEASE_NOTES_0.82.1.md) · [发布记录](../validation/RELEASE-0.82.1.md)

- `MCP_CREO_MechDog-0.82.1-source.zip`
- `MCP_CREO_MechDog-0.82.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.82.1-seed-library.zip`
- `MCP_CREO_MechDog-0.82.1-seed-library.zip.sha256`

种子包 SHA256 为 `5dfcc136f1238344f789da977a95fb81e1dc05f91efbc50ea9ef14e8630f8c2f`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.82.1)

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

## v0.81.0（2026-12-15，打包时点）

交付 6 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：倾斜解析平面刚体求解消除 58.27 mm 漂移（`2.274e-13 mm`）、`AutodimensionSketch -1` 诊断与成功作业刷新通道健康、解析平面复用主基准面回执与告警、180° 半圆弧精准告警、`before_save_geometry.bbox_mm` 轴初始化修复、米级 B 样条自动比例容差、镜像展开逐 op 标记与作业汇总、同名冲突溯源、墓碑标签建议名、零件圆柱面轴向跨度、`response_detail` 对齐、`toolkit_busy` 同进程识别及 `creo-modeling` Skill 同步。[版本说明](../release-notes/RELEASE_NOTES_0.81.0.md) · [发布记录](../validation/RELEASE-0.81.0.md)

- `MCP_CREO_MechDog-0.81.0-source.zip`
- `MCP_CREO_MechDog-0.81.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.81.0-seed-library.zip`
- `MCP_CREO_MechDog-0.81.0-seed-library.zip.sha256`

种子包 SHA256 为 `b86f41cf0821004cf40a239635da3d7b41ab73f44cb0839a2dd4b72f11b6c03d`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.81.0)

### v0.81.0 发布后核对

2026-12-15（UTC `2026-12-15T13:06:13Z` / 北京时间 `2026-12-15T21:06:13+08:00`）核对 GitHub Release（Release `483240893`，发布于 `2026-12-15T13:05:46Z`，非草稿、非 Pre-release，远端附注标签 `78e6c7b40f4b49f4c146f264382e5178d515c681` 解引用为目标提交 `89bbf931667185b0fcc14a0f190a7c695fc1cfea`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.81.0` 从远端逐个下载复核并退出码 0，输出 `v0.81.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.81.0-source.zip` | 7,457,709 | `26d7a370c6a6ca08aab7a165f6e3f9c6448c29b188e910ad9084e41c4cd5bdab` |
| `MCP_CREO_MechDog-0.81.0-source.zip.sha256` | 101 | `1dd885e6d2cf9bd90615fb78c4a949bccc839d3ca471f9dfab852c594214d889` |
| `MCP_CREO_MechDog-0.81.0-seed-library.zip` | 672,495 | `b86f41cf0821004cf40a239635da3d7b41ab73f44cb0839a2dd4b72f11b6c03d` |
| `MCP_CREO_MechDog-0.81.0-seed-library.zip.sha256` | 107 | `1bdb11e71eadf915cbe9874125fc81a635546acfe9ffcb05fc02c29fd015bfef` |

发布提交 `89bbf931` 上运行 `tools/test_unit.py`（run_id `1a9d026ff6804b01893502fd7950e736`）共登记 5517 项，其中 14 项跳过，失败与错误均为 0。

## v0.80.0（2026-12-15，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：修复 `compact` 及 32 KiB 预算裁剪误清空 `round`/`chamfer` `dry_run` `precheck` 并保底保留 `edge_filter_matches`/`degenerate_full_round`/`section_area_agreement`/`material_removed_mm3`、修正 `SKETCH_AREA_MISMATCH` 建议；`b_spline.through_points` 新增端点切矢 `start_tangent`/`end_tangent` 与非有理 B 样条解析面积/`curve_overshoot_mm` 判定；`surface_filter.normal` 默认有向匹配；`circle.diameter` 别名；同步更新 `creo-modeling` Skill。[版本说明](../release-notes/RELEASE_NOTES_0.80.0.md) · [发布记录](../validation/RELEASE-0.80.0.md)

- `MCP_CREO_MechDog-0.80.0-source.zip`
- `MCP_CREO_MechDog-0.80.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.80.0-seed-library.zip`
- `MCP_CREO_MechDog-0.80.0-seed-library.zip.sha256`

种子包 SHA256 为 `54349b742150367da7ed130a56c90e552c39b42a7b3db851982d07750962e323`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.80.0)

### v0.80.0 发布后核对

2026-12-15（UTC `2026-12-15T07:25:27Z` / 北京时间 `2026-12-15T15:25:27+08:00`）核对 GitHub Release（Release `482822635`，发布于 `2026-12-15T07:24:25Z`，非草稿、非 Pre-release，远端附注标签 `96466449ed55d1cfc8b04069eb9feb61f7bbab93` 解引用为目标提交 `f07585a7db5ed35e0246b2c133470453e73cb995`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.80.0` 从远端逐个下载复核并退出码 0，输出 `v0.80.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.80.0-source.zip` | 7,422,267 | `326ef7dda3c96b742417ead0b313f1e9106e9b35b0c297095abda5aefdc8f5f0` |
| `MCP_CREO_MechDog-0.80.0-source.zip.sha256` | 101 | `1d17baf92aa252d629f4d7b2e3a1de774cf2e42fd068d4f7eec9ad8248a48f2f` |
| `MCP_CREO_MechDog-0.80.0-seed-library.zip` | 672,493 | `54349b742150367da7ed130a56c90e552c39b42a7b3db851982d07750962e323` |
| `MCP_CREO_MechDog-0.80.0-seed-library.zip.sha256` | 107 | `4b92232a9107264d1aec1a1dcde30ab5d7143340b8f0ecab68c529f2b48d4603` |

发布提交 `f07585a7` 上运行 `tools/test_unit.py`（run_id `59d32a45f4ff4cc6b9aa3aeddb14a6bb`）共登记 5504 项，其中 14 项跳过，失败与错误均为 0。

## v0.79.0（2026-12-15，打包时点）

交付 3 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：`creo_new_loft_part` 准入阶段前置拦截自交截面（`SKETCH_SELF_INTERSECTION`/`SKETCH_CONTOUR_INTERSECTION`，点名交叉实体对与拆单舷 `suggested_fix`）、放样截面支持 `XY`/`YZ`/`XZ` 同族平行主平面与 `section_plane`/`section_axis`/`section_span_mm` 回执、JPEG `fit="tight"` 宽屏/竖屏过采样居中裁切（`aspect_crop_applied`）与 `preview` 顶层 `effective_zoom`，以及 `creo-modeling` Skill 同步。[版本说明](../release-notes/RELEASE_NOTES_0.79.0.md) · [发布记录](../validation/RELEASE-0.79.0.md)

- `MCP_CREO_MechDog-0.79.0-source.zip`
- `MCP_CREO_MechDog-0.79.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.79.0-seed-library.zip`
- `MCP_CREO_MechDog-0.79.0-seed-library.zip.sha256`

种子包 SHA256 为 `17ef7f66e890168a827bdf2a46751299756d3b00aec7650e23125e6355cc3f7f`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.79.0)

### v0.79.0 发布后核对

2026-12-15（UTC `2026-12-15T04:04:48Z` / 北京时间 `2026-12-15T12:04:48+08:00`）核对 GitHub Release（Release `482660325`，发布于 `2026-12-15T04:04:31Z`，非草稿、非 Pre-release，远端附注标签 `686142335cd80b834ce136b406aadbfe1d5b932d` 解引用为目标提交 `06f935ba0ac8cd0fa349198f04845b2a537b80d0`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.79.0` 从远端逐个下载复核并退出码 0，输出 `v0.79.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.79.0-source.zip` | 7,400,045 | `b87342aa7e4f472ed9dee35bc5756e7271f471724767958228142983b6b39dca` |
| `MCP_CREO_MechDog-0.79.0-source.zip.sha256` | 101 | `30c8e1df2dc3940a5eecf9582a39c7f134fc2ec72b18834908bc1ff6c3fc3bf6` |
| `MCP_CREO_MechDog-0.79.0-seed-library.zip` | 672,494 | `17ef7f66e890168a827bdf2a46751299756d3b00aec7650e23125e6355cc3f7f` |
| `MCP_CREO_MechDog-0.79.0-seed-library.zip.sha256` | 107 | `08dea86fdbc903f8c265329375fb4aa96de41278024fccde9dabf70c63387e7b` |

发布提交 `06f935ba` 上运行 `tools/test_unit.py`（run_id `8efef9996ec74b099506703a073a0aad`，受测源码指纹 `834be3b6cf12c2d132e8b4b8ab4557855815de9fbf79d1bf912bbcfcddb1f284`）共登记 5492 项，其中 14 项跳过，失败与错误均为 0。独立解压 `MCP_CREO_MechDog-0.79.0-source.zip` 并在解压目录新建 venv、安装 `requirements-dev.txt` 后运行 `tools/test_unit.py`：登记 5484 项、24 项跳过、失败 0、错误 2，两项错误均为 `tests/unit/test_worker_daemon.py` 依赖本机未随包分发的 `config.json`（按设计不入包），与源码缺陷无关。

## v0.78.0（2026-12-14，打包时点）

交付 3 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：种子放样残留几何诊断（`blend_rebuild_status`/`seed_residual_geometry`/`suggested_fix`）、`creo_callback_status` 通道忙时保留 `last_verified_*` 快照、JPEG `fit="tight"|"bbox"` 8 角点投影自适应贴边与 `viewport_model_bbox_mm`、`publish_native_json` Windows 写盘退避重试与 `connect` 阶段 `retry_recommended`、加料 0 体积 `zero_material_delta` 告警与顶层汇总、`edge_filter` 修复大弧/自由曲线坐标范围漏选并新增 `adjacent_surface_types`、`tools/package.py` 白名单补齐 `.agents/skills` 与 `templates/recipes` 随包交付，以及 `creo-modeling` Skill `sweep.md` 同步。[版本说明](../release-notes/RELEASE_NOTES_0.78.0.md) · [发布记录](../validation/RELEASE-0.78.0.md)

- `MCP_CREO_MechDog-0.78.0-source.zip`
- `MCP_CREO_MechDog-0.78.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.78.0-seed-library.zip`
- `MCP_CREO_MechDog-0.78.0-seed-library.zip.sha256`

种子包 SHA256 为 `e78a3326823f5b1b80468776fb92bab71db9ed0d75db2f3aa9e10d7aca4f0712`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.78.0)

### v0.78.0 发布后核对

2026-12-14（UTC `2026-12-14T14:27:03Z` / 北京时间 `2026-12-14T22:27:03+08:00`）核对 GitHub Release（Release `481771541`，发布于 `2026-12-14T14:26:33Z`，非草稿、非 Pre-release，远端附注标签 `c8c06700df966e1e2b3fb1b6d57adfad911b8af6` 解引用为目标提交 `08eb4d86ff45c124e7e9d9716caf69093136323c`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.78.0` 从远端逐个下载复核并退出码 0，输出 `v0.78.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.78.0-source.zip` | 7,382,412 | `805390d512283106f8f1448a9c59d1f919072275da66fcba9f0a7bb20d5beae1` |
| `MCP_CREO_MechDog-0.78.0-source.zip.sha256` | 101 | `274b84bd44aa573bbb53fb5f32f85e5e7522fc87dd2726ff35f49930de259f17` |
| `MCP_CREO_MechDog-0.78.0-seed-library.zip` | 672,494 | `e78a3326823f5b1b80468776fb92bab71db9ed0d75db2f3aa9e10d7aca4f0712` |
| `MCP_CREO_MechDog-0.78.0-seed-library.zip.sha256` | 107 | `3299fce1d18c1ea314c0f3e49a2b0e48de6833cc61761e9655137c021ef0e3d0` |

发布提交 `08eb4d86` 上运行 `tools/test_unit.py`（run_id `496e7ae100594ef7bc6dd889bb603d56`，受测源码指纹 `a6ca5b7a4d271f8a0fcaa688b8143bd6692b6dc556259d9b7e6193354483340e`）共登记 5487 项，其中 14 项跳过，失败与错误均为 0；干净 `MCP_CREO_MechDog-0.78.0-source.zip` 解压后在 `CREO_MCP_TOOL_PROFILE=full` 下运行原 0.77.0 失败 2 用例与 `test_bug289_feat167` / `test_bug290_package_allowlist` 10/10 通过。

## v0.77.0（2026-12-14，打包时点）

交付 4 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：`ProSolidOutlineCompute` 矩阵行列转置致 XZ/YZ 平面 `material_interval_along_normal` 与 `into_material` 错位修复、闭合 `b_spline` 切除再生失败时保留离散提示、JPEG `fit="tight"|"bbox"` 非原点模型居中补偿、`creo_capabilities` 12 枚种子元数据；装配 `placement="default"` 拒绝非零位姿、`creo_inspect_model(detail="full", section=...)` 顶置分页 `data` 并附组件 `label`/`source_model_id`、源码漂移时保留实时探针结论、`creo_capabilities(category="surface")` 置顶无回调替代路线；`creo_execute_plan`/`creo_new_loft_part` 内联终态支持 `response_detail="summary"|"poll"`、`creo_new_loft_part` 补齐 `replace_if_exists`/`plan_file`/`wait_seconds`、`compact` 白名单加入 `creo_erase_session_models`（19→20 工具）及 `creo-modeling` Skill 同步。[版本说明](../release-notes/RELEASE_NOTES_0.77.0.md) · [发布记录](../validation/RELEASE-0.77.0.md)

- `MCP_CREO_MechDog-0.77.0-source.zip`
- `MCP_CREO_MechDog-0.77.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.77.0-seed-library.zip`
- `MCP_CREO_MechDog-0.77.0-seed-library.zip.sha256`

种子包 SHA256 为 `0df98ef1c34c31ae5bb22e9c89f1fa6cd1c6f187ec2bc8589ecbd05a3bc231be`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.77.0)

### v0.77.0 发布后核对

2026-12-14（UTC `2026-12-14T10:44:35Z` / 北京时间 `2026-12-14T18:44:35+08:00`）核对 GitHub Release（Release `481479186`，发布于 `2026-12-14T10:43:51Z`，非草稿、非 Pre-release，远端附注标签 `92fd8fa6a0e8facbbcf65dc061823aac091a62f4` 解引用为目标提交 `aea267f4e26b5d0aa06c7c2df828305dd2a9041a`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.77.0` 从远端逐个下载复核并退出码 0，输出 `v0.77.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.77.0-source.zip` | 7,311,383 | `dbc4ef57c6d867920f87f929750c396e9bb16c8289fa3a3b25c332c05e7020b6` |
| `MCP_CREO_MechDog-0.77.0-source.zip.sha256` | 101 | `4db0a8c9f98d32668296296bcba7e32eeff1c54b56107803d7a46c3a09680177` |
| `MCP_CREO_MechDog-0.77.0-seed-library.zip` | 672,494 | `0df98ef1c34c31ae5bb22e9c89f1fa6cd1c6f187ec2bc8589ecbd05a3bc231be` |
| `MCP_CREO_MechDog-0.77.0-seed-library.zip.sha256` | 107 | `50cd70932d1cb2fb23a947c71578c51fae3718848c7f1f673fcdbfabf8071721` |

发布提交 `aea267f4` 的源码内容上运行 `tools/test_unit.py`（run_id `0ed9b0926cec4829a59c4111b4727b94`，测试时 HEAD 为 `9c7aa5a8`、工作树含待提交发布文档，受测源码指纹 `c33c3184ad5759b050aefc552e5523828ce1220122d10dbbe26781e9b880922a` 与发布提交一致）共登记 5479 项，其中 14 项跳过，失败与错误均为 0。

## v0.76.0（2026-12-14，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 19，内置种子 12 枚）：`ChamferOp`/原生 `chamfer` 对齐 `reference_mode`（`single_feature`/`sequential`，兼容 `batch` 别名）、圆角/倒角同圆连续重复弧自动去重 `deduplicated_same_circle_refs`、`radius_too_large`/`dry_run` 保守上限 `max_feasible_size_mm`、`creo_capabilities(category="solid")` 暴露 `loft`/`sweep`，以及轴阵列圆角/倒角种子 `AXIS_PATTERN_UNSUPPORTED_LEADER` 指引、`boolean_bodies(union)` 并合建议、源码漂移重启提示、草图 `duplicate_vertex`/`duplicate_edge` 区分、回转轴共线拆分段 `REVOLVE_AXIS_COLLINEAR_SPLIT` 前置拦截与 `creo-modeling` Skill 同步。[版本说明](../release-notes/RELEASE_NOTES_0.76.0.md) · [发布记录](../validation/RELEASE-0.76.0.md)

- `MCP_CREO_MechDog-0.76.0-source.zip`
- `MCP_CREO_MechDog-0.76.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.76.0-seed-library.zip`
- `MCP_CREO_MechDog-0.76.0-seed-library.zip.sha256`

种子包 SHA256 为 `7eff55bb52247a3d38680fc0fd32527cc2e91c007f739873d44db0b72ddc5761`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.76.0)

### v0.76.0 发布后核对

2026-12-14（UTC `2026-12-14T07:33:49Z` / 北京时间 `2026-12-14T15:33:49+08:00`）核对 GitHub Release（Release `481251961`，发布于 `2026-12-14T07:33:26Z`，非草稿、非 Pre-release，远端附注标签 `a5a5bfafe29e1585ff4c0c9d8dfa777b63c013b2` 解引用为目标提交 `454e671234f7d7ff23b223d0f6f5230ea0478d0d`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.76.0` 从远端逐个下载复核并退出码 0，输出 `v0.76.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.76.0-source.zip` | 7,286,405 | `7abed4d9c997903bf4081995521f7ced4ce983b55a1bdcd2bd73f7872ebe1532` |
| `MCP_CREO_MechDog-0.76.0-source.zip.sha256` | 101 | `f33f5d1b72ab15bc1c6674489f16934f695b732cad1026d97e3d0f06d2279b17` |
| `MCP_CREO_MechDog-0.76.0-seed-library.zip` | 672,494 | `7eff55bb52247a3d38680fc0fd32527cc2e91c007f739873d44db0b72ddc5761` |
| `MCP_CREO_MechDog-0.76.0-seed-library.zip.sha256` | 107 | `d3df315abd9e4c6231b537c5a921234e559dd799d203b16c073ee305a40b7c69` |

工作树 `454e6712` 上 `tools/test_unit.py`（run_id `e92a92e67a7c429eb30aea9f9fd35afc`）共登记 5465 项，其中 14 项跳过，失败与错误均为 0。

## v0.75.0（2026-12-14，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 19，内置种子 12 枚）：修复同圆心同半径不相交圆弧误判轮廓相交、`compact` 白名单补齐 `creo_callback_status`/`creo_new_loft_part`/`creo_list_seeds`、成功盲切实切区间 `cut_interval_mm`、大小写不敏感 `label_filter`、`circle_policy="all_arcs"`、统一 `edges.endpoints_mm`、亚 `1e-5 mm` 端点展宽改引 `three_points`、`weldability.kernel_snap_risk`、`volume_tolerance_mm3` 别名及 `creo-modeling` Skill 同步。[版本说明](../release-notes/RELEASE_NOTES_0.75.0.md) · [发布记录](../validation/RELEASE-0.75.0.md)

- `MCP_CREO_MechDog-0.75.0-source.zip`
- `MCP_CREO_MechDog-0.75.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.75.0-seed-library.zip`
- `MCP_CREO_MechDog-0.75.0-seed-library.zip.sha256`

种子包 SHA256 为 `cdb797de2ff9dd13e0578672e29b61685f80d26c9340c33768cd7da17277d8b8`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.75.0)

### v0.75.0 发布后核对

2026-12-14（UTC `2026-12-14T04:00:41Z` / 北京时间 `2026-12-14T12:00:41+08:00`）核对 GitHub Release（Release `481088451`，发布于 `2026-12-14T04:00:00Z`，非草稿、非 Pre-release，远端附注标签 `69225b88e58e090551c502cdc123320ef6ef9a90` 解引用为目标提交 `fd60b52c80587b756cf94313684fad17d2664b2b`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.75.0` 从远端逐个下载复核并退出码 0，输出 `v0.75.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.75.0-source.zip` | 7,268,089 | `86a5e7cd83ba1d87b40d4ed2e05d0a283f833dff5c92351537cdf5cc66233afb` |
| `MCP_CREO_MechDog-0.75.0-source.zip.sha256` | 101 | `80035930d57d50e4546bffd24576e28f04c3b3a0e58f1b386349d72e4f73bdb7` |
| `MCP_CREO_MechDog-0.75.0-seed-library.zip` | 672,494 | `cdb797de2ff9dd13e0578672e29b61685f80d26c9340c33768cd7da17277d8b8` |
| `MCP_CREO_MechDog-0.75.0-seed-library.zip.sha256` | 107 | `9fe1df0c428dca645bae4732fdace7550b568b9d9fe2e8adb4f246eb643f7713` |

工作树 `fd60b52c` 上 `tools/test_unit.py`（run_id `0c01faa814c74ceca895819a0ed08562`）共登记 5458 项，其中 14 项跳过，失败与错误均为 0。

## v0.74.0（2026-12-14，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 16，内置种子 12 枚）：`creo_capabilities` 统一 `usable_now` 单一可用判定与 `BLEND_CALLBACK_SETUP_REQUIRED` 同零件无回调替代路线、零去料切割双侧 `material_interval_mm` 与 `into_material=true` 建议、`ExtrudeOp.into_material=true` 扩展支持 `mode="add"` 与背向悬空增料 `direction_may_be_flipped` 告警、`input_precision` 提示修复与 `suggested_geometry_tolerance_mm`/斜基准面 `0.01 mm` 默认容差、`operations_result[i]` 预算内单 op 子树直出、JPEG `fit="bbox"`/`target_mm` 聚焦，以及补齐 `boolean_bodies` `{kind:"body", label}` 文档与 `boundary_highlights` 边界摘要。[版本说明](../release-notes/RELEASE_NOTES_0.74.0.md) · [发布记录](../validation/RELEASE-0.74.0.md)

- `MCP_CREO_MechDog-0.74.0-source.zip`
- `MCP_CREO_MechDog-0.74.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.74.0-seed-library.zip`
- `MCP_CREO_MechDog-0.74.0-seed-library.zip.sha256`

种子包 SHA256 为 `2ec6914c3b76f502c25b80c5e3b9c366b511856696b1df4a84b95100bf0fc7fa`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.74.0)

### v0.74.0 发布后核对

2026-12-14（UTC `2026-12-14T00:53:00Z` / 北京时间 `2026-12-14T08:53:00+08:00`）核对 GitHub Release（Release `480962555`，发布于 `2026-12-14T00:52:27Z`，非草稿、非 Pre-release，远端附注标签 `9e6684281597b464e1477db06b3cfa1e53fe63b7` 解引用为目标提交 `686641d81e54c202fb69c7f32218c22d0adf7600`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.74.0` 从远端逐个下载复核并退出码 0，输出 `v0.74.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.74.0-source.zip` | 7,252,943 | `1fd48cac8f9bcb2be5662d69e48371bceb0b3b3296158ac91a0d79033480eb78` |
| `MCP_CREO_MechDog-0.74.0-source.zip.sha256` | 101 | `685838e1a4f982cf23a8ca4319906a91c6ab05a7cdbd5b86e85924983aa17c44` |
| `MCP_CREO_MechDog-0.74.0-seed-library.zip` | 672,494 | `2ec6914c3b76f502c25b80c5e3b9c366b511856696b1df4a84b95100bf0fc7fa` |
| `MCP_CREO_MechDog-0.74.0-seed-library.zip.sha256` | 107 | `590ba6a92f2afe2d098944f8c065c6205d0af66e9bd802fa7cde5be86ac88265` |

工作树 `686641d8` 上 `tools/test_unit.py`（run_id `15d0df0c003f4c7aae51d71d5f405409`）共登记 5450 项，其中 14 项跳过，失败与错误均为 0。

## v0.73.0（2026-12-13，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 16，内置种子 12 枚）：`Arc.arc_policy="minor"|"major"`、草图自交诊断 >180° 优弧点名、`edge_filter.on_face` 几何平面选择器、`round(dry_run=true)` 单侧薄板边 `half_thickness_warning`（`adjacent_wall_span`）、`detail="full"` 分页首页 `operations_summary`、`b_spline.through_points` 均匀参数化及 `parameterization` 别名、`endpoint_policy="weld"` 保守默认容差 `0.01 mm` 及能力文档同步。[版本说明](../release-notes/RELEASE_NOTES_0.73.0.md) · [发布记录](../validation/RELEASE-0.73.0.md)

- `MCP_CREO_MechDog-0.73.0-source.zip`
- `MCP_CREO_MechDog-0.73.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.73.0-seed-library.zip`
- `MCP_CREO_MechDog-0.73.0-seed-library.zip.sha256`

种子包 SHA256 为 `e7ee3ff9936ba3005f91b590dae95b3afb03db89a2e297d93694172ea895c832`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.73.0)

### v0.73.0 发布后核对

2026-12-13（UTC `2026-12-13T10:33:00Z` / 北京时间 `2026-12-13T18:33:00+08:00`）核对 GitHub Release（Release `480301894`，发布于 `2026-12-13T10:32:34Z`，非草稿、非 Pre-release，远端附注标签 `4ad6ccb806349b962b7714d1b551927daf6253d2` 解引用为目标提交 `0b7177f76adbeea152087beea311a26a946cdc37`）：四附件与 Release 正文均已通过 `gh release download v0.73.0` / `gh api` 从远端逐个下载复核，`tools/check_release_assets.py --tag v0.73.0 --dir ... --body-file ...` 退出码 0，输出 `local_verified: four assets present; both sidecars match (version 0.73.0); release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.73.0-source.zip` | 7,223,781 | `1c269c570003d2a290194a95b257b5e9daf8b0737132b30cd134cca63f7055c5` |
| `MCP_CREO_MechDog-0.73.0-source.zip.sha256` | 101 | `96cbdb266423ab70f791596a7d0f0daba19afdf9447e798dbf933ac3f09f9cd9` |
| `MCP_CREO_MechDog-0.73.0-seed-library.zip` | 672,494 | `e7ee3ff9936ba3005f91b590dae95b3afb03db89a2e297d93694172ea895c832` |
| `MCP_CREO_MechDog-0.73.0-seed-library.zip.sha256` | 107 | `1a6304de921405f5a4283b9451e5c68bdf1448b86e0ee4b0fbf5c55e1a733c48` |

工作树 `0b7177f7` 上 `tools/test_unit.py`（run_id `508d2afd94a84eb390ef71e7f28ff6b2`）共登记 5442 项，其中 14 项跳过，失败与错误均为 0。

## v0.72.0（2026-12-13，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 16，内置种子 12 枚）：草图解析/内核双面积交叉校验 `section_area_agreement` 与 `SKETCH_AREA_MISMATCH` 告警、`round(dry_run=true)` 预检块与孪生边分组建议、同名覆写 `replace_if_exists`、按需跳过预览 `skip_preview`、JPEG 紧致取景 `fit="tight"`/`zoom`，以及 `input_entity_count`、已清除模型去矛盾 `recovery_guidance`、内联 `waited_seconds` 与 `step_verifications` 末步补齐。[版本说明](../release-notes/RELEASE_NOTES_0.72.0.md) · [发布记录](../validation/RELEASE-0.72.0.md)

- `MCP_CREO_MechDog-0.72.0-source.zip`
- `MCP_CREO_MechDog-0.72.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.72.0-seed-library.zip`
- `MCP_CREO_MechDog-0.72.0-seed-library.zip.sha256`

种子包 SHA256 为 `aa209357a2388f151ce0eabc4bba1de8bcd7d79bb941df251a09e2c6ebecdaa6`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.72.0)

### v0.72.0 发布后核对

2026-12-13（UTC `2026-12-13T07:54:00Z` / 北京时间 `2026-12-13T15:54:00+08:00`）核对 GitHub Release（Release `480199574`，发布于 `2026-12-13T07:53:41Z`，非草稿、非 Pre-release，远端附注标签 `c36a7fb38003ac15337c8c64e789c629ba7552fe` 解引用为目标提交 `0a1d0b4224845407c3214287a614463aad75ff5f`）：四附件与 Release 正文均已通过 `gh release download v0.72.0` / `gh api` 从远端逐个下载复核，`tools/check_release_assets.py --tag v0.72.0 --dir ... --body-file ...` 退出码 0，输出 `local_verified: four assets present; both sidecars match (version 0.72.0); release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.72.0-source.zip` | 7,197,490 | `731f18977f191dff2f500f89766c89ea14d1b05cc56e8932ad82e1f774c1d113` |
| `MCP_CREO_MechDog-0.72.0-source.zip.sha256` | 101 | `665fdc47bef57a8d8ad8295524e849a02423fffb56620147b64d705a35810bc7` |
| `MCP_CREO_MechDog-0.72.0-seed-library.zip` | 672,494 | `aa209357a2388f151ce0eabc4bba1de8bcd7d79bb941df251a09e2c6ebecdaa6` |
| `MCP_CREO_MechDog-0.72.0-seed-library.zip.sha256` | 107 | `6b46d5effa33cc8e1d9b65d32653d00914b5c3f1d466ddf5971449e57c5ab7b4` |

- `MCP_CREO_MechDog-0.72.0-source.zip`
- `MCP_CREO_MechDog-0.72.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.72.0-seed-library.zip`
- `MCP_CREO_MechDog-0.72.0-seed-library.zip.sha256`

工作树 `0a1d0b42` 上 `tools/test_unit.py`（run_id `763ed2e474364e99a52979eabc803434`）共登记 5431 项，其中 14 项跳过，失败与错误均为 0。

## v0.71.1（2026-12-13，打包时点）

交付 1 张工作卡（公开工具 130 / 默认 compact 16，内置种子 12 枚）：`compact` 白名单补齐 `creo_get_job` 与 `creo_get_recipe`（握手 Token 削减 91.81%）、修复内联等待静默降级 `response_detail="full"`、修复满板厚相切圆角 `created_surface_area_mm2` 误报 `0.0` 及 `step_verifications` 补 `label`。[版本说明](../release-notes/RELEASE_NOTES_0.71.1.md) · [发布记录](../validation/RELEASE-0.71.1.md)

- `MCP_CREO_MechDog-0.71.1-source.zip`
- `MCP_CREO_MechDog-0.71.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.71.1-seed-library.zip`
- `MCP_CREO_MechDog-0.71.1-seed-library.zip.sha256`

种子包 SHA256 为 `6bdd575567e6fd64adb0c78e164425024ffd5e51e23e960d8b7fbbc608a4b28d`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.71.1)

### v0.71.1 发布后核对

2026-12-13（UTC `2026-12-13T04:23:10Z` / 北京时间 `2026-12-13T12:23:10+08:00`）核对 GitHub Release（Release `480084903`，发布于 `2026-12-13T04:22:56Z`，非草稿、非 Pre-release，远端附注标签 `2d0e0b37a269df249a8aeea4bf6080bb3c89d483` 解引用为目标提交 `5d82674242930294ffd0cab5f2c15d8db1e72c5f`）：四附件与 Release 正文均已通过 `gh release download v0.71.1` / `gh api` 从远端逐个下载复核，`tools/check_release_assets.py --tag v0.71.1 --dir ... --body-file ...` 退出码 0，输出 `local_verified: four assets present; both sidecars match (version 0.71.1); release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.71.1-source.zip` | 7,174,484 | `86c70561efdeb085d14164e4a53195f6fb9d74ca5bf4fb765c4c535476560d9d` |
| `MCP_CREO_MechDog-0.71.1-source.zip.sha256` | 101 | `d1ef0e25740546fd20a34e6febb4826848efa8dc8547939b255ddc5ebc43545e` |
| `MCP_CREO_MechDog-0.71.1-seed-library.zip` | 672,494 | `6bdd575567e6fd64adb0c78e164425024ffd5e51e23e960d8b7fbbc608a4b28d` |
| `MCP_CREO_MechDog-0.71.1-seed-library.zip.sha256` | 107 | `dcef1c7e2c157da0b941b647110f2f287973f79b0c1be6c6093ce3010ac90e77` |

- `MCP_CREO_MechDog-0.71.1-source.zip`
- `MCP_CREO_MechDog-0.71.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.71.1-seed-library.zip`
- `MCP_CREO_MechDog-0.71.1-seed-library.zip.sha256`

工作树 `5d826742` 上 `tools/test_unit.py`（run_id `a3155afa4b904460a960658e6516a942`）共登记 5424 项，其中 14 项跳过，失败与错误均为 0。

## v0.71.0（2026-12-13，打包时点）

交付 2 张工作卡（公开工具 130 / 默认 compact 14，内置种子 12 枚）：建模性能与 Token 消耗深度优化（分级校验 `verify_mode`、RAII `ScopedDisplayFreeze` 显示冻结、`tool_profile="compact"` 93.28% 握手 Token 削减、`creo_capabilities(category=...)` 与 `templates/recipes/` 曲面配方懒加载）以及第二轮指甲刀实建反馈修复（相切弧端点焊接诊断/吸附、满板厚孪生边圆角互斥指引、非主平面 `mirror_plane`、`creo_get_job` `response_detail` 别名与 `creo_regenerate(reload_components=true)`）。[版本说明](../release-notes/RELEASE_NOTES_0.71.0.md) · [发布记录](../validation/RELEASE-0.71.0.md)

- `MCP_CREO_MechDog-0.71.0-source.zip`
- `MCP_CREO_MechDog-0.71.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.71.0-seed-library.zip`
- `MCP_CREO_MechDog-0.71.0-seed-library.zip.sha256`

种子包 SHA256 为 `11cc59196810bbd8dcfddb87de3cf57d0369dbd07d360627c89fb63e460e6104`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.71.0)

### v0.71.0 发布后核对

2026-12-13（UTC `2026-12-13T03:54:00Z` / 北京时间 `2026-12-13T11:54:00+08:00`）核对 GitHub Release（Release `480069377`，发布于 `2026-12-13T03:53:34Z`，非草稿、非 Pre-release，远端附注标签 `65fbf78ecbf3540b89ca73f76f2b793e1197fee6` 解引用为目标提交 `12b7886b22a86a62d9cf614c65c5eab8ad2b098f`）：四附件与 Release 正文均已通过 `gh release download v0.71.0` / `gh api` 从远端逐个下载复核，`tools/check_release_assets.py --tag v0.71.0 --dir ... --body-file ...` 退出码 0，输出 `local_verified: four assets present; both sidecars match (version 0.71.0); release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.71.0-source.zip` | 7,155,220 | `77aa790f91f0e199e367ce2cff5b097cae85309841699e523c7576ca8368bc8b` |
| `MCP_CREO_MechDog-0.71.0-source.zip.sha256` | 101 | `6e42e189db4622926de37114a3e1d5d4a392d53a1313d4ad9e65a5b7e018f095` |
| `MCP_CREO_MechDog-0.71.0-seed-library.zip` | 672,494 | `11cc59196810bbd8dcfddb87de3cf57d0369dbd07d360627c89fb63e460e6104` |
| `MCP_CREO_MechDog-0.71.0-seed-library.zip.sha256` | 107 | `6a71305b4225fec7e55cf2c387253dd70f18241e1c40ddb1ab511046b2ce67bb` |

- `MCP_CREO_MechDog-0.71.0-source.zip`
- `MCP_CREO_MechDog-0.71.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.71.0-seed-library.zip`
- `MCP_CREO_MechDog-0.71.0-seed-library.zip.sha256`

工作树 `12b7886b` 上 `tools/test_unit.py`（run_id `2c52ad8839014ed28c923815e256427b`）共登记 5421 项，其中 14 项跳过，失败与错误均为 0。

## v0.70.0（2026-12-12，打包时点）

交付 2 张工作卡（公开工具 130，内置种子 12 枚）：无引用解析草图平面（`origin+normal/u_axis/v_axis` 直建）、多点 `datum_points` 单点名给 `through_points` 引用、`round` 统一逐边回执 `per_edge` 与 `full_round` 失败双边边距/共享面诊断、`creo_get_job` 单条超预算 op 降级摘要与 `operations_result[i]` 字段子树分页、`edge_filter` 二面角范围与共面边排除、`mirror` 跨任务已有拉伸特征 3D 镜像重放、`merged_counts.logical_edges`、允许归档 `failed` 模型、P3 易踩坑修复及 `creo-modeling` 调用端建模 skill。[版本说明](../release-notes/RELEASE_NOTES_0.70.0.md) · [发布记录](../validation/RELEASE-0.70.0.md)

- `MCP_CREO_MechDog-0.70.0-source.zip`
- `MCP_CREO_MechDog-0.70.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.70.0-seed-library.zip`
- `MCP_CREO_MechDog-0.70.0-seed-library.zip.sha256`

种子包 SHA256 为 `3faaf0ebfe61a825a45aa54a5ecc9a2dcd0a0de997aa0862985be008ea361e75`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.70.0)

### v0.70.0 发布后核对

2026-12-12（UTC `2026-12-12T15:02:30Z` / 北京时间 `2026-12-12T23:02:30+08:00`）核对 GitHub Release（Release `479564594`，发布于 `2026-12-12T15:00:32Z`，非草稿、非 Pre-release，远端附注标签 `43617228f8023d382e913fc363bf993b4f3ed695` 解引用为目标提交 `bb4abcedb948c812bc627314c48b9de2729a2d50`）：四附件与 Release 正文均已通过 `gh release download v0.70.0` / `gh api` 从远端逐个下载复核，`tools/check_release_assets.py --tag v0.70.0 --dir ... --body-file ...` 退出码 0，输出 `local_verified: four assets present; both sidecars match (version 0.70.0); release body self-proof verified`（直接运行 `urllib` 遇瞬时 SSL EOF，经 `gh` 通道核验通过）。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.70.0-source.zip` | 7,119,247 | `57a718842ec93c1485d01cbfa3e8f0fc05693afc47b6f4ad401a4fbbf4522ebf` |
| `MCP_CREO_MechDog-0.70.0-source.zip.sha256` | 101 | `4aa8836bf29a4eba4cc32c8b93c1c9e23458783dac2d3fe072d4a77f41679b07` |
| `MCP_CREO_MechDog-0.70.0-seed-library.zip` | 672,493 | `3faaf0ebfe61a825a45aa54a5ecc9a2dcd0a0de997aa0862985be008ea361e75` |
| `MCP_CREO_MechDog-0.70.0-seed-library.zip.sha256` | 107 | `70c053348ea732f769d18d4723acb12cf73ba1b8170c0bca8f9fe32c2c355786` |

- `MCP_CREO_MechDog-0.70.0-source.zip`
- `MCP_CREO_MechDog-0.70.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.70.0-seed-library.zip`
- `MCP_CREO_MechDog-0.70.0-seed-library.zip.sha256`

工作树 `bb4abced` 上 `tools/test_unit.py`（run_id `0c69924e5efa426bae7a46ba40b6a70a`）共登记 5399 项，其中 14 项跳过，失败与错误均为 0。

## v0.69.0（2026-12-12，打包时点）

交付 5 项能力增强与实建反馈修复（公开工具 126→130，内置种子 12 枚）：新增工程图 DRW 副本导入、原生尺寸公差、形位公差框、Ra 粗糙度四项工具（社区网友“笑哈哈”贡献并经 Creo 10 适配增强）及 `gtol`/`roughness` 删除，修复 ISO 毫米图逗号小数回读、Creo 10 空窗/未显示依赖窗擦除死锁与冷作业热连接释放；并交付特征局部包围盒、Body 稳定标签、跨闭环相交/椭圆面积、样条向心插值与防漂移、`cut_side="outside"` 及 `edge_filter` 全边/排除相切边。[版本说明](../release-notes/RELEASE_NOTES_0.69.0.md) · [发布记录](../validation/RELEASE-0.69.0.md)

- `MCP_CREO_MechDog-0.69.0-source.zip`
- `MCP_CREO_MechDog-0.69.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.69.0-seed-library.zip`
- `MCP_CREO_MechDog-0.69.0-seed-library.zip.sha256`

种子包 SHA256 为 `5e2d1be18e2f5e1ea4b338f759be86074a62423ccf3c2b25f63c66055579bb70`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.69.0)

### v0.69.0 发布后核对

2026-12-12（UTC `2026-12-12T10:44:17Z` / 北京时间 `2026-12-12T18:44:17+08:00`）核对 GitHub Release（Release `479385473`，发布于 `2026-12-12T10:43:51Z`，非草稿、非 Pre-release，远端附注标签 `dc4328de5d10288fef6fa94d6afeb0456742e1c5` 解引用为目标提交 `0136edc233449e2c20f53c24db2c96d2ff83fae9`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.69.0` 退出码 0，输出 `v0.69.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.69.0-source.zip` | 7,085,262 | `87ee98e097d877bfa7a8f475a2af99ab65e84a556b0a6117199073c8cdcaaccc` |
| `MCP_CREO_MechDog-0.69.0-source.zip.sha256` | 101 | `a1d9a7ba289f6a94725e05f575d86fa9dd53e010676e5763bcd1b04ac9279c8f` |
| `MCP_CREO_MechDog-0.69.0-seed-library.zip` | 672,494 | `5e2d1be18e2f5e1ea4b338f759be86074a62423ccf3c2b25f63c66055579bb70` |
| `MCP_CREO_MechDog-0.69.0-seed-library.zip.sha256` | 107 | `d0579a24dd824b5e1a97fb98590c7304da4f4b977fb3717b7ca7464d9683e7d1` |

- `MCP_CREO_MechDog-0.69.0-source.zip`
- `MCP_CREO_MechDog-0.69.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.69.0-seed-library.zip`
- `MCP_CREO_MechDog-0.69.0-seed-library.zip.sha256`

工作树 `0136edc2` 上 `tools/test_unit.py`（run_id `10b64981583f48d7b362734a6d05785a`）共登记 5390 项，其中 14 项跳过，失败与错误均为 0。

## v0.68.0（2026-12-12，打包时点）

交付 2 项越野车车轮总成跨软件 TXT-only 实建反馈修复与性能优化（公开工具 125→126，内置种子 12 枚）：修复 `check_interference` 零干涉误回退 AABB 误报与 Creo 10 跨装配缓存串读、`creo_get_job(detail="poll"/"compact")` 完整透出干涉裁决字段、新增独立只读工具 `creo_check_interference`，以及 `set_material` 纯材料变更轻量化快路径（183 特征 56.2 s→1.47 s，提速 38.3×）与改用 `ProMaterialPropertySet` 修复更新已有材料报 `-2`。[版本说明](../release-notes/RELEASE_NOTES_0.68.0.md) · [发布记录](../validation/RELEASE-0.68.0.md)

- `MCP_CREO_MechDog-0.68.0-source.zip`
- `MCP_CREO_MechDog-0.68.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.68.0-seed-library.zip`
- `MCP_CREO_MechDog-0.68.0-seed-library.zip.sha256`

种子包 SHA256 为 `f1e9dfa37eac7513eafbcbd10aa41611601b86adc34923f46b4cec53b62a35d3`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.68.0)

### v0.68.0 发布后核对

2026-12-12（UTC `2026-12-12T02:44:25Z` / 北京时间 `2026-12-12T10:44:25+08:00`）核对 GitHub Release（Release `479099110`，发布于 `2026-12-12T02:43:35Z`，非草稿、非 Pre-release，远端附注标签 `ee82d9178ecb4cacde0678b292c3d898d92d3726` 解引用为目标提交 `c3179b6b6dc899908dce2e951c96b13aab1d9272`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.68.0` 退出码 0，输出 `v0.68.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.68.0-source.zip` | 7,022,515 | `9198ca10f1489bca93880997be8e5562f3cbc9386cf18c428479aea1a46fe8f5` |
| `MCP_CREO_MechDog-0.68.0-source.zip.sha256` | 101 | `3089c880695c146ec7e2c4b848bd64b54e66c67e9f030d92e201f114e95f328f` |
| `MCP_CREO_MechDog-0.68.0-seed-library.zip` | 672,494 | `f1e9dfa37eac7513eafbcbd10aa41611601b86adc34923f46b4cec53b62a35d3` |
| `MCP_CREO_MechDog-0.68.0-seed-library.zip.sha256` | 107 | `f0ced3660f4d0167feb5125df7ea0fd805c806281834ef8b7514f5f08c4ba0df` |

- `MCP_CREO_MechDog-0.68.0-source.zip`
- `MCP_CREO_MechDog-0.68.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.68.0-seed-library.zip`
- `MCP_CREO_MechDog-0.68.0-seed-library.zip.sha256`

工作树 `c3179b6b` 上 `tools/test_unit.py`（run_id `417a85abfbf24e2db072d3de7e5590c1`）共登记 5364 项，其中 14 项跳过，失败与错误均为 0。

## v0.67.0（2026-12-11，打包时点）

交付 6 项建模提速与实测反馈修复（公开工具 125，内置种子 12 枚）：常驻热连接 `creo_worker.exe daemon`（90 s 空闲休眠、跨单状态清零与无感冷启动降级）、MCP 提交 12 s 有界内联短等待与只读免截图、`creo_server_info` 版本漂移直显、`tools/mcp_gate.py` 真机几何回归与分阶段测速门禁、孔特征同计划 `feature_face`/`point_on_face` 定位、端点选择器 `nearest_candidates`、圆角/倒角 `expected_material_delta_mm3` 量级断言及回调三行排查清单。[版本说明](../release-notes/RELEASE_NOTES_0.67.0.md) · [发布记录](../validation/RELEASE-0.67.0.md)

- `MCP_CREO_MechDog-0.67.0-source.zip`
- `MCP_CREO_MechDog-0.67.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.67.0-seed-library.zip`
- `MCP_CREO_MechDog-0.67.0-seed-library.zip.sha256`

种子包 SHA256 为 `a4557bdf9d2e57228d9a50956acaac604609bbbaae67c0a332eef973d21843cc`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.67.0)

### v0.67.0 发布后核对

2026-12-11（UTC `2026-12-11T15:45:35Z` / 北京时间 `2026-12-11T23:45:35+08:00`）核对 GitHub Release（Release `478439733`，发布于 `2026-12-11T15:44:36Z`，非草稿、非 Pre-release，远端附注标签 `9be7c873e99f3d3bcdb7472af0c79009a11b8a98` 解引用为目标提交 `1a3235df006d4bb40e03a1946dbf4107c01ff81e`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.67.0` 退出码 0，输出 `v0.67.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.67.0-source.zip` | 7,007,723 | `0cf9ce14d6b79efe96e1d793284070f349307a77fb4d17d288c9ed1d5dfd0d7b` |
| `MCP_CREO_MechDog-0.67.0-source.zip.sha256` | 101 | `8e59c1ff67844dcad38787ef11cb2a7bac7b82e3d1a150b3d133fc2fad15c99b` |
| `MCP_CREO_MechDog-0.67.0-seed-library.zip` | 672,494 | `a4557bdf9d2e57228d9a50956acaac604609bbbaae67c0a332eef973d21843cc` |
| `MCP_CREO_MechDog-0.67.0-seed-library.zip.sha256` | 107 | `147af17f6c4b01b12438512ab750f2fd521c84c6a9f9bf6fc222431ef1dcf527` |

- `MCP_CREO_MechDog-0.67.0-source.zip`
- `MCP_CREO_MechDog-0.67.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.67.0-seed-library.zip`
- `MCP_CREO_MechDog-0.67.0-seed-library.zip.sha256`

工作树 `1a3235df` 上 `tools/test_unit.py`（run_id `24b558b79ffb457fbb659a8a8a540d59`）共登记 5357 项，其中 14 项跳过，失败与错误均为 0。

## v0.66.0（2026-12-11，打包时点）

交付 4 项 2026-12-11 越野车车轮 v1.8 跨软件实测反馈修复与建模能力增强（公开工具 124→125）：草图 2D 曲线链偏置实体 `type="offset"` 与薄壁 `material_side_probe`、独立材质工具 `creo_set_material`、草图提交回执默认 `compact` 瘦身与 `>180°` 大弧/自交顶层 `warnings[]`、`creo_delete_feature(purge_label=true)` 释放标签复用与墓碑冲突原因，以及 `counts.pattern_instances`/`native_feature_nodes` 拆分。[版本说明](../release-notes/RELEASE_NOTES_0.66.0.md) · [发布记录](../validation/RELEASE-0.66.0.md)

- `MCP_CREO_MechDog-0.66.0-source.zip`
- `MCP_CREO_MechDog-0.66.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.66.0-seed-library.zip`
- `MCP_CREO_MechDog-0.66.0-seed-library.zip.sha256`

种子包 SHA256 为 `7f22dfb2ff61f394184cb1806ec8f27ae3595f5506e1ec016c5bd13b32b58baf`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.66.0)

### v0.66.0 发布后核对

2026-12-11（UTC `2026-12-11T12:50:13Z` / 北京时间 `2026-12-11T20:50:13+08:00`）核对 GitHub Release（Release `478171472`，发布于 `2026-12-11T12:49:51Z`，非草稿、非 Pre-release，远端附注标签 `6fb73bd96c46f59ab2afb7a158499746e14fc017` 解引用为目标提交 `4945b63f5b36bc0af40af8854946403ef2de499e`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.66.0` 退出码 0，输出 `v0.66.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.66.0-source.zip` | 6,966,810 | `1babf4f3304a929164e9af84aa8ca8cba98efa86e90c8c0772c7e49e54b3b0c7` |
| `MCP_CREO_MechDog-0.66.0-source.zip.sha256` | 101 | `2df1e596001b551b6ac654689071f79f469571ffc8fa0b8c7b1bde2df5649205` |
| `MCP_CREO_MechDog-0.66.0-seed-library.zip` | 672,494 | `7f22dfb2ff61f394184cb1806ec8f27ae3595f5506e1ec016c5bd13b32b58baf` |
| `MCP_CREO_MechDog-0.66.0-seed-library.zip.sha256` | 107 | `6b85ae968c2bc80846c882c4cce7a117818e792d3cb88c2b732a2effd403b1a6` |

- `MCP_CREO_MechDog-0.66.0-source.zip`
- `MCP_CREO_MechDog-0.66.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.66.0-seed-library.zip`
- `MCP_CREO_MechDog-0.66.0-seed-library.zip.sha256`

工作树 `4945b63f` 上 `tools/test_unit.py`（run_id `4d97a75c0650495fb9b752d82b2f099b`）共登记 5340 项，其中 14 项跳过，失败与错误均为 0。

## v0.65.0（2026-12-11，打包时点）

交付 9 项 2026-12-11 反馈修复与建模能力增强（公开工具 123→124）：`creo_recolor_assembly` 跨编译单元 `static` 全局变量死锁修复、`creo_revolve` `sketch_points` 零漂移守卫与 `thin_side` 单侧薄壁、独立删特征工具 `creo_delete_feature`、薄壁旋转退化圆弧诊断、`axis_pattern` 轴/实例/角度/异常体积符号回执、`shell` 圆柱几何选择器与 `surfaces` 过滤、`edge_filter.merge_same_circle`、`round`/`chamfer` `dry_run` 只读预演与零件六向 `bounding_box_extremes`。[版本说明](../release-notes/RELEASE_NOTES_0.65.0.md) · [发布记录](../validation/RELEASE-0.65.0.md)

- `MCP_CREO_MechDog-0.65.0-source.zip`
- `MCP_CREO_MechDog-0.65.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.65.0-seed-library.zip`
- `MCP_CREO_MechDog-0.65.0-seed-library.zip.sha256`

种子包 SHA256 为 `7baf58358e8550b273c708ae795d770a840769dc18a40568b138090f48964023`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.65.0)

### v0.65.0 发布后核对

2026-12-11（UTC `2026-12-11T09:48:10Z` / 北京时间 `2026-12-11T17:48:10+08:00`）核对 GitHub Release（Release `477968703`，发布于 `2026-12-11T09:47:33Z`，非草稿、非 Pre-release，远端附注标签 `93d5d69a3008960d2461da08fd21abc26bd4b89d` 解引用为目标提交 `07e1106ea7bf1adebda88ab68b032fbf05cc38d0`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.65.0` 退出码 0，输出 `v0.65.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.65.0-source.zip` | 6,932,041 | `c2d2454869b61e718f4a3c6ffb37a9860087c38aa823bd0a7e386d5202522cd3` |
| `MCP_CREO_MechDog-0.65.0-source.zip.sha256` | 101 | `800cb8075873fa707cd82d742792fee97ab68344c06137f3050fd7a089872602` |
| `MCP_CREO_MechDog-0.65.0-seed-library.zip` | 672,494 | `7baf58358e8550b273c708ae795d770a840769dc18a40568b138090f48964023` |
| `MCP_CREO_MechDog-0.65.0-seed-library.zip.sha256` | 107 | `57342a9a967f2b478ee2568c5bd4a40370aadf12a4b0741974ec545869d917c2` |

- `MCP_CREO_MechDog-0.65.0-source.zip`
- `MCP_CREO_MechDog-0.65.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.65.0-seed-library.zip`
- `MCP_CREO_MechDog-0.65.0-seed-library.zip.sha256`

工作树 `07e1106e` 上 `tools/test_unit.py`（run_id `4a8982a5f4fc4017b46a9324e72b97f8`）共登记 5330 项，其中 14 项跳过，失败与错误均为 0。

## v0.64.1（2026-12-11，打包时点）

修复 `release_integrity.validate_release_body()` 在发布说明删除全部或单一 ZIP SHA256 时仍返回 `exit 0` 的缺口（要求正文同时包含源码包与种子包各自真实 sidecar SHA256，保留陌生 64-hex 拒绝），补齐单元与 CLI 无摘要负例回归，并在 POSTCHECK 补注 `0.61.4`/`0.61.5`/`0.61.7` 历史正文无摘要说明。[版本说明](../release-notes/RELEASE_NOTES_0.64.1.md) · [发布记录](../validation/RELEASE-0.64.1.md)

- `MCP_CREO_MechDog-0.64.1-source.zip`
- `MCP_CREO_MechDog-0.64.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.64.1-seed-library.zip`
- `MCP_CREO_MechDog-0.64.1-seed-library.zip.sha256`

种子包 SHA256 为 `02dc562d699a1714b782e5f629d37a9cfee9a839584c6b8f3f2f5239b90a37bb`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.64.1)

### v0.64.1 发布后核对

2026-12-11（UTC `2026-12-11T02:42:25Z` / 北京时间 `2026-12-11T10:42:25+08:00`）核对 GitHub Release（Release `477598420`，发布于 `2026-12-11T02:42:06Z`，非草稿、非 Pre-release，远端附注标签 `d8aa07d00d3eff1bd6bd08e8ddcfe652d3e60286` 解引用为目标提交 `b501290514aea0e016a95171c53ea07bd7739339`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.64.1` 退出码 0，输出 `v0.64.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.64.1-source.zip` | 6,882,115 | `d1dd080a3c42e07c3b768c024aa6b76542d723fa87f65f16f0fe344eae976653` |
| `MCP_CREO_MechDog-0.64.1-source.zip.sha256` | 101 | `033b190798fc48d414b212398f2391732a68730f7c5a67da52c8c530ec2ca81d` |
| `MCP_CREO_MechDog-0.64.1-seed-library.zip` | 672,494 | `02dc562d699a1714b782e5f629d37a9cfee9a839584c6b8f3f2f5239b90a37bb` |
| `MCP_CREO_MechDog-0.64.1-seed-library.zip.sha256` | 107 | `45702b5b173dfd6a9d96802865ab8610e1a8cf652eba0331fa29f58100ec0b4e` |

- `MCP_CREO_MechDog-0.64.1-source.zip`
- `MCP_CREO_MechDog-0.64.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.64.1-seed-library.zip`
- `MCP_CREO_MechDog-0.64.1-seed-library.zip.sha256`

工作树 `b5012905` 上 `tools/test_unit.py`（run_id `10aa2ef985f94c1a8ea59fc8870bd697`）共登记 5312 项，其中 14 项跳过，失败与错误均为 0。

## v0.64.0（2026-12-10，打包时点）

交付三项架构重构：C++ 执行入口状态守卫（Win32 互斥锁、`ProModeCurrentGet` 草绘挂起拦截、活跃模型与句柄校验及前置拒绝保护）、独立批量特征 JSON IR 工具 `creo_execute_ir` 与 C++ `ProGeomitem` 语义解析器 `semantic_ref`（包围盒/法向/邻接法向/曲线长度与 `RESOLVED`/`AMBIGUOUS`/`UNRESOLVED` 三态），以及复杂自由曲面工艺配方懒加载工具 `creo_get_recipe`（含 MCP Resource `creo://recipes/{topic}`）与默认 System Prompt 精简。[版本说明](../release-notes/RELEASE_NOTES_0.64.0.md) · [发布记录](../validation/RELEASE-0.64.0.md)

- `MCP_CREO_MechDog-0.64.0-source.zip`
- `MCP_CREO_MechDog-0.64.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.64.0-seed-library.zip`
- `MCP_CREO_MechDog-0.64.0-seed-library.zip.sha256`

种子包 SHA256 为 `645962590f3645fa61f27f005de1b890ad922faa2447aa19c573640df5cc30d2`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.64.0)

### v0.64.0 发布后核对

2026-12-10（UTC `2026-12-10T12:58:08Z` / 北京时间 `2026-12-10T20:58:08+08:00`）核对 GitHub Release（Release `476672037`，发布于 `2026-12-10T12:57:12Z`，非草稿、非 Pre-release，标签 `v0.64.0`，目标提交 `2169c642775324a6903327ec3fbd8ad040329a71`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.64.0` 退出码 0，输出 `v0.64.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.64.0-source.zip` | 6,873,510 | `29ca2878cfd5602958a05c96a13b65acb75e59633c7598e62fa6c910e247e226` |
| `MCP_CREO_MechDog-0.64.0-source.zip.sha256` | 101 | `e74e2e41e7abc161e05d7b47916fa0089402a6c44deb77728cd7db77fc15f415` |
| `MCP_CREO_MechDog-0.64.0-seed-library.zip` | 672,494 | `645962590f3645fa61f27f005de1b890ad922faa2447aa19c573640df5cc30d2` |
| `MCP_CREO_MechDog-0.64.0-seed-library.zip.sha256` | 107 | `8381e2230b0d5941424ee5212fc6052a7444c40d3d24773d6af00d3dd08c9194` |

- `MCP_CREO_MechDog-0.64.0-source.zip`
- `MCP_CREO_MechDog-0.64.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.64.0-seed-library.zip`
- `MCP_CREO_MechDog-0.64.0-seed-library.zip.sha256`

工作树 `2169c642` 上 `tools/test_unit.py`（run_id `0b113d79ee1043a48b22aebce3383316`）共登记 5307 项，其中 14 项跳过，失败与错误均为 0。

## v0.63.0（2026-12-10，打包时点）

交付 23 份跨软件建模规格书能力缺口补齐（Wave 1–3：草图型值点样条/多边形/旋转椭圆、拉伸双向 `to_surface`、`helical_sweep` 螺旋扫描、2D 线性阵列与 `curve_array_extrude`、`body_pattern`、放样防扭曲与 `edge_filter.feature`、3D `composite_curve`、180° 钣金折弯、`assembly_pattern`/`replace_component`/`check_interference`/`set_material` 与 `angle`/`tangent`/`perpendicular` 约束）及 2026-12-10 反馈批次（`full_round` 边对/面组全圆圆角、退化全圆诊断、包络弦高容差、`circle_policy="largest_arc"`、输入精度容差、`discard_new`、`summary` 与装配包围盒分页、引用文档补齐）。[版本说明](../release-notes/RELEASE_NOTES_0.63.0.md) · [发布记录](../validation/RELEASE-0.63.0.md)

- `MCP_CREO_MechDog-0.63.0-source.zip`
- `MCP_CREO_MechDog-0.63.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.63.0-seed-library.zip`
- `MCP_CREO_MechDog-0.63.0-seed-library.zip.sha256`

种子包 SHA256 为 `b6837b26a0873b4a7df369ba3d2fff56446730568132a385a11a30bdb33d73a5`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.63.0)

### v0.63.0 发布后核对

2026-12-10（UTC `2026-12-10T11:03:40Z` / 北京时间 `2026-12-10T19:03:40+08:00`）核对 GitHub Release（Release `476536922`，发布于 `2026-12-10T11:01:16Z`，非草稿、非 Pre-release，标签 `v0.63.0`，目标提交 `8629d1f8171125b094281baffd289ffeea88cb8d`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.63.0` 退出码 0，输出 `v0.63.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.63.0-source.zip` | 6,832,433 | `943fc508bb34d59dc0d34c444b8b94d5d899cc5fa3a981db81c3df53c00631d4` |
| `MCP_CREO_MechDog-0.63.0-source.zip.sha256` | 101 | `a9b9a0512eaf4c11841d34f1370434fc6755dde2b5ee61b313615e6a3c08ca89` |
| `MCP_CREO_MechDog-0.63.0-seed-library.zip` | 672,494 | `b6837b26a0873b4a7df369ba3d2fff56446730568132a385a11a30bdb33d73a5` |
| `MCP_CREO_MechDog-0.63.0-seed-library.zip.sha256` | 107 | `81ae66d1b28b3196e73231eb46e24f06d23b415ea630d9bb12b82dd2a383ecf4` |

- `MCP_CREO_MechDog-0.63.0-source.zip`
- `MCP_CREO_MechDog-0.63.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.63.0-seed-library.zip`
- `MCP_CREO_MechDog-0.63.0-seed-library.zip.sha256`

## v0.62.2（2026-12-09，打包时点）

增强圆角/倒角的边选择与失败诊断：`edge_filter` 新增命中数模式（`exact`/`at_least`/`closest`，配 `near_point_mm`）与命中数不符时逐边长度/端点摘要，`round`/`chamfer` 新增 `on_reference_failure="skip_failed"` 逐边降级与 sequential 失败逐 reference 探测，`reference_mode` 接受 `batch` 别名，`inspection_summary` 新增 `round_chamfer_inventory`，`creo_inspect_model(edges)` 补边长与圆弧半径，references 能力页分页预算放宽。[版本说明](../release-notes/RELEASE_NOTES_0.62.2.md) · [发布记录](../validation/RELEASE-0.62.2.md)

- `MCP_CREO_MechDog-0.62.2-source.zip`
- `MCP_CREO_MechDog-0.62.2-source.zip.sha256`
- `MCP_CREO_MechDog-0.62.2-seed-library.zip`
- `MCP_CREO_MechDog-0.62.2-seed-library.zip.sha256`

种子包 SHA256 为 `28d7defb01d61cf3eaa0d005a9b951645fa12bf2e4cf414f7b9a9af7ac22d9a0`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.62.2)

### v0.62.2 发布后核对

2026-12-10 核对 GitHub Release（Release `476033515`，标签 `v0.62.2`，目标提交 `2db2fb444868cbbf5649ccf9281be5d20d40bccc`）：四附件均已逐个下载复核，`tools/check_release_assets.py --tag v0.62.2` 退出码 0，两个 sidecar 与 ZIP 的 SHA256 一致（源码包 `7be22f3277d3910b3e4731b7ba849d150cf223513c53a64d019081e72cd534ee`，种子包 `28d7defb01d61cf3eaa0d005a9b951645fa12bf2e4cf414f7b9a9af7ac22d9a0`），Release 正文自校验通过。

- `MCP_CREO_MechDog-0.62.2-source.zip`
- `MCP_CREO_MechDog-0.62.2-source.zip.sha256`
- `MCP_CREO_MechDog-0.62.2-seed-library.zip`
- `MCP_CREO_MechDog-0.62.2-seed-library.zip.sha256`

## v0.62.1（2026-12-09，打包时点）

统一 `creo_session_status` 与 `creo_callback_status` 的源码变更判定源、新增 `creo_round` 失败分类与 `geometry_selector` 部分圆弧端点/空匹配最近候选边诊断，并补齐草图坐标容差提示、主轴平面三元组声明与多体并集文档对齐。[版本说明](../release-notes/RELEASE_NOTES_0.62.1.md) · [发布记录](../validation/RELEASE-0.62.1.md)

- `MCP_CREO_MechDog-0.62.1-source.zip`
- `MCP_CREO_MechDog-0.62.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.62.1-seed-library.zip`
- `MCP_CREO_MechDog-0.62.1-seed-library.zip.sha256`

种子包 SHA256 为 `41d0fd75c228e78a2055f4350d682b85ad367291b2decda900cc3195919ddc69`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.62.1)

### v0.62.1 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-09T07:58:11Z`（北京时间 `2026-12-09T15:58:11+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.62.1) 为 Release `474844726`，发布于 `2026-12-09T07:57:23Z`（北京时间 `2026-12-09T15:57:23+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `5d0b6ac4c3015a35bb677588d24d6e159d169870` 解引用为发布时远端 `main` 的提交 `ec88cc10dbe70cbe7ea42874bf860b3859a2380f`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.62.1`，退出码 0，输出 `v0.62.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.62.1-source.zip` | 6,671,059 | `f3fe9881e7930c9a03b3493c50971b90507b0d8f8da4917e14ed4a206194b1bc` |
| `MCP_CREO_MechDog-0.62.1-source.zip.sha256` | 101 | `bc0a14c21d9a78b470dc76df278b12ef7120433de7b52c749b6d51c340d2c7dd` |
| `MCP_CREO_MechDog-0.62.1-seed-library.zip` | 672,494 | `41d0fd75c228e78a2055f4350d682b85ad367291b2decda900cc3195919ddc69` |
| `MCP_CREO_MechDog-0.62.1-seed-library.zip.sha256` | 107 | `7afccd27aeba817790fb57af3e2b70a23ec73c57541d9acab552133388e90a3e` |

工作树 `ec88cc10` 上 `tools/test_unit.py`（run_id `39b82e22bc864edeb1d93f0e3f88ef2f`）共登记 5215 项，其中 14 项跳过，失败与错误均为 0。已复核 [BUG-260](../work-items/BUG-260.md)、[BUG-261](../work-items/BUG-261.md) 与 [BUG-262](../work-items/BUG-262.md) 的交付内容与本版实际能力相符（含 Creo 10 实机与 WorkBuddy 纯黑盒验收）。Creo 9 与 Creo 12.4 实机仍按工作卡跟踪。

## v0.62.0（2026-12-09，打包时点）

新增只读点在实体内与射线材料区间探测工具 `creo_probe_points`（公开工具 120→121），修复 `extrude cut` 必填元素树、内核再生失败透传与对称切建议、`feature_state` 同计划新建特征操作，以及 `poll` 视图去重、section 引导、更新文案与工具描述对齐。[版本说明](../release-notes/RELEASE_NOTES_0.62.0.md) · [发布记录](../validation/RELEASE-0.62.0.md)

- `MCP_CREO_MechDog-0.62.0-source.zip`
- `MCP_CREO_MechDog-0.62.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.62.0-seed-library.zip`
- `MCP_CREO_MechDog-0.62.0-seed-library.zip.sha256`

种子包 SHA256 为 `b6ff583b15b2ddc68394bdd83f29fd37bc83e47827e28acbf9d815858ef566e2`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.62.0)

### v0.62.0 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-09T05:49:51Z`（北京时间 `2026-12-09T13:49:51+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.62.0) 为 Release `474739486`，发布于 `2026-12-09T05:49:28Z`（北京时间 `2026-12-09T13:49:28+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `63e4f380be4e22186502927ddf3333f59663294e` 解引用为发布时远端 `main` 的提交 `2a427c50ef01808b7d83addf3a8a90e7b7bdee80`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.62.0`，退出码 0，输出 `v0.62.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.62.0-source.zip` | 6,646,499 | `baa3c278e344130415209310cec35b3443ce72d66066d7bce1cf7606636d3212` |
| `MCP_CREO_MechDog-0.62.0-source.zip.sha256` | 101 | `07f1cd7fd6e0d12e9ac302f535cedd8e6cbdb27da294ac3456056168501d5f00` |
| `MCP_CREO_MechDog-0.62.0-seed-library.zip` | 672,494 | `b6ff583b15b2ddc68394bdd83f29fd37bc83e47827e28acbf9d815858ef566e2` |
| `MCP_CREO_MechDog-0.62.0-seed-library.zip.sha256` | 107 | `01e3a0f9157a4abab47c903a0bfd6eff339344abd4a39cb0337ceb8da3951ad1` |

工作树 `2a427c50` 上 `tools/test_unit.py`（run_id `c81ac5c9e3ab41cd83d39d263c97b544`）共登记 5210 项，其中 14 项跳过，失败与错误均为 0。已复核 [FEAT-129](../work-items/FEAT-129.md)、[BUG-257](../work-items/BUG-257.md)、[BUG-258](../work-items/BUG-258.md) 与 [BUG-259](../work-items/BUG-259.md) 的交付内容与本版实际能力相符（含 Creo 10 实机与 WorkBuddy 全套纯黑盒验收）。Creo 9 与 Creo 12.4 实机仍按工作卡跟踪。

## v0.61.7（2026-12-09，打包时点）

修复 `mirror_plane` 与特征镜像二维反射未翻转 `thin_side`、放样失败缺少实测 Z 区间与 `>180°` 反绕弧诊断、`creo_capabilities` 会话已验证能力路径与家族映射，以及多操作计划校验报错附带 `[label='...']`（补齐 `v0.61.6` 标签单测快照隔离后正式发版）。[版本说明](../release-notes/RELEASE_NOTES_0.61.7.md) · [发布记录](../validation/RELEASE-0.61.7.md)

- `MCP_CREO_MechDog-0.61.7-source.zip`
- `MCP_CREO_MechDog-0.61.7-source.zip.sha256`
- `MCP_CREO_MechDog-0.61.7-seed-library.zip`
- `MCP_CREO_MechDog-0.61.7-seed-library.zip.sha256`

种子包 SHA256 为 `8394710b484d4273004704e80eaf7c7db12a22e520278454b8e7f6df0b227368`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.7)

### v0.61.7 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-09T02:51:46Z`（北京时间 `2026-12-09T10:51:46+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.7) 为 Release `474614266`，发布于 `2026-12-09T02:51:36Z`（北京时间 `2026-12-09T10:51:36+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `edf43a5f773a0d96c449b954f29cb9e47dda53e6` 解引用为发布时远端 `main` 的提交 `ce20baa680c541a652f3bc8e0044532c82f53f37`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.61.7`，退出码 0，输出 `v0.61.7: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.61.7-source.zip` | 6,613,432 | `8c145cfa57a6a5f52098d752d69029ec4989b9e23cbbad8e01c39977bbb46572` |
| `MCP_CREO_MechDog-0.61.7-source.zip.sha256` | 101 | `cd62101f3b651ab1b6c9d7cd655134f246605971e99045b1a69c31f1ffcdeef6` |
| `MCP_CREO_MechDog-0.61.7-seed-library.zip` | 672,494 | `8394710b484d4273004704e80eaf7c7db12a22e520278454b8e7f6df0b227368` |
| `MCP_CREO_MechDog-0.61.7-seed-library.zip.sha256` | 107 | `de195343446ddb89c005d54c8e5043f79b5103553e3ec7b2f1b711f20486c34f` |

工作树 `ce20baa6` 上 `tools/test_unit.py`（run_id `2d8c60192bd7466a836ad8ced36e6c23`）共登记 5199 项，其中 14 项跳过，失败与错误均为 0。已复核 [BUG-253](../work-items/BUG-253.md)、[BUG-254](../work-items/BUG-254.md)、[BUG-255](../work-items/BUG-255.md) 与 [BUG-256](../work-items/BUG-256.md) 的交付内容与本版实际能力相符（含 Creo 10 实机与 WorkBuddy 四项纯黑盒验收）。Creo 9 与 Creo 12.4 实机仍按工作卡跟踪。

补注（2026-12-11，[BUG-270](../work-items/BUG-270.md)）：`v0.61.7` 已发布的 GitHub Release body 正文不含 64 位 SHA256 摘要（0 个 64-hex），当时门禁因未强制正文至少包含双 ZIP 摘要而输出 `release body self-proof verified`；其四附件及 sidecar 均已由实算与 GitHub API digest 独立核对通过，历史标签、Release 与附件保持冻结不回改。

## v0.61.5（2026-12-08，打包时点）

拉伸薄壁新增显式偏移侧 `thin_side`（`both`/`side_one`/`side_two`）、薄壁多条开放链预检与原生单链诊断、`[near_tolerance]` 与 `endpoint_policy="weld"` 线-弧吸附一致性、`F08_SCOPE_RESOLVE_FAILED` 回传 `available_body_ids` 及常驻回调 opt-in `allow_resident_callback_autostart`。[版本说明](../release-notes/RELEASE_NOTES_0.61.5.md) · [发布记录](../validation/RELEASE-0.61.5.md)

- `MCP_CREO_MechDog-0.61.5-source.zip`
- `MCP_CREO_MechDog-0.61.5-source.zip.sha256`
- `MCP_CREO_MechDog-0.61.5-seed-library.zip`
- `MCP_CREO_MechDog-0.61.5-seed-library.zip.sha256`

种子包 SHA256 为 `8d7b6fd5e8ea03f745c067eb9c63b32fc25363ceb167eaae2c5c945d32a9d1c7`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.5)

### v0.61.5 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-08T13:54:25Z`（北京时间 `2026-12-08T21:54:25+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.5) 为 Release `473809657`，发布于 `2026-12-08T13:54:00Z`（北京时间 `2026-12-08T21:54:00+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `562bd254183226bd0b060beb6c8222940a4e0d67` 解引用为发布时远端 `main` 的提交 `717c1839eab5e6d538b9626c8ce8f5073b283da5`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.61.5`，退出码 0，输出 `v0.61.5: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.61.5-source.zip` | 6,597,153 | `9e05e174d63f5b9fe8abf0304df7cf9e4ac5ea4cc668f256e80fa9173e6dd3ae` |
| `MCP_CREO_MechDog-0.61.5-source.zip.sha256` | 101 | `84acf594ad610b3d97aaa21ee3d2f36f406d4a240211a6aa3a910dca0f51a296` |
| `MCP_CREO_MechDog-0.61.5-seed-library.zip` | 672,494 | `8d7b6fd5e8ea03f745c067eb9c63b32fc25363ceb167eaae2c5c945d32a9d1c7` |
| `MCP_CREO_MechDog-0.61.5-seed-library.zip.sha256` | 107 | `affc13af6d279d47750697207e616b61edfe35b99456b555e720b4c2020dd6a0` |

工作树 `717c1839` 上 `tools/test_unit.py`（run_id `75c1631aa3954d0495909cf7e731e89f`）共登记 5189 项，其中 14 项跳过，失败与错误均为 0。已复核 [FEAT-127](../work-items/FEAT-127.md)、[FEAT-128](../work-items/FEAT-128.md)、[BUG-250](../work-items/BUG-250.md)、[BUG-251](../work-items/BUG-251.md) 与 [BUG-252](../work-items/BUG-252.md) 的交付内容与本版实际能力相符（含 Creo 10 实机与 WorkBuddy 五步纯黑盒验收）。FEAT-128 冷启动实机及 Creo 9 / Creo 12.4 实机仍按工作卡跟踪。

补注（2026-12-11，[BUG-270](../work-items/BUG-270.md)）：`v0.61.5` 已发布的 GitHub Release body 正文不含 64 位 SHA256 摘要（0 个 64-hex），当时门禁因未强制正文至少包含双 ZIP 摘要而输出 `release body self-proof verified`；其四附件及 sidecar 均已由实算与 GitHub API digest 独立核对通过，历史标签、Release 与附件保持冻结不回改。

## v0.61.4（2026-12-08，打包时点）

拉伸新增原生 `depth_type="to_next"` 与方向二 `depth2_type="to_next"`（未指定 `scope` 切除自动绑定默认实体、特征树回读与能力声明同步）及 `creo_sweep` 截面求解/自动标注失败轨迹与反绕弧诊断。[版本说明](../release-notes/RELEASE_NOTES_0.61.4.md) · [发布记录](../validation/RELEASE-0.61.4.md)

- `MCP_CREO_MechDog-0.61.4-source.zip`
- `MCP_CREO_MechDog-0.61.4-source.zip.sha256`
- `MCP_CREO_MechDog-0.61.4-seed-library.zip`
- `MCP_CREO_MechDog-0.61.4-seed-library.zip.sha256`

种子包 SHA256 为 `12bd55c56f5d5a621a68a0edd3ee16f7414adeb9f72976394b2c1fed8348ca68`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.4)

### v0.61.4 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-08T12:15:53Z`（北京时间 `2026-12-08T20:15:53+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.4) 为 Release `473686047`，发布于 `2026-12-08T12:14:55Z`（北京时间 `2026-12-08T20:14:55+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `28d85215e96ef70cbf088a2493c544e4638be44a` 解引用为发布时远端 `main` 的提交 `5673f68a686d2b25ee93ddc95a653d6a0536e4d3`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.61.4`，退出码 0，输出 `v0.61.4: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.61.4-source.zip` | 6,578,770 | `da5f5ba0477e4e43ba6d8e930609cb17945e1943603e9bb11045cad91336339a` |
| `MCP_CREO_MechDog-0.61.4-source.zip.sha256` | 101 | `c8bf14b9e7530ded1ea62cd45be49264cafcf573ea7625419778fa742c628196` |
| `MCP_CREO_MechDog-0.61.4-seed-library.zip` | 672,494 | `12bd55c56f5d5a621a68a0edd3ee16f7414adeb9f72976394b2c1fed8348ca68` |
| `MCP_CREO_MechDog-0.61.4-seed-library.zip.sha256` | 107 | `0765fc0bd9652ae2bbc50783573bed90354bf1f04761de9f144a579596638931` |

工作树 `5673f68a` 上 `tools/test_unit.py`（run_id `eee7385296324fe0ad03495dd2346113`）共登记 5179 项，其中 14 项跳过，失败与错误均为 0。已复核 [FEAT-126](../work-items/FEAT-126.md) 与 [BUG-249](../work-items/BUG-249.md) 的交付内容与本版实际能力相符（含 Creo 10 实机与 WorkBuddy 四步纯黑盒验收）。Creo 9 与 Creo 12.4 实机仍按工作卡跟踪。

补注（2026-12-11，[BUG-270](../work-items/BUG-270.md)）：`v0.61.4` 已发布的 GitHub Release body 正文不含 64 位 SHA256 摘要（0 个 64-hex），当时门禁因未强制正文至少包含双 ZIP 摘要而输出 `release body self-proof verified`；其四附件及 sidecar 均已由实算与 GitHub API digest 独立核对通过，历史标签、Release 与附件保持冻结不回改。

## v0.61.3（2026-12-08，打包时点）

修复启动循环中途拉起新 Creo 后未顺延连接预算导致即刻 `probe_timeout`、WorkBuddy 受限宿主下同步只读通道报 `-4`、首次 `creo_new_loft_part` 窗口激活 `-8` 竞态及零去料切除 B 样条/缺失目标实体诊断。[版本说明](../release-notes/RELEASE_NOTES_0.61.3.md) · [发布记录](../validation/RELEASE-0.61.3.md)

- `MCP_CREO_MechDog-0.61.3-source.zip`
- `MCP_CREO_MechDog-0.61.3-source.zip.sha256`
- `MCP_CREO_MechDog-0.61.3-seed-library.zip`
- `MCP_CREO_MechDog-0.61.3-seed-library.zip.sha256`

种子包 SHA256 为 `2cf9d0b5d5872842d0b01165e3b83f535bfb77a0aa57a0017f24ac96cc4785f6`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.3)

### v0.61.3 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-08T09:01:40Z`（北京时间 `2026-12-08T17:01:40+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.3) 为 Release `473462937`，发布于 `2026-12-08T09:00:56Z`（北京时间 `2026-12-08T17:00:56+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `f0e7435998883c95dabfd56fb4cba33095777fe6` 解引用为发布时远端 `main` 的提交 `7fdd058f6374f36a04f09fe63f054237a3068bd5`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.61.3`，退出码 0，输出 `v0.61.3: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.61.3-source.zip` | 6,567,851 | `66d50d1b0988c55d68b3e6840314a4310174de84f1a0b3bd5d704c533e20b8ac` |
| `MCP_CREO_MechDog-0.61.3-source.zip.sha256` | 101 | `b2abcef35ee7403a6e5a6bec921db54e3fedff111225f1a1a626f3c4f9f5c886` |
| `MCP_CREO_MechDog-0.61.3-seed-library.zip` | 672,494 | `2cf9d0b5d5872842d0b01165e3b83f535bfb77a0aa57a0017f24ac96cc4785f6` |
| `MCP_CREO_MechDog-0.61.3-seed-library.zip.sha256` | 107 | `addce250833f1c20d5bc6ce177981a8e17c44d0d6a1d48546da2a44c9a2eb7b1` |

工作树 `7fdd058f` 上 `tools/test_unit.py`（run_id `ed0d3026813b4f2e9573493da54784c3`）共登记 5175 项，其中 14 项跳过，失败与错误均为 0。已复核 [BUG-247](../work-items/BUG-247.md) 与 [BUG-248](../work-items/BUG-248.md) 的交付内容与本版实际能力相符（含 Creo 10 实机与 WorkBuddy 黑盒四步复验）。Creo 9 与 Creo 12.4 实机仍按工作卡跟踪。

## v0.61.2（2026-12-08，打包时点）

修复 `creo_capabilities` 会话已验证族统计 `verified_in_session_count` / `verified_in_session_families` 在分离 runner 子进程下恒为 0 与非同名族无法按 `operations` 匹配的缺陷（MCP-9）。[版本说明](../release-notes/RELEASE_NOTES_0.61.2.md) · [发布记录](../validation/RELEASE-0.61.2.md)

- `MCP_CREO_MechDog-0.61.2-source.zip`
- `MCP_CREO_MechDog-0.61.2-source.zip.sha256`
- `MCP_CREO_MechDog-0.61.2-seed-library.zip`
- `MCP_CREO_MechDog-0.61.2-seed-library.zip.sha256`

种子包 SHA256 为 `cbcce534cc022ccd4a07b655438ddd32f32e018c485f8efcdee40bc43988f8ed`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.2)

### v0.61.2 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-08T02:59:36Z`（北京时间 `2026-12-08T10:59:36+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.2) 为 Release `473175577`，发布于 `2026-12-08T02:59:20Z`（北京时间 `2026-12-08T10:59:20+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `17d07ce03653a66012b0c638dfff34706759b185` 解引用为发布时远端 `main` 的提交 `36792ce2927a7c5fb3c8c3d8810737f8fd3f1f45`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.61.2`，退出码 0，输出 `v0.61.2: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.61.2-source.zip` | 6,551,891 | `b5dad50815ba7a278f2c23f2e0ea87cdfb753e1d4be9c96740850d573abfb83d` |
| `MCP_CREO_MechDog-0.61.2-source.zip.sha256` | 101 | `620eba44326aa09a1c0d9dd716ae15574cf3cece63a56c409a86b4bf8f892af4` |
| `MCP_CREO_MechDog-0.61.2-seed-library.zip` | 672,494 | `cbcce534cc022ccd4a07b655438ddd32f32e018c485f8efcdee40bc43988f8ed` |
| `MCP_CREO_MechDog-0.61.2-seed-library.zip.sha256` | 107 | `d98f31c11ae267ada9614c152a8f00eaca94ad696cf77a9f4c75c1d3e753db3f` |

工作树 `36792ce2` 上 `tools/test_unit.py`（run_id `a5c760125afa448b9def69e688c488d7`）共登记 5167 项，其中 14 项跳过，失败与错误均为 0。已复核 [BUG-246](../work-items/BUG-246.md) 的 MCP-9 跨进程会话统计修复与本版实际能力相符。WorkBuddy 黑盒、Creo 9 与 Creo 12.4 实机仍按工作卡跟踪。

## v0.61.1（2026-12-08，打包时点）

交付原生 46 TU 增量编译与核心 Python 模块按域拆分、仓库与发布包再瘦身及安全清理工具、`-11` 会话重启恢复指引与面板三连验收、草图偏差拒收二次释放挂起修复、零去料前序切割诊断提示、嵌套链接门禁补齐及 `creo_create_sketch` 圆弧输入字段保真补修。[版本说明](../release-notes/RELEASE_NOTES_0.61.1.md) · [发布记录](../validation/RELEASE-0.61.1.md)

- `MCP_CREO_MechDog-0.61.1-source.zip`
- `MCP_CREO_MechDog-0.61.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.61.1-seed-library.zip`
- `MCP_CREO_MechDog-0.61.1-seed-library.zip.sha256`

种子包 SHA256 为 `d8b34d175286e132453786c6b03c2f3fc9669b57ba9c030c8a4920b3e0c82725`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.1)

### v0.61.1 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-08T01:48:35Z`（北京时间 `2026-12-08T09:48:35+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.1) 为 Release `473124952`，发布于 `2026-12-08T01:47:47Z`（北京时间 `2026-12-08T09:47:47+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `80c6a95e1f9939b8f31e115cede12117fc1f92b5` 解引用为发布时远端 `main` 的提交 `ed63d9fc456e7cb9d8fdb19807ed647e2e72c47e`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.61.1`，退出码 0，输出 `v0.61.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.61.1-source.zip` | 6,547,232 | `7c9b782cfb1f65078e192d324b3db5bc7b05693390e7239d579a209476052349` |
| `MCP_CREO_MechDog-0.61.1-source.zip.sha256` | 101 | `28bb0645f8f30c093374a35b24d21ea64ab218d160079f6ac3cf99775e8b57ff` |
| `MCP_CREO_MechDog-0.61.1-seed-library.zip` | 672,494 | `d8b34d175286e132453786c6b03c2f3fc9669b57ba9c030c8a4920b3e0c82725` |
| `MCP_CREO_MechDog-0.61.1-seed-library.zip.sha256` | 107 | `0e7afe7d5db2ace7f7959148438e005a473d7dd8083f5e09579249e3ac8a5f7c` |

工作树 `ed63d9fc` 上 `tools/test_unit.py`（run_id `c6abf71b453d4e648b684e4335786bcf`）共登记 5165 项，其中 14 项跳过，失败与错误均为 0。已复核 [BUG-214](../work-items/BUG-214.md)、[BUG-217](../work-items/BUG-217.md)、[BUG-220](../work-items/BUG-220.md)、[BUG-243](../work-items/BUG-243.md)、[BUG-246](../work-items/BUG-246.md)、[DEV-117](../work-items/DEV-117.md)、[DEV-118](../work-items/DEV-118.md)、[DEV-119](../work-items/DEV-119.md) 与 [DEV-120](../work-items/DEV-120.md) 的交付内容与本版实际能力相符。Creo 9/Creo 12.4 实机、FEAT-125 WorkBuddy 黑盒、BUG-246 其余子项（含 MCP-9）及 BUG-217 原 8 条栅缝轮廓复现仍按工作卡跟踪。

## v0.61.0（2026-12-06，打包时点）

交付钣金法兰原生 `bend_position`（含 `bend_outside`）、折弯 `dry_run` 试探与 `bend_effect`/`bend_allowance_mm` 回执、`sheetmetal_attached_wall` 多边形 `profile`、`round`/`chamfer` 批量几何选边 `edge_filter`，以及近共线三点圆弧退化告警与 `fallback_to_line`、开放轮廓端点差值与 `arc.dir` 诊断、会话已验证族计数和工作区历史文档瘦身。[版本说明](../release-notes/RELEASE_NOTES_0.61.0.md) · [发布记录](../validation/RELEASE-0.61.0.md)

- `MCP_CREO_MechDog-0.61.0-source.zip`
- `MCP_CREO_MechDog-0.61.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.61.0-seed-library.zip`
- `MCP_CREO_MechDog-0.61.0-seed-library.zip.sha256`

种子包 SHA256 为 `7a55c825afc56d12a4597d3cfa9a0333f56c1b75daf0c23ef79c24e082049135`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.0)

### v0.61.0 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-06T12:20:39Z`（北京时间 `2026-12-06T20:20:39+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.61.0) 为 Release `471162698`，发布于 `2026-12-06T12:20:05Z`（北京时间 `2026-12-06T20:20:05+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `c973f07198cc9a6460d36cb964aaa5699a21f322` 解引用为发布时远端 `main` 的提交 `21777e363194031a4bfa446b0dfcff9a1cfc9faf`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.61.0`，退出码 0，输出 `v0.61.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.61.0-source.zip` | 6,428,549 | `fc88f2a718305d8e503d4c6f3f049019c8a7bb382c2f6ad0727bef9f7513a1c4` |
| `MCP_CREO_MechDog-0.61.0-source.zip.sha256` | 101 | `bd87b34c8287301b90f55e481f49d9dd70da22f88239bee20b7423769c31ae8e` |
| `MCP_CREO_MechDog-0.61.0-seed-library.zip` | 672,494 | `7a55c825afc56d12a4597d3cfa9a0333f56c1b75daf0c23ef79c24e082049135` |
| `MCP_CREO_MechDog-0.61.0-seed-library.zip.sha256` | 107 | `96428d816ca86fa5235cc7993ec38c18c67819a7b21eef80b50227972514fd05` |

工作树 `21777e36` 上 `tools/test_unit.py`（run_id `799fef5af09f440083911ff880432b29`）共登记 5142 项，其中 14 项跳过，失败与错误均为 0。已复核 [BUG-246](../work-items/BUG-246.md)、[FEAT-125](../work-items/FEAT-125.md) 与 [DEV-116](../work-items/DEV-116.md) 的交付内容与本版实际能力相符。独立解压源码包的全量单测、Creo 9/Creo 12.4 实机与 WorkBuddy 黑盒仍按工作卡跟踪。

## v0.60.1（2026-12-06，打包时点）

交付多弧刚体求解去多余 `ProSectionAutodim`、`auto` 含弧坐标求解与挂死会话强制拉起，以及多特征链式镜像、同计划圆角/倒角镜像展开、圆孔接缝点圆柱接缝边过滤与装配 `component_bounds`/`component_cylindrical_axes` 分段分页。[版本说明](../release-notes/RELEASE_NOTES_0.60.1.md) · [发布记录](../validation/RELEASE-0.60.1.md)

- `MCP_CREO_MechDog-0.60.1-source.zip`
- `MCP_CREO_MechDog-0.60.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.60.1-seed-library.zip`
- `MCP_CREO_MechDog-0.60.1-seed-library.zip.sha256`

种子包 SHA256 为 `973c85f851738154f08006d4bb04d31dbca0f6a62c05386c8f16bb2fe057131a`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.60.1)

### v0.60.1 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-06T03:53:36Z`（北京时间 `2026-12-06T11:53:36+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.60.1) 为 Release `470880156`，发布于 `2026-12-06T03:52:52Z`（北京时间 `2026-12-06T11:52:52+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `33811ddf5be8312fac22425da264ae7b356a1543` 解引用为发布时远端 `main` 的提交 `b2feba8bb31e3cd588bb5bdcb93f292d263d57dd`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.60.1`，退出码 0，输出 `v0.60.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 GitHub REST API 核对四个附件的大小与 digest，与本地发布物逐项一致。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.60.1-source.zip` | 12,735,829 | `ee5507a4151a732c61917ae722e5227c633b2cbeb11c8770d9a06afde6f7b573` |
| `MCP_CREO_MechDog-0.60.1-source.zip.sha256` | 101 | `1e2d9175c3d57ca868a3291e98a98c8e572b8e2d9df51f7b034fd843e93335f8` |
| `MCP_CREO_MechDog-0.60.1-seed-library.zip` | 672,494 | `973c85f851738154f08006d4bb04d31dbca0f6a62c05386c8f16bb2fe057131a` |
| `MCP_CREO_MechDog-0.60.1-seed-library.zip.sha256` | 107 | `51f7feef7dc036f489a210fabfdaeb3b04bcc8966088258035afa1123689a753` |

工作树 `b2feba8b` 上 `tools/test_unit.py`（run_id `bd90059e988d45b7a9ab22da73329a48`）共登记 5138 项，其中 6 项跳过，失败与错误均为 0。已复核 [BUG-244](../work-items/BUG-244.md) 与 [BUG-245](../work-items/BUG-245.md) 的交付内容与本版实际能力相符。独立解压源码包的全量单测、Creo 9/Creo 12.4 实机与 WorkBuddy 黑盒仍按工作卡跟踪。

## v0.60.0（2026-12-06，打包时点）

交付含弧坐标轮廓的刚体求解与显式重定圆心、共点弧输入诊断、插值样条标注提示与有界自动标注、可恢复的托管模型归档，以及位姿分页与 `creo_get_job(detail="poll")` 轻量轮询。[版本说明](../release-notes/RELEASE_NOTES_0.60.0.md) · [发布记录](../validation/RELEASE-0.60.0.md)

- `MCP_CREO_MechDog-0.60.0-source.zip`
- `MCP_CREO_MechDog-0.60.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.60.0-seed-library.zip`
- `MCP_CREO_MechDog-0.60.0-seed-library.zip.sha256`

种子包 SHA256 为 `43437572cc026b0daac36f8f65c6e0740e3835404d82a8ed86a0590cee8b6eed`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.60.0)

### v0.60.0 发布后核对

GitHub REST API 和 `git ls-remote origin` 核对时间为 `2026-12-06T00:10:28Z`（北京时间 `2026-12-06T08:10:28+08:00`）。[正式 Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.60.0) 为 Release `470759591`，发布于 `2026-12-06T00:10:07Z`（北京时间 `2026-12-06T08:10:07+08:00`）。API 确认为公开正式版，非草稿、非 Pre-release。远端附注标签 `50d8ccbed4df80136b432c7f3a3415f46c1d3970` 解引用为发布时远端 `main` 的提交 `3d9d8e1ba8f447942d4b95ad467b4700aff45fb9`，与本地标签及源码包来源一致。

在 Windows 的 UTF-8 模式下运行 `tools/check_release_assets.py --tag v0.60.0`，退出码 0，输出 `four assets downloaded and verified; both sidecars match; release body self-proof verified`。另用 API 与 `gh release download` 核对四个附件，逐件重算 SHA256 并比对 API 的大小、digest 与本地发布物。

| 附件 | 字节数 | 下载实算及 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.60.0-source.zip` | 12,707,851 | `32172a9f9f6c362cfcc7ef40ecf1aa3cd903142431b88441716dfdded495fa97` |
| `MCP_CREO_MechDog-0.60.0-source.zip.sha256` | 101 | `4317de9c53a6ca25685470da12755bd143972a98d2dc334f92c90887f3f7d6b1` |
| `MCP_CREO_MechDog-0.60.0-seed-library.zip` | 672,493 | `43437572cc026b0daac36f8f65c6e0740e3835404d82a8ed86a0590cee8b6eed` |
| `MCP_CREO_MechDog-0.60.0-seed-library.zip.sha256` | 107 | `b20402523f5b1b55a676eb5bedb85a284d5d3c581800c260707d6caa68745bd5` |

使用实际发布源码包在仓库外新建独立 Python 3.12.10 环境，安装 `requirements-dev.txt` 并核实导入来自解压目录。运行 `tools/test_unit.py` 共登记 5121 项，其中 17 项跳过，失败与错误均为 0；分发源码指纹 `96598b4c97cf49651ccf8ae8f44213d3123644bfd913da9ce20d53adadfb2151`（无 Git 元数据）。工作树的 5129 项回归含 6 项跳过。

已复核 [BUG-242](../work-items/BUG-242.md)、[FEAT-122](../work-items/FEAT-122.md)、[FEAT-023](../work-items/FEAT-023.md) 与 [BUG-236](../work-items/BUG-236.md) 的交付内容与本版实际能力相符。Creo 9、Creo 12.4 实机与 WorkBuddy 黑盒仍按工作卡跟踪。

## 历史版本归档说明

`v0.59.0` 及更早版本的发布后核对记录已从工作区主干移出，完整历史保留在 Git 标签 `archive/pre-docs-cleanup-v0.60.1` 及对应版本的 GitHub Release。
