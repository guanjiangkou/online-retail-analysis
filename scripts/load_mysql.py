"""把 data/clean 下的 4 张表灌进 MySQL 的 online_retail 库。

流程：建库建表 -> LOAD DATA LOCAL INFILE -> 逐表核对行数。

用法：
    python scripts/load_mysql.py

连接参数从环境变量读，没设就用本机默认值：
    MYSQL_HOST / MYSQL_PORT / MYSQL_USER / MYSQL_PASSWORD
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import pymysql

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
SCHEMA_SQL = PROJECT_ROOT / "sql" / "01_schema.sql"

MYSQL = dict(
    host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
    port=int(os.environ.get("MYSQL_PORT", "3306")),
    user=os.environ.get("MYSQL_USER", "root"),
    password=os.environ.get("MYSQL_PASSWORD", ""),   # 本机开发用；仓库里不写死密码
    charset="utf8mb4",
    local_infile=True,
)

# 表名 -> LOAD DATA 语句模板（%(path)s 填 csv 的绝对路径）
LOAD_TEMPLATES = {
    "orders": """
        LOAD DATA LOCAL INFILE '%(path)s'
        INTO TABLE orders
        CHARACTER SET utf8mb4
        FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"'
        LINES TERMINATED BY '\\r\\n'
        IGNORE 1 LINES
        (Invoice, StockCode, @description, Quantity, InvoiceDate, Price, @customer_id,
         Country, Source, @adj, @free, @rev, row_bucket, line_amount, @partial)
        SET Description      = NULLIF(@description, ''),
            CustomerID       = CAST(NULLIF(@customer_id, '') AS UNSIGNED),
            is_stock_adjust  = (@adj = 'True'),
            is_free          = (@free = 'True'),
            is_reversal      = (@rev = 'True'),
            is_partial_month = (@partial = 'True')
    """,
    "customers": """
        LOAD DATA LOCAL INFILE '%(path)s'
        INTO TABLE customers
        CHARACTER SET utf8mb4
        FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"'
        LINES TERMINATED BY '\\r\\n'
        IGNORE 1 LINES
        (CustomerID, Country, orders, `rows`, first_order, last_order, revenue)
    """,
    "products": """
        LOAD DATA LOCAL INFILE '%(path)s'
        INTO TABLE products
        CHARACTER SET utf8mb4
        FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"'
        LINES TERMINATED BY '\\r\\n'
        IGNORE 1 LINES
        (StockCode, Description, n)
    """,
    "returns": """
        LOAD DATA LOCAL INFILE '%(path)s'
        INTO TABLE returns
        CHARACTER SET utf8mb4
        FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"'
        LINES TERMINATED BY '\\r\\n'
        IGNORE 1 LINES
        (Invoice, StockCode, Description, Quantity, InvoiceDate, Price, @customer_id,
         Country, Source)
        SET CustomerID = CAST(NULLIF(@customer_id, '') AS UNSIGNED)
    """,
}

EXPECTED_ROWS = {
    "orders": 1_012_971,
    "customers": 5_855,
    "products": 4_925,
    "returns": 19_433,
}


def split_sql(text: str) -> list[str]:
    """去掉 -- 注释行，按分号切成单条语句。"""
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def main() -> int:
    if not MYSQL["password"]:
        print("请先设置环境变量 MYSQL_PASSWORD（PowerShell: $env:MYSQL_PASSWORD='...'）")
        return 1
    conn = pymysql.connect(**MYSQL)
    try:
        with conn.cursor() as cur:
            cur.execute("SET GLOBAL local_infile = 1")
            for stmt in split_sql(SCHEMA_SQL.read_text(encoding="utf-8")):
                cur.execute(stmt)
        conn.commit()
        conn.select_db("online_retail")
        print(f"[schema] {SCHEMA_SQL.name} 已执行")

        with conn.cursor() as cur:
            cur.execute("SET SESSION sql_mode = ''")
            for table, tpl in LOAD_TEMPLATES.items():
                csv_path = CLEAN_DIR / f"{table}.csv"
                sql = tpl % {"path": csv_path.as_posix()}
                t0 = time.time()
                cur.execute(sql)
                conn.commit()
                with conn.cursor() as c2:
                    c2.execute(f"SELECT COUNT(*) FROM {table}")
                    got = c2.fetchone()[0]
                want = EXPECTED_ROWS[table]
                flag = "OK" if got == want else "MISMATCH"
                print(f"[load] {table:<10} {got:>10,} 行 (期望 {want:>10,}) "
                      f"{flag}  {time.time() - t0:.1f}s")

        with conn.cursor() as cur:
            checks = [
                ("orders.line_amount 合计",
                 "SELECT ROUND(SUM(line_amount), 2) FROM orders", 20_094_580.34),
                ("orders 匿名行（CustomerID IS NULL）",
                 "SELECT COUNT(*) FROM orders WHERE CustomerID IS NULL", 234_247),
                ("orders Description 为空",
                 "SELECT COUNT(*) FROM orders WHERE Description IS NULL", 4_274),
                ("orders is_stock_adjust = 1",
                 "SELECT COUNT(*) FROM orders WHERE is_stock_adjust = 1", 3_393),
                ("orders is_free = 1",
                 "SELECT COUNT(*) FROM orders WHERE is_free = 1", 6_004),
                ("orders is_partial_month = 1",
                 "SELECT COUNT(*) FROM orders WHERE is_partial_month = 1", 24_879),
                ("orders 最早时间",
                 "SELECT MIN(InvoiceDate) FROM orders", "2009-12-01 07:45:00"),
                ("orders 最晚时间",
                 "SELECT MAX(InvoiceDate) FROM orders", "2011-12-09 12:50:00"),
            ]
            print("\n[check]")
            for name, sql, want in checks:
                cur.execute(sql)
                got = cur.fetchone()[0]
                flag = "OK" if str(got) == str(want) else "MISMATCH"
                print(f"  {name:<36} {got}  ({flag})")

            print("\n[check] orders.row_bucket 分布")
            cur.execute("SELECT row_bucket, COUNT(*) FROM orders GROUP BY row_bucket ORDER BY 2 DESC")
            for bucket, cnt in cur.fetchall():
                print(f"  {bucket:<8} {cnt:>10,}")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
