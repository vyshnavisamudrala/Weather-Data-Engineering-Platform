# 🌦️ OpenWeatherMap ETL — Production Data Engineering Portfolio

> **A production-grade Data Engineering & BI pipeline** built with Apache Airflow, PostgreSQL, and Streamlit — demonstrating real-time weather data ingestion, a multi-layer data warehouse, and an interactive analytics dashboard.

---

## 📐 Architecture

```
┌─────────────────────┐     every 5 min      ┌───────────────────────────────┐
│  OpenWeatherMap API │ ──────────────────►  │   Apache Airflow (ETL DAG)    │
│  (12 Dutch Cities)  │                      │                               │
└─────────────────────┘                      │  ┌─────────────────────────┐  │
                                             │  │  1. create_tables        │  │
                                             │  │  2. get_data + validate  │  │
                                             │  │  3. merge_data           │  │
                                             │  │  4. compute_daily_summary│  │
                                             │  │  5. compute_city_stats   │  │
                                             │  └──────────────┬──────────┘  │
                                             └─────────────────┼─────────────┘
                                                               │
                                                               ▼
                                             ┌─────────────────────────────────┐
                                             │         PostgreSQL               │
                                             │                                 │
                                             │  Raw Layer:                     │
                                             │    • weather                    │
                                             │    • weather_temp               │
                                             │                                 │
                                             │  Analytics Layer:               │
                                             │    • weather_daily_summary      │
                                             │    • weather_city_statistics    │
                                             └─────────────────┬───────────────┘
                                                               │
                                                               ▼
                                             ┌─────────────────────────────────┐
                                             │    Streamlit BI Dashboard       │
                                             │    (6 Tabs, Plotly charts,      │
                                             │     @st.cache_data, live data)  │
                                             └─────────────────────────────────┘
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Data Source** | OpenWeatherMap REST API | Real-time weather data for 12 cities |
| **Orchestration** | Apache Airflow 2.8+ | DAG scheduling, task dependency management |
| **Staging** | PostgreSQL `weather_temp` | Temporary buffer for each pipeline run |
| **Raw Warehouse** | PostgreSQL `weather` | Deduplicated append-only fact table |
| **Analytics Layer** | PostgreSQL `weather_daily_summary` / `weather_city_statistics` | Pre-aggregated tables for fast BI queries |
| **Dashboard** | Streamlit + Plotly | Interactive 6-tab BI dashboard |
| **ORM / Driver** | SQLAlchemy + psycopg2 | Database connectivity |
| **Containerisation** | Docker Compose | Airflow + PostgreSQL local environment |

---

## 🔄 Pipeline Flow

```
API Fetch (12 cities)
    │
    ▼
Data Quality Validation
    ├─ Temperature NOT NULL
    ├─ Temperature between -50°C and 60°C
    ├─ City name NOT empty
    └─ Weather description NOT NULL
    │
    ▼ (invalid rows logged & skipped)
Insert into weather_temp (ON CONFLICT DO NOTHING → deduplication)
    │
    ▼
Merge into weather (upsert — update description/temp if key exists)
    │
    ├──► compute_daily_summary  → weather_daily_summary (upsert per date/city)
    └──► compute_city_statistics → weather_city_statistics (full refresh)
```

---

## 📊 Dashboard Features

The Streamlit dashboard is organised into **6 tabs**:

| Tab | Description |
|---|---|
| 📊 **Executive Overview** | KPI cards, temperature distribution histogram, weather condition breakdown, hottest/coldest records |
| 📈 **Trend Analytics** | Multi-city temperature trend with adjustable rolling average, temperature volatility chart |
| 🧠 **Advanced Insights** | Per-city Z-score anomaly detection, heatmap from raw data |
| 🌍 **Geographic View** | Scatter mapbox showing live temperature per city |
| 🔬 **BI Analytics** | Daily summary heatmap, city temperature ranking bar chart, daily average bar chart, **City Comparison Tool** (select 2 cities → side-by-side line chart) |
| 📋 **Data Explorer** | Filterable raw data table with CSV download |

### Key Dashboard Capabilities
- **`@st.cache_data`** on all query functions (5-minute TTL) — fast repeated renders
- **Analytics layer queries** in the BI tab hit pre-aggregated tables, not the raw `weather` table
- **Manual Refresh** button clears all caches and reloads instantly
- **Auto-refresh** every 5 minutes via `st.rerun()`
- **Sidebar filters**: city multi-select, date range, temperature range, weather condition, aggregation period

---

## 🗄️ Data Warehouse Schema

### Raw Layer

```sql
weather (
    "Time"                TIMESTAMP,
    "City_Name"           TEXT,
    "Weather_Description" TEXT,
    "Temperature"         FLOAT,
    PRIMARY KEY ("Time", "City_Name")
)
```

### Analytics Layer

```sql
weather_daily_summary (
    date              DATE,
    city_name         TEXT,
    avg_temperature   FLOAT,
    max_temperature   FLOAT,
    min_temperature   FLOAT,
    record_count      INTEGER,
    PRIMARY KEY (date, city_name)
)

