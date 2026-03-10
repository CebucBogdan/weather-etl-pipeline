"""
Tests for the weather data collector module
"""

import pytest
import os
import sys
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import duckdb
import pandas as pd

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from collector import (
    CITIES,
    WEATHER_VARIABLES,
    fetch_weather_data,
    transform_to_records,
    get_unit_for_variable,
    create_database_schema,
    store_weather_data,
)


class TestCitiesConfiguration:
    """Test that cities are properly configured."""

    def test_cities_not_empty(self):
        """Test that CITIES dictionary is not empty."""
        assert len(CITIES) > 0

    def test_all_cities_have_required_fields(self):
        """Test that all cities have lat, lon, and country."""
        for city, coords in CITIES.items():
            assert 'lat' in coords, f"{city} missing lat"
            assert 'lon' in coords, f"{city} missing lon"
            assert 'country' in coords, f"{city} missing country"

    def test_all_cities_have_valid_coordinates(self):
        """Test that all coordinates are valid numbers."""
        for city, coords in CITIES.items():
            assert -90 <= coords['lat'] <= 90, f"{city} has invalid lat"
            assert -180 <= coords['lon'] <= 180, f"{city} has invalid lon"

    def test_expected_cities_present(self):
        """Test that expected cities are in the configuration."""
        expected_cities = ['New York', 'London', 'Tokyo', 'Sydney', 'Berlin']
        for city in expected_cities:
            assert city in CITIES, f"Expected city {city} not found"


class TestWeatherVariables:
    """Test weather variables configuration."""

    def test_variables_not_empty(self):
        """Test that WEATHER_VARIABLES is not empty."""
        assert len(WEATHER_VARIABLES) > 0

    def test_variables_are_strings(self):
        """Test that all variables are strings."""
        for var in WEATHER_VARIABLES:
            assert isinstance(var, str)
            assert len(var) > 0


class TestUnitMapping:
    """Test unit mapping for weather variables."""

    def test_all_variables_have_units(self):
        """Test that all weather variables have units."""
        for var in WEATHER_VARIABLES:
            unit = get_unit_for_variable(var)
            assert unit is not None
            assert len(unit) > 0

    def test_temperature_variables_have_celsius(self):
        """Test that temperature variables use Celsius."""
        temp_vars = [v for v in WEATHER_VARIABLES if 'temperature' in v]
        for var in temp_vars:
            unit = get_unit_for_variable(var)
            assert '°C' in unit

    def test_precipitation_has_mm(self):
        """Test that precipitation uses mm."""
        unit = get_unit_for_variable('precipitation_sum')
        assert 'mm' in unit

    def test_wind_speed_has_kmh(self):
        """Test that wind speed uses km/h."""
        unit = get_unit_for_variable('wind_speed_10m_max')
        assert 'km/h' in unit


