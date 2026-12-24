"""Measure the aggregation step on synthetic orders. No local warehouse needed."""

import argparse
import csv
from decimal import Decimal
import statistics
import sys
from time import perf_counter

import duckdb

QUERY = """
WITH items AS (SELECT order_id, sum(price) AS amount FROM lines GROUP BY 1),
payments AS (SELECT order_id, sum(paid) AS received FROM charges GROUP BY 1)
SELECT count(*), sum(amount), sum(received) FROM items JOIN payments USING(order_id)
"""


def measure(orders: int, repeats: int) -> dict:
    if orders < 1 or repeats < 1:
        raise ValueError("Positive sizes and repetitions are required")
    with duckdb.connect(config={"threads": 1}) as db:
        db.execute(
            "CREATE TABLE lines AS SELECT i // 3 AS order_id, 10.00 AS price FROM range(?) r(i)", [orders * 3]
        )
        db.execute(
            "CREATE TABLE charges AS SELECT i // 2 AS order_id, 15.00 AS paid FROM range(?) r(i)",
            [orders * 2],
        )
        times = []
        for iteration in range(repeats + 1):
            start = perf_counter()
            row = db.execute(QUERY).fetchone()
            elapsed = (perf_counter() - start) * 1000
            if row != (orders, Decimal(30 * orders), Decimal(30 * orders)):
                raise ValueError(f"Reconciliation failed for {orders} orders")
            if iteration:
                times.append(elapsed)
        return dict(
            orders=orders,
            rows=orders * 5,
            repetitions=repeats,
            median_ms=round(statistics.median(times), 3),
            min_ms=round(min(times), 3),
            max_ms=round(max(times), 3),
            duckdb=duckdb.__version__,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--orders", nargs="+", type=int, default=[10000, 100000, 1000000])
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    rows = [measure(size, args.repeats) for size in args.orders]
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
