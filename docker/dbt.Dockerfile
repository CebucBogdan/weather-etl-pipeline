FROM python:3.11-slim

WORKDIR /dbt_project

# Install dbt with DuckDB adapter
RUN pip install --no-cache-dir dbt-duckdb

# Copy dbt project
COPY dbt_project/ ./dbt_project/

# Copy data directory  
RUN mkdir -p /data

# Run dbt deps and dbt run as separate commands using shell
CMD sh -c "dbt deps && dbt run"
