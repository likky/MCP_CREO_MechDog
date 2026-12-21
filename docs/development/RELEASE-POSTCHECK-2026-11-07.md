# 发布后附件核对记录（2026-11-07）

本文件补记 DEV-075 指出的缺口：`RELEASING.md` 第 7 步要求「发布后用 `gh release view` 或 `tools/check_release_assets.py --tag <tag>` 核对远端恰有四个附件、两个 sidecar 与对应远端 ZIP 摘要一致，核对结果写入发布记录」，但此前只在各版 `RELEASE-*.md` 里记结论，没有可复核的发布后留存。原有小节记录**发布之后**对远端实际对象的重新下载与重算结果；2026-11-08新增小节另标历史索引、外部元数据和未核验事实；发布前的本地打包、CI 与验收结论仍以各版版本说明和发布记录为准。

### v0.96.1 发布后核对

2026-12-21（发布时间 `2026-12-21T02:18:10Z` / 北京时间 `2026-12-21T10:18:10+08:00`；核对时间 `2026-12-21T02:19:15Z` / `2026-12-21T10:19:15+08:00`）核对 GitHub Release（Release `490614096`，非草稿、非 Pre-release；附注标签 `v0.96.1` 解引用为目标提交 `0ad6a3513bee936e7c2eacb81ac5090b7067c696`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.96.1` 从远端逐个下载复核并退出码 0，输出 `v0.96.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.96.1-source.zip` | 5,989,195 | `342fb16baa4206c5f26bb1aebd9ba4cd9f2ff6eca05db751e94efe62f4d1b109` |
| `MCP_CREO_MechDog-0.96.1-source.zip.sha256` | 101 | `072fe76ed068cabd51637c1a60103739a030cde420535713e5806454149ef79e` |
| `MCP_CREO_MechDog-0.96.1-seed-library.zip` | 672,494 | `57f70cef4b69b7eaead4da46260a9a207bf3426ea22c9905d460bbc3ca049507` |
| `MCP_CREO_MechDog-0.96.1-seed-library.zip.sha256` | 107 | `86f959255db8b192ec1d77a26ff800bb61f8aee3ccf95d25896d16da6b6bfce8` |

发布提交 `0ad6a3513bee936e7c2eacb81ac5090b7067c696` 上运行 `tools/test_unit.py`（run_id `a4ec338534c64d8f82388dd53306da8b`）共登记 5827 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.96.1` 与 `--post-release` 均通过。

### v0.96.0 发布后核对

2026-12-20（发布时间 `2026-12-20T15:20:43Z` / 北京时间 `2026-12-20T23:20:43+08:00`；核对时间 `2026-12-20T15:21:37Z` / `2026-12-20T23:21:37+08:00`）核对 GitHub Release（Release `490139029`，非草稿、非 Pre-release；附注标签 `v0.96.0` 解引用为目标提交 `e2af9dfb05e3f8ff75bcbb700540d296243272e3`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.96.0` 从远端逐个下载复核并退出码 0，输出 `v0.96.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.96.0-source.zip` | 5,975,635 | `d326e0f80e65f54294079b0e87bdeaa55e1849c518ff21daae4ccf9ccabb76b5` |
| `MCP_CREO_MechDog-0.96.0-source.zip.sha256` | 101 | `3b153b47bde18be8896a453ab16629c60fb5db10e0d8ac7affa7ea2e79c98e84` |
| `MCP_CREO_MechDog-0.96.0-seed-library.zip` | 672,494 | `7468f212ed98b87c3b98bd3fb86c94048bf1bcb49a43bddb240517f84f319b89` |
| `MCP_CREO_MechDog-0.96.0-seed-library.zip.sha256` | 107 | `ee378374ea2a47702ad7c43cad88c37fde39efe1b30448c81404133adacb73b9` |

发布提交 `e2af9dfb05e3f8ff75bcbb700540d296243272e3` 上运行 `tools/test_unit.py`（run_id `f9db5468583f4991b50d159efb86c9ba`）共登记 5821 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.96.0` 与 `--post-release` 均通过。

### v0.95.0 发布后核对

