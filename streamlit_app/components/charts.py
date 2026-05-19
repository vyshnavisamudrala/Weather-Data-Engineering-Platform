import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import numpy as np
from config import CITY_COORDINATES


# ── Shared Theme Helper ───────────────────────────────────────────────────────

def apply_dark_theme(fig):
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E0E0E0', family='Inter, sans-serif'),
        title=dict(font=dict(size=18, color='#F0F6FC')),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            title_font=dict(color='#ADB5BD'),
            tickfont=dict(color='#8B949E')
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='#30363D',
            zeroline=False,
            title_font=dict(color='#ADB5BD'),
            tickfont=dict(color='#8B949E')
        ),
        legend=dict(
            bgcolor='rgba(0,0,0,0)',
            font=dict(color='#ADB5BD')
        ),
        margin=dict(l=20, r=20, t=60, b=40)
    )
    return fig


# ── Existing Charts (preserved) ───────────────────────────────────────────────

def render_temp_distribution(df):
    """Temperature distribution histogram from raw weather data."""
    if df.empty:
        st.info("No data available for distribution chart.")
        return
    fig = px.histogram(
        df, x="Temperature", nbins=20,
        title="🌡️ Temperature Distribution",
        color_discrete_sequence=['#58A6FF'],
        opacity=0.75,
        marginal="rug",
        labels={"Temperature": "Temperature (°C)"}
    )
    fig.update_traces(marker_line_width=0.5, marker_line_color='#1f6feb')
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def render_weather_breakdown(df):
    if df.empty:
        st.info("No data available for weather breakdown.")
        return
    counts = df["Weather_Description"].value_counts().reset_index()
    counts.columns = ["Weather", "Count"]
    fig = px.bar(
        counts, x="Weather", y="Count",
        title="☁️ Weather Condition Breakdown",
        color="Weather",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def render_multi_city_trend(df, show_rolling=False):
    if df.empty:
        st.info("No trend data available.")
        return
    fig = go.Figure()
    for city in df["City_Name"].unique():
        city_df = df[df["City_Name"] == city]
        fig.add_trace(go.Scatter(
            x=city_df["time_bucket"], y=city_df["avg_temp"],
            mode='lines', name=city,
            line=dict(width=2)
        ))
        if show_rolling:
            fig.add_trace(go.Scatter(
                x=city_df["time_bucket"], y=city_df["rolling_avg"],
                mode='lines', name=f"{city} (Roll Avg)",
                line=dict(dash='dash', width=1)
            ))
    fig.update_layout(title="📈 Temperature Trends Over Time", hovermode="x unified")
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def render_heatmap(df):
    """Render daily heatmap from advanced_insights data (City vs Date)."""
    if df.empty:
        st.info("No data available for heatmap.")
        return
    pivot_df = df.pivot(index="City_Name", columns="date", values="avg_temp")
    fig = px.imshow(
        pivot_df,
        color_continuous_scale='RdBu_r',
        title="🗺️ Temperature Heatmap (City vs Date)",
        labels={"color": "Avg Temp (°C)"}
    )
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def plot_volatility_metrics(df, **kwargs):
    window_size = kwargs.get('window_size', 3)
    if df.empty or 'volatility' not in df.columns:
        st.info("No data available for volatility tracking.")
        return
    plot_df = df.dropna(subset=['volatility'])
    if plot_df.empty:
        st.info(f"Not enough data points for rolling volatility (requires ≥ {window_size} per city).")
        return
    if len(df) < 5:
        st.warning("Selected range is narrow; volatility may be less accurate.")
    fig = px.line(
        plot_df, x="time_bucket", y="volatility", color="City_Name",
        title=f"📊 Temperature Volatility ({window_size}-Period Rolling Window)",
        line_shape="spline",
        markers=True
    )
    fig.update_layout(hovermode="x unified")
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def plot_anomaly_detections(df, **kwargs):
    threshold = kwargs.get('threshold', 2.0)
    if df.empty:
        st.info("No data available for anomaly detection.")
        return
    plot_df = df.dropna(subset=['avg_temp', 'z_score']).sort_values('date')
    if len(plot_df) < 5:
        st.warning("Dataset too small for reliable anomaly detection.")
    anomalies = plot_df[plot_df['is_anomaly']]
    if anomalies.empty:
        st.success(f"✅ No anomalies detected (Threshold: ±{threshold} Z-Score).")
    fig = go.Figure()
    for city in plot_df["City_Name"].unique():
        city_df = plot_df[plot_df["City_Name"] == city]
        fig.add_trace(go.Scatter(
            x=city_df["date"], y=city_df["avg_temp"],
            mode='lines+markers', name=city, opacity=0.4,
            marker=dict(size=6), line=dict(width=1, shape='spline'),
            customdata=np.stack((city_df['z_score'],), axis=-1),
            hovertemplate="<b>%{fullData.name}</b><br>Date: %{x}<br>Temp: %{y:.1f}°C<br>Z-Score: %{customdata[0]:.2f}<extra></extra>"
        ))
    if not anomalies.empty:
        fig.add_trace(go.Scatter(
            x=anomalies["date"], y=anomalies["avg_temp"],
            mode='markers', name='🚨 Anomaly',
            marker=dict(color='#F85149', size=12, symbol='circle-open', line=dict(width=2)),
            customdata=np.stack((anomalies['City_Name'], anomalies['z_score']), axis=-1),
            hovertemplate="<b>%{customdata[0]} ANOMALY</b><br>Date: %{x}<br>Temp: %{y:.1f}°C<br>Z-Score: %{customdata[1]:.2f}<extra></extra>"
        ))
    fig.update_layout(title=f"🔍 Statistical Anomalies (Z-Score Threshold: ±{threshold})", hovermode="closest")
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def render_geo_map(df):
    if df.empty:
        st.info("No data for geographic view.")
        return
    map_data = df.groupby("City_Name").agg(
        Temperature=("Temperature", "mean"),
        Weather_Description=("Weather_Description", lambda x: x.iloc[0])
    ).reset_index()
    map_data["lat"] = map_data["City_Name"].map(lambda x: CITY_COORDINATES.get(x, {}).get("lat", 0))
    map_data["lon"] = map_data["City_Name"].map(lambda x: CITY_COORDINATES.get(x, {}).get("lon", 0))
    fig = px.scatter_mapbox(
        map_data, lat="lat", lon="lon", color="Temperature",
        size="Temperature", hover_name="City_Name",
        hover_data=["Weather_Description"],
        color_continuous_scale="Viridis", size_max=15, zoom=1,
        mapbox_style="carto-darkmatter",
        title="🌍 Global Weather Overview"
    )
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
    st.plotly_chart(fig, use_container_width=True)


# ── New Analytics Charts (use pre-aggregated tables) ─────────────────────────

def render_daily_summary_heatmap(daily_summary_df):
    """City vs Date heatmap from weather_daily_summary."""
    if daily_summary_df.empty:
        st.info("No daily summary data available. Run the Airflow pipeline first.")
        return
    pivot = daily_summary_df.pivot(
        index="city_name", columns="date", values="avg_temperature"
    )
    fig = px.imshow(
        pivot,
        color_continuous_scale="RdYlBu_r",
        title="🌡️ Daily Temperature Heatmap (City × Date)",
        labels={"color": "Avg Temp (°C)", "x": "Date", "y": "City"},
        aspect="auto"
    )
    fig.update_xaxes(tickangle=45, tickformat="%b %d")
    fig.update_coloraxes(colorbar_title="°C")
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def render_city_temperature_ranking(city_stats_df):
    """Horizontal bar chart ranking cities by average temperature."""
    if city_stats_df.empty:
        st.info("No city statistics available. Run the Airflow pipeline first.")
        return
    df_sorted = city_stats_df.sort_values("avg_temperature", ascending=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=df_sorted["city_name"],
        x=df_sorted["avg_temperature"],
        orientation='h',
        marker=dict(
            color=df_sorted["avg_temperature"],
            colorscale="RdBu_r",
            showscale=True,
            colorbar=dict(title="°C", tickfont=dict(color="#ADB5BD")),
        ),
        text=df_sorted["avg_temperature"].round(1).astype(str) + "°C",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Avg Temp: %{x:.1f}°C<br>"
            "<extra></extra>"
        )
    ))
    fig.update_layout(
        title="🏆 City Temperature Ranking (Hottest → Coldest)",
        xaxis_title="Average Temperature (°C)",
        yaxis_title="City",
        height=max(350, len(df_sorted) * 38)
    )
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def render_city_comparison(comparison_df, city_a, city_b):
    """Line chart comparing temperature trends for two selected cities."""
    if comparison_df.empty:
        st.info(f"No comparison data for {city_a} and {city_b}.")
        return
    fig = go.Figure()
    palette = {"a": "#58A6FF", "b": "#FF7B72"}
    for idx, city in enumerate([city_a, city_b]):
        city_df = comparison_df[comparison_df["city_name"] == city]
        color = list(palette.values())[idx]
        fig.add_trace(go.Scatter(
            x=city_df["date"],
            y=city_df["avg_temperature"],
            mode='lines+markers',
            name=city,
            line=dict(width=2.5, color=color),
            marker=dict(size=7, color=color),
            hovertemplate=f"<b>{city}</b><br>Date: %{{x}}<br>Avg Temp: %{{y:.1f}}°C<extra></extra>"
        ))
    fig.update_layout(
        title=f"🔀 City Comparison: {city_a} vs {city_b}",
        xaxis_title="Date",
        yaxis_title="Avg Temperature (°C)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)


def render_daily_avg_bar(daily_summary_df, selected_city=None):
    """Bar chart of daily average temperature (optionally filtered to one city)."""
    if daily_summary_df.empty:
        st.info("No daily summary data available. Run the Airflow pipeline first.")
        return
    df = daily_summary_df.copy()
    if selected_city:
        df = df[df["city_name"] == selected_city]
        title = f"📅 Daily Avg Temperature — {selected_city}"
    else:
        # aggregate across all cities per date
        df = df.groupby("date", as_index=False)["avg_temperature"].mean()
        title = "📅 Daily Average Temperature (All Cities)"

    fig = px.bar(
        df,
        x="date",
        y="avg_temperature",
        title=title,
        color="avg_temperature",
        color_continuous_scale="RdYlBu_r",
        labels={"avg_temperature": "Avg Temp (°C)", "date": "Date"},
        text=df["avg_temperature"].round(1).astype(str) + "°C"
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False, xaxis_tickangle=45)
    st.plotly_chart(apply_dark_theme(fig), use_container_width=True)
