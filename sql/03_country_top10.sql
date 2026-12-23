-- 标题：国家营收 Top 10
-- 问题：营收集中在哪些国家
-- 口径：营收 = SUM(line_amount)；占比 = 该国营收 ÷ 全表营收 × 100；订单数 = COUNT(DISTINCT Invoice)
-- 结果：全表 43 个国家，United Kingdom 占 85.22%

SELECT Country,
       SUM(line_amount) AS revenue,
       ROUND(SUM(line_amount) / (SELECT SUM(line_amount) FROM orders) * 100, 2) AS pct,
       COUNT(DISTINCT Invoice) AS orders
FROM orders
GROUP BY Country
ORDER BY revenue DESC
LIMIT 10;
