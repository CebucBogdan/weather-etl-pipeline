# Weather Data Pipeline Tests

This directory contains tests for the weather data pipeline.

## Test Structure

```
tests/
├── __init__.py
├── conftest.py           # Pytest configuration
├── test_collector.py     # Tests for the weather collector
├── test_dashboard.py     # Tests for the Streamlit dashboard
└── README.md            # This file
```

## Running Tests

### Install Dependencies

```bash
pip install -r requirements.txt
pip install -r requirements-test.txt
```

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test Files

```bash
# Test only the collector
pytest tests/test_collector.py -v

# Test only the dashboard
pytest tests/test_dashboard.py -v
```

### Run with Coverage

```bash
pytest tests/ --cov=src --cov=dashboard --cov-report=html
```

## Test Coverage

### Collector Tests (`test_collector.py`)
- **TestCitiesConfiguration**: Validates city configuration
- **TestWeatherVariables**: Tests weather variable definitions
- **TestUnitMapping**: Tests unit conversions
- **TestFetchWeatherData**: Tests API fetching with mocks
- **TestTransformToRecords**: Tests data transformation
- **TestDatabaseOperations**: Tests DuckDB operations
- **TestIntegration**: End-to-end integration tests

### Dashboard Tests (`test_dashboard.py`)
- **TestDashboardImports**: Validates module imports
- **TestSampleData**: Tests sample data generation
- **TestDashboardQueries**: Tests SQL query structure
- **TestStreamlitConfig**: Tests Streamlit configuration
- **TestDashboardComponents**: Tests UI components
- **TestDataLoading**: Tests data loading functions

## Notes

- Tests use mocks for external dependencies (API, database)
- DuckDB tests use temporary directories for isolation
- Dashboard tests check for syntax errors and component existence
