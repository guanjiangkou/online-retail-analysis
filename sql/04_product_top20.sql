-- 标题：商品营收 Top 20
-- 问题：营收最高的 20 个商品
-- 口径：只算商品行（row_bucket = '商品'，不含运费/礼品券/调整/测试）；商品名取自 products 表
-- 备注：第 4 名 23843 只有 1 单（80,995 件）

SELECT o.StockCode,
       p.Description,
       SUM(o.line_amount) AS revenue,
       SUM(o.Quantity) AS qty
FROM orders AS o
JOIN products AS p ON o.StockCode = p.StockCode
WHERE o.row_bucket = '商品'
GROUP BY o.StockCode, p.Description
ORDER BY revenue DESC
LIMIT 20;
