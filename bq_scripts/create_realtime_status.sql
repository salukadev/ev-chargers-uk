CREATE OR REPLACE TABLE `evchargers-484609.raw_layer.realtime_status` (
    charger_id STRING,
    status STRING,
    current_load_kw FLOAT64,
    voltage INT64,
    event_timestamp TIMESTAMP,
    
    -- Metadata Columns (Required for 'Write Metadata' subscriptions)
    subscription_name STRING,
    message_id STRING,
    publish_time TIMESTAMP,
    attributes STRING, -- This stores extra attributes as a JSON-like string
    ingest_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(event_timestamp);