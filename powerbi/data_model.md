# Power BI data model

Use Import mode and the exact typed queries under `queries/`. Relationships are enumerated in [relationships.json](relationships.json). All are 1:* and single direction, dimension to fact. There are no direct fact-to-fact relationships.

```mermaid
erDiagram
  dim_geography ||--o{ dim_customer : state_code
  dim_customer ||--o{ fact_orders : customer_id
  dim_customer ||--o{ fact_order_items : customer_id
  dim_customer ||--o{ fact_payments : customer_id
  dim_customer ||--o{ fact_reviews : customer_id
  dim_customer ||--o{ fact_order_sellers : customer_id
  dim_date ||--o{ fact_orders : purchase_date
  dim_date ||--o{ fact_order_items : purchase_date
  dim_date ||--o{ fact_payments : purchase_date
  dim_date ||--o{ fact_reviews : purchase_date
  dim_date ||--o{ fact_order_sellers : purchase_date
  dim_category ||--o{ dim_product : category_key
  dim_product ||--o{ fact_order_items : product_id
  dim_seller ||--o{ fact_order_items : seller_id
  dim_seller ||--o{ fact_order_sellers : seller_id
```

This is a fact constellation with conformed dimensions and two normalized lookup paths. No global geography-to-seller relationship: that would create a second path into item facts and confuse buyer versus seller location. Seller state remains an attribute in dim_seller.

| Fact | Grain | Additivity / caveat |
|---|---|---|
| fact_orders | order_id | Item value and freight additive by order. Distinct customers not additive across months. |
| fact_order_items | order_id + order_item_id | Item GMV additive. Distinct order count not additive across seller/category. |
| fact_payments | order_id + payment_sequential | Sum paid value; never multiply by installments or allocate full payment to every product. |
| fact_reviews | order_id + review_id | All responses; use is_latest_for_order for order-level satisfaction. |
| fact_order_sellers | order_id + seller_id | Seller item GMV additive; order-level outcome can appear in multiple sellers, so do not sum seller order counts globally. |
| fact_targets | month + region + scenario_type | Synthetic business input. Keep disconnected from actual operational facts. |

Derived `mart_*`, `analysis_*`, quality tables and pipeline_runs stay disconnected when used as standalone snapshots. Their visuals use their own filter fields. The primary five business pages use conformed facts; optional categorical CX tables and scenario panels clearly identify their snapshot scope.

Seller/product filters do not naturally filter fact_orders or payments in a one-way constellation. Use the provided **Selected Item Orders**, **Selected Item Customers**, **Selected Item Review** and **Selected Item Late Rate** measures, which transfer a distinct set of order IDs through TREATAS. The resulting order outcome is associated with those items; it is not an allocation of responsibility. Do not turn on bidirectional filters to make this implicit.

Hide technical keys and base numeric columns from report view; prefer explicit measures. Disable auto date/time; mark dim_date as the date table and sort month name by month_number. Active calendar relationships use purchase date. Delivered-date reporting requires an explicit role-playing date table or a deliberately inactive relation with USERELATIONSHIP; it is not enabled by default.

Synthetic scenarios are displayed only in a clearly labeled panel using mart_targets. Do not relate fact_targets by region to a state-grain dimension, and do not blend target sums across scenario_type.