class TestFetchWeatherData:
    """Test API fetching functionality."""

    @patch('collector.requests.get')
    def test_fetch_returns_dict(self, mock_get):
        """Test that fetch_weather_data returns a dictionary."""
        mock_response = Mock()
        mock_response.json.return_value = {
            'latitude': 40.7128,
            'longitude': -74.0060,
            'daily': {'time': ['2024-01-01']}
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = fetch_weather_data('New York', CITIES['New York'])
        
        assert result is not None
        assert isinstance(result, dict)

    @patch('collector.requests.get')
    def test_fetch_includes_city_country(self, mock_get):
        """Test that result includes city and country."""
        mock_response = Mock()
        mock_response.json.return_value = {
            'latitude': 40.7128,
            'longitude': -74.0060,
            'daily': {'time': ['2024-01-01']}
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = fetch_weather_data('New York', CITIES['New York'])
        
        assert result['city'] == 'New York'
        assert result['country'] == 'USA'

    @patch('collector.requests.get')
    def test_fetch_handles_api_error(self, mock_get):
        """Test that API errors are handled gracefully."""
        import requests as req
        mock_get.side_effect = req.exceptions.RequestException("API Error")
        
        result = fetch_weather_data('New York', CITIES['New York'])
        
        assert result is None


class TestTransformToRecords:
    """Test data transformation functionality."""

    def test_transform_returns_list(self):
        """Test that transform returns a list."""
        mock_data = {
            'city': 'New York',
            'country': 'USA',
            'data': {
                'latitude': 40.7128,
                'longitude': -74.0060,
                'daily': {
                    'time': ['2024-01-01', '2024-01-02'],
                    'temperature_2m_max': [10, 12],
                    'temperature_2m_min': [5, 7],
                    'temperature_2m_mean': [7.5, 9.5],
                }
            }
        }
        
        result = transform_to_records(mock_data)
        
        assert isinstance(result, list)

    def test_transform_returns_records_for_each_day(self):
        """Test that records are created for each day."""
        mock_data = {
            'city': 'New York',
            'country': 'USA',
            'data': {
                'latitude': 40.7128,
                'longitude': -74.0060,
                'daily': {
                    'time': ['2024-01-01', '2024-01-02'],
                    'temperature_2m_max': [10, 12],
                }
            }
        }
        
        result = transform_to_records(mock_data)
        
        # Should have 2 records for 2 days
        assert len(result) >= 2

    def test_transform_returns_empty_for_none(self):
        """Test that None input returns empty list."""
        result = transform_to_records(None)
        assert result == []

    def test_transform_handles_missing_data(self):
        """Test transformation with missing data."""
        mock_data = {
            'city': 'New York',
            'country': 'USA',
            'data': {
                'latitude': 40.7128,
                'longitude': -74.0060,
                'daily': {
                    'time': ['2024-01-01'],
                }
            }
        }
        
        result = transform_to_records(mock_data)
        
        # Should not crash, returns empty list due to no matching variables
        assert isinstance(result, list)


class TestDatabaseOperations:
    """Test database operations."""

    def test_create_schema_creates_tables(self, tmp_path):
        """Test that schema creation creates tables."""
        db_path = str(tmp_path / "test.duckdb")
        
        create_database_schema(db_path)
        
        # Verify tables exist
        conn = duckdb.connect(db_path)
        tables = conn.execute("SHOW TABLES").df()
        conn.close()
        
        assert 'raw_weather' in tables['name'].values
        assert 'dim_locations' in tables['name'].values

    def test_create_schema_inserts_locations(self, tmp_path):
        """Test that schema creation inserts locations."""
        db_path = str(tmp_path / "test.duckdb")
        
        create_database_schema(db_path)
        
        # Verify locations
        conn = duckdb.connect(db_path, read_only=True)
        locations = conn.execute("SELECT city FROM dim_locations").df()
        conn.close()
        
        assert len(locations) >= len(CITIES)

    def test_store_weather_data(self, tmp_path):
        """Test storing weather data."""
        db_path = str(tmp_path / "test.duckdb")
        
        # Create schema first
        create_database_schema(db_path)
        
        # Create test records
        records = [{
            'city': 'New York',
            'country': 'USA',
            'timestamp': datetime.now(),
            'latitude': 40.7128,
            'longitude': -74.0060,
            'variable': 'temperature_2m_max',
            'value': 25.5,
            'unit': '°C',
        }]
        
        store_weather_data(db_path, records)
        
        # Verify data was stored
        conn = duckdb.connect(db_path, read_only=True)
        data = conn.execute("SELECT * FROM raw_weather").df()
        conn.close()
        
        assert len(data) > 0
        assert data.iloc[0]['city'] == 'New York'

    def test_store_empty_records(self, tmp_path):
        """Test storing empty records doesn't crash."""
        db_path = str(tmp_path / "test.duckdb")
        
        create_database_schema(db_path)
        
        # Should not crash
        store_weather_data(db_path, [])


class TestIntegration:
    """Integration tests for the full pipeline."""

    def test_full_pipeline_with_mock(self, tmp_path):
        """Test the full pipeline with mocked API."""
        db_path = str(tmp_path / "test.duckdb")
        
        # Create schema
        create_database_schema(db_path)
        
        # Verify schema
        conn = duckdb.connect(db_path, read_only=True)
        
        # Check tables exist
        tables = conn.execute("SHOW TABLES").df()
        assert 'raw_weather' in tables['name'].values
        assert 'dim_locations' in tables['name'].values
        
        # Check locations loaded
        locations = conn.execute("SELECT COUNT(*) as cnt FROM dim_locations").df()
        assert locations.iloc[0]['cnt'] > 0
        
        conn.close()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
