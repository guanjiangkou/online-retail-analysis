# Online Retail II 数据分析

UCI 的 Online Retail II 数据集，走一遍完整流程：**审计 → 清洗 → MySQL 入库 → SQL 分析 → Power BI 看板 → 报告**。

1,067,371 行 ｜ 2009-12-01 ~ 2011-12-09 ｜ 英国在线礼品零售 ｜ Python(pandas) · MySQL 8.4 · Power BI Desktop

**一句话结论**：966 个高频客户贡献 66.76% 的营收，英国占 85.22%，11 月为两年营收峰值。

![总览](docs/img/01_overview.png)

## 从哪里看起

| 看 | 文件 |
|---|---|
| 结论与发现 | `docs/03_report.md` |
| 看板（3 页） | `bi/online_retail_dashboard.pbix` |
| 指标口径 | `docs/02_metric_dictionary.md` |
| 清洗决策 | `docs/01_decision_table.md` |

## 目录结构

```
notebooks/   01_audit.ipynb（数据审计）  02_clean.ipynb（清洗 9 步 + 行数追踪）
sql/         01_schema.sql  +  02~08 共 7 条业务 SQL
scripts/     build_retail_all.py（xlsx → csv）  load_mysql.py（csv → MySQL）  verify_report_numbers.py（核对报告数字）
docs/        01_决策表  02_指标字典  03_报告  stockcode_alias.csv + img/（看板截图）
bi/          online_retail_dashboard.pbix
data/        不入库，见 data/README.md
```

## 三条做法

1. **决策先行**：清洗之前先写 `docs/01_decision_table.md`——每条删除/切表先写清「现象 → 判断 → 处理 → 理由 → 影响哪个指标」，代码只是执行；表里没有的动作不写。
2. **数字可回查**：报告里的每个数都能落到一条 SQL（报告末尾有对照表），行数从 1,067,371 到 1,012,971 的每一步记在 `02_clean.ipynb` 的行数追踪表里。
3. **边界写在前面**：没有成本字段 → 只有营业额口径；23.12% 的行没有 CustomerID → 客户分析只覆盖 85.68% 的营收；2011-12 只到 9 号 → 不参与月份比较。见报告「五、局限」。

## 本地复现

1. `pip install -r requirements.txt`
2. 下载数据放到 `data/raw/`（见 `data/README.md`）
3. `python scripts/build_retail_all.py` → 生成 `data/raw/retail_all.csv`
4. 依次跑 `notebooks/01_audit.ipynb`、`notebooks/02_clean.ipynb` → 产出 `data/clean/*.parquet`
5. `$env:MYSQL_PASSWORD='...'; python scripts/load_mysql.py` → 建表并灌入 MySQL `online_retail`
6. 依次执行 `sql/02_*.sql` ~ `sql/08_*.sql`
7. Power BI Desktop 打开 `bi/online_retail_dashboard.pbix`（数据源 MySQL `online_retail`）
8. `python scripts/verify_report_numbers.py` → 把报告里 20 个数字对着数据库重算一遍，全部通过才算复现成功

## 数据来源

UCI Machine Learning Repository — Online Retail II（id 502），CC BY 4.0，DOI: 10.24432/C5CG6D

## 许可

代码 MIT ｜ 数据 CC BY 4.0（UCI）


