import pandas as pd
from datetime import datetime, timedelta
import os
import sqlite3

# Phase 1: EXTRACT

def extract_sensor_data(file_path):
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return pd.DataFrame()  # Return an empty DataFrame
    
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return pd.DataFrame()  # Return an empty DataFrame

    # Rename columns to match expected names
    df.rename(columns={
        'Temperature (°C)': 'temperature',
        'Pressure (bar)': 'pressure',
        'Vibration (mm/s)': 'vibration'
    }, inplace=True)

    # Add machine_id if not present
    if 'machine_id' not in df.columns:
        df['machine_id'] = 'Machine_1'
    
    df['machine_id'] = df['machine_id'].astype(str)

    # last_seven_days = datetime.now() - timedelta(days=7)
    # df['Timestamp'] = pd.to_datetime(df['Timestamp'], errors='coerce')
    # df.rename(columns={'Timestamp': 'timestamp'}, inplace=True)
    # filtered_df = df[df['timestamp'] >= last_seven_days]
    
    # For testing, skip date filtering
    df['Timestamp'] = pd.to_datetime(df['Timestamp'], errors='coerce')
    df.rename(columns={'Timestamp': 'timestamp'}, inplace=True)
    filtered_df = df
    
    return filtered_df[['timestamp', 'machine_id', 'temperature', 'pressure', 'vibration']]

def extract_quality_data(file_path):
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return pd.DataFrame()  # Return an empty DataFrame

    try:
        df = pd.read_csv(file_path, encoding='utf-8')
    except UnicodeDecodeError:
        try:
            df = pd.read_csv(file_path, encoding='ISO-8859-1')
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return pd.DataFrame()  # Return an empty DataFrame

    if 'status' in df.columns:
        df = df[df['status'] == 'completed']
    
    # Rename columns to match expected names
    df.rename(columns={'machine_status': 'result', 'failure_type': 'defect_type'}, inplace=True)
    
    # Ensure timestamp is datetime
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    
    df['machine_id'] = df['machine_id'].astype(str)
    
    df['line_id'] = 'Line_1'
    
    return df  # Return DataFrame with quality check results

# Phase 2: TRANSFORM

def clean_sensor_data(df):
    df.replace([-999, -1, None], pd.NA, inplace=True)
    df['temperature'] = df['temperature'].where(df['temperature'].between(0, 150), pd.NA)
    df['pressure'] = df['pressure'].where(df['pressure'].between(0, 10), pd.NA)
    df['vibration'] = df['vibration'].where(df['vibration'].between(0, 100), pd.NA)
    df.ffill(inplace=True)
    df['data_quality'] = 'good'
    df.loc[df.isna().any(axis=1), 'data_quality'] = 'invalid'
    return df

def standardize_data(df):
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['machine_id'] = df['machine_id'].str.lower().str.replace(' ', '_')
    df.columns = df.columns.str.replace(' ', '_')
    df['record_id'] = range(1, len(df) + 1)
    df['line_id'] = 'Line_1'
    df['power'] = None
    return df

def join_sensor_quality(sensor_df, quality_df):
    merged_df = pd.merge(sensor_df, quality_df, on=['timestamp', 'machine_id'], how='left', suffixes=('', '_quality'))
    merged_df['quality_status'] = merged_df['result'].apply(lambda x: 'not_checked' if pd.isna(x) else x)
    return merged_df

def calculate_hourly_summaries(merged_df):
    merged_df['hour'] = merged_df['timestamp'].dt.floor('h')
    summary_df = merged_df.groupby(['hour', 'machine_id']).agg(
        avg_temperature=('temperature', 'mean'),
        min_temperature=('temperature', 'min'),
        max_temperature=('temperature', 'max'),
        avg_pressure=('pressure', 'mean'),
        avg_vibration=('vibration', 'mean'),
        total_checks=('result', 'count'),
        defect_count=('defect_type', lambda x: (x == 'defect').sum()),
    ).reset_index()
    summary_df['defect_rate'] = (summary_df['defect_count'] / summary_df['total_checks']) * 100
    summary_df['line_id'] = 'Line_1'
    return summary_df

