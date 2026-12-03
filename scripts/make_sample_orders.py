"""Create a small sample of the orders source with deliberate defects (for testing US-07).

This is NOT the real generator (US-01, US-02). It only gives the loader something to run on
until the real data exists. Output goes to data/sample/ (not committed to Git).

    uv run python scripts/make_sample_orders.py
"""

from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path("data/sample")
random.seed(42)


def write(name: str, header: list[str], rows: list[list[object]]) -> None:
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    start = datetime(2024, 12, 1)

    customers = [
        [f"C{i:05d}", random.choice(["B2C", "B2C", "B2B"]), random.choice(["Warszawa", "Krakow", "Gdansk"]),
         "PL", (start + timedelta(days=random.randint(0, 300))).isoformat(timespec="seconds")]
        for i in range(1, 201)
    ]
    customers.append(["C00001", "B2C", "Warszawa", "PL", "2025-01-01T10:00:00"])  # DUPLICATE_CUSTOMER
    customers.append(["C99999", "VIP", "Lodz", "PL", "2025-01-01T10:00:00"])      # INVALID_VALUE
    write("customers.csv", ["customer_id", "customer_type", "city", "country", "created_at"], customers)

    orders, lines = [], []
    for i in range(1, 1001):
        oid = f"O{i:06d}"
        ts = start + timedelta(minutes=random.randint(0, 60 * 24 * 730))
        cust = "" if random.random() < 0.1 else f"C{random.randint(1, 200):05d}"  # ~10% guest orders
        orders.append([oid, cust, ts.isoformat(timespec="seconds"),
                       random.choice(["own_store", "marketplace"]),
                       random.choice(["placed", "paid", "shipped", "delivered", "cancelled"]),
                       random.choice(["0", "0", "10.00", "25.50"]), random.choice(["0", "14.99"]),
                       (ts + timedelta(days=3)).date().isoformat()])
        for n in range(1, random.randint(1, 4) + 1):
            lines.append([oid, n, f"SKU-{random.randint(1, 2000):04d}", random.randint(1, 3),
                          f"{random.uniform(9, 1500):.2f}", "0"])

    # Deliberate defects
    orders.append(list(orders[0]))                                  # DUPLICATE_ORDER
    orders[5][4] = "sent"                                           # INVALID_STATUS
    orders[6][2] = ""                                               # MISSING_REQUIRED
    orders[7][2] = "31/02/2025"                                     # INVALID_VALUE
    lines.append(["O999999", 1, "SKU-0001", 1, "99.00", "0"])       # ORPHAN_LINE
    lines.append(["O000010", 1, "SKU-0002", 1, "99.00", "0"])       # DUPLICATE_LINE
    lines.append(["O000011", 9, "SKU-0003", 0, "99.00", "0"])       # INVALID_VALUE (quantity 0)
    lines.append(["O000012", 9, "SKU-0004", 1, "-5.00", "0"])       # INVALID_VALUE (negative price)

    write("orders.csv", ["order_id", "customer_id", "order_ts", "channel", "status",
                         "order_discount", "shipping_fee", "promised_delivery"], orders)
    write("order_lines.csv", ["order_id", "line_no", "sku", "quantity", "unit_price", "line_discount"], lines)
    print(f"Written to {OUT}: {len(customers)} customers, {len(orders)} orders, {len(lines)} order lines")


if __name__ == "__main__":
    main()
