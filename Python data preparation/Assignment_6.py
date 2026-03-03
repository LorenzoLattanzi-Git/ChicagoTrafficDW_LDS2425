import pyodbc

# Database connection settings
server = 'tcp:lds.di.unipi.it'
database = 'Group_ID_28_DB'
username = 'Group_ID_28'
password = '6F400GUA'
connection_string = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};UID={username};PWD={password}"

# Create the connection to the database
conn = pyodbc.connect(connection_string)
cursor = conn.cursor()

def create_ssis_tables():
    # Step 1: Get all table names in the specified database
    cursor.execute("""
    SELECT t.name
    FROM sys.tables t
    """)
    tables = cursor.fetchall()

    for table in tables:
        table_name = table[0]
        
        # Step 2: Get primary key column(s) for the table
        cursor.execute(f"""
        SELECT c.COLUMN_NAME
        FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE c
        JOIN INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
        ON c.CONSTRAINT_NAME = tc.CONSTRAINT_NAME
        WHERE tc.TABLE_NAME = '{table_name}' AND tc.CONSTRAINT_TYPE = 'PRIMARY KEY'
        """)
        primary_keys = [row[0] for row in cursor.fetchall()]

        # Step 3: Create the query to copy 10% of the data
        create_table_query = f"""
        SELECT TOP 10 PERCENT * 
        INTO {table_name}_SSIS
        FROM {table_name}
        """
        
        try:
            # Create the table with 10% of the records
            cursor.execute(create_table_query)
            conn.commit()
            print(f"Table {table_name}_SSIS created successfully.")
            
            # Step 4: Recreate the primary key
            if primary_keys:
                primary_key_query = f"""
                ALTER TABLE {table_name}_SSIS
                ADD CONSTRAINT PK_{table_name}_SSIS PRIMARY KEY ({', '.join(primary_keys)});
                """
                cursor.execute(primary_key_query)
                conn.commit()
                print(f"Primary key added to {table_name}_SSIS.")
        
        except Exception as e:
            print(f"Error creating table {table_name}_SSIS: {e}")
            continue

def ensure_foreign_key_consistency():
    # Step 5: Copy related data for foreign key consistency
    cursor.execute("""
    SELECT fk.name AS fk_name, 
           parent.name AS parent_table, 
           parent_col.name AS parent_column,
           ref.name AS referenced_table,
           ref_col.name AS referenced_column
    FROM sys.foreign_keys fk
    INNER JOIN sys.foreign_key_columns fk_cols
        ON fk.object_id = fk_cols.constraint_object_id
    INNER JOIN sys.tables parent
        ON fk_cols.parent_object_id = parent.object_id
    INNER JOIN sys.columns parent_col
        ON fk_cols.parent_object_id = parent_col.object_id AND fk_cols.parent_column_id = parent_col.column_id
    INNER JOIN sys.tables ref
        ON fk_cols.referenced_object_id = ref.object_id
    INNER JOIN sys.columns ref_col
        ON fk_cols.referenced_object_id = ref_col.object_id AND fk_cols.referenced_column_id = ref_col.column_id
    """)
    
    foreign_keys = cursor.fetchall()
    for fk in foreign_keys:
        parent_table, parent_column, referenced_table, referenced_column = fk[1], fk[2], fk[3], fk[4]
        
        # Ensure that foreign key references are consistent
        try:
            query = f"""
            INSERT INTO {referenced_table}_SSIS ({referenced_column})
            SELECT DISTINCT {referenced_column}
            FROM {parent_table}_SSIS
            WHERE {referenced_column} NOT IN (SELECT {referenced_column} FROM {referenced_table}_SSIS);
            """
            cursor.execute(query)
            conn.commit()
            print(f"Consistency ensured for FK from {parent_table} to {referenced_table}.")
        except Exception as e:
            print(f"Error ensuring FK consistency for {parent_table} -> {referenced_table}: {e}")

# Create SSIS tables
create_ssis_tables()

# Ensure foreign key consistency
ensure_foreign_key_consistency()

# Close the connection
cursor.close()
conn.close()
