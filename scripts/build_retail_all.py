"""把 UCI 原始 xlsx 的两个 sheet 合成 data/raw/retail_all.csv。

输入 : data/raw/online_retail_II.xlsx
输出 : data/raw/retail_all.csv  （1,067,371 行 × 9 列）

做了三件事：
  1. 两个 sheet 纵向拼接，加一列 Source 标明来自哪个 sheet；
  2. CustomerID 从 float 转成可空整数（原表是 12345.0 这种）；
  3. InvoiceDate 统一成 "YYYY-MM-DD HH:MM:SS" 字符串，na_rep 为空字符串。

用法：
    python scripts/build_retail_all.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
XLSX = RAW_DIR / "online_retail_II.xlsx"
OUT = RAW_DIR / "retail_all.csv"

COLUMNS = ["Invoice", "StockCode", "Description", "Quantity",
           "InvoiceDate", "Price", "CustomerID", "Country", "Source"]


def main() -> int:
    book = pd.ExcelFile(XLSX)
    frames = []
    for sheet in book.sheet_names:
        part = book.parse(sheet)
        part["Source"] = sheet
        frames.append(part)
        print(f"[sheet] {sheet:<16} {part.shape[0]:>9,} rows x {part.shape[1]:>2} cols")

    frame = pd.concat(frames, ignore_index=True)
    frame["CustomerID"] = frame["Customer ID"].astype("Int64")
    frame = frame.drop(columns=["Customer ID"])
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    frame = frame[COLUMNS]

    frame.to_csv(OUT, index=False, encoding="utf-8", na_rep="")
    print(f"[write] {OUT.name}  {len(frame):,} rows x {frame.shape[1]} cols  "
          f"{OUT.stat().st_size:,} bytes")
    print(f"[check] CustomerID 缺失 {int(frame['CustomerID'].isna().sum()):,} 行")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
