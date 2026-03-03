import csv

def fill_missing_values_inplace(csv_file, fixed_values):
    """
    Reads a CSV file, replaces missing values with fixed values for specific columns,
    and writes the changes back to the same file.

    Parameters:
    - csv_file: Path to the CSV file.
    - fixed_values: A dictionary where keys are column indices (0-based)
                    and values are the fixed values for missing entries in those columns.
    """
    try:
        # Open the CSV file for reading
        with open(csv_file, 'r') as infile:
            reader = csv.reader(infile)
            data = list(reader)  # Read all rows into a list
        
        # Ensure the CSV has data
        if not data:
            print("The CSV file is empty.")
            return
        
        # Apply missing value replacement
        header = data[0]  # Assume the first row is the header
        filled_data = [header]  # Start with the header

        for row in data[1:]:  # Skip the header
            filled_row = row[:]
            for col_idx, fixed_value in fixed_values.items():
                # Replace missing values (empty cells) in the specified columns
                if col_idx < len(row) and not row[col_idx].strip():
                    filled_row[col_idx] = fixed_value
            filled_data.append(filled_row)
        
        # Write the modified data back to the same file
        with open(csv_file, 'w', newline='') as outfile:
            writer = csv.writer(outfile)
            writer.writerows(filled_data)
        
        print(f"Missing values have been replaced in {csv_file}.")
    
    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
    except Exception as e:
        print(f"An error occurred: {e}")


def main ():
    # Example usage
    crashes = r"C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Crashes_.csv"
    vehicles = r"C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Vehicles_.csv"
    people = r"C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/People_.csv"  # Path to your CSV file
    fixed_values_v = {
        6: 'Unknown',
        7: 'Unknown',              
        8: 'XX',
        10: 'Unknown',  # type: ignore
        11: 'Unknown/NA',
        12: 'Unknown/NA',
        13: 'Unknown',
        14: 'Unknown',
        16: 'Unknown',   
    }
    fixed_values_p = {   
        5: 'Unknown',
        6: 'XX',  
        7: 'U',    
        9: 'Unknown', 
        10: 'Unknown', 
        11: 'Unknown',
        12: 'Unknown', 
        13: 'Unknown', 
        14: 'Unknown',
        15: 'Unknown',
        16: 'Unknown',    
    }
    fixed_values_c = {
        12: 'Unknown',
        33: 0.0,
        34: 0.0,
        35: 'POINT (0.0 0.0)'
    }


    fill_missing_values_inplace(crashes, fixed_values_c)
    fill_missing_values_inplace(vehicles, fixed_values_v)
    fill_missing_values_inplace(people, fixed_values_p)


main()