import csv

def load_reference_data(reference_file, id_column1):
    # Load the second file into a dictionary using (id_column1) as keys
    reference_data = {}
    with open(reference_file, 'r') as ref_file:
        reader = csv.DictReader(ref_file)
        for row in reader:
            key = (row[id_column1])
            reference_data[key] = row  # Store the entire row for easy lookup
    return reference_data

def load_reference_data2(reference_file, id_column1, id_column2):
    # Load the second file into a dictionary using (id_column1, id_column2) as keys
    reference_data = {}
    with open(reference_file, 'r') as ref_file:
        reader = csv.DictReader(ref_file)
        for row in reader:
            key = (row[id_column1], row[id_column2])
            reference_data[key] = row  # Store the entire row for easy lookup
    return reference_data

def rename_column_in_place(file_path, old_column_name, new_column_name):
    # Step 1: Read the data from the CSV file into memory
    with open(file_path, 'r') as infile:
        reader = csv.DictReader(infile)
        # Update fieldnames by replacing the old column name with the new one
        fieldnames = [new_column_name if field == old_column_name else field for field in reader.fieldnames]
        
        # Read all rows into a list to keep the data in memory
        rows = [row for row in reader]
        
        # Rename the key in each row dictionary if it matches the old column name
        for row in rows:
            if old_column_name in row:
                row[new_column_name] = row.pop(old_column_name)

    # Step 2: Write the modified data back to the same file
    with open(file_path, 'w', newline='') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

def fill_missing_values(source_file, reference_data, id_column1, output_file, reference_file):
    with open(source_file, 'r') as src_file:
        reader = csv.DictReader(src_file)
        fieldnames = reader.fieldnames
        data = list(reader)
    with open(reference_file, 'r') as refer_file:
        reader = csv.DictReader(reference_file)
        fieldnames1 = reader.fieldnames
    with open(output_file, 'w', newline='') as out_file:
        writer = csv.DictWriter(out_file, fieldnames=fieldnames)
        writer.writeheader()

        # Flag to track if any filling happened
        filling_occurred = False

        for row in data:
            # Create a unique identifier for the current row
            key = (row[id_column1])
            if key in reference_data:
                ref_row = reference_data[key]
                print(ref_row)
                
                # Check each field for missing values and fill them
                for field in fieldnames:
                    if row[field] == '' or row[field].lower() == 'nan':  # If the field is missing
                        if field in fieldnames1:
                            if ref_row[field]:  # Only fill if reference has a non-empty value
                                print(f"Filling missing value in field '{field}' for key {key}: Original: {row[field]}, Filled: {ref_row[field]}")
                                row[field] = ref_row[field]
                                filling_occurred = True 
            
            writer.writerow(row)
        # Check if no filling occurred
        if not filling_occurred:
            print(f"No missing values were filled in '{source_file}'.")
    
def fill_missing_values2(source_file, reference_data, id_column1, id_column2, output_file, reference_file):
    with open(source_file, 'r') as src_file:
        reader = csv.DictReader(src_file)
        fieldnames = reader.fieldnames
        data = list(reader)
    with open(reference_file, 'r') as refer_file:
        reader = csv.DictReader(reference_file)
        fieldnames1 = reader.fieldnames
    with open(output_file, 'w', newline='') as out_file:
        writer = csv.DictWriter(out_file, fieldnames=fieldnames)
        writer.writeheader()

        # Flag to track if any filling happened
        filling_occurred = False

        for row in data:
            # Create a unique identifier for the current row
            key = (row[id_column1], row[id_column2])
            if key in reference_data:
                ref_row = reference_data[key]
                print(ref_row)
                
                # Check each field for missing values and fill them
                for field in fieldnames:
                    if row[field] == '' or row[field].lower() == 'nan':  # If the field is missing
                        if field in fieldnames1:
                            if ref_row[field]:  # Only fill if reference has a non-empty value
                                print(f"Filling missing value in field '{field}' for key {key}: Original: {row[field]}, Filled: {ref_row[field]}")
                                row[field] = ref_row[field]
                                filling_occurred = True 
            
            writer.writerow(row)
        # Check if no filling occurred
        if not filling_occurred:
            print(f"No missing values were filled in '{source_file}'.")

def main():
    # Paths to the data files
    crashes_i_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/Data/Crashes.csv"
    people_i_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/Data/People.csv"
    vehicles_i_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/Data/Vehicles.csv"

    complete_c_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/CompleteData/CompleteCrashes.csv"
    complete_p_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/CompleteData/CompletePeople.csv"
    complete_v_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/CompleteData/CompleteVehicles.csv"

    crashes_o_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/Data/Crashes_.csv"
    people_o_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/Data/People_.csv"
    vehicles_o_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/Data/Vehicles_.csv"

    # Changing column name
    #old_column_name = 'LATTITUDE'
    #new_column_name = 'LATITUDE'

    ## Rename column
    #rename_column_in_place(complete_c_path, old_column_name, new_column_name)
    #rename_column_in_place(complete_p_path, old_column_name, new_column_name)
    #rename_column_in_place(complete_v_path, old_column_name, new_column_name)

    # Define the columns that form the unique identifier (adjust names as needed)
    c_column1 = 'CRASH_UNIT_ID'
    c_column2 = 'CRASH_HOUR'

    # Load the reference data and fill missing values
    reference_c_data = load_reference_data2(complete_c_path, c_column1, c_column2)
    fill_missing_values2(crashes_i_path, reference_c_data, c_column1, c_column2, crashes_o_path, complete_c_path)

    v_column1 = 'CRASH_UNIT_ID'

    reference_v_data = load_reference_data(complete_v_path, v_column1)
    fill_missing_values(vehicles_i_path, reference_v_data, v_column1, vehicles_o_path)

    p_column1 = 'PERSON_ID'

    reference_p_data = load_reference_data(complete_p_path, p_column1)
    fill_missing_values(people_i_path, reference_p_data, p_column1, people_o_path)


main()