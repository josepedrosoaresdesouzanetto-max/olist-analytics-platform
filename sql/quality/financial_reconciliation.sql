-- Grain: order with items and payments; decimal arithmetic, tolerance 0.01 BRL.
WITH items AS (SELECT order_id,sum(price+freight_value) expected FROM stg_order_items GROUP BY 1),
payments AS (SELECT order_id,sum(payment_value) paid FROM stg_payments GROUP BY 1)
SELECT order_id,expected,paid,paid-expected AS delta
FROM items JOIN payments USING(order_id) WHERE abs(paid-expected)>0.01;
