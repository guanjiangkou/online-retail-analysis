-- 标题：客户集中度
-- 问题：前 10% 的客户贡献多少营收
-- 口径：有 CustomerID 的客户 5,855 个，前 10% = 按营收降序前 586 个；分母 = 有 CustomerID 部分的营收 17,217,683.14
-- 结果：top_rev = 10,990,672.06，占 63.83%

SELECT SUM(rev) AS top_rev,
       ROUND(SUM(rev) / (SELECT SUM(line_amount) FROM orders WHERE CustomerID IS NOT NULL) * 100, 2) AS pct
FROM (
    SELECT SUM(line_amount) AS rev
    FROM orders
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
    ORDER BY rev DESC
    LIMIT 586
) AS t;
