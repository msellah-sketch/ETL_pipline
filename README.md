# ETL Pipeline – Production Line Data Integration

## Project Overview
This project implements an ETL (Extract, Transform, Load) pipeline for a manufacturing
production line. The objective is to extract sensor and quality inspection data from CSV
files, clean and transform it, and load it into a centralized SQLite database for
monitoring and analysis.

The project simulates a real industrial data engineering scenario where production data
is scattered and needs to be structured for decision-making.

## Data Sources
- **Smart Manufacturing IoT-Cloud Monitoring Dataset**
  - Contains machine sensor readings such as temperature, pressure, vibration, and power.
- **Industrial IoT Fault Detection Dataset**
  - Contains quality inspection results, defect flags, and machine status information.

## ETL Pipeline Description

### 1. Extract
- Read sensor and quality data from CSV files
- Handle missing files and encoding issues
- Convert timestamps to datetime format

### 2. Transform
- Clean sensor data by replacing error values (-999, -1) with null values
- Validate acceptable ranges for temperature, pressure, and vibration
- Standardize column names and identifiers
- Join sensor data with quality inspection data using machine and timestamp
- Generate hourly production summaries
- Calculate defect rates and basic statistics

### 3. Load
- Create and populate a SQLite database
- Store detailed sensor data, quality checks, and aggregated hourly summaries

## Database Structure
The SQLite database contains the following tables:
- **sensor_readings**: detailed machine sensor data
- **quality_checks**: inspection results and defect information
- **hourly_summary**: aggregated hourly metrics per machine and line



