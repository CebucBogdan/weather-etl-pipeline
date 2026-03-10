-- Staging model: Clean and prepare raw weather data
-- This model selects from the raw_weather table and prepares it for transformation

SELECT 
    city,
    country,
    timestamp::DATE AS date,
    latitude,
    longitude,
    variable,
    value,
    unit,
    created_at
FROM {{ source('raw', 'raw_weather') }}
WHERE value IS NOT NULL
