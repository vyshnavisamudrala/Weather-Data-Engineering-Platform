import streamlit as st

# Database Configuration
DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "weather_db",
    "user": "postgres",
    "password": "Maryala@02"
}

# UI Configuration
PAGE_TITLE = "Weather Intelligence Dashboard"
PAGE_ICON = "🌦️"
LAYOUT = "wide"

# Professional Dark Theme CSS
CUSTOM_CSS = """
<style>
    /* Main Background */
    .stApp {
        background-color: #0E1117;
        color: #E0E0E0;
    }

    /* Main Title glow */
    h1 {
        text-shadow: 0 0 10px rgba(88, 166, 255, 0.2);
    }

    /* KPI Cards Styling */
    .kpi-card {
        background-color: #1E2228;
        padding: 24px;
        border-radius: 12px;
        border: 1px solid #30363D;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
        transition: all 0.3s ease;
    }
    
    .kpi-card:hover {
        transform: translateY(-5px);
        border-color: #58A6FF;
        background-color: #23272E;
    }

    .kpi-label {
        color: #ADB5BD; /* Lighter gray for better visibility */
        font-size: 0.95rem;
        font-weight: 500;
        margin-bottom: 8px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .kpi-value {
        color: #FFFFFF;
        font-size: 2rem;
        font-weight: 800;
        font-family: 'Inter', sans-serif;
    }
    
    .kpi-delta {
        font-size: 0.9rem;
        margin-top: 8px;
        font-weight: 600;
    }
    
    .delta-up { color: #3FB950; }
    .delta-down { color: #F85149; }

    /* Sidebar Styling - Matches Dark Dashboard Theme */
    [data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }

    /* Target the Title "Filters" - White with subtle glow */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1 {
        color: #F0F6FC !important;
        font-size: 2.2rem !important;
        font-weight: 900 !important;
        text-shadow: 0 0 10px rgba(88, 166, 255, 0.2) !important;
        margin-bottom: 25px !important;
    }

    /* COMPREHENSIVE TARGET FOR ALL WIDGET LABELS - Light Gray for dark background */
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] label p,
    [data-testid="stSidebar"] label span,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] [data-testid="stHeader"],
    [data-testid="stSidebar"] .stWidgetLabel {
        color: #E0E0E0 !important; /* Light gray for better contrast on dark */
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.8px !important;
        opacity: 1 !important;
    }

    /* SPECIFIC FIX FOR SELECTBOX & MULTISELECT LABELS */
    div[data-testid="stSidebar"] .stSelectbox label p,
    div[data-testid="stSidebar"] .stSelectbox label span,
    div[data-testid="stSidebar"] .stMultiSelect label p,
    div[data-testid="stSidebar"] .stMultiSelect label span,
    div[data-testid="stSidebar"] .stDateInput label p,
    div[data-testid="stSidebar"] .stDateInput label span,
    div[data-testid="stSidebar"] .stSlider label p,
    div[data-testid="stSidebar"] .stSlider label span {
        color: #E0E0E0 !important; /* Light gray */
    }

    /* COMPREHENSIVE FIX FOR SIDEBAR FIELDS VISIBILITY (Dark theme fields) */
    div[data-testid="stSidebar"] div[data-baseweb="select"] > div,
    div[data-testid="stSidebar"] div[data-baseweb="input"] > div,
    div[data-testid="stSidebar"] div[data-baseweb="base-input"] > div,
    div[data-testid="stSidebar"] div[role="combobox"],
    div[data-testid="stSidebar"] div[role="button"],
    div[data-testid="stSidebar"] div[role="presentation"] {
        background-color: #1E2228 !important;
        color: #FFFFFF !important;
        border: 1px solid #30363D !important;
    }

    /* Fix for text inside the fields - WHITE COLOR for selected items */
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] [data-baseweb="select"] span,
    [data-testid="stSidebar"] [data-baseweb="base-input"] div {
        color: #FFFFFF !important; /* White */
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 600 !important;
    }

    /* CALENDAR/DATE PICKER STYLING - Dark Theme with Black Elements */
    [data-testid="stSidebar"] [data-testid="stDateInput"] {
        background-color: #1E2228 !important;
    }
    
    /* Calendar popover background */
    div[data-baseweb="popover"] {
        background-color: #FFFFFF !important;
        border: 1px solid #30363D !important;
    }
    
    /* Calendar header (month/year navigation) - BLACK TEXT */
    div[data-baseweb="calendar-header"],
    div[data-baseweb="calendar-header"] * {
        background-color: #FFFFFF !important;
        color: #000000 !important;
    }
    
    /* Previous/Next month buttons */
    button[data-baseweb="calendar-prev-month"],
    button[data-baseweb="calendar-next-month"] {
        color: #000000 !important;
    }
    
    /* Calendar day labels (Mon, Tue, Wed, etc.) - BLACK */
    div[data-baseweb="calendar"] th,
    table[data-baseweb="calendar"] th {
        background-color: #F0F0F0 !important;
        color: #000000 !important;
        border-bottom: 1px solid #CCCCCC !important;
        font-weight: 700 !important;
    }
    
    /* Calendar day cells - VISIBLE with BLACK TEXT */
    div[data-baseweb="calendar"] td,
    table[data-baseweb="calendar"] td {
        background-color: #FFFFFF !important;
        color: #000000 !important;
        border: 1px solid #E0E0E0 !important;
    }
    
    /* Calendar day buttons - BLACK TEXT for all dates */
    button[data-baseweb="calendar-day"] {
        background-color: #FFFFFF !important;
        color: #000000 !important;
    }
    
    /* Calendar selected/hovered days */
    button[data-baseweb="calendar-day"]:hover {
        background-color: #F5F5F5 !important;
        color: #000000 !important;
    }
    
    /* Calendar range selection endpoints - BLUE with WHITE */
    button[data-baseweb="calendar-day"][data-is-range-start="true"],
    button[data-baseweb="calendar-day"][data-is-range-end="true"] {
        background-color: #58A6FF !important;
        color: #FFFFFF !important;
    }
    
    /* Calendar range highlight - LIGHT BLUE background with BLACK text */
    div[data-baseweb="calendar"] tr td[data-is-range-between="true"] {
        background-color: #E6F3FF !important;
        color: #000000 !important;
    }
    
    /* Disabled/out-of-range dates - make visible but grayed */
    button[data-baseweb="calendar-day"][aria-disabled="true"] {
        color: #999999 !important;
        cursor: not-allowed;
    }

    /* Ensure dropdown items and popover text show in WHITE */
    div[data-baseweb="popover"] *,
    div[data-baseweb="menu"] *,
    div[data-baseweb="list-box"] *,
    div[role="listbox"] * {
        color: #FFFFFF !important;
    }
    
    /* Dropdown menu background - REMOVE BACKGROUND (transparent) */
    ul[data-baseweb="menu"],
    ul[role="listbox"] {
        background-color: transparent !important;
        border: 1px solid #30363D !important;
    }
    
    /* Dropdown option hover state - subtle highlight */
    li[data-baseweb="menu-item"]:hover,
    li[role="option"]:hover {
        background-color: #30363D !important;
    }
    
    /* Dropdown selected option - subtle highlight */
    li[data-baseweb="menu-item"][aria-selected="true"],
    li[role="option"][aria-selected="true"] {
        background-color: #23272E !important;
    }

    /* SPECIFIC FIX FOR MULTISELECT TAGS - White text on dark background */
    span[data-baseweb="tag"] {
        background-color: #30363D !important; /* Dark background for contrast */
        color: #FFFFFF !important; /* White text */
    }
    
    /* Ensure slider values and selected items are white */
    [data-testid="stSidebar"] [data-testid="stThumbValue"],
    [data-testid="stSidebar"] [data-testid="stTickBarMin"],
    [data-testid="stSidebar"] [data-testid="stTickBarMax"] {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }
    
    /* Ensure headings in sidebar match the dark theme */
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3 {
        color: #F0F6FC !important;
        font-weight: 900 !important;
        border-bottom: 2px solid #30363D;
        padding-bottom: 5px;
    }

    /* Improve vertical spacing */
    [data-testid="stSidebar"] .stSelectbox, 
    [data-testid="stSidebar"] .stMultiSelect,
    [data-testid="stSidebar"] .stSlider,
    [data-testid="stSidebar"] .stDateInput {
        margin-bottom: 35px !important;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background-color: transparent;
        border-bottom: 1px solid #30363D;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        font-weight: 600;
        color: #8B949E;
        transition: color 0.2s ease;
    }

    .stTabs [aria-selected="true"] {
        color: #58A6FF !important;
        border-bottom: 2px solid #58A6FF !important;
    }

    /* Global Plotly Chart Borders & Headers */
    .js-plotly-plot {
        border-radius: 12px;
        overflow: hidden;
        margin-top: 15px;
    }
    
    /* Improve subheader visibility */
    .stMarkdown h2, .stMarkdown h3 {
        color: #F0F6FC;
        font-weight: 700;
    }

    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
"""

