CREATE OR REPLACE VIEW `evchargers-484609.dbt_prod_marts.fact_latest_status` AS
SELECT
    charger_id,
    status,
    voltage,
    current_load_kw,
    ingest_timestamp as last_updated_at
FROM `evchargers-484609.raw_layer.realtime_status`
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY charger_id 
    ORDER BY last_updated_at DESC
) = 1