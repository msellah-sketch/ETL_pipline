import sqlite3

conn = sqlite3.connect('production.db')
cursor = conn.cursor()

# Check total records loaded
cursor.execute("SELECT COUNT(*) FROM sensor_readings;")
print("Total Sensor Records:", cursor.fetchone()[0])

# View hourly summary for a specific line
cursor.execute("SELECT * FROM hourly_summary WHERE line_id = 'Line_1' ORDER BY hour DESC LIMIT 10;")
print("Hourly Summary for Line_1:", cursor.fetchall())

# Find high defect rate hours
cursor.execute("SELECT hour, line_id, machine_id, defect_rate FROM hourly_summary WHERE defect_rate > 5.0 ORDER BY defect_rate DESC;")
print("High Defect Rate Hours:", cursor.fetchall())

# Check data quality distribution
cursor.execute("SELECT data_quality, COUNT(*) as count FROM sensor_readings GROUP BY data_quality;")
print("Data Quality Distribution:", cursor.fetchall())

# Join sensor data with quality checks
cursor.execute("""
SELECT s.timestamp, s.machine_id, s.temperature, q.result as quality_result
FROM sensor_readings s
LEFT JOIN quality_checks q ON s.machine_id = q.machine_id AND s.timestamp = q.timestamp
LIMIT 10;""")
print("Sensor Data with Quality Checks:", cursor.fetchall())

# Average temperature by machine
cursor.execute("""
SELECT machine_id, AVG(temperature) as avg_temp, MIN(temperature) as min_temp, MAX(temperature) as max_temp
FROM sensor_readings GROUP BY machine_id;""")
print("Average Temperature by Machine:", cursor.fetchall())

conn.close()