# Phase 3: LOAD

def create_database_schema(db_name):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sensor_readings (
        record_id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        line_id TEXT,
        machine_id TEXT,
        temperature REAL,
        pressure REAL,
        vibration REAL,
        power REAL,
        data_quality TEXT
    );''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quality_checks (
        check_id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        line_id TEXT,
        machine_id TEXT,
        result TEXT,
        defect_type TEXT
    );''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS hourly_summary (
        summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
        hour DATETIME,
        line_id TEXT,
        machine_id TEXT,
        avg_temperature REAL,
        min_temperature REAL,
        max_temperature REAL,
        avg_pressure REAL,
        avg_vibration REAL,
        total_checks INTEGER,
        defect_count INTEGER,
        defect_rate REAL
    );''')

    conn.commit()
    conn.close()

def create_db_connection(db_name):
    return sqlite3.connect(db_name)

def load_data_to_database(sensor_df, quality_df, summary_df, db_name):
    conn = create_db_connection(db_name)
    
    sensor_df.drop('record_id', axis=1).to_sql('sensor_readings', conn, if_exists='append', index=False)
    quality_df[['timestamp', 'line_id', 'machine_id', 'result', 'defect_type']].to_sql('quality_checks', conn, if_exists='append', index=False)
    summary_df.to_sql('hourly_summary', conn, if_exists='append', index=False)
    
    conn.close()

def test_queries(db_name):
    conn = create_db_connection(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM sensor_readings;")
    print("Total Sensor Records:", cursor.fetchone()[0])

    cursor.execute("SELECT * FROM hourly_summary WHERE line_id = 'Line_1' ORDER BY hour DESC LIMIT 10;")
    print("Hourly Summary for Line_1:", cursor.fetchall())

    cursor.execute("SELECT hour, line_id, machine_id, defect_rate FROM hourly_summary WHERE defect_rate > 5.0 ORDER BY defect_rate DESC;")
    print("High Defect Rate Hours:", cursor.fetchall())

    cursor.execute("SELECT data_quality, COUNT(*) as count FROM sensor_readings GROUP BY data_quality;")
    print("Data Quality Distribution:", cursor.fetchall())

    cursor.execute("""
    SELECT s.timestamp, s.machine_id, s.temperature, q.result as quality_result
    FROM sensor_readings s
    LEFT JOIN quality_checks q ON s.machine_id = q.machine_id AND s.timestamp = q.timestamp
    LIMIT 10;""")
    print("Sensor Data with Quality Checks:", cursor.fetchall())

    cursor.execute("""
    SELECT machine_id, AVG(temperature) as avg_temp, MIN(temperature) as min_temp,
    MAX(temperature) as max_temp FROM sensor_readings GROUP BY machine_id;""")
    print("Average Temperature by Machine:", cursor.fetchall())

    conn.close()

# Example Usage
if __name__ == "__main__":
    sensor_file = 'industrial_fault_detection_data_1000.csv'
    quality_file = 'smart_manufacturing_data.csv'
    db_name = 'production.db'

    # Extract data
    sensor_df = extract_sensor_data(sensor_file)
    quality_df = extract_quality_data(quality_file)
    sensor_df = extract_sensor_data(sensor_file)  
    print("Sensor Data Extracted:", sensor_df.shape)   
    quality_df = extract_quality_data(quality_file)   
    print("Quality Data Extracted:", quality_df.shape)

    # Clean and transform data
    cleaned_sensor_df = clean_sensor_data(sensor_df)
    standardized_sensor_df = standardize_data(cleaned_sensor_df)
    merged_df = join_sensor_quality(standardized_sensor_df, quality_df)
    summary_df = calculate_hourly_summaries(merged_df)

    # Create database schema and load data
    create_database_schema(db_name)
    load_data_to_database(standardized_sensor_df, quality_df, summary_df, db_name)

    # Test the pipeline
    test_queries(db_name)