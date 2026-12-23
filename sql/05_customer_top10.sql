-- 标题：客户营收 Top 10
-- 问题：营收最高的 10 个客户
-- 口径：只看有 CustomerID 的行（234,247 行空 CustomerID 已排除，占 23.12%）；订单数 = COUNT(DISTINCT Invoice)

SELECT CustomerID,
       SUM(line_amount) AS revenue,
       COUNT(DISTINCT Invoice) AS orders
FROM orders
WHERE CustomerID IS NOT NULL
GROUP BY CustomerID
ORDER BY revenue DESC
LIMIT 10;
