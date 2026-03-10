"""
Weather Dashboard
Streamlit dashboard for visualizing weather data from DuckDB
"""

import streamlit as st
import pandas as pd
import duckdb
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Weather Data Dashboard",
    page_icon="🌤️",
    layout="wide"
)

# Database path
DB_PATH = "data/weather_latest.duckdb"


@st.cache_data
def load_data(query: str) -> pd.DataFrame:
    """Load data from DuckDB."""
    try:
        conn = duckdb.connect(DB_PATH, read_only=True)
        df = conn.execute(query).df()
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()


def main():
    """Main dashboard function."""
    st.title("🌤️ Weather Data Dashboard")
    st.markdown("Real-time weather insights from 5 major cities worldwide")
    
    # Sidebar for filters
    st.sidebar.header("Filters")
    
    # Load daily weather data
    daily_weather_query = """
        SELECT 
            city,
            country,
            date,
            temperature_max,
            temperature_min,
            temperature_mean,
            temperature_range,
            precipitation_sum,
            precipitation_probability,
            wind_speed_max,
            weather_condition
        FROM main.fct_daily_weather
        ORDER BY date DESC, city
    """
    
    # Load city comparison data
    city_comparison_query = """
        SELECT 
            city,
            country,
            days_count,
            ROUND(avg_temperature_max, 1) as avg_temperature_max,
            ROUND(avg_temperature_min, 1) as avg_temperature_min,
            ROUND(avg_temperature_mean, 1) as avg_temperature_mean,
            ROUND(avg_temperature_range, 1) as avg_temperature_range,
            ROUND(total_precipitation, 1) as total_precipitation,
            ROUND(avg_precipitation_probability, 1) as avg_precipitation_probability,
            ROUND(avg_wind_speed, 1) as avg_wind_speed,
            temperature_rank
        FROM main.rpt_city_comparison
        ORDER BY temperature_rank
    """
    
    # Try to load data, show sample data if not available
    try:
        df_daily = load_data(daily_weather_query)
        df_comparison = load_data(city_comparison_query)
        
        if df_daily.empty:
            st.warning("No data available yet. Please run the data collector first.")
            st.info("Run: `python src/collector.py` to fetch weather data")
            show_sample_data()
            return
    except Exception as e:
        st.warning(f"Could not load transformed data: {e}")
        st.info("Running collector and dbt transformations...")
        show_sample_data()
        return
    
    # City selector
    cities = df_daily["city"].unique().tolist()
    selected_cities = st.sidebar.multiselect(
        "Select Cities",
        options=cities,
        default=cities
    )
    
    # Filter data
    if selected_cities:
        df_daily = df_daily[df_daily["city"].isin(selected_cities)]
    
    # Date range filter
    min_date = df_daily["date"].min()
    max_date = df_daily["date"].max()
    date_range = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    if len(date_range) == 2:
        start_date = pd.to_datetime(date_range[0])
        end_date = pd.to_datetime(date_range[1])
        df_daily = df_daily[
            (df_daily["date"] >= start_date) & 
            (df_daily["date"] <= end_date)
        ]
    
    # KPI Row
    st.markdown("### 📊 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_temp = df_daily["temperature_mean"].mean()
        st.metric("Average Temperature", f"{avg_temp:.1f}°C")
    
    with col2:
        total_precip = df_daily["precipitation_sum"].sum()
        st.metric("Total Precipitation", f"{total_precip:.1f} mm")
    
    with col3:
        avg_wind = df_daily["wind_speed_max"].mean()
        st.metric("Avg Wind Speed", f"{avg_wind:.1f} km/h")
    
    with col4:
        cities_count = df_daily["city"].nunique()
        st.metric("Cities Tracked", cities_count)
    
    # Charts Row
    st.markdown("### 📈 Temperature Trends")
    
    # Line chart for temperature trends
    fig_temp = px.line(
        df_daily,
        x="date",
        y="temperature_mean",
        color="city",
        markers=True,
        title="Average Temperature Over Time",
        labels={
            "date": "Date",
            "temperature_mean": "Temperature (°C)",
            "city": "City"
        }
    )
    fig_temp.update_layout(height=400)
    st.plotly_chart(fig_temp, use_container_width=True)
    
    # Second row of charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🌡️ Temperature Comparison")
        # Bar chart for temperature comparison
        fig_bar = px.bar(
            df_comparison,
            x="city",
            y="avg_temperature_mean",
            color="city",
            title="Average Temperature by City",
            labels={
                "city": "City",
                "avg_temperature_mean": "Avg Temperature (°C)"
            }
        )
        fig_bar.update_layout(height=350)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with col2:
        st.markdown("### 🌧️ Precipitation Comparison")
        # Bar chart for precipitation
        fig_precip = px.bar(
            df_comparison,
            x="city",
            y="total_precipitation",
            color="city",
            title="Total Precipitation by City",
            labels={
                "city": "City",
                "total_precipitation": "Total Precipitation (mm)"
            }
        )
        fig_precip.update_layout(height=350)
        st.plotly_chart(fig_precip, use_container_width=True)
    
    # Data table
    st.markdown("### 📋 Detailed Weather Data")
    
    # Format the dataframe for display
    df_display = df_daily.copy()
    df_display["date"] = pd.to_datetime(df_display["date"]).dt.strftime("%Y-%m-%d")
    df_display = df_display.round(1)
    
    # Show data with sorting
    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True
    )
    
    # City comparison table
    st.markdown("### 🏙️ City Statistics")
    st.dataframe(
        df_comparison,
        use_container_width=True,
        hide_index=True
    )
    
    # Footer
    st.markdown("---")
    st.markdown(
        f"**Weather Data Pipeline** | Data source: Open-Meteo API | "
        f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )


def show_sample_data():
    """Show sample data when real data is not available."""
    st.markdown("### Sample Data Preview")
    
    # Create sample data
    sample_cities = ["New York", "London", "Tokyo", "Sydney", "Berlin"]
    sample_data = []
    
    for city in sample_cities:
        for i in range(7):
            date = datetime.now() - timedelta(days=i)
            sample_data.append({
                "city": city,
                "date": date.strftime("%Y-%m-%d"),
                "temperature_max": 20 + (i % 10),
                "temperature_min": 10 + (i % 5),
                "temperature_mean": 15 + (i % 7),
                "precipitation_sum": i * 0.5,
                "precipitation_probability": 20 + (i * 10),
                "wind_speed_max": 10 + (i * 2),
                "weather_condition": ["Clear", "Cloudy", "Rain", "Partly Cloudy"][i % 4]
            })
    
    df_sample = pd.DataFrame(sample_data)
    
    # Show sample charts
    fig_sample = px.line(
        df_sample,
        x="date",
        y="temperature_mean",
        color="city",
        title="Sample: Temperature Trends (Demo Data)",
        markers=True
    )
    fig_sample.update_layout(height=350)
    st.plotly_chart(fig_sample, use_container_width=True)
    
    st.info("👆 This is sample data. Run the pipeline to see real weather data!")


if __name__ == "__main__":
    main()