2026-12-20（发布时间 `2026-12-20T13:14:15Z` / 北京时间 `2026-12-20T21:14:15+08:00`）核对 GitHub Release（Release `490037817`，非草稿、非 Pre-release；附注标签 `v0.95.0` 解引用为目标提交 `b5860b919107a5f5e661369d068d4e31ff252737`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.95.0` 从远端逐个下载复核并退出码 0，输出 `v0.95.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.95.0-source.zip` | 5,959,958 | `c5559f81c67c5be1e9ab7c501f28924e50a0ce608621930879f667289f8f4931` |
| `MCP_CREO_MechDog-0.95.0-source.zip.sha256` | 101 | `3b92fc51e01694251c83a43dd1e7cbe30eab9c2157d6d745f990960bb5495ad3` |
| `MCP_CREO_MechDog-0.95.0-seed-library.zip` | 672,494 | `f97884cedfa2b1da35f2d5c2aa029cf1f7c9a2b3e442bab8b05b77d77511f481` |
| `MCP_CREO_MechDog-0.95.0-seed-library.zip.sha256` | 107 | `cb854fd933c018880f2781e89775172d7e254abd3302b10141ed290b393f60f5` |

发布提交 `b5860b919107a5f5e661369d068d4e31ff252737` 上运行 `tools/test_unit.py`（run_id `93ba1e187c2446a99aa8ff559210c719`）共登记 5813 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.95.0` 与 `--post-release` 均通过。

### v0.94.0 发布后核对

2026-12-20（发布时间 `2026-12-20T05:21:19Z` / 北京时间 `2026-12-20T13:21:19+08:00`）核对 GitHub Release（Release `489731786`，非草稿、非 Pre-release；附注标签 `v0.94.0` 解引用为目标提交 `ec6d8c8c457767f77c4651c32063bcf5a4f5bdcd`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.94.0` 从远端逐个下载复核并退出码 0，输出 `v0.94.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.94.0-source.zip` | 5,934,022 | `a3c5728ea8a7e9c90dcd8584dd62c7952b94dcc5864151d9941eb70188425f82` |
| `MCP_CREO_MechDog-0.94.0-source.zip.sha256` | 101 | `7881b8fde02c62ae60b1de68d511954e267ea1de7e40de61fbaa9c7553c95f88` |
| `MCP_CREO_MechDog-0.94.0-seed-library.zip` | 672,494 | `8b4f63863aff6caabfad1c8c5219d04c6828a0c41594ba293503b7a33e2f302f` |
| `MCP_CREO_MechDog-0.94.0-seed-library.zip.sha256` | 107 | `df3e77490fb2c11f7d164b5c1fb806000a8f2e607f23e158042ea7364307ff03` |

发布提交 `ec6d8c8c457767f77c4651c32063bcf5a4f5bdcd` 上运行 `tools/test_unit.py`（run_id `7ff03a2010a24647aa540079a59ee1e6`）共登记 5804 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.94.0` 与 `--post-release` 均通过。

### v0.93.0 发布后核对

2026-12-20（发布时间 `2026-12-20T01:19:23Z` / 北京时间 `2026-12-20T09:19:23+08:00`）核对 GitHub Release（Release `489604400`，非草稿、非 Pre-release；附注标签 `v0.93.0` 解引用为目标提交 `8bd65d3926646b79cd361e687214c71851f173fa`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.93.0` 从远端逐个下载复核并退出码 0，输出 `v0.93.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.93.0-source.zip` | 5,910,727 | `642f19e42dc8ce209b4197bf29331b7ae41ff0a4ee72f616c47815ab3d4d222e` |
| `MCP_CREO_MechDog-0.93.0-source.zip.sha256` | 101 | `742c06ccde86e83edd7af2022b88c73caeda0cdea2105c0f451317b8e2db2a3b` |
| `MCP_CREO_MechDog-0.93.0-seed-library.zip` | 672,494 | `bcebc8fc5c894bca090a79287a6420b77db4ca3e9b9a60da60cac67d2e3dfe23` |
| `MCP_CREO_MechDog-0.93.0-seed-library.zip.sha256` | 107 | `b05d6ce18696368f31fbfe92cbe2aaf6278777869cca9adbc6ff9d213fd9d5f8` |

发布提交 `8bd65d3926646b79cd361e687214c71851f173fa` 上运行 `tools/test_unit.py`（run_id `56befb8372454416909614721a939b14`）共登记 5798 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.93.0` 与 `--post-release` 均通过。

### v0.92.0 发布后核对

