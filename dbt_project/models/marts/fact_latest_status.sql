{{ config(materialized='view') }}

SELECT
    charger_id,
    status, 
    voltage,
    current_load_kw,
    last_updated_at,
FROM evchargers-484609.raw_layer.realtime_status 
-- Keep only the latest row:
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY charger_id 
    ORDER BY last_updated_at DESC
) = 1