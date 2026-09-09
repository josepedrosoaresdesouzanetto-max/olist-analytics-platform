# Data lineage

```mermaid
flowchart LR
  O[orders CSV] --> SO[stg_orders]
  I[items CSV] --> SI[stg_order_items]
  P[payments CSV] --> SP[stg_payments]
  R[reviews CSV] --> SR[stg_reviews]
  SI --> IT[int_item_totals / order]
  SP --> PT[int_payment_totals / order]
  SR --> RL[int_review_latest / order]
  SO --> IO[int_orders]
  IT --> IO
  PT --> IO
  RL --> IO
  IO --> FO[fact_orders]
  FO --> E[mart_executive / GMV and SLA]
  FO --> CX[mart_customer_experience]
  SI --> FI[fact_order_items]
  FI --> S[mart_sales / category and buyer UF]
  FO --> B[Historical monthly regional baseline]
  IBGE[IBGE states] --> B
  B --> X[Excel / SYNTHETIC_BUSINESS_TARGET]
  X --> T[fact_targets]
  T --> TC[mart_targets / coverage validation]
  FO --> TC
  TC --> SC[Portfolio scenario panel only]
```

| Metric | Raw fields | Transformation | Consumer |
|---|---|---|---|
| Delivered GMV | items.price, orders.order_status | Decimal sums per order; delivered filter | fact_orders / mart_executive |
| Paid value | payments.payment_value | Sum payment rows once; no installment multiplier | fact_payments |
| Financial delta | payments.value, items.price/freight | Independently aggregate both sources by order, subtract | int_orders / quality evidence |
| SLA | purchase, actual delivery, estimated delivery | Eligible delivered order; compare calendar dates | fact_orders / mart_logistics |
| Average review | review_score + answer timestamp | Latest one per order, not item-weighted | fact_orders / CX mart |
| Customer repeat | customer_unique_id, purchase | Count delivered orders per observed identity | customer segments / cohorts |
| Category GMV | products.category, items.product_id | Preserve unknown/untranslated labels; join product dimension | mart_sales |
| Seller experience | items.seller_id, orders/reviews | Reduce to order-seller before attaching order outcomes | fact_order_sellers / mart_sellers |
| Region | customers.customer_state | IBGE state-to-macroregion reference | geography / logistics / scenario baseline |
| Scenario target | prior-year regional GMV × growth assumption | Excel ROUND formula; read/validate; coverage guard | **Portfolio scenario only**, never observed-performance evidence |
| DQ Score | check-level eligible/failure counts | Equal-weight rule rates within each of five dimensions, then mean | mart_data_quality |

Customer and seller city strings are preserved after case/trim normalization, without invented municipality codes. Geolocation observations are profiled and quality-checked but excluded from the dimensional join path because ZIP is not unique and state attribution can conflict.
