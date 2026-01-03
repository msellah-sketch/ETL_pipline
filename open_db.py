import sqlite3

conn = sqlite3.connect('production.db')
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [row[0] for row in cursor.fetchall()]
print("Tables in the database:")
for table in tables:
    print(f"- {table}")

    # Show schema for each table
    cursor.execute(f"PRAGMA table_info({table});")
    columns = cursor.fetchall()
    print(f"  Columns: {[col[1] for col in columns]}")

    # Show first 5 rows
    cursor.execute(f"SELECT * FROM {table} LIMIT 5;")
    rows = cursor.fetchall()
    print(f"  Sample data: {rows}")
    print()

conn.close()