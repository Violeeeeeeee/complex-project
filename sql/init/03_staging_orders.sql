-- Staging tables for the orders source (US-07).
-- Values are typed but not yet business-validated; invalid rows go to staging.reject_log.
-- Column names are a first draft and must match the generator output (US-01, US-02) [check].

CREATE TABLE IF NOT EXISTS staging.raw_customers (
    customer_id   TEXT        NOT NULL,
    customer_type TEXT,                            -- 'B2B' or 'B2C'
    city          TEXT,
    country       TEXT,
    created_at    TIMESTAMP,
    batch_id      UUID        NOT NULL REFERENCES staging.load_log (batch_id) ON DELETE CASCADE,
    source_file   TEXT,
    loaded_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (customer_id, batch_id)
);

CREATE TABLE IF NOT EXISTS staging.raw_orders (
    order_id          TEXT          NOT NULL,
    customer_id       TEXT,                        -- may be empty for guest orders [check]
    order_ts          TIMESTAMP     NOT NULL,
    channel           TEXT,
    status            TEXT          NOT NULL,      -- placed, paid, shipped, delivered, cancelled
    order_discount    NUMERIC(12,2) DEFAULT 0,
    shipping_fee      NUMERIC(12,2) DEFAULT 0,
    promised_delivery DATE,
    batch_id          UUID          NOT NULL REFERENCES staging.load_log (batch_id) ON DELETE CASCADE,
    source_file       TEXT,
    loaded_at         TIMESTAMPTZ   NOT NULL DEFAULT now(),
    PRIMARY KEY (order_id, batch_id)
);

CREATE TABLE IF NOT EXISTS staging.raw_order_lines (
    order_id    TEXT          NOT NULL,
    line_no     INTEGER       NOT NULL,
    sku         TEXT          NOT NULL,
    quantity    INTEGER       NOT NULL,
    unit_price  NUMERIC(12,2) NOT NULL,
    line_discount NUMERIC(12,2) DEFAULT 0,
    batch_id    UUID          NOT NULL REFERENCES staging.load_log (batch_id) ON DELETE CASCADE,
    source_file TEXT,
    loaded_at   TIMESTAMPTZ   NOT NULL DEFAULT now(),
    PRIMARY KEY (order_id, line_no, batch_id)
);

CREATE INDEX IF NOT EXISTS ix_raw_orders_ts       ON staging.raw_orders (order_ts);
CREATE INDEX IF NOT EXISTS ix_raw_order_lines_sku ON staging.raw_order_lines (sku);
