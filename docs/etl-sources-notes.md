# ETL: how we load the three sources (Sprint 0 notes)

| | |
|---|---|
| **Author** | Dinmukhammed Abdullayev |
| **Areas** | 4 (ETL/ELT), 5 (Warehouse and SQL) |
| **Status** | Draft for discussion |
| **Related to** | ADR-002 (Python ETL + SQL core/mart), `docs/architecture/data-lineage.md`, US-06, US-07, FR-03 |

Items marked **[check]** are assumptions to confirm with the team.

## 1. General approach

- Follows ADR-002: Python extracts and validates, then writes valid rows to `staging` and invalid rows to `staging.reject_log`. SQL builds `core` and `mart` later.
- Every run gets a `batch_id`. One row per run goes to `staging.load_log`: source, start time, end time, rows read, rows loaded, rows rejected, status.
- Every staging row keeps `batch_id`, `source_file` (or `source_table`) and `loaded_at`.
- Loads are idempotent: re-running the same batch does not create duplicates (delete-and-reload by `batch_id`, or a unique business key) **[check]**.
- Bulk insert with `COPY` or `execute_values`, as ADR-002 says, so 100,000+ orders and 1M+ events load fast.
- Credentials come from `.env` (not in Git). No data files in Git.

## 2. The three sources

| | Orders (shop database) | Web events | Stock and prices (ERP) |
|---|---|---|---|
| **Format** | Database tables (in our project: generator output, CSV or a source DB) **[check]** | JSON (batches or JSON Lines) | CSV exports |
| **Volume** | ≥ 100,000 orders over 24 months, plus order lines and customers | ≥ 1,000,000 events (Sprint 2) | Daily stock snapshot per SKU and warehouse; price list with changes over time |
| **Extraction** | Full load in Sprint 1; later incremental by `updated_at` or order date **[check]** | Read file by file; track already loaded files | Read the latest file per day; keep every snapshot date |
| **Staging tables** | `raw_orders`, `raw_order_lines`, `raw_customers` | `raw_web_events` | `raw_stock_snapshots`, `raw_purchase_prices` |
| **Sprint** | Sprint 1 (US-07) | Sprint 2 | Sprint 2 |

## 3. Validation rules and reject reasons

Rows that fail go to `staging.reject_log` with: `batch_id`, source, record key, `reject_reason`, raw row (as JSON), `rejected_at`.

**Orders (Sprint 1)**
- `DUPLICATE_ORDER` — same order ID appears more than once.
- `INVALID_STATUS` — status is not one of: placed, paid, shipped, delivered, cancelled.
- `UNKNOWN_SKU` — SKU in an order line does not exist in the product master.
- `MISSING_REQUIRED` — empty order ID, customer ID, date or quantity.
- `INVALID_VALUE` — quantity ≤ 0, negative price, or a date outside the 24-month range.
- `ORPHAN_LINE` — order line without its order.

**Web events (Sprint 2)**
- Broken JSON, missing `event_id` or timestamp, unknown event type, duplicate `event_id`.

**Stock and prices (Sprint 2)**
- `MISSING_COST` — no purchase price for a SKU.
- Unknown SKU or warehouse, negative stock, overlapping price periods for the same SKU.

## 4. Special cases from the interviews

- **Kits (bundles):** one order line can be one kit made of 3 SKUs. Staging keeps the line as it arrives; the split into SKUs happens in `core` **[check]**.
- **Split shipments:** one order can ship in several parcels from warehouses A and B. Parcel data comes with carrier data in Sprint 2.
- **Purchase price changes over time:** prices are stored with valid-from dates, so `core` can build `dim_product_scd2` and value COGS by order date (ADR-003).
- **B2B/B2C and guest customers:** kept as attributes in `raw_customers`; guests may have no customer ID **[check]**.
- **Returns with reasons and promised delivery date:** loaded with orders if the generator provides them, otherwise in Sprint 2 **[check]**.

## 5. Load order

1. Master data (products, customers) — needed to check SKUs and customers.
2. Orders, then order lines.
3. Later (Sprint 2): stock and prices, then web events.

## 6. Open questions for the team

1. In what form does the generator produce orders: CSV files, or does it write straight into a source database? **[check]**
2. Do we keep the full raw row in `reject_log` as JSON, or only the key and the reason?
3. Should a rejected order also reject all its order lines?
4. Incremental loading: by date, by `updated_at`, or always a full reload in this project?
