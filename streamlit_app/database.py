import pandas as pd
import streamlit as st
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from config import DB_CONFIG

@st.cache_resource
def get_db_engine():
    """Create and cache the SQLAlchemy engine."""
    user = DB_CONFIG["user"]
    password = quote_plus(DB_CONFIG["password"])
    host = DB_CONFIG["host"]
    port = DB_CONFIG["port"]
    database = DB_CONFIG["database"]
    
    connection_string = f"postgresql://{user}:{password}@{host}:{port}/{database}"
    return create_engine(connection_string)

@st.cache_data(ttl=300)  # Cache for 5 minutes
def run_query(query, params=None):
    """Run a SQL query and return a pandas DataFrame."""
    engine = get_db_engine()
    try:
        with engine.connect() as conn:
            df = pd.read_sql(query, conn, params=params)
        return df
    except Exception as e:
        st.error(f"Database Query Error: {e}")
        return pd.DataFrame()
