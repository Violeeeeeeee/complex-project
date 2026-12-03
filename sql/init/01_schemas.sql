-- Three warehouse layers (ADR-001, ADR-002).
-- staging: raw data as loaded from the sources, plus load and reject logs
-- core:    cleaned and integrated data
-- mart:    star schema for BI (facts and dimensions)

CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS mart;

COMMENT ON SCHEMA staging IS 'Raw source data, load log and reject log';
COMMENT ON SCHEMA core    IS 'Cleaned and integrated data';
COMMENT ON SCHEMA mart    IS 'Star schema for BI';
