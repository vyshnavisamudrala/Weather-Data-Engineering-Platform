-- Compute Weather Daily Summary
INSERT INTO weather_daily_summary (date, city_name, avg_temperature, max_temperature, min_temperature, record_count)
SELECT 
    DATE("Time") as date, 
    "City_Name" as city_name, 
    AVG("Temperature") as avg_temperature, 
    MAX("Temperature") as max_temperature, 
    MIN("Temperature") as min_temperature, 
    COUNT(*) as record_count
FROM weather
GROUP BY DATE("Time"), "City_Name"
ON CONFLICT (date, city_name) 
DO UPDATE SET 
    avg_temperature = EXCLUDED.avg_temperature,
    max_temperature = EXCLUDED.max_temperature,
    min_temperature = EXCLUDED.min_temperature,
    record_count = EXCLUDED.record_count;

-- Compute City Statistics
TRUNCATE TABLE weather_city_statistics;
INSERT INTO weather_city_statistics (city_name, avg_temperature, max_temperature, min_temperature, std_temperature, total_records)
SELECT 
    "City_Name" as city_name, 
    AVG("Temperature") as avg_temperature, 
    MAX("Temperature") as max_temperature, 
    MIN("Temperature") as min_temperature, 
    STDDEV("Temperature") as std_temperature, 
    COUNT(*) as total_records
FROM weather
GROUP BY "City_Name";
