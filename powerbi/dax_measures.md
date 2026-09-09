# DAX measures

Create each measure separately. Table/column names match typed exports. Decimal amounts use BRL. The base commercial scope is final status delivered; calendar follows purchase date. DAX and Power Query are prepared from actual schemas and reviewed statically; execution in Power BI Desktop remains external validation.

## Commercial and customer measures

```dax
Total Orders = COUNTROWS(fact_orders)

Delivered Orders = CALCULATE(COUNTROWS(fact_orders), fact_orders[is_delivered] = TRUE())

Approved Orders = CALCULATE(COUNTROWS(fact_orders), fact_orders[is_approved] = TRUE())

Total Customers = CALCULATE(DISTINCTCOUNT(fact_orders[customer_unique_id]), fact_orders[is_delivered] = TRUE())

GMV = CALCULATE(SUM(fact_order_items[item_value]), fact_order_items[is_delivered] = TRUE())

Item Orders = CALCULATE(DISTINCTCOUNT(fact_order_items[order_id]), fact_order_items[is_delivered] = TRUE())

Average Order Value = DIVIDE([GMV], [Item Orders])

Total Items = CALCULATE(COUNTROWS(fact_order_items), fact_order_items[is_delivered] = TRUE())

Items per Order = DIVIDE([Total Items], [Item Orders])

Freight = CALCULATE(SUM(fact_order_items[freight_value]), fact_order_items[is_delivered] = TRUE())

Average Freight = DIVIDE([Freight], [Item Orders])

Freight to GMV = DIVIDE([Freight], [GMV])

GMV Share Category = DIVIDE([GMV], CALCULATE([GMV], REMOVEFILTERS(dim_category)))

Average Review = CALCULATE(AVERAGE(fact_orders[latest_review_score]), fact_orders[is_delivered] = TRUE())

Reviewed Orders = CALCULATE(COUNT(fact_orders[latest_review_score]), fact_orders[is_delivered] = TRUE())

Negative Review Rate = DIVIDE(CALCULATE(COUNTROWS(fact_orders), fact_orders[is_delivered] = TRUE(), fact_orders[latest_review_score] >= 1, fact_orders[latest_review_score] <= 2), [Reviewed Orders])

Observed Repeat Customers =
COUNTROWS(FILTER(VALUES(fact_orders[customer_unique_id]), [Delivered Orders] > 1))
```

Repeat customers above counts repeat **within the active date/filter window**. The lifetime-observed cohort tables use first observed delivered purchase across the dataset; these interpretations differ.

## Logistics

```dax
Logistics Eligible Orders =
CALCULATE(COUNTROWS(fact_orders), fact_orders[is_delivered] = TRUE(), NOT ISBLANK(fact_orders[is_late]))

Late Orders = CALCULATE(COUNTROWS(fact_orders), fact_orders[is_late] = TRUE())

Late Delivery Rate = DIVIDE([Late Orders], [Logistics Eligible Orders])

On-Time Delivery Rate = IF([Logistics Eligible Orders] > 0, 1 - [Late Delivery Rate])

Average Delivery Days = AVERAGE(fact_orders[delivery_days])

Average Approval Hours = AVERAGE(fact_orders[approval_hours])

Average Purchase to Ship Days = AVERAGE(fact_orders[purchase_to_ship_days])

Average Delay Late Only = CALCULATE(AVERAGE(fact_orders[delay_days]), fact_orders[is_late] = TRUE())
```

NULL is distinct from on time; use NOT ISBLANK, never implicitly treat missing delivery as false. Approval and purchase-to-ship means use all valid observed intervals, regardless of final status. Delivery means require delivered status in SQL.

## Explicit item-to-order context

```dax
Selected Item Orders =
VAR OrdersInScope = CALCULATETABLE(VALUES(fact_order_items[order_id]), fact_order_items[is_delivered] = TRUE())
RETURN CALCULATE([Delivered Orders], KEEPFILTERS(TREATAS(OrdersInScope, fact_orders[order_id])))

Selected Item Customers =
VAR OrdersInScope = CALCULATETABLE(VALUES(fact_order_items[order_id]), fact_order_items[is_delivered] = TRUE())
RETURN CALCULATE([Total Customers], KEEPFILTERS(TREATAS(OrdersInScope, fact_orders[order_id])))

Selected Item Review =
VAR OrdersInScope = CALCULATETABLE(VALUES(fact_order_items[order_id]), fact_order_items[is_delivered] = TRUE())
RETURN CALCULATE([Average Review], KEEPFILTERS(TREATAS(OrdersInScope, fact_orders[order_id])))

Selected Item Late Rate =
VAR OrdersInScope = CALCULATETABLE(VALUES(fact_order_items[order_id]), fact_order_items[is_delivered] = TRUE())
RETURN CALCULATE([Late Delivery Rate], KEEPFILTERS(TREATAS(OrdersInScope, fact_orders[order_id])))

Selected Item Delivery Days =
VAR OrdersInScope = CALCULATETABLE(VALUES(fact_order_items[order_id]), fact_order_items[is_delivered] = TRUE())
RETURN CALCULATE([Average Delivery Days], KEEPFILTERS(TREATAS(OrdersInScope, fact_orders[order_id])))
```

