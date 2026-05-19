-- weather_daily_summary Table
CREATE TABLE IF NOT EXISTS weather_daily_summary (
    date DATE,
    city_name TEXT,
    avg_temperature FLOAT,
    max_temperature FLOAT,
    min_temperature FLOAT,
    record_count INTEGER,
    PRIMARY KEY (date, city_name)
);

-- weather_city_statistics Table
CREATE TABLE IF NOT EXISTS weather_city_statistics (
    city_name TEXT PRIMARY KEY,
    avg_temperature FLOAT,
    max_temperature FLOAT,
    min_temperature FLOAT,
    std_temperature FLOAT,
    total_records INTEGER
);
