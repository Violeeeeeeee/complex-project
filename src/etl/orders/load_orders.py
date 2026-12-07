"""Load orders, order lines and customers from CSV files into staging (US-07).

Run from the repository root (database must be running, see README):

    uv run python src/etl/orders/load_orders.py --input data/sample

The input folder must contain customers.csv, orders.csv and order_lines.csv.
For each file the script:
  1. writes a row to staging.load_log (status 'running');
  2. validates every row; invalid rows go to staging.reject_log with a reason;
  3. deletes rows from an earlier load of the same file (idempotent re-run);
  4. bulk-loads valid rows with COPY;
  5. updates load_log with rows read / loaded / rejected, finish time and status.
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validation import validate_customers, validate_order_lines, validate_orders

Validator = Callable[[list[dict[str, str]]], tuple[list[dict[str, Any]], list[dict[str, Any]]]]

TABLES = {
    "customers": ("staging.raw_customers", ["customer_id", "customer_type", "city", "country", "created_at"]),
    "orders": (
        "staging.raw_orders",
        ["order_id", "customer_id", "order_ts", "channel", "status",
         "order_discount", "shipping_fee", "promised_delivery"],
    ),
    "order_lines": (
        "staging.raw_order_lines",
        ["order_id", "line_no", "sku", "quantity", "unit_price", "line_discount"],
    ),
}


def connect() -> psycopg.Connection:
    load_dotenv()
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_file(conn: psycopg.Connection, source: str, path: Path, validate: Validator) -> list[dict[str, Any]]:
    """Load one CSV file. Returns the clean rows (orders are needed to check order lines)."""
    table, columns = TABLES[source]
    batch_id = uuid.uuid4()
    source_file = path.name

    with conn.transaction():
        conn.execute(
            "INSERT INTO staging.load_log (batch_id, source, source_file) VALUES (%s, %s, %s)",
            (batch_id, source, source_file),
        )

    try:
        raw_rows = read_csv(path)
        clean, rejects = validate(raw_rows)

        with conn.transaction():
            # Idempotency: a re-run of the same file replaces the previous load.
            conn.execute(f"DELETE FROM {table} WHERE source_file = %s", (source_file,))
            with conn.cursor() as cur:
                with cur.copy(f"COPY {table} ({', '.join(columns)}, batch_id, source_file) FROM STDIN") as copy:
                    for row in clean:
                        copy.write_row([row[c] for c in columns] + [batch_id, source_file])
                cur.executemany(
                    "INSERT INTO staging.reject_log "
                    "(batch_id, source, record_key, reject_reason, reject_detail, raw_record) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    [
                        (batch_id, source, r["record_key"], r["reject_reason"], r["reject_detail"],
                         Jsonb(r["raw_record"]))
                        for r in rejects
                    ],
                )
            conn.execute(
                "UPDATE staging.load_log SET finished_at = now(), rows_read = %s, rows_loaded = %s, "
                "rows_rejected = %s, status = 'success' WHERE batch_id = %s",
                (len(raw_rows), len(clean), len(rejects), batch_id),
            )
        print(f"{source:<12} read {len(raw_rows):>7}  loaded {len(clean):>7}  rejected {len(rejects):>5}")
        return clean
    except Exception as exc:
        conn.rollback()
        with conn.transaction():
            conn.execute(
                "UPDATE staging.load_log SET finished_at = now(), status = 'failed', error_message = %s "
                "WHERE batch_id = %s",
                (str(exc)[:1000], batch_id),
            )
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description="Load orders source into staging (US-07).")
    parser.add_argument("--input", default="data/sample", help="folder with customers.csv, orders.csv, order_lines.csv")
    args = parser.parse_args()
    folder = Path(args.input)

    with connect() as conn:
        load_file(conn, "customers", folder / "customers.csv", validate_customers)
        orders = load_file(conn, "orders", folder / "orders.csv", validate_orders)
        valid_ids = {o["order_id"] for o in orders}
        load_file(conn, "order_lines", folder / "order_lines.csv",
                  lambda rows: validate_order_lines(rows, valid_ids))
    print("Done. Details: staging.load_log and staging.reject_log")


if __name__ == "__main__":
    main()
