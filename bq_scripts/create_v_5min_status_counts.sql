CREATE OR REPLACE VIEW `evchargers-484609.dbt_prod_marts.v_5min_status_counts`
AS

WITH bucketed_data AS (
    SELECT
        -- Floor timestamp to the nearest 300 seconds (5 mins)
        TIMESTAMP_SECONDS(
            DIV(UNIX_SECONDS(event_timestamp), 300) * 300
        ) AS report_timestamp,
        
        status,
        charger_id

    FROM `evchargers-484609.raw_layer.realtime_status`
    WHERE event_timestamp IS NOT NULL
)

SELECT
    report_timestamp,
    status,
    COUNT(DISTINCT charger_id) AS charger_count

FROM bucketed_data
GROUP BY 1, 2
ORDER BY 1 DESC;