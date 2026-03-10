
  
  create view "weather_latest"."main"."int_daily_weather_pivot__dbt_tmp" as (
    -- Intermediate model: Pivot weather data to have one row per city per day
-- This creates columns for each weather variable

WITH pivoted_weather AS (
    SELECT 
        city,
        country,
        date,
        MAX(CASE WHEN variable = 'temperature_2m_max' THEN value END) AS temperature_max,
        MAX(CASE WHEN variable = 'temperature_2m_min' THEN value END) AS temperature_min,
        MAX(CASE WHEN variable = 'temperature_2m_mean' THEN value END) AS temperature_mean,
        MAX(CASE WHEN variable = 'precipitation_sum' THEN value END) AS precipitation_sum,
        MAX(CASE WHEN variable = 'precipitation_probability_max' THEN value END) AS precipitation_probability,
        MAX(CASE WHEN variable = 'wind_speed_10m_max' THEN value END) AS wind_speed_max,
        MAX(CASE WHEN variable = 'weather_code' THEN value END) AS weather_code
    FROM "weather_latest"."main"."stg_raw_weather"
    GROUP BY city, country, date
)
SELECT 
    *,
    temperature_max - temperature_min AS temperature_range
FROM pivoted_weather
  );