2026-12-19（发布时间 `2026-12-19T13:20:50Z` / 北京时间 `2026-12-19T21:20:50+08:00`）核对 GitHub Release（Release `489105296`，非草稿、非 Pre-release；附注标签 `v0.92.0` 解引用为目标提交 `4d7555ea18684b40e6d645c4c5778603964742cf`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.92.0` 从远端逐个下载复核并退出码 0，输出 `v0.92.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.92.0-source.zip` | 5,897,646 | `ea1540a37dfcbe20638c19295f2521b84cb643e88dfac5bd53c7c193217e2b7a` |
| `MCP_CREO_MechDog-0.92.0-source.zip.sha256` | 101 | `d4a7c9f05eabe542be27db0a9a7842e20f7845088944345d6d837c37e11e862b` |
| `MCP_CREO_MechDog-0.92.0-seed-library.zip` | 672,494 | `fa2ec909a9a9c4548bc26f91c942731f1de242e9c29f0b380c8e47eb5e45927b` |
| `MCP_CREO_MechDog-0.92.0-seed-library.zip.sha256` | 107 | `e05371db6b91ee2ecb34c15fef99306830ba72880314c7900c91d5d7413ae3aa` |

发布提交 `4d7555ea18684b40e6d645c4c5778603964742cf` 上运行 `tools/test_unit.py`（run_id `cfe6c1698ff441518f5bcc1cee509355`）共登记 5789 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.92.0` 与 `--post-release` 均通过。

### v0.91.0 发布后核对

2026-12-19（发布时间 `2026-12-19T12:19:19Z` / 北京时间 `2026-12-19T20:19:19+08:00`）核对 GitHub Release（Release `489062430`，非草稿、非 Pre-release；附注标签 `v0.91.0` 解引用为目标提交 `48a74665ccd2074d6683d561c4772da9f90d98bb`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.91.0` 从远端逐个下载复核并退出码 0，输出 `v0.91.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.91.0-source.zip` | 5,878,586 | `2b9f5b564ba2ff05503c0f20519b36be73f7d060824db15b69d56af5da1d1589` |
| `MCP_CREO_MechDog-0.91.0-source.zip.sha256` | 101 | `7bfa9bd788bca561df9574ac48b87b039996fed26f7393243ee38ff945f577f8` |
| `MCP_CREO_MechDog-0.91.0-seed-library.zip` | 672,494 | `0a5905fc138beac187136e2b8694a2e96ff919bb3819ce22b7d3fa1f94b8365f` |
| `MCP_CREO_MechDog-0.91.0-seed-library.zip.sha256` | 107 | `b3116c8ec9c375d85b56117db58769ccfda51074b67cb5d6328052edbc19d7cd` |

发布提交 `48a74665ccd2074d6683d561c4772da9f90d98bb` 上运行 `tools/test_unit.py`（run_id `f8a11b17d1aa40ca8fda1bbf962dc6f8`）共登记 5780 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.91.0` 与 `--post-release` 均通过。

### v0.90.0 发布后核对

2026-12-19（发布时间 `2026-12-19T01:21:56Z` / 北京时间 `2026-12-19T09:21:56+08:00`）核对 GitHub Release（Release `488668993`，非草稿、非 Pre-release；附注标签 `v0.90.0` 解引用为目标提交 `4a1cf1384f917e6ca797fe598981ebb104dbed97`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.90.0` 从远端逐个下载复核并退出码 0，输出 `v0.90.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.90.0-source.zip` | 5,846,167 | `5a6acef9b053e5fb652d00543464a655fc3a21498793a4514b445d697df5bb13` |
| `MCP_CREO_MechDog-0.90.0-source.zip.sha256` | 101 | `547972383ceeb9a85411444978557541123ca11921fc03d873d44dc339bde2d2` |
| `MCP_CREO_MechDog-0.90.0-seed-library.zip` | 672,493 | `237420947420ce36185d6a5cb7c7e21ce8c233dc802c21e02e5ccf7f86034729` |
| `MCP_CREO_MechDog-0.90.0-seed-library.zip.sha256` | 107 | `ca53e386cb6c7cbc852403ed4a788be04d40e198c57d9acc2a4a16779f264b79` |

发布提交 `4a1cf1384f917e6ca797fe598981ebb104dbed97` 上运行 `tools/test_unit.py`（run_id `eb4faf64b05b4585af89f7df5a461114`）共登记 5764 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.90.0` 与 `--post-release` 均通过。

