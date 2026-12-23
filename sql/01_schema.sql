-- ============================================================
-- 01_schema.sql
-- Online Retail II 清洗后数据的建库建表脚本
-- 上游：notebooks/01_audit.ipynb（审计）、notebooks/02_clean.ipynb（清洗）
-- 由 scripts/load_mysql.py 自动执行
-- 注：StockCode 用 utf8mb4_0900_bin（区分大小写、不忽略尾部空格），否则 15056BL / 15056bl 会被当成同一个编码
-- ============================================================

CREATE DATABASE IF NOT EXISTS online_retail
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE online_retail;

-- 订单明细主表：1,012,971 行
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
  Invoice          varchar(10)   NOT NULL COMMENT '发票号',
  StockCode        varchar(16)   NOT NULL COLLATE utf8mb4_0900_bin COMMENT '商品编码（保留原写法，大小写敏感）',
  Description      varchar(64)   NULL     COMMENT '商品描述',
  Quantity         int           NOT NULL COMMENT '数量，负数为库存调整',
  InvoiceDate      datetime      NOT NULL COMMENT '开票时间',
  Price            decimal(12,3) NOT NULL COMMENT '单价',
  CustomerID       int           NULL     COMMENT '客户号，NULL = 匿名订单',
  Country          varchar(32)   NOT NULL COMMENT '国家',
  Source           varchar(20)   NOT NULL COMMENT '来源文件（Year 2009-2010 / 2010-2011）',
  is_stock_adjust  tinyint(1)    NOT NULL COMMENT '1 = 零金额库存调整单',
  is_free          tinyint(1)    NOT NULL COMMENT '1 = 单价为 0 的赠品行',
  is_reversal      tinyint(1)    NOT NULL COMMENT '1 = 负价行（实际全为 0）',
  row_bucket       varchar(10)   NOT NULL COMMENT '商品 / 运费 / 礼品券',
  line_amount      decimal(16,3) NOT NULL COMMENT '= Quantity * Price',
  is_partial_month tinyint(1)    NOT NULL COMMENT '1 = 2011-12（数据只到 9 号）',
  KEY idx_orders_invoice  (Invoice),
  KEY idx_orders_stock    (StockCode),
  KEY idx_orders_customer (CustomerID),
  KEY idx_orders_date     (InvoiceDate),
  KEY idx_orders_country  (Country)
) ENGINE=InnoDB;

-- 客户汇总：5,855 行，来自 orders 里有 CustomerID 的 778,724 行
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
  CustomerID  int           NOT NULL COMMENT '客户号',
  Country     varchar(32)   NOT NULL COMMENT '国家',
  orders      int           NOT NULL COMMENT '发票数',
  `rows`      int           NOT NULL COMMENT '明细行数（rows 是保留字，查询要加反引号）',
  first_order datetime      NOT NULL COMMENT '首单时间',
  last_order  datetime      NOT NULL COMMENT '末单时间',
  revenue     decimal(16,3) NOT NULL COMMENT '消费总额 = SUM(line_amount)',
  PRIMARY KEY (CustomerID),
  KEY idx_customers_country (Country)
) ENGINE=InnoDB;

-- 商品维表：4,925 行，每个 StockCode 取出现次数最多的描述
DROP TABLE IF EXISTS products;
CREATE TABLE products (
  StockCode   varchar(16) NOT NULL COLLATE utf8mb4_0900_bin COMMENT '商品编码（大小写敏感）',
  Description varchar(64) NOT NULL COMMENT '描述（该编码出现次数最多的一条）',
  n           int         NOT NULL COMMENT '该编码在 orders 中的行数',
  PRIMARY KEY (StockCode)
) ENGINE=InnoDB;

-- 取消单（C 开头发票）：19,433 行，步 2 切出来的
DROP TABLE IF EXISTS returns;
CREATE TABLE returns (
  Invoice     varchar(10)   NOT NULL COMMENT '发票号（C 开头）',
  StockCode   varchar(16)   NOT NULL COLLATE utf8mb4_0900_bin COMMENT '商品编码（原写法，大小写敏感）',
  Description varchar(64)   NOT NULL COMMENT '商品描述',
  Quantity    int           NOT NULL COMMENT '数量（负数）',
  InvoiceDate datetime      NOT NULL COMMENT '开票时间',
  Price       decimal(12,3) NOT NULL COMMENT '单价',
  CustomerID  int           NULL     COMMENT '客户号，NULL = 匿名',
  Country     varchar(32)   NOT NULL COMMENT '国家',
  Source      varchar(20)   NOT NULL COMMENT '来源文件',
  KEY idx_returns_invoice  (Invoice),
  KEY idx_returns_stock    (StockCode),
  KEY idx_returns_customer (CustomerID)
) ENGINE=InnoDB;
