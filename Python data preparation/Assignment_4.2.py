import os
import csv

# Define schema mapping for the tables
schema = {
    "Group_ID_28.Cause": ["RD_NO","PRIM_CONTRIBUTORY_CAUSE", "SEC_CONTRIBUTORY_CAUSE"],
    "Group_ID_28.Crash": ["RD_NO", "REPORT_TYPE", "FIRST_CRASH_TYPE", "CRASH_TYPE", "NUM_UNITS", 
                          "DATE_POLICE_NOTIFIED", "WEATHER_CONDITION", "CRASH_DATE"],
    "Group_ID_28.Date": ["CRASH_DATE", "CRASH_HOUR", "CRASH_DAY_OF_WEEK", "CRASH_MONTH"],
    "Group_ID_28.Geography": ["RD_NO","STREET_NAME", "STREET_NO", "STREET_DIRECTION", 
                               "BEAT_OF_OCCURRENCE", "LATITUDE", "LONGITUDE", "LOCATION"],
    "Group_ID_28.Injury": ["RD_NO","INJURIES_NON_INCAPACITATING", "INJURIES_REPORTED_NOT_EVIDENT", 
                           "INJURIES_NO_INDICATION", "INJURIES_UNKNOWN", "INJURIES_FATAL", 
                           "INJURIES_INCAPACITATING", "MOST_SEVERE_INJURY"],
    "Group_ID_28.Person": ["PERSON_ID", "CITY", "STATE", "AGE", "SEX", "PERSON_TYPE", 
                           "INJURY_CLASSIFICATION", "PHYSICAL_CONDITION", 
                           "BAC_RESULT", "SAFETY_EQUIPMENT", "EJECTION", "AIRBAG_DEPLOYED", 
                           "DRIVER_ACTION", "DRIVER_VISION"],
    "Group_ID_28.Road_Conditions": ["RD_NO","POSTED_SPEED_LIMIT", "TRAFFIC_CONTROL_DEVICE", 
                                    "DEVICE_CONDITION", "LIGHTING_CONDITION", 
                                    "TRAFFICWAY_TYPE", "ALIGNMENT", "ROADWAY_SURFACE_COND", 
                                    "ROAD_DEFECT"],
    "Group_ID_28.Vehicle": ["CRASH_UNIT_ID", "RD_NO", "VEHICLE_ID", "UNIT_NO", "MAKE", 
                            "MODEL", "LIC_PLATE_STATE", "VEHICLE_YEAR", "VEHICLE_TYPE", 
                            "VEHICLE_DEFECT", "VEHICLE_USE", "TRAVEL_DIRECTION", 
                            "MANEUVER", "FIRST_CONTACT_POINT", "OCCUPANT_CNT"],
}

# Input files
input_files = [
        "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Crashes_.csv",
        "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/People_.csv",
        "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Vehicles_.csv",
    ]
output_dir = "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/"

paths = {
        "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Injury.csv" : "INJURY_ID",
        "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Geography.csv": "GEOGRAPHY_ID",
        "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Road_Conditions.csv":"ROAD_CONDITIONS_ID",
        "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Cause.csv":"CAUSE_ID"
}

# Ensure output directory exists
os.makedirs(output_dir, exist_ok=True)

def read_csv(file_path):
    
    with open(file_path, mode="r", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)
        rows = list(reader)
    return headers, rows

def split_into_tables(schema, input_files, output_dir):
    
    # Dictionary to store headers and rows for each table
    table_data = {table: [] for table in schema.keys()}
    table_headers = {table: columns for table, columns in schema.items()}
    table_row_counts = {table: 0 for table in schema.keys()}  # To count rows for each table

    # Process each input file
    for file_path in input_files:
        headers, rows = read_csv(file_path)
        header_index_map = {col: idx for idx, col in enumerate(headers)}

        for table_name, columns in schema.items():
            # Identify column indices relevant to the current table
            selected_indices = [header_index_map[col] for col in columns if col in header_index_map]

            for row in rows:
                # Extract relevant columns for the table
                filtered_row = [row[idx] for idx in selected_indices]
                if len(filtered_row) == len(columns):  # Add only complete rows
                    table_data[table_name].append(filtered_row)
                    table_row_counts[table_name] += 1  # Increment the row count

    # Write each table to a separate CSV file
    for table_name, rows in table_data.items():
        output_file = os.path.join(output_dir, f"{table_name}.csv")
        with open(output_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(table_headers[table_name])  # Write headers
            writer.writerows(rows)  # Write rows
        print(f"Table '{table_name}' written to {output_file} with {table_row_counts[table_name]} rows")

def add_progressive_column(file_column_map):
   
    for file, new_column_name in file_column_map.items():
        # Open the input CSV file for reading
        with open(file, mode='r', newline='', encoding='utf-8') as infile:
            reader = csv.reader(infile)
            rows = list(reader)

        # Add the new column to the header and rows
        header = rows[0]  # First row is the header
        header.append(new_column_name)

        # Add progressive integer values to each row
        for index, row in enumerate(rows[1:], start=1):
            row.append(index)

        # Write the updated data back to the same file
        with open(file, mode='w', newline='', encoding='utf-8') as outfile:
            writer = csv.writer(outfile)
            writer.writerows(rows)

        print(f"New column '{new_column_name}' added to '{file}'.")

# Execute the function
split_into_tables(schema, input_files, output_dir)
add_progressive_column(paths)
