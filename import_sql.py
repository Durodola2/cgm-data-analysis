import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',
    database='cgm_database'
)

cursor = conn.cursor()

# Read and execute SQL file
sql_file = r"C:\Users\David\Desktop\cgm_dclp5_index(1).sql"

with open(sql_file, 'r', encoding='utf-8') as f:
    sql_content = f.read()

# First, extract and execute the CREATE TABLE statement
# Look for the full CREATE TABLE statement including all constraints
create_table_start = sql_content.find("CREATE TABLE")
if create_table_start == -1:
    create_table_start = sql_content.find("CREATE TABLE IF NOT EXISTS")

if create_table_start != -1:
    # Find the end of the CREATE TABLE statement (look for ENGINE=)
    engine_start = sql_content.find("ENGINE=", create_table_start)
    if engine_start != -1:
        # Find the semicolon after ENGINE
        create_table_end = sql_content.find(";", engine_start) + 1
        create_table_sql = sql_content[create_table_start:create_table_end]
        
        print("Executing CREATE TABLE...")
        print(create_table_sql[:200] + "...")
        
        # Replace unsupported collation
        create_table_sql = create_table_sql.replace("utf8mb4_0900_ai_ci", "utf8mb4_general_ci")
        
        try:
            cursor.execute(create_table_sql)
            conn.commit()
            print("[OK] Created table")
        except Exception as e:
            print(f"[ERROR] Creating table: {e}")
            # Try without IF NOT EXISTS
            if "IF NOT EXISTS" in create_table_sql:
                create_table_sql = create_table_sql.replace("IF NOT EXISTS", "")
                try:
                    cursor.execute(create_table_sql)
                    conn.commit()
                    print("[OK] Created table (retry)")
                except Exception as e2:
                    print(f"[ERROR] Creating table (retry): {e2}")
            conn.rollback()

# Now extract and execute INSERT statements
insert_start = sql_content.find("INSERT INTO")
if insert_start != -1:
    insert_sql = sql_content[insert_start:]
    
    # Split INSERT statements by semicolon
    statements = []
    current = ""
    for char in insert_sql:
        current += char
        if char == ';':
            statements.append(current)
            current = ""
    
    print(f"Found {len(statements)} INSERT statements")
    
    success_count = 0
    error_count = 0
    
    for i, statement in enumerate(statements):
        statement = statement.strip()
        if statement and statement.upper().startswith("INSERT"):
            try:
                cursor.execute(statement)
                conn.commit()
                success_count += 1
                if success_count % 100 == 0:
                    print(f"[{success_count}/{len(statements)}] OK")
            except Exception as e:
                error_count += 1
                if error_count <= 5:  # Only print first 5 errors
                    print(f"[ERROR] Statement {i+1}: {e}")
                conn.rollback()
    
    print(f"[OK] Processed {success_count} INSERT statements successfully")
    if error_count > 0:
        print(f"[INFO] {error_count} statements had errors")

cursor.close()
conn.close()

print("\nSQL import complete!")
