-- US-06 acceptance check: the three schemas and the staging tables exist.
-- Run: docker exec -i gadgetbox-warehouse psql -U gadgetbox -d gadgetbox < sql/check_environment.sql

SELECT schema_name
FROM information_schema.schemata
WHERE schema_name IN ('staging', 'core', 'mart')
ORDER BY schema_name;

SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_schema = 'staging'
ORDER BY table_name;
