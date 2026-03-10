"""
Weather Data Collector
Fetches weather data from Open-Meteo API and stores in DuckDB
"""

import requests
import duckdb
import pandas as pd
from datetime import datetime
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Open-Meteo API base URL
BASE_URL = "https://api.open-meteo.com/v1/forecast"

# Cities to track with their coordinates
CITIES = {
    "New York": {"lat": 40.7128, "lon": -74.0060, "country": "USA"},
    "London": {"lat": 51.5074, "lon": -0.1278, "country": "UK"},
    "Tokyo": {"lat": 35.6762, "lon": 139.6503, "country": "Japan"},
    "Sydney": {"lat": -33.8688, "lon": 151.2093, "country": "Australia"},
    "Berlin": {"lat": 52.5200, "lon": 13.4050, "country": "Germany"},
}

# Weather variables to fetch
WEATHER_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "precipitation_probability_max",
    "wind_speed_10m_max",
    "weather_code",
]


def create_database_schema(db_path: str):
    """Create DuckDB tables for weather data."""
    conn = duckdb.connect(db_path)
    
    # Create raw weather table
    conn.execute("""
        CREATE SEQUENCE IF NOT EXISTS weather_id_seq
    """)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw_weather (
            id INTEGER DEFAULT nextval('weather_id_seq'),
            city VARCHAR,
            country VARCHAR,
            timestamp TIMESTAMP,
            latitude DOUBLE,
            longitude DOUBLE,
            variable VARCHAR,
            value DOUBLE,
            unit VARCHAR,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create location dimension table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS dim_locations (
            city VARCHAR PRIMARY KEY,
            country VARCHAR,
            latitude DOUBLE,
            longitude DOUBLE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Insert locations if not exist
    for city, data in CITIES.items():
        conn.execute("""
            INSERT OR IGNORE INTO dim_locations (city, country, latitude, longitude)
            VALUES (?, ?, ?, ?)
        """, (city, data["country"], data["lat"], data["lon"]))
    
    conn.commit()
    conn.close()
    logger.info("Database schema created successfully")


def fetch_weather_data(city: str, coords: dict) -> dict:
    """Fetch weather data from Open-Meteo API for a specific city."""
    params = {
        "latitude": coords["lat"],
        "longitude": coords["lon"],
        "daily": WEATHER_VARIABLES,
        "timezone": "auto",
        "past_days": 7,
        "forecast_days": 7,
    }
    
    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        logger.info(f"Successfully fetched data for {city}")
        return {"city": city, "country": coords["country"], "data": data}
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching data for {city}: {e}")
        return None


def transform_to_records(weather_data: dict) -> list:
    """Transform API response to database records."""
    if not weather_data:
        return []
    
    city = weather_data["city"]
    country = weather_data["country"]
    data = weather_data["data"]
    
    records = []
    daily = data.get("daily", {})
    dates = daily.get("time", [])
    
    for i, date in enumerate(dates):
        timestamp = datetime.fromisoformat(date)
        
        for variable in WEATHER_VARIABLES:
            value = daily.get(variable, [None] * len(dates))[i]
            if value is not None:
                records.append({
                    "city": city,
                    "country": country,
                    "timestamp": timestamp,
                    "latitude": data["latitude"],
                    "longitude": data["longitude"],
                    "variable": variable,
                    "value": float(value) if value else None,
                    "unit": get_unit_for_variable(variable),
                })
    
    return records


def get_unit_for_variable(variable: str) -> str:
    """Get the unit for each weather variable."""
    units = {
        "temperature_2m_max": "°C",
        "temperature_2m_min": "°C",
        "temperature_2m_mean": "°C",
        "precipitation_sum": "mm",
        "precipitation_probability_max": "%",
        "wind_speed_10m_max": "km/h",
        "weather_code": "code",
    }
    return units.get(variable, "")


def store_weather_data(db_path: str, records: list):
    """Store weather records in DuckDB."""
    if not records:
        logger.warning("No records to store")
        return
    
    conn = duckdb.connect(db_path)
    
    # Insert records
    for record in records:
        conn.execute("""
            INSERT INTO raw_weather (city, country, timestamp, latitude, longitude, variable, value, unit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record["city"],
            record["country"],
            record["timestamp"],
            record["latitude"],
            record["longitude"],
            record["variable"],
            record["value"],
            record["unit"],
        ))
    
    conn.commit()
    conn.close()
    logger.info(f"Stored {len(records)} weather records")


def run_collection(db_path: str = "data/weather_latest.duckdb"):
    """Main function to run the weather data collection."""
    logger.info("Starting weather data collection...")
    
    # Create database schema
    create_database_schema(db_path)
    
    # Fetch data for each city
    all_records = []
    for city, coords in CITIES.items():
        logger.info(f"Fetching weather data for {city}...")
        weather_data = fetch_weather_data(city, coords)
        
        if weather_data:
            records = transform_to_records(weather_data)
            all_records.extend(records)
        
        # Rate limiting - be nice to the API
        time.sleep(1)
    
    # Store all records
    if all_records:
        store_weather_data(db_path, all_records)
        logger.info(f"Collection complete! Total records: {len(all_records)}")
    else:
        logger.warning("No data was collected")


if __name__ == "__main__":
    run_collection()
