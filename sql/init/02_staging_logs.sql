-- Load log and reject log, used by every ETL run (ADR-002, US-07, FR-03).

CREATE TABLE IF NOT EXISTS staging.load_log (
    batch_id      UUID PRIMARY KEY,
    source        TEXT        NOT NULL,           -- e.g. 'orders', 'web_events', 'erp_stock'
    source_file   TEXT,
    started_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at   TIMESTAMPTZ,
    rows_read     INTEGER     NOT NULL DEFAULT 0,
    rows_loaded   INTEGER     NOT NULL DEFAULT 0,
    rows_rejected INTEGER     NOT NULL DEFAULT 0,
    status        TEXT        NOT NULL DEFAULT 'running'
                  CHECK (status IN ('running', 'success', 'failed')),
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS staging.reject_log (
    reject_id     BIGSERIAL PRIMARY KEY,
    batch_id      UUID        NOT NULL REFERENCES staging.load_log (batch_id) ON DELETE CASCADE,
    source        TEXT        NOT NULL,
    record_key    TEXT,                            -- e.g. order_id or order_id/line_no
    reject_reason TEXT        NOT NULL,            -- e.g. DUPLICATE_ORDER, UNKNOWN_SKU
    reject_detail TEXT,
    raw_record    JSONB,
    rejected_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_reject_log_batch  ON staging.reject_log (batch_id);
CREATE INDEX IF NOT EXISTS ix_reject_log_reason ON staging.reject_log (reject_reason);