weather_city_statistics (
    city_name         TEXT PRIMARY KEY,
    avg_temperature   FLOAT,
    max_temperature   FLOAT,
    min_temperature   FLOAT,
    std_temperature   FLOAT,
    total_records     INTEGER
)
```

---

## 🚀 Setup Instructions

### Prerequisites
- Docker Desktop (running)
- Python 3.10+
- OpenWeatherMap API key (free tier works)

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/OpenWeatherMapAPI-ETL.git
cd OpenWeatherMapAPI-ETL
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
OPENWEATHERMAP_API_KEY=your_api_key_here
```

### 3. Start Airflow + PostgreSQL via Docker

```bash
docker-compose up -d
```

Wait ~60 seconds for Airflow to initialise, then visit:
- **Airflow UI**: http://localhost:8080 (user: `airflow`, pass: `airflow`)
- **PostgreSQL**: `localhost:5432` / database: `weather_db`

### 4. Configure Airflow Connections

In the Airflow UI → **Admin → Connections**, add:

| Conn ID | Type | Details |
|---|---|---|
| `weather_pg_conn` | Postgres | host=`postgres`, port=`5432`, schema=`weather_db`, login=`airflow`, password=`airflow` |
| `openweathermap_conn_id` | HTTP | host=`https://api.openweathermap.org` |

### 5. Trigger the DAG

In the Airflow UI, enable and trigger the `weather-etl` DAG. It runs automatically every 5 minutes after that.

### 6. Install Dashboard Dependencies

```bash
pip install -r requirements.txt
```

### 7. Update Dashboard Config

Edit `streamlit_app/config.py` and update `DB_CONFIG` with your PostgreSQL credentials.

### 8. Launch the Streamlit Dashboard

```bash
cd streamlit_app
streamlit run app.py
```

Visit **http://localhost:8501**

---

## 📁 Project Structure

```
OpenWeatherMapAPI-ETL/
├── airflow/
│   └── dags/
│       └── weather_etl.py          # ETL DAG with validation + aggregation tasks
├── streamlit_app/
│   ├── app.py                      # Main dashboard app (6 tabs)
│   ├── config.py                   # DB config, CSS theme, city coordinates
│   ├── database.py                 # SQLAlchemy engine + cached run_query()
│   ├── queries.py                  # All SQL query functions (cached)
│   └── components/
│       ├── charts.py               # All Plotly chart functions
│       ├── kpi_cards.py            # KPI metric card renderer
│       └── layout.py               # Sidebar and footer components
├── sql/
│   ├── create_tables.sql           # DDL for all tables
│   └── aggregation_queries.sql     # Aggregation SQL logic
├── docker-compose.yaml             # Airflow + PostgreSQL stack
├── requirements.txt                # Python dependencies
└── README.md
```

---

## ✅ Data Quality Checks

The Airflow pipeline validates each record before insertion:

| Check | Rule | On Failure |
|---|---|---|
| Temperature not null | `Temperature IS NOT NULL` | Log warning, skip row |
| Temperature in range | `-50°C ≤ Temperature ≤ 60°C` | Log warning, skip row |
| City name not empty | `len(city_name) > 0` | Log warning, skip row |
| Weather description not null | `Weather_Description IS NOT NULL` | Log warning, skip row |
| Duplicate prevention | `ON CONFLICT DO NOTHING` in staging | Silently ignored |

Invalid rows are **logged with details** and skipped — the pipeline continues to process remaining cities.

---

## 👤 Author

Built as a **mid-to-senior Data Engineering portfolio project** demonstrating:
- Production-style Airflow DAG design (staged ETL, task dependencies)
- Multi-layer Data Warehouse pattern (raw → analytics)
- BI Dashboard engineering with caching and aggregation optimisation
- Data quality validation as a pipeline-first concern
