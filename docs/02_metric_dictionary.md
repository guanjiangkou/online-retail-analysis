# 指标字典（online_retail）

库：`online_retail`（MySQL 8.4）
表：`orders` 1,012,971 行（订单明细）｜`returns` 19,433 行（取消单）｜`customers` 5,855 行｜`products` 4,925 行

## 口径总则

- **时间范围**：2009-12-01 至 2011-12-09。2011-12 只有 1–9 号的数据（`is_partial_month = 1`），当月数字不能和其他月比。
- **金额**：`line_amount = Quantity * Price` 已算好；`orders` 里的营收含运费（`row_bucket = '运费'`）和礼品券（`'礼品券'`），不只是商品。
- **订单**：一个 `Invoice` = 一单，一单有多行明细。
- **匿名订单**：`CustomerID IS NULL` 共 234,247 行（23.12%），不进任何按客户的统计。

## 指标

| 指标 | 含义 | 公式 | 备注 |
|---|---|---|---|
| line_amount | 行金额 | `Quantity * Price` | orders 的计算列（元） |
| revenue | 营收 | `SUM(line_amount)` | 只统计 orders 表；含运费与礼品券 |
| orders | 订单数 | `COUNT(DISTINCT Invoice)` | 统计 orders 表；Invoice 去重计数 |
| customers | 客户数 | `COUNT(DISTINCT CustomerID)` | 只算 CustomerID 非空的行（5,855 个）；不是 `COUNT(*)`；按月统计时同一个人跨月会重复计 |
| aov | 客单价 | `SUM(line_amount) / COUNT(DISTINCT Invoice)` | 含运费与礼品券；月表里就是「当月营收 ÷ 当月订单数」 |
| qty | 销量 | `SUM(Quantity)` | 只统计 orders 表；`products.n` 是该编码的行数，不是销量 |
| pct | 占比 | `ROUND(分子 / 分母 * 100, 2)` | 分母两种：03 国家 → 全表营收 20,094,580.34；06 客户集中度、07 复购分桶 → 有 CustomerID 的营收 17,217,683.14（差 2,876,897.20 是匿名单）。存百分数（85.22 不是 0.8522）；分母不同的占比不能相加、不能互比 |
| order_bucket | 复购分桶 | `CASE WHEN n_orders=1 THEN '一单' WHEN n_orders BETWEEN 2 AND 3 THEN '二三单' WHEN n_orders BETWEEN 4 AND 9 THEN '四九单' ELSE '十单及以上' END` | n_orders = 每个 CustomerID 的 `COUNT(DISTINCT Invoice)`，且 CustomerID IS NOT NULL；四档人数 1,613 / 1,604 / 1,672 / 966 |
| n_orders | 客户订单数 | `COUNT(DISTINCT Invoice)`，`GROUP BY CustomerID` | 分桶用的中间量 |
| line_count | 明细行数 | `COUNT(*)` | 07 各桶：34,612 / 82,877 / 211,918 / 449,317 |
| return_amount | 退货金额 | `-SUM(Quantity * Price)` | returns 表没有金额列；有 1 行 Quantity 为正（manual 调整 C496350 / M），不能逐行取绝对值；1,523,414.81 |
| return_rate | 退货率 | `ROUND(-SUM(Quantity * Price) / 全表营收 * 100, 2)` | 分母是 orders 全表营收 20,094,580.34 → 7.58% |