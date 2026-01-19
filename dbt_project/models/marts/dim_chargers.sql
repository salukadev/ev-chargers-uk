WITH history AS (
    SELECT * FROM {{ ref('chargers_snapshot') }}
),

gis_logic AS (
    SELECT 
        *,
        ST_GEOGPOINT(longitude, latitude) AS charger_point,
        -- Central London Centroid (Charing Cross)
        ST_GEOGPOINT(-0.1276, 51.5073) AS center_of_london
    FROM history
)

SELECT
    charger_id,
    location_name,
    operator_name,
    connector_count,
    CASE WHEN dbt_valid_to IS NULL THEN TRUE ELSE FALSE END AS is_current_record,
    is_reservable,
    access_restriction,
    address_full,
    latitude,
    longitude,
    last_updated_at

FROM gis_logic
WHERE ST_DWITHIN(charger_point, center_of_london, 5000) -- 5km radius