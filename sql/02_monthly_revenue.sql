-- 标题：月度营收趋势
-- 问题：两年间营收、订单数、客户数、客单价怎么变
-- 口径：营收 = SUM(line_amount)；订单数 = COUNT(DISTINCT Invoice)；客户数 = COUNT(DISTINCT CustomerID)；客单价 = 营收 ÷ 订单数
-- 行数：25

SELECT DATE_FORMAT(InvoiceDate, '%Y-%m') AS ym,
       SUM(line_amount) AS revenue,
       COUNT(DISTINCT Invoice) AS orders,
       COUNT(DISTINCT CustomerID) AS customers,
       ROUND(SUM(line_amount) / COUNT(DISTINCT Invoice), 2) AS aov
FROM orders
GROUP BY ym
ORDER BY ym;
