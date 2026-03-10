@echo off
REM Weather Data Pipeline - Windows Run Script

echo =========================================
echo Weather Data Pipeline
echo =========================================

REM Create data directory
if not exist "data" mkdir data

REM Step 1: Install dependencies
echo.
echo Step 1: Installing dependencies...
pip install -r requirements.txt

REM Step 2: Run weather collector
echo.
echo Step 2: Collecting weather data...
python src\collector.py

REM Step 3: Run dbt transformations
echo.
echo Step 3: Running dbt transformations...
cd dbt_project
dbt deps
dbt run
cd ..

REM Step 4: Start Streamlit dashboard
echo.
echo Step 4: Starting Streamlit dashboard...
echo Dashboard will be available at: http://localhost:8501
streamlit run dashboard\app.py --server.port 8501
