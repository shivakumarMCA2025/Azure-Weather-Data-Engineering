CREATE TABLE dbo.WeatherHourly
(
    observation_time DATETIME2 NOT NULL,
    location_name VARCHAR(100) NOT NULL,
    temperature_c FLOAT NULL,
    humidity_pct FLOAT NULL,
    precipitation_mm FLOAT NULL,
    wind_speed_kmh FLOAT NULL,
    weather_code INT NULL,
    ingestion_run VARCHAR(20) NOT NULL
);
