WITH source AS (
    SELECT * FROM {{ source('raw_layer', 'ev_chargers') }}
),

flattened AS (
    SELECT
        -- 1. Get the standard top-level columns
        id AS charger_id,
        commonName AS location_name,
        lat AS latitude,
        lon AS longitude,
        placeType AS place_type,

        -- 2. FLATTEN THE ARRAY
        -- Basic Text Fields
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'Operator') AS operator_name,
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'Reference') AS operator_reference,
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'Location') AS address_full,
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'Region') AS region,
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'Restrictions') AS access_restriction,
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'PricingUrl') AS pricing_url,
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'PaymentMethods') AS payment_methods,
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'AuthenticationMethods') AS auth_methods,
        (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'ElectricalCharacteristics') AS electrical_characteristics,

        -- CASE 
        --     WHEN LOWER(commonName) LIKE '%taxi-only%' THEN TRUE
        --     ELSE FALSE 
        -- END AS is_taxi_only,

        -- Boolean Fields (Safely cast 'true'/'false' strings to REAL Booleans)
        CAST(
            LOWER((SELECT value FROM UNNEST(additionalProperties) WHERE key = 'IsReservable')) 
            AS BOOL
        ) AS is_reservable,

        -- Integer Fields (Safely cast string numbers to INT64)
        SAFE_CAST(
            (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'ConnectorCount') 
            AS INT64
        ) AS connector_count,

        -- Timestamp Fields (Parsing the specific format TfL uses)
        -- Example: "Jan 14 2026 4:29PM"
        -- We try to parse it, or leave it null if the format changes
        PARSE_TIMESTAMP(
            '%b %d %Y %I:%M%p', 
            (SELECT value FROM UNNEST(additionalProperties) WHERE key = 'LastUpdated')
        ) AS last_updated_at

    FROM source
)

SELECT * FROM flattened
-- Optional: Filter out bad data here
WHERE latitude IS NOT NULL
  AND operator_name IS NOT NULL