# Static City Coordinates for Geographic View
CITY_COORDINATES = {
    # World Cities
    "New York": {"lat": 40.7128, "lon": -74.0060},
    "London": {"lat": 51.5074, "lon": -0.1278},
    "Tokyo": {"lat": 35.6895, "lon": 139.6917},
    "Paris": {"lat": 48.8566, "lon": 2.3522},
    "Berlin": {"lat": 52.5200, "lon": 13.4050},
    "Sydney": {"lat": -33.8688, "lon": 151.2093},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777},
    "Dubai": {"lat": 25.2048, "lon": 55.2708},
    "Singapore": {"lat": 1.3521, "lon": 103.8198},
    "Toronto": {"lat": 43.6532, "lon": -79.3832},
    "Delhi": {"lat": 28.6139, "lon": 77.2090},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867},
    "Chennai": {"lat": 13.0827, "lon": 80.2707},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639},
    # Dutch Cities (ETL Pipeline)
    "Papendrecht": {"lat": 51.8336, "lon": 4.6944},
    "Dordrecht": {"lat": 51.8133, "lon": 4.6686},
    "Sliedrecht": {"lat": 51.8275, "lon": 4.7744},
    "Alblasserdam": {"lat": 51.8667, "lon": 4.6667},
    "Zwijndrecht": {"lat": 51.8167, "lon": 4.6333},
    "Hendrik-Ido-Ambacht": {"lat": 51.8500, "lon": 4.6167},
    "Ridderkerk": {"lat": 51.8667, "lon": 4.5833},
    "Rotterdam": {"lat": 51.9225, "lon": 4.4792},
    "Barendrecht": {"lat": 51.8556, "lon": 4.5344},
    "Amsterdam": {"lat": 52.3676, "lon": 4.9041},
    "Breda": {"lat": 51.5719, "lon": 4.7683},
    "Tilburg": {"lat": 51.5555, "lon": 5.0913},
}
