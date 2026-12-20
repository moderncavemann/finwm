# finwm

Finance World Model 的私有市场数据仓库。原始下载文件放在 `data/raw`，可直接用于回放的派生输入放在 `data/processed`。目录结构以复原后的路径为准。

[数据附件与当前进度](https://github.com/moderncavemann/finwm/releases/tag/market-v1) · [逐文件清单](manifest.json) · [来源与使用说明](SOURCES.md)

Git 保存清单和工具，附件独立存放在 GitHub Releases。下载仓库 ZIP 只会得到索引和脚本。下表是计划收录的文件，实际可用数量由远端附件校验决定。

## 检查与取回

使用 Python 3.9 或更新版本和已登录本仓库的 GitHub CLI。先运行 `status.py` 查看各数据组。`ready` 表示本组所需附件已全部上传且 GitHub 返回的大小和 SHA-256 均与清单一致。上传期间检查脚本会以状态码 1 退出，其他已完成组仍可取回。

```sh
gh repo clone moderncavemann/finwm
cd finwm
python3 status.py
python3 restore.py --list
python3 restore.py --group raw.crypto_ethbtc --dest ./restore
python3 restore.py --verify-only --group raw.crypto_ethbtc --dest ./restore
```

`--group` 可重复指定。全量下载用 `python3 restore.py --all --dest ./restore`，建议至少预留 430 GB 空间。下载中断后可重复执行，已通过校验的文件与附件会复用。工具拒绝覆盖同名冲突文件。

小文件按组打包成 tar，较大文件单独存放或按字节顺序分卷。还原时逐附件和逐文件计算 SHA-256，保留原始文件字节与相对路径。`manifest.json` 中每个文件的 `assets` 列出所需附件及其顺序。下载凭证、样本、归档副本和处理结果均计入文件数，不能当作独立交易日相加。

## 数据范围

- 原始数据与来源记录共 539 个文件，346.217 GB。
- 派生回放输入共 136 个文件，1.595 GB。
- 合计 675 个文件，347,812,085,800 字节，分为 268 个附件。
- Hyperliquid L4 的 BTC 拒单归档已补齐并通过发布方 MD5 核对。归档中早期的下载凭证记录的是补齐前的快照。
- alphat01–04 仅有公开元数据，实际 A 股逐笔文件来自 phields。Nasdaq BX 的七个开盘前缀文件按原实验保留，仅覆盖归档的开头，不能作完整 gzip 解压。
- 忽略下载缓存、重复字节片段、日志、锁、运行脚本及本地可执行文件。

| 数据组 | 文件数 | GB | 附件数 |
|---|---:|---:|---:|
| `raw.a_share_tick_by_tick` | 41 | 4.4892 | 8 |
| `raw.crypto_ethbtc` | 14 | 0.0183 | 1 |
| `raw.cryptohftdata` | 291 | 0.0932 | 1 |
| `raw.equity_nasdaq_bx_full` | 20 | 8.3217 | 11 |
| `raw.equity_nasdaq_bx_open15` | 7 | 0.3901 | 1 |
| `raw.equity_nasdaq_main_202512` | 16 | 87.5942 | 62 |
| `raw.fi2010` | 3 | 1.8644 | 2 |
| `raw.hyperliquid_l4` | 23 | 195.4600 | 137 |
| `raw.lobster_samples` | 42 | 0.1210 | 1 |
| `raw.tardis` | 12 | 0.1267 | 1 |
| `raw.truefx` | 64 | 0.6461 | 1 |
| `raw.xnas_fresh` | 6 | 47.0919 | 33 |
| `processed.crypto_ethbtc` | 15 | 0.0033 | 1 |
| `processed.equity_nasdaq_bx` | 11 | 0.0009 | 1 |
| `processed.equity_nasdaq_bx_additions_20261202` | 7 | 0.0065 | 1 |
| `processed.equity_nasdaq_bx_full` | 8 | 0.0115 | 1 |
| `processed.equity_nasdaq_bx_open15` | 8 | 0.0002 | 1 |
| `processed.equity_nasdaq_main_202512` | 16 | 0.2818 | 1 |
| `processed.equity_nasdaq_main_202512_msft` | 16 | 0.1576 | 1 |
| `processed.sol_fresh` | 31 | 0.3069 | 1 |
| `processed.xnas_fresh` | 24 | 0.8266 | 1 |
