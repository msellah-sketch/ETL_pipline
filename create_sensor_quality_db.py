import sqlite3

# Create a new DB file for sensor_with_quality results
conn = sqlite3.connect('sensor_with_quality.db')
cursor = conn.cursor()

# Create the sensor_with_quality table
cursor.execute('''
CREATE TABLE sensor_with_quality (
    timestamp TEXT,
    machine_id TEXT,
    temperature REAL,
    quality_result TEXT
);
''')

# Insert the data from the query results
sensor_data = [
    ('2023-03-10 00:00:00', 'machine_1', 64.81, None),
    ('2023-03-10 00:01:00', 'machine_1', 93.35, None),
    ('2023-03-10 00:02:00', 'machine_1', 119.84, None),
    ('2023-03-10 00:03:00', 'machine_1', 108.58, None),
    ('2023-03-10 00:04:00', 'machine_1', 114.52, None),
    ('2023-03-10 00:05:00', 'machine_1', 102.70, None),
    ('2023-03-10 00:06:00', 'machine_1', 105.38, None),
    ('2023-03-10 00:07:00', 'machine_1', 117.94, None),
    ('2023-03-10 00:08:00', 'machine_1', 69.97, None),
    ('2023-03-10 00:09:00', 'machine_1', 89.15, None)
]

cursor.executemany("INSERT INTO sensor_with_quality VALUES (?, ?, ?, ?);", sensor_data)

conn.commit()
conn.close()

print("Sensor with quality results saved to sensor_with_quality.db")