import csv
import os

# Paths to input and output files
people_file_path = "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/People_.csv"
damage_to_user_output = "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Damage_To_User.csv"
auxiliary_files_map = {
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Injury.csv": "INJURY_ID",
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Geography.csv": "GEOGRAPHY_ID",
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Road_Conditions.csv": "ROAD_CONDITIONS_ID",
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Cause.csv": "CAUSE_ID"
}

auxiliary_files = [
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Injury.csv",
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Geography.csv",
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Road_Conditions.csv",
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Cause.csv"
]
fact_map = {"C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Group_ID_28.Damage_To_User.csv": "FACT_ID"}



# Define the schema for Damage_To_User table
damage_to_user_schema = ["DAMAGE", "DAMAGE_CATEGORY", "PERSON_ID", "VEHICLE_ID", "RD_NO", "CRASH_DATE"]

# Ensure output directory exists
os.makedirs(os.path.dirname(damage_to_user_output), exist_ok=True)


def read_csv_to_dict(file_path, key_column):
    
    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return {row[key_column]: row for row in reader}


def write_dict_to_csv(file_path, headers, rows):
   
    with open(file_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def create_empty_damage_to_user(output_file, schema_columns):
    
    with open(output_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=schema_columns)
        writer.writeheader()
    print(f"Empty Damage_To_User CSV created at {output_file}.")


def populate_damage_to_user(people_file, damage_to_user_file, schema_columns):
    
    with open(people_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        people_rows = list(reader)

    # Create rows with the schema columns filled from People.csv
    damage_rows = []
    for person in people_rows:
        damage_row = {}
        for col in schema_columns:
            damage_row[col] = person.get(col, None)  # Directly fill with data from People.csv, leave as None if missing
        damage_rows.append(damage_row)

    # Write the populated rows to Damage_To_User.csv
    write_dict_to_csv(damage_to_user_file, headers=schema_columns, rows=damage_rows)
    print(f"Damage_To_User populated with {len(damage_rows)} rows from {people_file}.")
    print(f"Total rows in People.csv: {len(people_rows)}, Total rows in Damage_To_User.csv: {len(damage_rows)}.")


def merge_auxiliary_columns(damage_to_user_file, aux_files):
    
    # Read the Damage_To_User file to get the rows
    with open(damage_to_user_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        damage_data = list(reader)

    # Create an index of Damage_To_User rows by RD_NO for efficient lookup
    damage_index = {}
    for row in damage_data:
        rd_no = row["RD_NO"]
        if rd_no not in damage_index:
            damage_index[rd_no] = []
        damage_index[rd_no].append(row)

    # Iterate over each auxiliary file and process its rows
    for aux_file, aux_column in aux_files.items():
        aux_data = read_csv_to_dict(aux_file, key_column="RD_NO")

        # Add auxiliary column to matching rows in damage_data
        for rd_no, aux_row in aux_data.items():
            if rd_no in damage_index:
                for damage_row in damage_index[rd_no]:
                    damage_row[aux_column] = aux_row[aux_column]

    # Fill missing auxiliary columns with None
    all_columns = set(damage_data[0].keys())
    for _, aux_column in aux_files.items():
        if aux_column not in all_columns:
            for row in damage_data:
                row[aux_column] = None

    # Write the merged data back to the CSV file
    write_dict_to_csv(damage_to_user_file, headers=damage_data[0].keys(), rows=damage_data)
    print(f"Auxiliary columns merged into {damage_to_user_file} with duplicates of RD_NO handled.")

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

def remove_rd_no_column_from_aux_files(aux_files):
    
    for aux_file in aux_files:
        with open(aux_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        # Check if RD_NO is in the headers and remove it
        headers = reader.fieldnames
        if "RD_NO" in headers:
            headers.remove("RD_NO")

            # Remove the RD_NO field from all rows
            for row in rows:
                row.pop("RD_NO", None)

            # Overwrite the auxiliary file without RD_NO
            with open(aux_file, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows)

            print(f"Column 'RD_NO' removed from {aux_file}.")
        else:
            print(f"No 'RD_NO' column found in {aux_file}.")


# Execute the steps
create_empty_damage_to_user(damage_to_user_output, damage_to_user_schema)
populate_damage_to_user(people_file_path, damage_to_user_output, damage_to_user_schema)
merge_auxiliary_columns(damage_to_user_output, auxiliary_files_map)
add_progressive_column(fact_map)
remove_rd_no_column_from_aux_files(auxiliary_files)
