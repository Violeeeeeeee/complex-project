"""Row validation for the orders source.

Pure functions without database access, so they can be unit-tested.
Each validator returns (clean_rows, rejects). A reject is a dict with
record_key, reject_reason, reject_detail and the raw row.
Reject reasons follow docs/etl-sources-notes.md, section 3.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

VALID_STATUSES = {"placed", "paid", "shipped", "delivered", "cancelled"}
VALID_CUSTOMER_TYPES = {"B2B", "B2C"}

Row = dict[str, str]
Reject = dict[str, Any]


def _reject(key: str | None, reason: str, detail: str, raw: Row) -> Reject:
    return {"record_key": key, "reject_reason": reason, "reject_detail": detail, "raw_record": raw}


def _blank(value: str | None) -> bool:
    return value is None or value.strip() == ""


def _parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.strip())


def _parse_date(value: str) -> date:
    return date.fromisoformat(value.strip())


def _parse_money(value: str | None) -> Decimal:
    if _blank(value):
        return Decimal(0)
    return Decimal(value.strip())  # type: ignore[union-attr]


def validate_customers(rows: list[Row]) -> tuple[list[dict[str, Any]], list[Reject]]:
    clean: list[dict[str, Any]] = []
    rejects: list[Reject] = []
    seen: set[str] = set()
    for raw in rows:
        key = (raw.get("customer_id") or "").strip()
        if not key:
            rejects.append(_reject(None, "MISSING_REQUIRED", "customer_id is empty", raw))
            continue
        if key in seen:
            rejects.append(_reject(key, "DUPLICATE_CUSTOMER", "customer_id appears more than once", raw))
            continue
        ctype = (raw.get("customer_type") or "").strip().upper()
        if ctype not in VALID_CUSTOMER_TYPES:
            rejects.append(_reject(key, "INVALID_VALUE", f"customer_type '{raw.get('customer_type')}'", raw))
            continue
        try:
            created = _parse_ts(raw["created_at"]) if not _blank(raw.get("created_at")) else None
        except ValueError:
            rejects.append(_reject(key, "INVALID_VALUE", f"created_at '{raw.get('created_at')}'", raw))
            continue
        seen.add(key)
        clean.append(
            {
                "customer_id": key,
                "customer_type": ctype,
                "city": (raw.get("city") or "").strip() or None,
                "country": (raw.get("country") or "").strip() or None,
                "created_at": created,
            }
        )
    return clean, rejects


def validate_orders(rows: list[Row]) -> tuple[list[dict[str, Any]], list[Reject]]:
    clean: list[dict[str, Any]] = []
    rejects: list[Reject] = []
    seen: set[str] = set()
    for raw in rows:
        key = (raw.get("order_id") or "").strip()
        if not key or _blank(raw.get("order_ts")) or _blank(raw.get("status")):
            rejects.append(_reject(key or None, "MISSING_REQUIRED", "order_id, order_ts or status is empty", raw))
            continue
        if key in seen:
            rejects.append(_reject(key, "DUPLICATE_ORDER", "order_id appears more than once", raw))
            continue
        status = raw["status"].strip().lower()
        if status not in VALID_STATUSES:
            rejects.append(_reject(key, "INVALID_STATUS", f"status '{raw['status']}'", raw))
            continue
        try:
            order_ts = _parse_ts(raw["order_ts"])
            discount = _parse_money(raw.get("order_discount"))
            shipping = _parse_money(raw.get("shipping_fee"))
            promised = _parse_date(raw["promised_delivery"]) if not _blank(raw.get("promised_delivery")) else None
        except (ValueError, InvalidOperation) as exc:
            rejects.append(_reject(key, "INVALID_VALUE", f"cannot parse value: {exc}", raw))
            continue
        if discount < 0 or shipping < 0:
            rejects.append(_reject(key, "INVALID_VALUE", "negative order_discount or shipping_fee", raw))
            continue
        seen.add(key)
        clean.append(
            {
                "order_id": key,
                "customer_id": (raw.get("customer_id") or "").strip() or None,  # empty = guest order
                "order_ts": order_ts,
                "channel": (raw.get("channel") or "").strip() or None,
                "status": status,
                "order_discount": discount,
                "shipping_fee": shipping,
                "promised_delivery": promised,
            }
        )
    return clean, rejects


def validate_order_lines(
    rows: list[Row], valid_order_ids: set[str]
) -> tuple[list[dict[str, Any]], list[Reject]]:
    clean: list[dict[str, Any]] = []
    rejects: list[Reject] = []
    seen: set[tuple[str, int]] = set()
    for raw in rows:
        order_id = (raw.get("order_id") or "").strip()
        key = f"{order_id}/{(raw.get('line_no') or '').strip()}"
        if not order_id or _blank(raw.get("line_no")) or _blank(raw.get("sku")):
            rejects.append(_reject(key, "MISSING_REQUIRED", "order_id, line_no or sku is empty", raw))
            continue
        try:
            line_no = int(raw["line_no"])
            quantity = int(raw["quantity"])
            unit_price = _parse_money(raw.get("unit_price"))
            line_discount = _parse_money(raw.get("line_discount"))
        except (ValueError, InvalidOperation, KeyError, TypeError) as exc:
            rejects.append(_reject(key, "INVALID_VALUE", f"cannot parse value: {exc}", raw))
            continue
        if quantity <= 0 or unit_price < 0 or line_discount < 0:
            rejects.append(_reject(key, "INVALID_VALUE", "quantity <= 0 or negative price/discount", raw))
            continue
        if order_id not in valid_order_ids:
            rejects.append(_reject(key, "ORPHAN_LINE", "order_id not found among valid orders", raw))
            continue
        if (order_id, line_no) in seen:
            rejects.append(_reject(key, "DUPLICATE_LINE", "order_id + line_no appears more than once", raw))
            continue
        seen.add((order_id, line_no))
        clean.append(
            {
                "order_id": order_id,
                "line_no": line_no,
                "sku": raw["sku"].strip(),
                "quantity": quantity,
                "unit_price": unit_price,
                "line_discount": line_discount,
            }
        )
    return clean, rejects
