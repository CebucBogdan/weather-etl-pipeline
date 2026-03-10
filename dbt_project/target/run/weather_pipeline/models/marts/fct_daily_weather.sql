
  
    
    

    create  table
      "weather_latest"."main"."fct_daily_weather__dbt_tmp"
  
    as (
      -- Fact model: Daily weather metrics
-- This is the main fact table for weather data



SELECT 
    city,
    country,
    date,
    temperature_max,
    temperature_min,
    temperature_mean,
    temperature_range,
    precipitation_sum,
    precipitation_probability,
    wind_speed_max,
    weather_code,
    -- Add weather condition label based on WMO weather codes
    CASE 
        WHEN weather_code = 0 THEN 'Clear sky'
        WHEN weather_code <= 3 THEN 'Partly cloudy'
        WHEN weather_code <= 49 THEN 'Fog'
        WHEN weather_code <= 59 THEN 'Drizzle'
        WHEN weather_code <= 69 THEN 'Rain'
        WHEN weather_code <= 79 THEN 'Snow'
        WHEN weather_code <= 99 THEN 'Thunderstorm'
        ELSE 'Unknown'
    END AS weather_condition
FROM "weather_latest"."main"."int_daily_weather_pivot"
ORDER BY date DESC, city
    );
  
  