
  
    
    

    create  table
      "weather_latest"."main"."rpt_city_comparison__dbt_tmp"
  
    as (
      -- Report model: City comparison metrics
-- Aggregated weather statistics for comparing cities



WITH city_stats AS (
    SELECT 
        city,
        country,
        COUNT(*) AS days_count,
        AVG(temperature_max) AS avg_temperature_max,
        AVG(temperature_min) AS avg_temperature_min,
        AVG(temperature_mean) AS avg_temperature_mean,
        AVG(temperature_range) AS avg_temperature_range,
        SUM(precipitation_sum) AS total_precipitation,
        AVG(precipitation_probability) AS avg_precipitation_probability,
        AVG(wind_speed_max) AS avg_wind_speed,
        MAX(temperature_max) AS max_temperature_recorded,
        MIN(temperature_min) AS min_temperature_recorded
    FROM "weather_latest"."main"."int_daily_weather_pivot"
    GROUP BY city, country
)
SELECT 
    *,
    -- Rank cities by average temperature
    ROW_NUMBER() OVER (ORDER BY avg_temperature_mean DESC) AS temperature_rank,
    -- Calculate heating/cooling degree days (base 18°C)
    SUM(CASE WHEN avg_temperature_mean < 18 THEN 18 - avg_temperature_mean ELSE 0 END) 
        OVER (PARTITION BY city) AS heating_degree_days,
    SUM(CASE WHEN avg_temperature_mean > 18 THEN avg_temperature_mean - 18 ELSE 0 END) 
        OVER (PARTITION BY city) AS cooling_degree_days
FROM city_stats
ORDER BY avg_temperature_mean DESC
    );
  
  