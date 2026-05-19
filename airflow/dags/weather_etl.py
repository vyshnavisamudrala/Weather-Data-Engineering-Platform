"""
This DAG is for the extraction, transformation, and loading (ETL) of weather data.
The data is fetched from the OpenWeatherMap API and stored in a PostgreSQL database.

The ETL process runs every 5 minutes (as per the schedule_interval parameter).
The process consists of the following steps:

1. Creating and updating the analytics layer tables in the PostgreSQL database if they don't exist.
2. Creating a temporary 'weather_temp' table for the current run.
3. Fetching and validating weather data for selected cities from the OpenWeatherMap API.
4. Merging the validated data into the main 'weather' table.
5. Computing daily summaries and city-level statistics for BI dashboards.
"""

import datetime
import pendulum
import os
import logging

from airflow.decorators import dag, task
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.providers.http.hooks.http import HttpHook

@dag(
    dag_id="weather-etl",
    schedule_interval="*/5 * * * *",
    start_date=pendulum.datetime(2023, 1, 1, tz="UTC"),
    catchup=False,
    dagrun_timeout=datetime.timedelta(minutes=5),
    doc_md=__doc__,
)
def WeatherETL():
    # Task to create the main weather and analytics tables
    create_tables = PostgresOperator(
        task_id="create_tables",
        postgres_conn_id="weather_pg_conn",
        sql="""
            CREATE TABLE IF NOT EXISTS weather (
                "Time" TIMESTAMP,
                "City_Name" TEXT,
                "Weather_Description" TEXT,
                "Temperature" FLOAT,
                PRIMARY KEY ("Time", "City_Name")
            );
            
            CREATE TABLE IF NOT EXISTS weather_daily_summary (
                date DATE,
                city_name TEXT,
                avg_temperature FLOAT,
                max_temperature FLOAT,
                min_temperature FLOAT,
                record_count INTEGER,
                PRIMARY KEY (date, city_name)
            );

            CREATE TABLE IF NOT EXISTS weather_city_statistics (
                city_name TEXT PRIMARY KEY,
                avg_temperature FLOAT,
                max_temperature FLOAT,
                min_temperature FLOAT,
                std_temperature FLOAT,
                total_records INTEGER
            );
        """,
    )

    create_weather_temp_table = PostgresOperator(
        task_id="create_weather_temp_table",
        postgres_conn_id="weather_pg_conn",
        sql="""
            DROP TABLE IF EXISTS weather_temp;
            CREATE TABLE weather_temp (
                "Time" TIMESTAMP,
                "City_Name" TEXT,
                "Weather_Description" TEXT,
                "Temperature" FLOAT,
                PRIMARY KEY ("Time", "City_Name")
            );""",
    )

    def validate_weather_data(data):
        """Reusable validation function for weather data."""
        if data['Temperature'] is None:
            logging.warning(f"Validation failed: Temperature is NULL for {data['City_Name']}")
            return False
        if not (-50 <= data['Temperature'] <= 60):
            logging.warning(f"Validation failed: Temperature {data['Temperature']} out of bounds for {data['City_Name']}")
            return False
        if not data['City_Name']:
            logging.warning(f"Validation failed: City Name is empty")
            return False
        if data['Weather_Description'] is None:
            logging.warning(f"Validation failed: Weather Description is NULL for {data['City_Name']}")
            return False
        return True

    @task
    def get_data():
        cities = ["Papendrecht","Dordrecht","Sliedrecht", "Alblasserdam", "Zwijndrecht", 
                "Hendrik-Ido-Ambacht", "Ridderkerk", "Rotterdam", "Barendrecht", 
                "Amsterdam","Breda,nl", "Tilburg"]

        api_key = os.getenv("OPENWEATHERMAP_API_KEY")
        if not api_key:
            raise Exception("Missing OPENWEATHERMAP_API_KEY environment variable")
        
        http_hook = HttpHook(method='GET', http_conn_id='openweathermap_conn_id')
        postgres_hook = PostgresHook(postgres_conn_id="weather_pg_conn")
        conn = postgres_hook.get_conn()
        cur = conn.cursor()

        for city in cities:
            try:
                endpoint = f"/data/2.5/weather?q={city}&appid={api_key}&units=metric"
                response = http_hook.run(endpoint)
                data = response.json()
                
                # Extract relevant data
                time = datetime.datetime.utcfromtimestamp(data['dt'])
                timezone_offset = datetime.timedelta(seconds=data['timezone'])
                local_time = time + timezone_offset
                city_name = data['name']
                weather_description = ", ".join([weather['description'] for weather in data['weather']])
                temperature = data['main']['temp']

                weather_record = {
                    "Time": local_time,
                    "City_Name": city_name,
                    "Weather_Description": weather_description,
                    "Temperature": temperature
                }

                # Data Quality Check
                if validate_weather_data(weather_record):
                    insert_sql = """
                        INSERT INTO weather_temp ("Time", "City_Name", "Weather_Description", "Temperature")
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT ("Time", "City_Name") DO NOTHING;
                    """
                    cur.execute(insert_sql, (local_time, city_name, weather_description, temperature))
                else:
                    logging.info(f"Skipping invalid record for {city_name}")

            except Exception as e:
                logging.error(f"Error fetching data for {city}: {e}")
                continue

        conn.commit()

    @task
    def merge_data():
        query = """
            INSERT INTO weather ("Time", "City_Name", "Weather_Description", "Temperature")
            SELECT DISTINCT "Time", "City_Name", "Weather_Description", "Temperature"
            FROM weather_temp
            ON CONFLICT ("Time", "City_Name")
            DO UPDATE SET
                "Weather_Description" = EXCLUDED."Weather_Description",
                "Temperature" = EXCLUDED."Temperature";
        """
        postgres_hook = PostgresHook(postgres_conn_id="weather_pg_conn")
        postgres_hook.run(query)

    @task
    def compute_daily_summary():
        query = """
            INSERT INTO weather_daily_summary (date, city_name, avg_temperature, max_temperature, min_temperature, record_count)
            SELECT DATE("Time") as date, "City_Name" as city_name, AVG("Temperature"), MAX("Temperature"), MIN("Temperature"), COUNT(*)
            FROM weather
            GROUP BY DATE("Time"), "City_Name"
            ON CONFLICT (date, city_name) DO UPDATE SET 
                avg_temperature = EXCLUDED.avg_temperature,
                max_temperature = EXCLUDED.max_temperature,
                min_temperature = EXCLUDED.min_temperature,
                record_count = EXCLUDED.record_count;
        """
        postgres_hook = PostgresHook(postgres_conn_id="weather_pg_conn")
        postgres_hook.run(query)

    @task
    def compute_city_statistics():
        query = """
            TRUNCATE TABLE weather_city_statistics;
            INSERT INTO weather_city_statistics (city_name, avg_temperature, max_temperature, min_temperature, std_temperature, total_records)
            SELECT "City_Name", AVG("Temperature"), MAX("Temperature"), MIN("Temperature"), STDDEV("Temperature"), COUNT(*)
            FROM weather
            GROUP BY "City_Name";
        """
        postgres_hook = PostgresHook(postgres_conn_id="weather_pg_conn")
        postgres_hook.run(query)

    [create_tables, create_weather_temp_table] >> get_data() >> merge_data() >> [compute_daily_summary(), compute_city_statistics()]

dag = WeatherETL()
