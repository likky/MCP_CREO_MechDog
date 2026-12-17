# MCP_CREO_MechDog 0.87.1 发布说明

上一版本：0.87.0（`v0.87.0`，提交 `bd000f23`）。

- **适用场景**：修复 `v0.87.0` 推送后 GitHub Actions `Development checks` 因新增实机测试脚本风格回归报错的问题；使全库静态检查、离线验收与全量单元测试恢复全绿。
- **正式功能**：无（PATCH，仅测试文件风格修复）。
- **缺陷修复**：[BUG-308](../work-items/BUG-308.md) 修复 `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` 的 2 处 Ruff 导入排序（`I001`）与代码格式回归（`da4a0ab3` 引入），消除 `dev_check.py` 与 CI 失败项。
- **内部整理**：无。
- **验证证据**：`ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 通过（风格 0 回归、离线验收 3/3 通过）；全量单元测试 0 失败（报告绑定 `tools/package.py`，见发布记录）；DEV-130 解压冒烟通过。详见[发布记录](../validation/RELEASE-0.87.1.md)。
- **兼容性与升级说明**：仅格式化测试脚本，生产代码、工具面、原生二进制与模型语义与 `0.87.0` 完全一致，直接升级。
- **未测范围**：WorkBuddy 黑盒；Creo 9/12.4 独立对照；非轴对齐面 D1/D2 倒角方向（沿用 `0.87.0`）。
