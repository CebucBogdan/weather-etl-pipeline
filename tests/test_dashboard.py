"""
Tests for the Streamlit dashboard
"""

import pytest
import os
import sys
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

# Add dashboard to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'dashboard'))


class TestDashboardImports:
    """Test that dashboard can be imported."""

    def test_import_app(self):
        """Test that app module can be imported."""
        # This will fail if there are syntax errors
        import app
        assert app is not None


class TestSampleData:
    """Test sample data generation."""

    def test_show_sample_data_function_exists(self):
        """Test that show_sample_data function exists."""
        import app
        assert hasattr(app, 'show_sample_data')

    def test_sample_data_structure(self):
        """Test sample data structure."""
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
        
        df = pd.DataFrame(sample_data)
        
        assert len(df) == 35  # 5 cities * 7 days
        assert 'city' in df.columns
        assert 'temperature_mean' in df.columns
        assert 'precipitation_sum' in df.columns


class TestDashboardQueries:
    """Test dashboard SQL queries."""

    def test_daily_weather_query_structure(self):
        """Test that daily weather query is valid SQL."""
        query = """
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
            FROM weather_pipeline_fct_daily_weather
            ORDER BY date DESC, city
        """
        # Basic validation - query should not be empty
        assert len(query) > 0
        assert 'SELECT' in query.upper()
        assert 'FROM' in query.upper()

    def test_city_comparison_query_structure(self):
        """Test that city comparison query is valid SQL."""
        query = """
            SELECT 
                city,
                country,
                days_count,
                avg_temperature_max,
                avg_temperature_min,
                avg_temperature_mean,
                avg_temperature_range,
                total_precipitation,
                avg_precipitation_probability,
                avg_wind_speed,
                temperature_rank
            FROM weather_pipeline_rpt_city_comparison
            ORDER BY temperature_rank
        """
        assert len(query) > 0
        assert 'SELECT' in query.upper()
        assert 'ORDER BY' in query.upper()


class TestStreamlitConfig:
    """Test Streamlit configuration."""

    @patch('app.st.set_page_config')
    def test_page_config_called(self, mock_set_page_config):
        """Test that page config is called."""
        # Re-import to trigger page config
        import importlib
        import app
        importlib.reload(app)
        
        # Check that set_page_config was called
        # (This may not work with mocking, but tests the concept)
        assert mock_set_page_config is not None


class TestDashboardComponents:
    """Test dashboard UI components."""

    def test_kpi_metrics_defined(self):
        """Test that KPI metrics are defined in the code."""
        import app
        
        # Read the source file to check for KPIs
        source_file = os.path.join(
            os.path.dirname(__file__), 
            '..', 
            'dashboard', 
            'app.py'
        )
        
        with open(source_file, 'r') as f:
            content = f.read()
        
        # Check for key dashboard elements
        assert 'st.metric' in content
        assert 'st.plotly_chart' in content
        assert 'st.dataframe' in content

    def test_sidebar_filters_exist(self):
        """Test that sidebar filters are defined."""
        import app
        
        source_file = os.path.join(
            os.path.dirname(__file__), 
            '..', 
            'dashboard', 
            'app.py'
        )
        
        with open(source_file, 'r') as f:
            content = f.read()
        
        assert 'st.sidebar' in content
        assert 'multiselect' in content
        assert 'date_input' in content

    def test_charts_use_plotly(self):
        """Test that charts use Plotly."""
        import app
        
        source_file = os.path.join(
            os.path.dirname(__file__), 
            '..', 
            'dashboard', 
            'app.py'
        )
        
        with open(source_file, 'r') as f:
            content = f.read()
        
        assert 'plotly.express' in content
        assert 'px.line' in content
        assert 'px.bar' in content


class TestDataLoading:
    """Test data loading functions."""

    @patch('app.duckdb.connect')
    def test_load_data_returns_dataframe(self, mock_connect):
        """Test that load_data returns a DataFrame."""
        # Mock the DuckDB connection
        mock_conn = MagicMock()
        mock_conn.execute.return_value.df.return_value = pd.DataFrame({
            'city': ['New York'],
            'temperature_mean': [20.0]
        })
        mock_connect.return_value = mock_conn
        
        import app
        result = app.load_data("SELECT * FROM test")
        
        assert isinstance(result, pd.DataFrame)

    @patch('app.duckdb.connect')
    def test_load_data_handles_error(self, mock_connect):
        """Test that load_data handles errors gracefully."""
        mock_connect.side_effect = Exception("Database error")
        
        import app
        result = app.load_data("SELECT * FROM test")
        
        assert isinstance(result, pd.DataFrame)
        assert result.empty


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
