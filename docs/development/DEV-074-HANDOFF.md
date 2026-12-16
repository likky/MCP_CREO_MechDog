# DEV-074：0.17.4 反馈离线结果与接手清单

日期：2026-11-07 起的离线交接摘要。工作卡：[DEV-074](../work-items/DEV-074.md)。原始逐章对照、原始实测日志和完整接手表已归档在 Git 历史（v0.82.1 清理前，见标签 `archive/pre-docs-cleanup-v0.82.1`）；本文保留结论与仍开放的范围。

## 完成状态（2026-11-08 摘要）

| 编号 | 状态 | 证据/说明 |
| --- | --- | --- |
| H01 / FEAT-058 | **完成**：非零 origin 大跨度 resize 修复，Creo 12.4.0.0 实机 14/14 | 原证据见历史记录 |
| H02 / FEAT-009 | **完成**：两截面直纹曲面放样 `surface_loft` / `creo_surface_loft`，实机 quilt 800 mm²、trim 两侧 400、thicken 2 mm=1600 mm³ | 详见 [FEAT-009](../work-items/FEAT-009.md) |
| H03 / FEAT-039 | **实机交付（2026-11-08）**：`quilt_merge` 两片共边 400→800 mm²、保存重载 true、2 mm thicken 成功；不相邻负例 -1 回滚 | 详见 [FEAT-039](../work-items/FEAT-039.md) |
| H04 / FEAT-039 | **完成**：曲面组级 `open_edges`/`gap_max_mm`/`overlap` 四态测量，实机四例 42 项检查通过 | 详见 [FEAT-039](../work-items/FEAT-039.md) |
| H05 / FEAT-014 | **反证完成，门禁保持**：钣金实体增料/成形类路线不可用 | 详见 [FEAT-014](../work-items/FEAT-014.md) |
| H06 / FEAT-039 | 保留侧质心/bbox/方向已实机交付；trim 特征标签下游引用 `-4` 仍开放 | 见 [FEAT-039](../work-items/FEAT-039.md) |
| H07 / FEAT-039 | **反证完成，门禁保持（2026-11-08 实机）**：独立 quilt 偏置无路线；`surface_offset` 只产生偏置壁；复制+法向平移只是平移副本 | 详见 [FEAT-039](../work-items/FEAT-039.md) |
| H08 / FEAT-055 | **实机验收完成（2026-11-08）**：`surface_round` 与数值曲率/G1 `surface_curvature` 已公开并实机验收 | 详见 [FEAT-055](../work-items/FEAT-055.md) |
| H09 / FEAT-039 | 替代路线（曲面旋转生成球面）已交付；独立 `surface_boundary_fill` 实机反证、门禁保持 | 详见 [FEAT-039](../work-items/FEAT-039.md) |
| H10 / FEAT-039 | **完成**：三片独立 quilt 组级测量与逐片加厚；五爪整瓶整链实机 63 项通过 | 详见 [FEAT-039](../work-items/FEAT-039.md) |
| H11 / DEV-072, DEV-074 | 发布附件与标签本机只读核对完成 | 历史核对记录 |
| H12 / BUG-115, BUG-109 | 公开 MCP 实机 38/38 回执复验完成 | 详见对应工作卡 |
| H13 / DEV-066 | 剩余 17 处 Git 读取迁入 `source_provenance.local_provenance`，缺 Git 显式降级 | 详见 [DEV-066](../work-items/DEV-066.md) |

## 仍开放范围（按工作卡跟踪）

- **FEAT-058**：非零 origin 等子项已交付；坐标换参/扩展 frame、Creo 9/10 等未排期，见 [FEAT-058](../work-items/FEAT-058.md)。
- **FEAT-039**：H06 trim 特征标签下游 `-4`、H07 独立 quilt 偏置、任意非平面 fill 等仍开放，见 [FEAT-039](../work-items/FEAT-039.md)。
- **FEAT-055**：曲面圆角 `PRO_ROUND_REF_EDGE`/变半径/过渡、圆角后 thicken/solidify、Creo 9/10 等未覆盖，见 [FEAT-055](../work-items/FEAT-055.md)。
- **FEAT-014**：钣金增料/成形类路线保持门禁，见 [FEAT-014](../work-items/FEAT-014.md)。
- **BUG-109 / DEV-072 / DEV-074**：其余历史反馈现场与会话、Creo 9/10、非 mm、WorkBuddy 黑盒仍需后续验证；详见各自工作卡。

## 接手约束

本机只使用 `MCP_CREO_MechDog_dev`，不擅自连接、结束 Creo、清 unknown 或故障注入；历史时点“当前服务版本保持 0.18.0、不合 main、不发 Release”的约束已随 0.18.3/0.19.0 发布结束。后续发布证据见 [RELEASE-POSTCHECK-2026-11-07.md](RELEASE-POSTCHECK-2026-11-07.md)。
