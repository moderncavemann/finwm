# 数据来源与使用说明

此仓库供账户持有人在私有环境复现实验。各数据集保留各自的使用条件。请保持仓库私有，未经相应许可不要公开、转授或再分发。下列开放许可只对应注明的数据集。

- [Nasdaq BX ITCH](https://emi.nasdaq.com/ITCH/Nasdaq%20BX%20ITCH/) 与 [Nasdaq ITCH](https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/) 提供 BX 样本、主板归档及后续新增的 XNAS 文件。日期、来源 URL 和校验值见各文件旁的凭证。
- [LOBSTER](https://php.lobsterdata.com/info/DataSamples.php) 提供分档盘口和消息公开示例。AAPL 一档 ZIP 位于原始数据目录顶层。
- [phields 盘口](https://huggingface.co/datasets/phields/a-share-l2-market-depth) 与 [phields 成交](https://huggingface.co/datasets/phields/a-share-l2-trades) 包含 2026-07-24 的 A 股样本。数据卡与源文件对应保存。alphat01–04 仅含目录元数据。
- [Binance Public Data](https://data.binance.vision/?prefix=data/spot/daily/trades/ETHBTC/) 提供 ETHBTC 日成交压缩包。
- [TrueFX](https://www.truefx.com/truefx-historical-downloads-2/) 提供外汇报价，保留月包与按货币对拆分的 ZIP。
- [Tardis](https://docs.tardis.dev/historical-data-details/hyperliquid) 和 [CryptoHFTData](https://www.cryptohftdata.com/docs/rest-introduction) 提供 BTC 永续的成交及盘口样本。各自的数据有重合。
- FI-2010 · Adamantios Ntakaris, Martin Magris, Juho Kanniainen, Moncef Gabbouj, Alexandros Iosifidis. *Benchmark Dataset for Mid-Price Forecasting of Limit Order Book Data with Machine Learning Methods*. [Fairdata](https://etsin.fairdata.fi/dataset/73eb48d7-4dbc-4a10-a52a-da745b47a649/data) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 原始 ZIP 按原字节保存。
- Hyperliquid L4 · Jakob Albers, Mihai Cucuringu, Sam Howison, Alexander Y. Shestopaloff. *An Open Book: Level 4 Order Book Data from the Hyperliquid Exchange*. [Zenodo 18184441](https://doi.org/10.5281/zenodo.18184441) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 原件可能拆分或重新打包，复原后字节不变。项目提取的小时样本及处理后的回放输入单列。
