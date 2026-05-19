import pandas as pd
import numpy as np
from database import run_query
import streamlit as st

def get_unique_cities():
    query = 'SELECT DISTINCT "City_Name" FROM weather ORDER BY "City_Name"'
    df = run_query(query)
    return df["City_Name"].tolist() if not df.empty else []

def get_unique_weather_conditions():
    query = 'SELECT DISTINCT "Weather_Description" FROM weather ORDER BY "Weather_Description"'
    df = run_query(query)
    return df["Weather_Description"].tolist() if not df.empty else []

def get_date_range():
    query = 'SELECT MIN("Time") as min_t, MAX("Time") as max_t FROM weather'
    df = run_query(query)
    if not df.empty:
        return df["min_t"].min(), df["max_t"].max()
    return None, None

def get_main_data(cities=None, date_range=None, temp_range=None, conditions=None):
    """Fetch filtered main data."""
    query = 'SELECT * FROM weather WHERE 1=1'
    params = {}
    
    if cities:
        query += ' AND "City_Name" IN %(cities)s'
        params['cities'] = tuple(cities)
    
    if date_range and len(date_range) == 2:
        query += ' AND "Time"::date BETWEEN %(start_date)s AND %(end_date)s'
        params['start_date'] = date_range[0]
        params['end_date'] = date_range[1]
    
    if temp_range:
        query += ' AND "Temperature" BETWEEN %(min_temp)s AND %(max_temp)s'
        params['min_temp'] = temp_range[0]
        params['max_temp'] = temp_range[1]
        
    if conditions:
        query += ' AND "Weather_Description" IN %(conditions)s'
        params['conditions'] = tuple(conditions)
        
    query += ' ORDER BY "Time" DESC'
    return run_query(query, params)

def get_kpi_metrics(cities=None, date_range=None):
    """Calculate KPI metrics."""
    # Base filters
    where_clause = "WHERE 1=1"
    params = {}
    if cities:
        where_clause += ' AND "City_Name" IN %(cities)s'
        params['cities'] = tuple(cities)
    if date_range and len(date_range) == 2:
        where_clause += ' AND "Time"::date BETWEEN %(start_date)s AND %(end_date)s'
        params['start_date'] = date_range[0]
        params['end_date'] = date_range[1]

    # Total Records
    q_total = f'SELECT COUNT(*) as count FROM weather {where_clause}'
    total_records = run_query(q_total, params)["count"].iloc[0]

    # Total Cities
    q_cities = f'SELECT COUNT(DISTINCT "City_Name") as count FROM weather {where_clause}'
    total_cities = run_query(q_cities, params)["count"].iloc[0]

    # Latest Avg Temperature
    q_latest_avg = f"""
        SELECT AVG("Temperature") as avg_temp 
        FROM weather 
        {where_clause} 
        AND "Time" = (SELECT MAX("Time") FROM weather)
    """
    latest_avg_temp = run_query(q_latest_avg, params)["avg_temp"].iloc[0]

    # Max/Min Today
    q_today_stats = f"""
        SELECT MAX("Temperature") as max_temp, MIN("Temperature") as min_temp 
        FROM weather 
        {where_clause} 
        AND "Time"::date = (SELECT MAX("Time")::date FROM weather)
    """
    today_stats = run_query(q_today_stats, params)
    max_temp_today = today_stats["max_temp"].iloc[0]
    min_temp_today = today_stats["min_temp"].iloc[0]

    # Data Freshness
    q_freshness = 'SELECT MAX("Time") as last_update FROM weather'
    last_update = run_query(q_freshness)["last_update"].iloc[0]

    return {
        "total_records": total_records,
        "total_cities": total_cities,
        "latest_avg_temp": latest_avg_temp,
        "max_temp_today": max_temp_today,
        "min_temp_today": min_temp_today,
        "last_update": last_update
    }

