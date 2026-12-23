-- 标题：退货率
-- 问题：退货金额占营业额多少
-- 口径：退货金额 = -SUM(Quantity × Price)（returns 表没有金额列，且有一行 Quantity 为正的 manual 调整，不能逐行取绝对值）；分母 = orders 总营收 20,094,580.34
-- 结果：1,523,414.81 ÷ 20,094,580.34 = 7.58%

SELECT -r.return_amount AS return_amount,
       o.line_amount AS revenue,
       ROUND(-r.return_amount / o.line_amount * 100, 2) AS return_rate
FROM (
  SELECT SUM(Quantity * Price) AS return_amount
  FROM returns
  WHERE Invoice LIKE 'C%'
) r
CROSS JOIN (
  SELECT SUM(line_amount) AS line_amount
  FROM orders
) o;
