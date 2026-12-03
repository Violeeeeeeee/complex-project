"""Unit tests for orders validation (US-07). No database needed: uv run pytest tests/test_etl"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "etl" / "orders"))

from validation import validate_customers, validate_order_lines, validate_orders


def order(**kw):
    row = {"order_id": "O1", "customer_id": "C1", "order_ts": "2025-03-01T10:00:00", "channel": "own_store",
           "status": "paid", "order_discount": "0", "shipping_fee": "0", "promised_delivery": "2025-03-04"}
    row.update(kw)
    return row


def line(**kw):
    row = {"order_id": "O1", "line_no": "1", "sku": "SKU-1", "quantity": "1", "unit_price": "10.00",
           "line_discount": "0"}
    row.update(kw)
    return row


def reasons(rejects):
    return [r["reject_reason"] for r in rejects]


def test_valid_order_passes():
    clean, rejects = validate_orders([order()])
    assert len(clean) == 1 and rejects == []


def test_duplicate_order_rejected():
    clean, rejects = validate_orders([order(), order()])
    assert len(clean) == 1 and reasons(rejects) == ["DUPLICATE_ORDER"]


def test_invalid_status_rejected():
    _, rejects = validate_orders([order(status="sent")])
    assert reasons(rejects) == ["INVALID_STATUS"]


def test_missing_timestamp_rejected():
    _, rejects = validate_orders([order(order_ts="")])
    assert reasons(rejects) == ["MISSING_REQUIRED"]


def test_bad_date_rejected():
    _, rejects = validate_orders([order(order_ts="31/02/2025")])
    assert reasons(rejects) == ["INVALID_VALUE"]


def test_guest_order_allowed():
    clean, _ = validate_orders([order(customer_id="")])
    assert clean[0]["customer_id"] is None


def test_orphan_line_rejected():
    _, rejects = validate_order_lines([line(order_id="O404")], valid_order_ids={"O1"})
    assert reasons(rejects) == ["ORPHAN_LINE"]


def test_zero_quantity_rejected():
    _, rejects = validate_order_lines([line(quantity="0")], valid_order_ids={"O1"})
    assert reasons(rejects) == ["INVALID_VALUE"]


def test_duplicate_line_rejected():
    clean, rejects = validate_order_lines([line(), line()], valid_order_ids={"O1"})
    assert len(clean) == 1 and reasons(rejects) == ["DUPLICATE_LINE"]


def test_every_reject_has_reason():
    rows = [order(), order(), order(order_id="O2", status="x"), order(order_id="O3", order_ts="")]
    clean, rejects = validate_orders(rows)
    assert len(clean) + len(rejects) == len(rows)
    assert all(r["reject_reason"] for r in rejects)


def test_invalid_customer_type_rejected():
    _, rejects = validate_customers([{"customer_id": "C1", "customer_type": "VIP", "created_at": ""}])
    assert reasons(rejects) == ["INVALID_VALUE"]
