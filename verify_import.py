import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',
    database='cgm_database'
)

cursor = conn.cursor()

# Check if table exists
cursor.execute("SHOW TABLES LIKE 'cgm_dclp5_index'")
result = cursor.fetchone()

if result:
    print(f"[OK] Table 'cgm_dclp5_index' exists")
    
    # Count records
    cursor.execute("SELECT COUNT(*) FROM cgm_dclp5_index")
    count = cursor.fetchone()[0]
    print(f"[OK] Total records: {count}")
    
    # Show sample data
    cursor.execute("SELECT * FROM cgm_dclp5_index LIMIT 5")
    print("\nSample records:")
    for row in cursor.fetchall():
        print(row)
else:
    print("[ERROR] Table 'cgm_dclp5_index' does not exist")

cursor.close()
conn.close()
