# FEAT-119：钣金沿草图线折弯与成形状态加料能力

**分类：部分交付，剩余待验收（P08/P09 钣金实机闭环；P10 的钣金局部折弯与成形加料已解除阻断，MCP-P10-01/02/03 均有实机通过的直接能力，P10-04/05/06 维持前批修复）。**（目标版本：0.59.0）

## 当前摘要（压缩保留）

> 原卡中“见下文/见文末/见下节”等指向历史章节的说明，对应章节已归档到 Git 历史；本卡只保留当前摘要与未测范围。

- **主台账状态**：部分交付，剩余待验收（P08/P09 实机闭环；P10-01/02/03 已直接修复）
- **目标版本**：0.59.0
- **剩余工作 / 依赖**：钣金"沿草图线折弯/折后壁"与成形状态加料能力（缺口文档 5.1/5.2）。已交付 `sheetmetal_bend`（`sketch`/`curves` 二选一、`PRO_FEAT_BEND`、折前/折后材料包络与 `growth_mm`、`bend_location=one/two/both`、强制 `PRO_FACTOR_Y`）、`sheetmetal_rip`（边界到边界常规撕裂）、`sheetmetal_split_area`（分割区域，解锁内部舌片局部折弯）、折弯端让空 `rip`/`stretch`/`rectangular`/`obround`（创建后回读校验）与 `sheetmetal_flange_profile`（2-32 段线段截面，弧段拒绝），并补登记 `sheetmetal_bend`/`sheetmetal_rip`/`sheetmetal_split_area` 到 `REGISTERED_OPERATIONS` 及修复 `sheetmetal_flange` Y 因子类型。**核心绕过路径已验证**：`sheetmetal_flange angle=0` = 同平面共面延伸壁（原生 `advanced.cpp:2652` 注释"angle 0 is a straight in-plane continuation"），schema `Field(gt=0)` → `Field(ge=0)` 放行。**P08**：Creo 10 实机闭环、保存重载 true；偏差源于求解器三角化（vol +0.024%、area +0.017%、面数 45/34 vs TXT 30/23，非建模错误）。**P09**：Creo 10 实机闭环、vol 3042 vs TXT 3043 (-0.04%)、area 3681 vs TXT 3683 (-0.06%)、flange Z=-6.3500 精确、四角 R1 验证；两 -Y 凸台因 flange+round 拓扑相交面积 7.8 vs 理想 9.2。**P10 v4**：Creo 10 实机 11/11 checks 通过、plate 44.65×41×2 → notch gap 4.65 mm（2×20mm FREE segments）→ angle=0 flanges（上臂 flip=False Y 20.5→50.5、下臂 flip=True Y -20.5→-50.5）→ R1 rounds → **trapezoid cuts（8 polyline triangles，每侧 shrink 3.728mm，root 20 → tip 12.544mm）** → **R6.35 round heads（4 circles at tip centers X=±12.325, Y=±50.5）** → center Ø25 + 2×Ø5 holes；box X=44.65 Y=100.04 Z=2，vol=5934.20 mm³，area=6924.04 mm³，saved=True（`tools/live_tests/test_feat119_p10_v4.py`、report `build/feat119_p10_v4/report.json`）。polyline sketch schema 原生支持 `closed=True` + ≥3 points，Creo 10 sketch solver 接受 8 个闭合 polyline + 4 个 circle 同 sketch 单次 cut 成功。实机约束：① flange attach edge 必须是 **plate FREE 外边界**；② flanges 必须在 rounds 之前。2026-12-05 晚直接修复：`sheetmetal_flange.auto_relief`（先建旧无释放树，仅实测相邻材料被裁时删除并用 rip/both 重建一次；P10 缺口底边包络保持 44.65×41×30，P08 体积/面积逐位不变）、`sheetmetal_bend.height`（自由边上的单条直线折弯线直接路由为 flange，`route=flange_on_free_edge`，一次调用得到 P10 耳）、`sheetmetal_attached_wall`（Fill 树 selected-body 分支，把 P10 5.5×6.35×2 凸台并入既有钣金 body：+69.85 mm³、body 数 1→1、保存重载 true）。三项专项 13/13、P10 反馈驱动 51/51、全量单测 5101 项 0 失败。剩余：P10 完整钣金件的 v5 下游切除/草图求解失败、FEAT-014 角部让空/斜接/成形、Creo 12.4 与 WorkBuddy 黑盒验收。

## 历史记录归档

本卡此前按日期追加的实机记录、作业号、原始命令输出与逐项证据已归档到 Git 历史（提交 `1c3d9f88` 之前）；可用 `git show 1c3d9f88:docs/work-items/FEAT-119.md` 查阅原文。后续进展请直接更新本卡摘要与工作卡链接。
