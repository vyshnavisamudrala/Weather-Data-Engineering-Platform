import streamlit as st

def kpi_card(label, value, delta=None, delta_prefix="", delta_suffix="", is_increase_good=True):
    """
    Renders a custom professional KPI card.
    """
    delta_html = ""
    if delta is not None:
        color_class = "delta-up" if (delta >= 0 if is_increase_good else delta <= 0) else "delta-down"
        arrow = "↑" if delta >= 0 else "↓"
        delta_html = f'<div class="kpi-delta {color_class}">{arrow} {delta_prefix}{abs(delta):.1f}{delta_suffix}</div>'

    card_content = f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """
    st.markdown(card_content, unsafe_allow_html=True)

def render_kpi_row(metrics):
    """Renders a row of KPI cards."""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        kpi_card("Total Records", f"{metrics['total_records']:,}")
    with col2:
        kpi_card("Cities Tracked", f"{metrics['total_cities']}")
    with col3:
        kpi_card("Current Avg Temp", f"{metrics['latest_avg_temp']:.1f}°C")
    with col4:
        kpi_card("Max Temp (Today)", f"{metrics['max_temp_today']:.1f}°C")
    with col5:
        kpi_card("Min Temp (Today)", f"{metrics['min_temp_today']:.1f}°C")
