import streamlit as st
import pandas as pd
import time
from datetime import datetime

# Import modular components
from config import PAGE_TITLE, PAGE_ICON, LAYOUT, CUSTOM_CSS
from queries import (
    get_main_data, get_kpi_metrics, fetch_trend_metrics,
    get_advanced_insights, get_top_bottom_records,
    get_daily_summary, get_city_statistics, get_city_comparison
)
from components.kpi_cards import render_kpi_row
from components.charts import (
    render_temp_distribution, render_weather_breakdown, render_multi_city_trend,
    plot_volatility_metrics, render_heatmap, plot_anomaly_detections, render_geo_map,
    render_daily_summary_heatmap, render_city_temperature_ranking,
    render_city_comparison, render_daily_avg_bar
)
from components.layout import render_sidebar, render_footer

# Page Config
st.set_page_config(page_title=PAGE_TITLE, page_icon=PAGE_ICON, layout=LAYOUT)

# Apply Custom CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Sidebar Filters
filters = render_sidebar()

# Title and Manual Refresh
col_title, col_refresh = st.columns([4, 1])
with col_title:
    st.title(f"{PAGE_ICON} {PAGE_TITLE}")
with col_refresh:
    if st.button("🔄 Manual Refresh"):
        st.cache_data.clear()
        st.rerun()

# --- DATA FETCHING ---
with st.spinner("Analyzing weather data..."):
    main_df = get_main_data(
        cities=filters["cities"],
        date_range=filters["date_range"],
        temp_range=filters["temp_range"],
        conditions=filters["conditions"]
    )
    kpis = get_kpi_metrics(cities=filters["cities"], date_range=filters["date_range"])
    daily_summary_df = get_daily_summary(cities=filters["cities"], date_range=filters["date_range"])
    city_stats_df = get_city_statistics(cities=filters["cities"])

# --- TABS LAYOUT ---
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Executive Overview",
    "📈 Trend Analytics",
    "🧠 Advanced Insights",
    "🌍 Geographic View",
    "🔬 BI Analytics",
    "📋 Data Explorer"
])

# ─────────────────────────────────────────────────────────────────────────────
# 1. Executive Overview
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    st.subheader("Key Performance Indicators")
    render_kpi_row(kpis)
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        render_temp_distribution(main_df)
    with col2:
        render_weather_breakdown(main_df)

    st.markdown("### 🏆 Top Records")
    h_col, c_col = st.columns(2)
    hottest, coldest = get_top_bottom_records(cities=filters["cities"])
    with h_col:
        st.write("🔥 **Hottest 5 Timestamps**")
        st.dataframe(hottest, use_container_width=True)
    with c_col:
        st.write("❄️ **Coldest 5 Timestamps**")
        st.dataframe(coldest, use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
# 2. Trend Analytics
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    st.subheader("Temperature Trend Analysis")

    col_tr1, col_tr2 = st.columns([3, 1])
    with col_tr2:
        window_val = st.slider(
            "Adjust Rolling Window", 2, 10, 3,
            help="Set the period for moving average and volatility calculations."
        )

    trend_df_tab = fetch_trend_metrics(
        cities=filters["cities"],
        date_range=filters["date_range"],
        aggregation=filters["aggregation"],
        window=window_val
    )

    show_rolling = st.checkbox("Show Rolling Average Line", value=True)
    render_multi_city_trend(trend_df_tab, show_rolling=show_rolling)

    st.markdown("---")
    plot_volatility_metrics(trend_df_tab, window_size=window_val)

# ─────────────────────────────────────────────────────────────────────────────
# 3. Advanced Insights
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    st.subheader("Statistical Analysis & Anomaly Detection")

    col_in1, col_in2 = st.columns([3, 1])
    with col_in2:
        threshold_val = st.slider(
            "Anomaly Sensitivity (Z-Score)", 1.5, 3.0, 2.0, 0.1,
            help="Higher values are less sensitive to outliers."
        )

    insights_df_tab = get_advanced_insights(cities=filters["cities"], threshold=threshold_val)

    render_heatmap(insights_df_tab)
    st.markdown("---")
    plot_anomaly_detections(insights_df_tab, threshold=threshold_val)

# ─────────────────────────────────────────────────────────────────────────────
# 4. Geographic View
# ─────────────────────────────────────────────────────────────────────────────
with tab4:
    st.subheader("Worldwide Weather Visualization")
    render_geo_map(main_df)

# ─────────────────────────────────────────────────────────────────────────────
# 5. BI Analytics (NEW — uses pre-aggregated analytics tables)
# ─────────────────────────────────────────────────────────────────────────────
with tab5:
    st.subheader("📊 Business Intelligence Analytics")
    st.caption("All charts in this tab are powered by pre-aggregated warehouse tables for maximum performance.")

    # ── Row 1: Heatmap + City Ranking ────────────────────────────────────────
    st.markdown("### Temperature Heatmap")
    render_daily_summary_heatmap(daily_summary_df)

    st.markdown("---")
    st.markdown("### 🏆 City Temperature Ranking")
    render_city_temperature_ranking(city_stats_df)

    st.markdown("---")

    # ── Row 2: Daily Average Bar ──────────────────────────────────────────────
    st.markdown("### 📅 Daily Average Temperature")
    bar_col1, bar_col2 = st.columns([3, 1])
    with bar_col2:
        all_cities_in_summary = (
            daily_summary_df["city_name"].unique().tolist()
            if not daily_summary_df.empty else []
        )
        city_for_daily = st.selectbox(
            "Filter to a City (optional)",
            options=["All Cities"] + all_cities_in_summary,
            index=0,
            key="daily_bar_city"
        )
    selected_city_daily = None if city_for_daily == "All Cities" else city_for_daily
    render_daily_avg_bar(daily_summary_df, selected_city=selected_city_daily)

    st.markdown("---")

    # ── Row 3: City Comparison Tool ───────────────────────────────────────────
    st.markdown("### 🔀 City Comparison Tool")
    avail_cities = (
        daily_summary_df["city_name"].unique().tolist()
        if not daily_summary_df.empty else ["Amsterdam", "Rotterdam"]
    )
    cmp_col1, cmp_col2 = st.columns(2)
    with cmp_col1:
        city_a = st.selectbox("City A", options=avail_cities, index=0, key="city_cmp_a")
    with cmp_col2:
        remaining = [c for c in avail_cities if c != city_a]
        city_b = st.selectbox("City B", options=remaining, index=0, key="city_cmp_b")

    if city_a and city_b and city_a != city_b:
        comparison_df = get_city_comparison(city_a, city_b, date_range=filters["date_range"])
        render_city_comparison(comparison_df, city_a, city_b)
    else:
        st.warning("Please select two distinct cities to compare.")

# ─────────────────────────────────────────────────────────────────────────────
# 6. Data Explorer
# ─────────────────────────────────────────────────────────────────────────────
with tab6:
    st.subheader("Raw Weather Data Explorer")

    csv = main_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Data as CSV",
        data=csv,
        file_name=f'weather_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
        mime="text/csv",
    )

    st.dataframe(main_df, use_container_width=True)

# Footer
render_footer()

# Auto-refresh Logic (every 5 minutes)
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()

if time.time() - st.session_state.last_refresh > 300:
    st.session_state.last_refresh = time.time()
    st.rerun()
