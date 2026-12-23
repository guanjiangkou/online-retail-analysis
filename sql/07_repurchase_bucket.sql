-- 标题：客户复购分桶
-- 问题：按客户下单次数分成 4 档，看各档人数与营收贡献
-- 口径：订单数 = COUNT(DISTINCT Invoice)；只看有 CustomerID 的行
-- 结果：一单 1,613 人 / 3.19%；二三单 1,604 / 9.55%；四九单 1,672 / 20.49%；十单及以上 966 / 66.76%

SELECT
  CASE
    WHEN n_orders = 1             THEN '一单'
    WHEN n_orders BETWEEN 2 AND 3 THEN '二三单'
    WHEN n_orders BETWEEN 4 AND 9 THEN '四九单'
    ELSE '十单及以上'
  END AS order_bucket,
  COUNT(*) AS customers,
  SUM(line_count) AS line_count,
  ROUND(SUM(revenue) /
             (SELECT SUM(line_amount) FROM orders WHERE CustomerID IS NOT NULL) * 100, 2) AS pct,
  SUM(revenue)    AS revenue
FROM (
  SELECT CustomerID,
         COUNT(DISTINCT Invoice) AS n_orders,
         COUNT(*)                AS line_count,
         SUM(line_amount)        AS revenue
  FROM orders
  WHERE CustomerID IS NOT NULL
  GROUP BY CustomerID
) t
GROUP BY order_bucket
ORDER BY FIELD(order_bucket, '一单', '二三单', '四九单', '十单及以上');
