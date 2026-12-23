"""核对 `docs/03_report.md` 里出现的每个数字：连 MySQL 跑一遍，对不上就报错。

用法：
    $env:MYSQL_PASSWORD = "..."; python scripts/verify_report_numbers.py

全部通过返回 0，有对不上的返回 1。
"""
from __future__ import annotations

import os
import sys

import pymysql

MYSQL = dict(
    host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
    port=int(os.environ.get("MYSQL_PORT", "3306")),
    user=os.environ.get("MYSQL_USER", "root"),
    password=os.environ.get("MYSQL_PASSWORD", ""),
    charset="utf8mb4",
    database="online_retail",
)

# (报告里写的, SQL, 期望值)
CHECKS = [
    ("营收", "SELECT ROUND(SUM(line_amount),2) FROM orders", 20094580.34),
    ("订单数", "SELECT COUNT(DISTINCT Invoice) FROM orders", 44943),
    ("客单价", "SELECT ROUND(SUM(line_amount)/COUNT(DISTINCT Invoice),2) FROM orders", 447.11),
    ("客户数", "SELECT COUNT(DISTINCT CustomerID) FROM orders", 5855),
    ("运费", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE row_bucket='运费'", 448962.53),
    ("礼品券", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE row_bucket='礼品券'", 1756.17),
    ("商品营收", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE row_bucket='商品'", 19643861.64),
    ("匿名行数", "SELECT COUNT(*) FROM orders WHERE CustomerID IS NULL", 234247),
    ("匿名营收", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE CustomerID IS NULL", 2876897.20),
    ("退货金额", "SELECT ROUND(-SUM(Quantity*Price),2) FROM returns", 1523414.81),
    ("退货率%", "SELECT ROUND(-SUM(Quantity*Price)/(SELECT SUM(line_amount) FROM orders)*100,2) FROM returns", 7.58),
    ("前10%客户营收", "SELECT ROUND(SUM(rev),2) FROM (SELECT SUM(line_amount) rev FROM orders WHERE CustomerID IS NOT NULL GROUP BY CustomerID ORDER BY rev DESC LIMIT 586) t", 10990672.06),
    ("前10%占比%", "SELECT ROUND(SUM(rev)/(SELECT SUM(line_amount) FROM orders WHERE CustomerID IS NOT NULL)*100,2) FROM (SELECT SUM(line_amount) rev FROM orders WHERE CustomerID IS NOT NULL GROUP BY CustomerID ORDER BY rev DESC LIMIT 586) t", 63.83),
    ("英国营收", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE Country='United Kingdom'", 17125579.35),
    ("英国占比%", "SELECT ROUND(SUM(line_amount)/(SELECT SUM(line_amount) FROM orders)*100,2) FROM orders WHERE Country='United Kingdom'", 85.22),
    ("2011-11 营收", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE DATE_FORMAT(InvoiceDate,'%Y-%m')='2011-11'", 1500524.36),
    ("2010-11 营收", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE DATE_FORMAT(InvoiceDate,'%Y-%m')='2010-11'", 1454574.64),
    ("商品 22423 营收", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE StockCode='22423'", 330590.32),
    ("客户 18102 营收", "SELECT ROUND(SUM(line_amount),2) FROM orders WHERE CustomerID=18102", 580987.04),
    ("客户 18102 订单数", "SELECT COUNT(DISTINCT Invoice) FROM orders WHERE CustomerID=18102", 145),
]

BUCKETS = [
    ("1 单", 1613, 549948.96, 3.19),
    ("2–3 单", 1604, 1644067.75, 9.55),
    ("4–9 单", 1672, 3528442.04, 20.49),
    ("10 单及以上", 966, 11495224.38, 66.76),
]


def main() -> int:
    if not MYSQL["password"]:
        print("请先设置环境变量 MYSQL_PASSWORD")
        return 1
    conn = pymysql.connect(**MYSQL)
    bad = 0
    try:
        with conn.cursor() as cur:
            for name, sql, want in CHECKS:
                cur.execute(sql)
                got = float(cur.fetchone()[0])
                ok = abs(got - float(want)) < 0.011
                bad += not ok
                print(f"{'OK  ' if ok else 'FAIL'} {name:<16} {got:>16,.2f}  期望 {want:>16,.2f}")

            cur.execute(
                "SELECT CASE WHEN n=1 THEN '1 单' WHEN n<=3 THEN '2–3 单' "
                "WHEN n<=9 THEN '4–9 单' ELSE '10 单及以上' END AS bucket, "
                "COUNT(*) AS customers, ROUND(SUM(rev),2) AS revenue, "
                "ROUND(SUM(rev)/(SELECT SUM(line_amount) FROM orders WHERE CustomerID IS NOT NULL)*100,2) AS pct "
                "FROM (SELECT CustomerID, COUNT(DISTINCT Invoice) n, SUM(line_amount) rev "
                "FROM orders WHERE CustomerID IS NOT NULL GROUP BY CustomerID) t GROUP BY bucket"
            )
            rows = {r[0]: r[1:] for r in cur.fetchall()}
            for label, cust, rev, pct in BUCKETS:
                got = rows.get(label)
                ok = (got is not None and got[0] == cust
                      and abs(float(got[1]) - rev) < 0.011
                      and abs(float(got[2]) - pct) < 0.011)
                bad += not ok
                print(f"{'OK  ' if ok else 'FAIL'} 分桶 {label:<12} {got}")
    finally:
        conn.close()
    print("\n" + ("全部通过" if bad == 0 else f"{bad} 项不符"))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())