### v0.89.1 发布后核对

2026-12-18（发布时间 `2026-12-18T05:06:47Z` / 北京时间 `2026-12-18T13:06:47+08:00`）核对 GitHub Release（Release `487418824`，非草稿、非 Pre-release；附注标签 `v0.89.1` 解引用为目标提交 `b947a8f5c92effc389e85fa05f5fcada4a3805ac`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.89.1` 从远端逐个下载复核并退出码 0，输出 `v0.89.1: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.89.1-source.zip` | 5,805,877 | `f053bc8106c488b905537ee7ad944f5f194db423564ad08d665fea3263c10d9a` |
| `MCP_CREO_MechDog-0.89.1-source.zip.sha256` | 101 | `b6ee76c8b7a7bf46edd5eda0ee3d3813268c6b3e7a63aaa5635a0d8efa362498` |
| `MCP_CREO_MechDog-0.89.1-seed-library.zip` | 672,494 | `858df3cab0532ec6f9045916297f06b577c3c234a77d023640775d598267beae` |
| `MCP_CREO_MechDog-0.89.1-seed-library.zip.sha256` | 107 | `1f7349be109e4972f592616249d6efdedb693d30375030b1c7c642fa6683f10f` |

发布提交 `b947a8f5c92effc389e85fa05f5fcada4a3805ac` 上运行 `tools/test_unit.py`（run_id `953294748c434baba510cd1a21677234`）共登记 5750 项，其中 14 项跳过，失败与错误均为 0；`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟在 `tools/package.py` 内实跑通过（4 个 golden 快照套件 + `tests.unit.test_feat113_query_index`）。`tools/check_release_records.py --version 0.89.1` 与 `--post-release` 均通过。

### v0.89.0 发布后核对

