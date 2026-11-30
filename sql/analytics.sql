-- 1. Daily weather summary
SELECT
    CAST(observation_time AS DATE) AS weather_date,
    location_name,
    AVG(temperature_c) AS avg_temperature_c,
    MIN(temperature_c) AS min_temperature_c,
    MAX(temperature_c) AS max_temperature_c,
    AVG(humidity_pct) AS avg_humidity_pct,
    SUM(precipitation_mm) AS total_precipitation_mm
FROM dbo.WeatherHourly
GROUP BY CAST(observation_time AS DATE), location_name
ORDER BY weather_date;

-- 2. Hourly temperature trend
SELECT observation_time, temperature_c, humidity_pct
FROM dbo.WeatherHourly
WHERE location_name = 'Bengaluru'
ORDER BY observation_time;

-- 3. Wind speed by day
SELECT
    CAST(observation_time AS DATE) AS weather_date,
    AVG(wind_speed_kmh) AS avg_wind_kmh,
    MAX(wind_speed_kmh) AS max_wind_kmh
FROM dbo.WeatherHourly
GROUP BY CAST(observation_time AS DATE)
ORDER BY weather_date;
