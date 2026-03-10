#!/bin/bash
# Run tests for weather data pipeline

echo "========================================="
echo "Running Weather Data Pipeline Tests"
echo "========================================="

# Install test dependencies
echo ""
echo "Installing test dependencies..."
pip install -r requirements.txt
pip install -r requirements-test.txt

# Run pytest
echo ""
echo "Running tests..."
pytest tests/ -v --tb=short

echo ""
echo "========================================="
echo "Test run complete!"
echo "========================================="