2026-12-17（发布时间 `2026-12-17T13:57:51Z` / 北京时间 `2026-12-17T21:57:51+08:00`）核对 GitHub Release（Release `486457667`，非草稿、非 Pre-release；附注标签 `v0.89.0` 解引用为目标提交 `1de202e448ab4955d96f2879169b8880601635ed`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.89.0` 从远端逐个下载复核并退出码 0，输出 `v0.89.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.89.0-source.zip` | 5,798,166 | `9db04121f196faedc7c196d8a836b9d326e38d97aabdf3ab209797131f1fa44f` |
| `MCP_CREO_MechDog-0.89.0-source.zip.sha256` | 101 | `30faf05bd76d6e51988151c86a9d899b26ee98239c916c8c0b71e3e22676b27e` |
| `MCP_CREO_MechDog-0.89.0-seed-library.zip` | 672,494 | `a32b6ca35e09449e895cc85586750480b05c1923fdeb903cfae7b9654b2fce66` |
| `MCP_CREO_MechDog-0.89.0-seed-library.zip.sha256` | 107 | `9ae39f9b3c929269d080328e460d76a6e629f885977deef30481d03e83e313a1` |

发布提交 `1de202e448ab4955d96f2879169b8880601635ed` 上运行 `tools/test_unit.py`（run_id `46cb6d16587b479184aa96c62214540b`）共登记 5748 项，其中 14 项跳过，失败与错误均为 0；DEV-130 解压冒烟在 `tools/package.py` 内实跑（4 个 golden 快照套件从源码 ZIP 解压后通过）。`tools/check_release_records.py --version 0.89.0` 与 `--post-release` 均通过。

### v0.88.0 发布后核对

2026-12-17（发布时间 `2026-12-17T09:35:24Z` / 北京时间 `2026-12-17T17:35:24+08:00`）核对 GitHub Release（Release `486124534`，非草稿、非 Pre-release；附注标签 `v0.88.0` 解引用为目标提交 `fcea8083281b861af1efcbee31c79b494e3a0841`）：四附件与 Release 正文均已通过 `tools/check_release_assets.py --tag v0.88.0` 从远端逐个下载复核并退出码 0，输出 `v0.88.0: four assets downloaded and verified; both sidecars match; release body self-proof verified`。

| 附件 | 字节数 | 远端 API SHA256 |
| --- | ---: | --- |
| `MCP_CREO_MechDog-0.88.0-source.zip` | 5,719,236 | `8ca4309e592b7e120b148f9d33e1e4a7dc6e05767bb6d0a10f3890795ee71f40` |
| `MCP_CREO_MechDog-0.88.0-source.zip.sha256` | 101 | `e5392a0b7ec050298dd915c1686d63713c23028b3b101949ea74e7c3f4802374` |
| `MCP_CREO_MechDog-0.88.0-seed-library.zip` | 672,494 | `70a1d16872b19d0eb6f82eb2794f508253415c2a74425a1cbbc479ea7543f658` |
| `MCP_CREO_MechDog-0.88.0-seed-library.zip.sha256` | 107 | `0063cc5910853152134a4cd55b0b7591cbe950acfeb6d4b219ff13195a6d0107` |

发布提交 `fcea8083281b861af1efcbee31c79b494e3a0841` 上运行 `tools/test_unit.py`（run_id `2e4aaaebfdfb46f498f42560711a43ba`）共登记 5702 项，其中 14 项跳过，失败与错误均为 0；DEV-130 解压冒烟在 `tools/package.py` 内实跑（4 个 golden 快照套件从源码 ZIP 解压后通过）。`tools/check_release_records.py --version 0.88.0` 与 `--post-release` 均通过。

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

## v0.96.1（2026-12-21，打包时点）

交付 3 个条目（`BUG-330`、`FEAT-208`、`FEAT-209`；公开工具 130 / 默认 compact 20，内置种子 12 枚，无 C++ 原生变更）：基于火星车结构原型（TXT v1.5，17 零件 + 4 装配）在 `0.96.0` 上的端到端 TXT-only 实机建模反馈，修复 `helical_sweep(frame_mode="constant_normal_follow_axis")` 实体/切除多段内部接缝共面再生失败并在回执直出 `profile_frame_base_*`/`profile_frame_source`/`segment_overlap_mm`，补齐 `creo_capabilities` 高频嵌套字段最小合法示例，并同步更新 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.96.1.md) · [发布记录](../validation/RELEASE-0.96.1.md)

- `MCP_CREO_MechDog-0.96.1-source.zip`
- `MCP_CREO_MechDog-0.96.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.96.1-seed-library.zip`
- `MCP_CREO_MechDog-0.96.1-seed-library.zip.sha256`

种子包 SHA256 为 `57f70cef4b69b7eaead4da46260a9a207bf3426ea22c9905d460bbc3ca049507`（种子库内容未变更，仅种子清单版本随 0.96.1 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.96.1)

## v0.96.0（2026-12-20，打包时点）

交付 5 个条目（`BUG-328`、`BUG-329`、`FEAT-205`、`FEAT-206`、`FEAT-207`；公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）：基于火星车结构原型（TXT v1.5，17 零件 + 4 装配）在 `0.95.0` 上的端到端实机建模反馈，新增 `helical_sweep(frame_mode="constant_normal_follow_axis", twist_segments=...)` 随螺旋绕轴旋转扫掠、`helical_sweep.start_direction` 与局部基/起终点回执、打通同计划 `mirror` 展开 `helical_sweep` 及其 `axis_pattern` 并更新过期报错文案、首特征 `sweep` 自动清理 `without_material` 孤立空体，并同步更新 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.96.0.md) · [发布记录](../validation/RELEASE-0.96.0.md)

- `MCP_CREO_MechDog-0.96.0-source.zip`
- `MCP_CREO_MechDog-0.96.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.96.0-seed-library.zip`
- `MCP_CREO_MechDog-0.96.0-seed-library.zip.sha256`

种子包 SHA256 为 `7468f212ed98b87c3b98bd3fb86c94048bf1bcb49a43bddb240517f84f319b89`（种子库内容未变更，仅种子清单版本随 0.96.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.96.0)

## v0.95.0（2026-12-20，打包时点）

交付 8 个条目（`BUG-326`、`BUG-327`、`FEAT-199`、`FEAT-200`、`FEAT-201`、`FEAT-202`、`FEAT-203`、`FEAT-204`；公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）：基于 `0.94.0` 验收报告反馈，新增多会话 `session_groups` 分组与 `Not Responding` 告警及 `close_unresponsive_sessions=true` 受控收敛、`mirror` 同计划/跨计划完整 `expansion_map` 回执、`creo_callback_status(enable_autostart=true)` 一键配置 autostart 与 `loft` 不可用替代提示、`creo_capabilities(section="operations_index")` 全量 op 速查、`creo_execute_plan(replay_from_model_id=...)` 历史 plan 跨版本重放重建、`cross_cad_surface_summary` 跨 CAD 面型别名映射、`sweep_geometry` 圆弧/样条世界坐标采样与 Front 平面示例，以及 5 微米草图退化微段自动清理与多实体桥接。[版本说明](../release-notes/RELEASE_NOTES_0.95.0.md) · [发布记录](../validation/RELEASE-0.95.0.md)

- `MCP_CREO_MechDog-0.95.0-source.zip`
- `MCP_CREO_MechDog-0.95.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.95.0-seed-library.zip`
- `MCP_CREO_MechDog-0.95.0-seed-library.zip.sha256`

种子包 SHA256 为 `f97884cedfa2b1da35f2d5c2aa029cf1f7c9a2b3e442bab8b05b77d77511f481`（种子库内容未变更，仅种子清单版本随 0.95.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.95.0)

## v0.94.0（2026-12-20，打包时点）

交付 7 个条目（`BUG-323`、`BUG-324`、`BUG-325`、`FEAT-195`、`FEAT-196`、`FEAT-197`、`FEAT-198`；公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）：基于火星车结构原型（TXT v1.5，P17 轮胎）0.93.0 实机验收反馈，扩展 `mirror` 支持 `sweep`/`axis_pattern` 同计划与跨计划特征级镜像回放、在 `sweep_geometry` 输出 `profile_point_to_world_mapping` 与样本世界坐标、统一 `helical_sweep` 与 `sweep` schema、`feature_state(delete)` 默认自动清理 `without_material` 孤立空体、修复 `force_new_session` 双进程识别与 `-36` 指引、草图自动清理近零长度退化线段，并补充 `unusable_reason` 与 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.94.0.md) · [发布记录](../validation/RELEASE-0.94.0.md)

- `MCP_CREO_MechDog-0.94.0-source.zip`
- `MCP_CREO_MechDog-0.94.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.94.0-seed-library.zip`
- `MCP_CREO_MechDog-0.94.0-seed-library.zip.sha256`

种子包 SHA256 为 `8b4f63863aff6caabfad1c8c5219d04c6828a0c41594ba293503b7a33e2f302f`（种子库内容未变更，仅种子清单版本随 0.94.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.94.0)

## v0.93.0（2026-12-20，打包时点）

交付 4 个条目（`BUG-321`、`BUG-322`、`FEAT-193`、`FEAT-194`；公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）：修复 `round(dry_run=true)` 断开同圆弧段误报 `duplicate_circle_pairs`，新增凸圆弧等径圆角退化预警 `round_size_reaches_arc_radius`，`edge_filter` 新增 `convexity: "convex" | "concave"` 并支持 `exclude_tangent_edges`/`exclude_coplanar_edges` 独立准入，并同步更新 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.93.0.md) · [发布记录](../validation/RELEASE-0.93.0.md)

- `MCP_CREO_MechDog-0.93.0-source.zip`
- `MCP_CREO_MechDog-0.93.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.93.0-seed-library.zip`
- `MCP_CREO_MechDog-0.93.0-seed-library.zip.sha256`

种子包 SHA256 为 `bcebc8fc5c894bca090a79287a6420b77db4ca3e9b9a60da60cac67d2e3dfe23`（种子库内容未变更，仅种子清单版本随 0.93.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.93.0)

## v0.92.0（2026-12-19，打包时点）

交付 7 个条目（`BUG-317`、`BUG-318`、`BUG-319`、`BUG-320`、`FEAT-190`、`FEAT-191`、`FEAT-192`；公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）：新增 `sweep.constant_normal_direction`（`PRO_FRAME_CONST_Z_DIR`）与 `helical_sweep(frame_mode="constant_normal", trajectory=...)`，修复 `Arc` 二次校验误报与 `transform_entity_2d`/`reflect_entity_v` 圆弧角旋转缺陷，增强 `hole point_on_face` 候选平面与反向外法向诊断、会话能力验证升级与 `submittable_family_count`、`startup_status` 检查期准入提示，支持 `Rectangle(center/width/height)`、`arc_reseat` 推荐 `three_points` 中点与跨计划 `revolve` 镜像回放。[版本说明](../release-notes/RELEASE_NOTES_0.92.0.md) · [发布记录](../validation/RELEASE-0.92.0.md)

- `MCP_CREO_MechDog-0.92.0-source.zip`
- `MCP_CREO_MechDog-0.92.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.92.0-seed-library.zip`
- `MCP_CREO_MechDog-0.92.0-seed-library.zip.sha256`

种子包 SHA256 为 `fa2ec909a9a9c4548bc26f91c942731f1de242e9c29f0b380c8e47eb5e45927b`（种子库内容未变更，仅种子清单版本随 0.92.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.92.0)

## v0.91.0（2026-12-19，打包时点）

交付 7 个条目（`BUG-313`、`BUG-314`、`BUG-315`、`BUG-316`、`FEAT-187`、`FEAT-188`、`FEAT-189`；公开工具 130 / 默认 compact 20，内置种子 12 枚，重编 `creo_worker.exe`）：强化零去料诊断，修复圆角/内凹倒角预检符号、环形台阶真实径向宽度与超宽内凹倒角警告、`skip_failed` 跳过零匹配 `edge_filter` 及 `sequential` 去重对账，新增 `distance_angle` 倒角 `auto_planar_neighbor`/逐边 `angle_reference`、`edges` 统一 `type_name`/`midpoint_mm`、`creo_inspect_model` `fields` 投影与 Creo 10 预览隐藏坐标系，清理 `creo_capabilities` 类型泄露并修正 `server.py`/`JpegOptions`/`summary_job` 与 `creo-modeling` 手册。[版本说明](../release-notes/RELEASE_NOTES_0.91.0.md) · [发布记录](../validation/RELEASE-0.91.0.md)

- `MCP_CREO_MechDog-0.91.0-source.zip`
- `MCP_CREO_MechDog-0.91.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.91.0-seed-library.zip`
- `MCP_CREO_MechDog-0.91.0-seed-library.zip.sha256`

种子包 SHA256 为 `0a5905fc138beac187136e2b8694a2e96ff919bb3819ce22b7d3fa1f94b8365f`（种子库内容未变更，仅种子清单版本随 0.91.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.91.0)

## v0.90.0（2026-12-19，打包时点）

交付 5 个条目（`BUG-312`、`FEAT-183`、`FEAT-184`、`FEAT-185`、`FEAT-186`；公开工具 130 / 默认 compact 20，内置种子 12 枚）：基于 23 份跨软件三维建模说明书的系统对照，修复 `assembly_pattern` SO(3) 旋转合成并补 `full_circle`/`total_angle_deg`/`skip_instances`，新增 `transform_13` 13 元组位姿直传与 `CHIRAL_MIRROR_TRANSFORM` 手性诊断、`arc_slot` 弧形槽、`extrude.start_offset`、`axis_pattern.full_circle`、同计划 `revolve` 镜像、`creo_inspect_model` 按面型汇总 `surface_type_summary`（含 `ProSrftype` 枚举解码），以及 3 篇新配方（11→14）与 `creo-modeling` 三篇参考手册。[版本说明](../release-notes/RELEASE_NOTES_0.90.0.md) · [发布记录](../validation/RELEASE-0.90.0.md)

- `MCP_CREO_MechDog-0.90.0-source.zip`
- `MCP_CREO_MechDog-0.90.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.90.0-seed-library.zip`
- `MCP_CREO_MechDog-0.90.0-seed-library.zip.sha256`

种子包 SHA256 为 `237420947420ce36185d6a5cb7c7e21ce8c233dc802c21e02e5ccf7f86034729`（种子库内容未变更，仅种子清单版本随 0.90.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.90.0)

## v0.89.1（2026-12-18，打包时点）

交付 1 个条目（`BUG-311`；公开工具 130 / 默认 compact 20，内置种子 12 枚）：修复 `v0.89.0` `FEAT-113` 500 条目查询索引基准单测在普通 Windows 下的确定性耗时断言失败（改为零读盘/索引解析计数确定性断言与 `CREO_MCP_ENFORCE_PERF_BENCH`/`CREO_MCP_SKIP_PERF_BENCH` 开关），优化 `query_index._scan_target_files` 延迟 `Path` 构造，将 `test_feat113_query_index` 纳入 `tools/package.py` 的 `CLEAN_TREE_SMOKE_MODULES` 解压冒烟，并同步开发/建模 skill 至 `0.89.0` 基线。[版本说明](../release-notes/RELEASE_NOTES_0.89.1.md) · [发布记录](../validation/RELEASE-0.89.1.md)

- `MCP_CREO_MechDog-0.89.1-source.zip`
- `MCP_CREO_MechDog-0.89.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.89.1-seed-library.zip`
- `MCP_CREO_MechDog-0.89.1-seed-library.zip.sha256`

种子包 SHA256 为 `858df3cab0532ec6f9045916297f06b577c3c234a77d023640775d598267beae`（种子库内容未变更，仅种子清单版本随 0.89.1 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.89.1)

## v0.89.0（2026-12-17，打包时点）

交付 4 个条目（`FEAT-113`、`FEAT-137`、`FEAT-182`、`DEV-141`；公开工具 130 / 默认 compact 20，内置种子 12 枚）：新增 5 篇机械零件族配方与 `creo-modeling` 多视角视觉自检闭环、`creo_capabilities` 支持 `offset:limit` 分页、`list_jobs`/`list_models` 增量索引缓存（500 目录 4.2x–16.3x 提速）与 200 条有界飞行记录器、统一声明式 `ResultProjector` 及 `native/generic_dispatch.cpp` 84 操作静态分派注册表（重编 `creo_worker.exe` 通过 Creo 10 实机 `run_id=c5dd1e` 56/56 黑盒）。[版本说明](../release-notes/RELEASE_NOTES_0.89.0.md) · [发布记录](../validation/RELEASE-0.89.0.md)

- `MCP_CREO_MechDog-0.89.0-source.zip`
- `MCP_CREO_MechDog-0.89.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.89.0-seed-library.zip`
- `MCP_CREO_MechDog-0.89.0-seed-library.zip.sha256`

种子包 SHA256 为 `a32b6ca35e09449e895cc85586750480b05c1923fdeb903cfae7b9654b2fce66`（种子库内容未变更，仅种子清单版本随 0.89.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.89.0)

## v0.88.0（2026-12-17，打包时点）

交付 7 个条目（公开工具 130 / 默认 compact 20，内置种子 12 枚）：新增公开 MCP stdio 黑盒代理与 56 个金标场景（`run_id=5b0c68`，Creo 10 56/56 通过）、建立[功能能力地图](../CAPABILITY_MATRIX.md)与轻量化[统一台账](../BACKLOG.md)（废止 WorkBuddy/Creo 9/12.4 人工前置门槛并瘦身发布门禁），并修复 `creo_execute_ir` 二次校验必拒与已核验发布事后归档打包门禁误拒。[版本说明](../release-notes/RELEASE_NOTES_0.88.0.md) · [发布记录](../validation/RELEASE-0.88.0.md)

- `MCP_CREO_MechDog-0.88.0-source.zip`
- `MCP_CREO_MechDog-0.88.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.88.0-seed-library.zip`
- `MCP_CREO_MechDog-0.88.0-seed-library.zip.sha256`

种子包 SHA256 为 `70a1d16872b19d0eb6f82eb2794f508253415c2a74425a1cbbc479ea7543f658`（种子库内容未变更，仅种子清单版本随 0.88.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.88.0)

## v0.87.1（2026-12-17，打包时点）

交付 1 张工作卡（公开工具 130 / 默认 compact 20，内置种子 12 枚）：修复 `v0.87.0` 新增实机测试脚本 `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` 的 2 处 Ruff 导入排序与格式回归，恢复全库风格 0 回归与 CI 全绿。[版本说明](../release-notes/RELEASE_NOTES_0.87.1.md) · [发布记录](../validation/RELEASE-0.87.1.md)

- `MCP_CREO_MechDog-0.87.1-source.zip`
- `MCP_CREO_MechDog-0.87.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.87.1-seed-library.zip`
- `MCP_CREO_MechDog-0.87.1-seed-library.zip.sha256`

种子包 SHA256 为 `cbaa6b6130b4ffcac225714ee8fcb29a7e4c793805549e3979227d03d9b0bc7c`（种子库内容未变更，仅种子清单版本随 0.87.1 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.87.1)

## 历史版本归档说明

`v0.87.0` 及更早版本的发布后核对记录与 `RELEASE-*.md` 原件已随 `DEV-140` 从工作区主干移出，完整历史保留在 Git 标签 `archive/pre-feature-ledger-v0.87.1`（`v0.81.0` 及更早另存 `archive/pre-docs-cleanup-v0.82.1` 与 `archive/pre-docs-cleanup-v0.60.1`）及对应版本的 GitHub Release。