@st.cache_data(ttl=300)
def fetch_trend_metrics(cities=None, date_range=None, aggregation='Hourly', **kwargs):
    """Fetch and process data for trend analysis with dynamic rolling window."""
    window = kwargs.get('window', 3)
    group_col = 'date_trunc(\'hour\', "Time")' if aggregation == 'Hourly' else 'DATE("Time")'
    
    query = f"""
        SELECT {group_col} as time_bucket, 
               "City_Name", 
               AVG("Temperature") as avg_temp
        FROM weather
        WHERE 1=1
    """
    params = {}
    if cities:
        query += ' AND "City_Name" IN %(cities)s'
        params['cities'] = tuple(cities)
    if date_range and len(date_range) == 2:
        query += ' AND "Time"::date BETWEEN %(start_date)s AND %(end_date)s'
        params['start_date'] = date_range[0]
        params['end_date'] = date_range[1]
        
    query += f' GROUP BY time_bucket, "City_Name" ORDER BY time_bucket ASC'
    df = run_query(query, params)
    
    if not df.empty:
        # Sort values explicitly before rolling calculations
        df = df.sort_values(['City_Name', 'time_bucket'])
        # Calculate rolling average
        df['rolling_avg'] = df.groupby('City_Name')['avg_temp'].transform(
            lambda x: x.rolling(window=window, min_periods=1).mean()
        )
        # Calculate volatility (rolling std)
        df['volatility'] = df.groupby('City_Name')['avg_temp'].transform(
            lambda x: x.rolling(window=window, min_periods=window).std()
        )
        
    return df

@st.cache_data(ttl=300)
def get_advanced_insights(cities=None, **kwargs):
    """Fetch data for heatmap and perform hardened anomaly detection."""
    threshold = kwargs.get('threshold', 2.0)
    query = """
        SELECT DATE("Time") as date, "City_Name", AVG("Temperature") as avg_temp
        FROM weather
        WHERE 1=1
    """
    params = {}
    if cities:
        query += ' AND "City_Name" IN %(cities)s'
        params['cities'] = tuple(cities)
        
    query += ' GROUP BY date, "City_Name" ORDER BY date ASC'
    df = run_query(query, params)
    
    if not df.empty:
        # Per-city Z-score calculation with std check
        df = df.copy() # Avoid fragmentation
        df['mean'] = df.groupby('City_Name')['avg_temp'].transform('mean')
        df['std'] = df.groupby('City_Name')['avg_temp'].transform('std').fillna(0)
        
        # Calculate Z-score safely
        df['z_score'] = np.where(
            df['std'] > 0, 
            (df['avg_temp'] - df['mean']) / df['std'], 
            0
        )
        df['is_anomaly'] = df['z_score'].abs() > threshold
        
    return df

def get_top_bottom_records(cities=None, n=5):
    """Hottest and Coldest timestamps."""
    where_clause = "WHERE 1=1"
    params = {'n': n}
    if cities:
        where_clause += ' AND "City_Name" IN %(cities)s'
        params['cities'] = tuple(cities)
        
    hottest_q = f'SELECT "Time", "City_Name", "Temperature" FROM weather {where_clause} ORDER BY "Temperature" DESC LIMIT %(n)s'
    coldest_q = f'SELECT "Time", "City_Name", "Temperature" FROM weather {where_clause} ORDER BY "Temperature" ASC LIMIT %(n)s'
    
    return run_query(hottest_q, params), run_query(coldest_q, params)


# ── Analytics Layer Queries (use pre-aggregated tables) ──────────────────────

@st.cache_data(ttl=300)
def get_daily_summary(cities=None, date_range=None):
    """Fetch weather_daily_summary for heatmap and daily bar charts."""
    query = "SELECT * FROM weather_daily_summary WHERE 1=1"
    params = {}
    if cities:
        query += " AND city_name IN %(cities)s"
        params["cities"] = tuple(cities)
    if date_range and len(date_range) == 2:
        query += " AND date BETWEEN %(start_date)s AND %(end_date)s"
        params["start_date"] = date_range[0]
        params["end_date"] = date_range[1]
    query += " ORDER BY date ASC"
    return run_query(query, params)


@st.cache_data(ttl=300)
def get_city_statistics(cities=None):
    """Fetch weather_city_statistics for city-level analytics."""
    query = "SELECT * FROM weather_city_statistics WHERE 1=1"
    params = {}
    if cities:
        query += " AND city_name IN %(cities)s"
        params["cities"] = tuple(cities)
    query += " ORDER BY avg_temperature DESC"
    return run_query(query, params)


@st.cache_data(ttl=300)
def get_city_comparison(city_a, city_b, date_range=None):
    """Fetch temperature-over-time data for two cities, for comparison chart."""
    query = """
        SELECT date, city_name, avg_temperature
        FROM weather_daily_summary
        WHERE city_name IN %(cities)s
    """
    params = {"cities": (city_a, city_b)}
    if date_range and len(date_range) == 2:
        query += " AND date BETWEEN %(start_date)s AND %(end_date)s"
        params["start_date"] = date_range[0]
        params["end_date"] = date_range[1]
    query += " ORDER BY date ASC"
    return run_query(query, params)