## Monthly comparisons

These measures return blank outside a single full calendar month or the conservative comparable window. January 2017 lacks full daily coverage; August 2018 onward may be censored. Update boundaries together with config/settings.toml after reviewing coverage.

```dax
Full Month Selected =
HASONEVALUE(dim_date[year_month]) && COUNTROWS(VALUES(dim_date[date])) = DAY(MAX(dim_date[date])) && DAY(MIN(dim_date[date])) = 1 && MAX(dim_date[date]) = EOMONTH(MAX(dim_date[date]), 0)

MoM Growth =
VAR PriorGMV = CALCULATE([GMV], DATEADD(dim_date[date], -1, MONTH))
RETURN IF([Full Month Selected] && MIN(dim_date[date]) >= DATE(2017,3,1) && MAX(dim_date[date]) <= DATE(2018,7,31), DIVIDE([GMV] - PriorGMV, PriorGMV))

YoY Growth =
VAR PriorGMV = CALCULATE([GMV], DATEADD(dim_date[date], -1, YEAR))
RETURN IF([Full Month Selected] && MIN(dim_date[date]) >= DATE(2018,2,1) && MAX(dim_date[date]) <= DATE(2018,7,31), DIVIDE([GMV] - PriorGMV, PriorGMV))
```

## Payments and seller comparison

```dax
Paid Value All Statuses = SUM(fact_payments[payment_value])

Payment Records = COUNTROWS(fact_payments)

Average Payment Value = DIVIDE([Paid Value All Statuses], [Payment Records])

Average Known Installments = CALCULATE(AVERAGE(fact_payments[payment_installments]), fact_payments[payment_installments] >= 1)

Credit Card Installments = CALCULATE([Average Known Installments], fact_payments[payment_type] = "credit_card")

Payment Method Share = DIVIDE([Paid Value All Statuses], CALCULATE([Paid Value All Statuses], REMOVEFILTERS(fact_payments[payment_type])))

Active Sellers = CALCULATE(DISTINCTCOUNT(fact_order_items[seller_id]), fact_order_items[is_delivered] = TRUE())

Seller Orders = CALCULATE(COUNTROWS(fact_order_sellers), fact_order_sellers[is_delivered] = TRUE())

Seller GMV = CALCULATE(SUM(fact_order_sellers[item_value]), fact_order_sellers[is_delivered] = TRUE())

Seller Review = CALCULATE(AVERAGE(fact_order_sellers[latest_review_score]), fact_order_sellers[is_delivered] = TRUE())

Seller Late Rate = DIVIDE(CALCULATE(COUNTROWS(fact_order_sellers), fact_order_sellers[is_late] = TRUE()), CALCULATE(COUNTROWS(fact_order_sellers), NOT ISBLANK(fact_order_sellers[is_late])))

Seller Eligible = IF([Seller Orders] >= 30, 1, 0)

Seller GMV Rank =
IF([Seller Eligible] = 1, RANKX(FILTER(ALLSELECTED(dim_seller[seller_id]), [Seller Orders] >= 30), [Seller GMV], , DESC, Dense))
```

Seller eligibility updates with the selected period. For CX ranking also require 30 nonmissing reviews and 30 eligible deliveries using equivalent COUNT measures. SQL operational flags are full-period screening rules (>15% late or <3.5 review) and are not a validated causal risk score. Do not use them as dynamic date-filtered ranks. Payments do not respond to category/seller without an explicit attribution policy; the payment panel has date, buyer geography and method filters only.

## Governance and isolated portfolio scenario

```dax
Data Quality Score = MAX(mart_data_quality[data_quality_score])
Checks Executed = MAX(mart_data_quality[checks_executed])
Checks Failed = MAX(mart_data_quality[checks_failed])
Critical Issues = MAX(mart_data_quality[critical_checks_failed])
Raw Null Rate = MAX(mart_data_quality[raw_null_rate])
Raw Duplicate Rate = MAX(mart_data_quality[raw_duplicate_rate])
Duplicate Key Rate = MAX(mart_data_quality[duplicate_key_rate])
Referential Integrity = MAX(mart_data_quality[referential_integrity_score])
Last Pipeline Run = MAX(pipeline_runs[finished_at])

Scenario Target =
IF(HASONEVALUE(mart_targets[scenario_type]), CALCULATE(SUM(mart_targets[target_gmv_brl]), mart_targets[baseline_coverage_sufficient] = TRUE(), mart_targets[comparable_month] = TRUE()))

Scenario Actual =
IF(HASONEVALUE(mart_targets[scenario_type]), CALCULATE(SUM(mart_targets[actual_gmv]), mart_targets[baseline_coverage_sufficient] = TRUE(), mart_targets[comparable_month] = TRUE()))

Portfolio Scenario Attainment = DIVIDE([Scenario Actual], [Scenario Target])
```

Never sum or average row attainment percentages. Use matched eligible numerator/denominator, one scenario selected, and title **Portfolio scenario / not real Olist targets**. Use `mart_targets[month]` and `[region]` slicers local to this disconnected panel. Coverage reason is always visible. The workbook and analytical tables retain rejected baseline rows.

References: [Microsoft TREATAS](https://learn.microsoft.com/en-us/dax/treatas-function-dax), [relationships](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand).
