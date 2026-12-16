# MCP_CREO_MechDog 0.84.1 发布说明

上一版本：0.84.0（`v0.84.0`，提交 `3514c148`）。

- **适用场景**：在无本机 `config.json` 的环境（GitHub Actions 等 CI runner）运行全量单元测试的团队；本版让单测全环境自洽。
- **正式功能**：无（PATCH，仅缺陷修复）。
- **缺陷修复**：[BUG-301](../work-items/BUG-301.md) `tests/unit/test_worker_daemon.py` 两个 `run_generic_via_daemon` 用例直连本机 `config.json`（经 `bridge.native_environment`），在 CI 上抛 `Missing config.json` 使全量单测报错——此前被 dev_check 风格回归短路掩盖，单测从未在 CI 执行到；现补 `bridge.native_environment` 桩，单测不再读取任何本机配置。
- **内部整理**：无。
- **验证证据**：`tests.unit.test_worker_daemon` 5 项通过，且经「`config()` 必不被调用」守卫探针证实自洽（`HERMETIC_OK`）；全量单元测试 0 失败（报告绑定 `tools/package.py`，见发布记录）；GitHub Actions Development checks 全绿（见发布后核对）。详见[发布记录](../validation/RELEASE-0.84.1.md)。
- **兼容性与升级说明**：仅测试文件变更，生产代码、工具面与模型语义与 0.84.0 完全一致，直接升级。
- **未测范围**：无新增（沿用 0.84.0 的未测范围清单）。
