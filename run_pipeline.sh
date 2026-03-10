#!/bin/bash
# Weather Data Pipeline - Run Script
# This script runs the complete weather data pipeline locally

export PATH="$HOME/.local/bin:$PATH"

set -e

echo "========================================="
echo "Weather Data Pipeline"
echo "========================================="

# Create data directory
mkdir -p data

# Step 1: Install dependencies
echo ""
echo "Step 1: Installing dependencies..."
pip install -r requirements.txt

# Step 2: Run weather collector
echo ""
echo "Step 2: Collecting weather data..."
python3 src/collector.py

# Step 3: Run dbt transformations
echo ""
echo "Step 3: Running dbt transformations..."
cd dbt_project
dbt deps
dbt run
cd ..

# Step 4: Start Streamlit dashboard
echo ""
echo "Step 4: Starting Streamlit dashboard..."
echo "Dashboard will be available at: http://localhost:8501"
streamlit run dashboard/app.py --server.port 8501
