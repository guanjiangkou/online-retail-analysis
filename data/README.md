# 数据说明

`data/` 不入库（见根目录 `.gitignore`）。复现之前先按本文件把原始文件放回 `data/raw/`。

## 下载

| 项 | 值 |
|---|---|
| 数据集 | UCI Machine Learning Repository — **Online Retail II**（id 502） |
| 地址 | https://archive.ics.uci.edu/dataset/502/online+retail+ii |
| 许可 | CC BY 4.0 ｜ DOI: 10.24432/C5CG6D |
| 规模 | 1,067,371 行 ｜ 2009-12-01 ~ 2011-12-09 ｜ 英国在线礼品零售 |
| 原始压缩包 | `online_retail_II.zip`，45,622,418 字节，sha256 `572E36277C2390FBFDE10664750731E0A86F55E33470D91919085F0408E67BFB` |
| 解压后 | `online_retail_II.xlsx`，45,622,278 字节，sha256 `BCBE73B35F5B7BABF197FB0CB983A11F5D9FF929078D4AA53D171B1F2DF2E980` |

## 目录

| 目录 | 内容 | 入库 |
|---|---|:---:|
| `raw/` | 原始 xlsx、两个 sheet 的 csv、合并后的 `retail_all.csv`（1,067,371 行 × 9 列，110 MB） | 否 |
| `staging/` | 清洗中间表 | 否 |
| `clean/` | 最终四张表 `orders` / `customers` / `products` / `returns`（parquet + csv） | 否 |

## 从 xlsx 到 retail_all.csv

`01_audit.ipynb` 读的是 `data/raw/retail_all.csv`，不是 xlsx。合并由脚本完成：

```bash
python scripts/build_retail_all.py
```

它把两个 sheet（Year 2009-2010 / Year 2010-2011）纵向拼接，补一列 `Source` 标明来源 sheet，
`CustomerID` 转可空整数，`InvoiceDate` 统一为 `YYYY-MM-DD HH:MM:SS`。

产物 1,067,371 行 × 9 列，sha256 `453A6B02A3DC1B31103D239DB3F6264BEADEC265DE6BA065F9B44668BFF299FF`。
