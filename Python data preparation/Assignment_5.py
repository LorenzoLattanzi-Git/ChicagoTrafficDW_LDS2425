import pyodbc
import csv
import os

# Database connection settings
server = 'tcp:lds.di.unipi.it'
database = 'Group_ID_28_DB'
username = 'Group_ID_28'
password = '6F400GUA'
connection_string = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};UID={username};PWD={password}"

# Your database schema
SCHEMA = {
   #"Group_ID_28.Cause": ["CAUSE_ID", "PRIM_CONTRIBUTORY_CAUSE", "SEC_CONTRIBUTORY_CAUSE"],
   #"Group_ID_28.Crash": ["RD_NO", "REPORT_TYPE", "FIRST_CRASH_TYPE", "CRASH_TYPE", "NUM_UNITS", "DATE_POLICE_NOTIFIED", "WEATHER_CONDITIONS"],
   #"Group_ID_28.Date": ["CRASH_DATE", "CRASH_HOUR", "CRASH_DAY_OF_WEEK", "CRASH_MONTH"],
   #"Group_ID_28.Geography": ["GEOGRAPHY_ID", "STREET_NAME", "STREET_NO", "STREET_DIRECTION", "BEAT_OF_OCCURRENCE", "LATITUDE", "LONGITUDE", "LOCATION"],
   #"Group_ID_28.Injury": ["INJURY_ID", "INJURIES_NON_INCAPACITATING", "INJURIES_REPORTED_NOT_EVIDENT", "INJURIES_NO_INDICATION", "INJURIES_UNKNOWN", "INJURIES_FATAL", "INJURIES_INCAPACITATING", "MOST_SEVERE_INJURY"],
   #"Group_ID_28.Person": ["PERSON_ID", "CITY", "STATE", "AGE", "SEX", "PERSON_TYPE", "INJURY_CLASSIFICATION", "PHYSICAL_CONDITION", "BAC_RESULT", "SAFETY_EQUIPMENT", "EJECTION", "AIRBAG_DEPLOYED", "DRIVER_ACTION", "DRIVER_VISION"],
   #"Group_ID_28.Road_Conditions": ["ROAD_CONDITIONS_ID", "POSTED_SPEED_LIMIT", "TRAFFIC_CONTROL_DEVICE", "DEVICE_CONDITIONS", "LIGHTING_CONDITIONS", "TRAFFICWAY_TYPE", "ALIGNMENT", "ROADWAY_SURFACE_COND", "ROAD_DEFECT"],
   #"Group_ID_28.Vehicle": ["CRASH_UNIT_ID", "VEHICLE_ID", "UNIT_NO", "MAKE", "MODEL", "LIC_STATE_PLATE", "VEHICLE_YEAR", "VEHICLE_TYPE", "VEHICLE_DEFECT", "VEHICLE_USE", "TRAVEL_DIRECTION", "MANEUVER", "FIRST_CONTACT_POINT", "OCCUPANT_COUNT"],
   "Group_ID_28.Damage_To_User": ["FACT_ID", "DAMAGE", "DAMAGE_CATEGORY", "PERSON_ID", "VEHICLE_ID", "RD_NO", "CRASH_DATE","INJURY_ID", "GEOGRAPHY_ID", "ROAD_CONDITIONS_ID", "CAUSE_ID"],
}


def reorder_csv_columns_in_place(input_folder):
    
    for table_name, column_order in SCHEMA.items():
        input_file = os.path.join(input_folder, f"{table_name}.csv")
        
        if not os.path.exists(input_file):
            print(f"File '{input_file}' non trovato. Ignorato...")
            continue

        try:
            temp_file = input_file + ".tmp"  # File temporaneo per evitare corruzioni
            with open(input_file, mode='r', encoding='utf-8') as infile, open(temp_file, mode='w', encoding='utf-8', newline='') as outfile:
                reader = csv.DictReader(infile)
                writer = csv.DictWriter(outfile, fieldnames=column_order)

                # Scrittura dell'intestazione e delle righe riorganizzate
                writer.writeheader()
                for row in reader:
                    reordered_row = {col: row.get(col, "") for col in column_order}
                    writer.writerow(reordered_row)

            # Sostituzione del file originale con quello temporaneo
            os.replace(temp_file, input_file)
            print(f"Colonne riorganizzate per '{table_name}'.")

        except Exception as e:
            print(f"Errore durante la riorganizzazione di '{input_file}': {e}")
            if os.path.exists(temp_file):
                os.remove(temp_file)

def insert_data(cursor, table_name, data, start_row):
   
    columns = SCHEMA[table_name]
    placeholders = ", ".join("?" for _ in columns)
    insert_query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"

    cursor.fast_executemany = True  # Enable batch execution
    batch_size = 50000
    rows_processed = 0
    for i, row in enumerate(data):
        if i < start_row:
            continue  # Skip rows before the start_row

        if len(row) != len(columns):
            print(f"Skipping row due to column mismatch: {row}")
            continue

        try:
            cursor.execute(insert_query, row)
            rows_processed += 1
            print("row_added" + str(i))

            if rows_processed % batch_size == 0:
                cursor.connection.commit()  # Commit every 10,000 rows
                print(f"Committed {rows_processed} rows for table {table_name}.")

        except pyodbc.IntegrityError as e:
            if "PRIMARY KEY" in str(e):
                print(f"Skipping row due to duplicate primary key: {row}" + " " +str(i))
            else:
                print(f"Failed to insert row: {row}. Error: {e}" + " " + str(i))

    # Final commit after processing all rows
    cursor.connection.commit()
    print(f"Final commit: Total {rows_processed} rows inserted into {table_name}.")


def load_csv_data(csv_folder_path, start_row):
   
    data = {}
    for table_name in SCHEMA.keys():
        file_name = f"{table_name}.csv"  # Construct expected file name
        file_path = os.path.join(csv_folder_path, file_name)
        if os.path.exists(file_path):
            with open(file_path, mode='r', encoding='utf-8') as file:
                reader = csv.reader(file)
                next(reader)  # Skip the header row
                rows = [tuple(row) for i, row in enumerate(reader) if i >= start_row]
                data[table_name] = rows
        else:
            print(f"CSV file for table {table_name} not found. Skipping...")
    return data


def main():
    csv_folder_path = "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/"  # Path to the folder containing CSV files
    
    #reorder_csv_columns_in_place(csv_folder_path)
    
    try:
        # Establish the connection
        cnxn = pyodbc.connect(connection_string)
        cursor = cnxn.cursor()

        # Set the starting row
        start_row = 0  # Example: Start inserting from row 1000

        # Load data from CSV files, starting from the specified row
        data_to_insert = load_csv_data(csv_folder_path, start_row=start_row)

        # Insert data into each table
        for table_name, rows in data_to_insert.items():
            print(f"Inserting into table: {table_name}")
            insert_data(cursor, table_name, rows, start_row)
            print(f"Inserted rows into {table_name} starting from row {start_row}.")

        print("Data insertion complete.")

    except pyodbc.Error as e:
        print(f"Database connection failed: {e}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'cnxn' in locals():
            cnxn.close()


main()
