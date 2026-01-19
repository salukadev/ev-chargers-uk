{% snapshot chargers_snapshot %}

{{
    config(
      target_schema='snapshots',
      unique_key='charger_id',
      strategy='check',
      check_cols=['operator_name', 'connector_count', 'payment_method']
    )
}}

SELECT * FROM {{ ref('stg_chargers') }}

{% endsnapshot %}