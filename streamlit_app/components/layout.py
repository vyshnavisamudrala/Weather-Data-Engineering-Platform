import streamlit as st
import datetime
from queries import get_unique_cities, get_unique_weather_conditions, get_date_range

def render_sidebar():
    """Renders the global sidebar filters."""
    st.sidebar.title("🔍 Filters")
    st.sidebar.markdown("---")
    
    cities = get_unique_cities()
    city_filter = st.sidebar.multiselect("Select Cities", options=cities, default=cities[:3] if len(cities) > 3 else cities)
    
    # Get date range with proper error handling
    min_t, max_t = get_date_range()
    
    # Set default date range values
    if min_t and max_t:
        default_start = min_t.date() if hasattr(min_t, 'date') else min_t
        default_end = max_t.date() if hasattr(max_t, 'date') else max_t
    else:
        # Fallback to last 7 days if no data in database
        default_end = datetime.date.today()
        default_start = default_end - datetime.timedelta(days=7)
    
    date_range = st.sidebar.date_input(
        "Date Range",
        value=(default_start, default_end),
        min_value=min_t.date() if min_t and hasattr(min_t, 'date') else None,
        max_value=max_t.date() if max_t and hasattr(max_t, 'date') else None
    )
    
    temp_range = st.sidebar.slider("Temperature Range (°C)", -20.0, 50.0, (0.0, 40.0))
    
    conditions = get_unique_weather_conditions()
    condition_filter = st.sidebar.multiselect("Weather Conditions", options=conditions)
    
    aggregation = st.sidebar.selectbox("Aggregation Level", options=["Hourly", "Daily"])
    
    st.sidebar.markdown("---")
    st.sidebar.info("💡 Pro Tip: Filters update automatically across all tabs.")
    
    return {
        "cities": city_filter,
        "date_range": date_range,
        "temp_range": temp_range,
        "conditions": condition_filter,
        "aggregation": aggregation
    }

def render_footer():
    """Renders the dashboard footer."""
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #8B949E; padding: 20px;">
            <p>© 2026 Weather Intelligence BI | Professional ETL Pipeline</p>
            <p>Data refreshed every 5 minutes from OpenWeatherMap API</p>
        </div>
        """,
        unsafe_allow_html=True
    )
