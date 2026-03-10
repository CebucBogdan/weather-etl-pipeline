# 🌤️ Weather Data Pipeline

A data engineering project that collects weather data from the Open-Meteo API, transforms it with dbt, stores it in DuckDB, and visualizes it with Streamlit.

## 🏗️ Architecture

```
Open-Meteo API → Python Collector → DuckDB (Raw)
                                     ↓
                              dbt Transforms
                                     ↓
                              DuckDB (Marts)
                                     ↓
                              Streamlit Dashboard
```

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| Data Collection | Python + Requests |
| Data Transformation | dbt + DuckDB adapter |
| Data Storage | DuckDB |
| Containerization | Docker + Docker Compose |
| Dashboard | Streamlit + Plotly |
| Weather API | [Open-Meteo](https://open-meteo.com/) (Free, no API key) |

## 📁 Project Structure

```
weather_data/
├── docker-compose.yml       # Docker orchestration
├── requirements.txt         # Python dependencies
├── run_pipeline.sh          # Local run script
├── README.md                # This file
├── src/
│   └── collector.py         # Weather data collector
├── dashboard/
│   └── app.py              # Streamlit dashboard
├── docker/
│   ├── collector.Dockerfile
│   ├── dbt.Dockerfile
│   └── dashboard.Dockerfile
└── dbt_project/
    ├── dbt_project.yml
    ├── profiles.yml
    └── models/
        ├── schema.yml
        ├── staging/
        ├── intermediate/
        └── marts/
```

## 🚀 Quick Start (Recommended: Local Mode)

### Run Locally (No Docker Required)

1. **Navigate to the project directory:**
```bash
cd weather_data
```

2. **Create data directory:**
```bash
mkdir data
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the collector to fetch weather data:**
```bash
python src/collector.py
```

5. **Run dbt transformations:**
```bash
cd dbt_project
dbt deps
dbt run
cd ..
```

6. **Start the Streamlit dashboard:**
```bash
streamlit run dashboard/app.py
```

The dashboard will be available at: http://localhost:8501

### Run with Docker (Alternative)

```bash
docker compose up --build
```

Note: If you encounter issues with Docker, please use the local mode above.

## 📊 Features

### Data Collection
- Fetches current weather + 7-day forecast
- Tracks 5 major cities worldwide
- Collects: temperature, precipitation, wind speed, weather codes

### Data Transformation (dbt)
- **Staging Layer**: Cleans and prepares raw data
- **Intermediate Layer**: Pivots data for analysis
- **Marts Layer**:
  - `fct_daily_weather`: Daily weather metrics with conditions
  - `rpt_city_comparison`: City comparison statistics

### Dashboard Visualizations
- KPI metrics (avg temp, precipitation, wind speed)
- Temperature trend line chart
- City comparison bar charts
- Detailed weather data table
- Interactive filtering by city and date

## 📍 Tracked Cities

| City | Country | Latitude | Longitude |
|------|---------|----------|-----------|
| New York | USA | 40.7128 | -74.0060 |
| London | UK | 51.5074 | -0.1278 |
| Tokyo | Japan | 35.6762 | 139.6503 |
| Sydney | Australia | -33.8688 | 151.2093 |
| Berlin | Germany | 52.5200 | 13.4050 |

## 🔧 Configuration

### Adding New Cities

Edit [`src/collector.py`](src/collector.py) and add cities to the `CITIES` dictionary:

```python
CITIES = {
    "Your City": {"lat": 40.7128, "lon": -74.0060, "country": "USA"},
}
```

### Changing Weather Variables

Edit the `WEATHER_VARIABLES` list in [`src/collector.py`](src/collector.py).

Available variables from Open-Meteo:
- `temperature_2m_max`, `temperature_2m_min`, `temperature_2m_mean`
- `precipitation_sum`, `precipitation_probability_max`
- `wind_speed_10m_max`, `wind_speed_10m_mean`
- `weather_code`, `sunrise`, `sunset`

## 📝 License

This project is for educational purposes.

## 🙏 Acknowledgments

- [Open-Meteo](https://open-meteo.com/) for the free weather API
- [dbt](https://www.getdbt.com/) for data transformation
- [DuckDB](https://duckdb.org/) for analytical database
- [Streamlit](https://streamlit.io/) for the dashboard framework
