import csv
from datetime import datetime

# Input files
input_files = [
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Crashes_.csv",
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/People_.csv",
    "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Vehicles_.csv",
]

path_c = "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Crashes_.csv"
columns = ["CRASH_DATE", "DATE_POLICE_NOTIFIED"]

def read_csv_to_dict(file_path):
    try:
        with open(file_path, 'r') as file:
            reader = csv.DictReader(file)
            data = {column: [] for column in reader.fieldnames}
            for row in reader:
                for column, value in row.items():
                    # Replace missing values (empty strings) with '0'
                    data[column].append(value if value.strip() != '' else '0')
        return data
    except FileNotFoundError:
        print(f"Errore: il file '{file_path}' non è stato trovato.")
        return {}
    except Exception as e:
        print(f"Si è verificato un errore durante la lettura del file: {e}")
        return {}

def is_convertible_to_float(value):
    try:
        # Attempt to convert to float, ignore non-numeric values
        if value.strip() == '':  # Allow empty strings but treat them as non-numeric
            return False
        float(value)
        return True
    except ValueError:
        return False

def check_float_columns(data):
    float_columns = {}
    for column, values in data.items():
        # Check if all values in the column can be converted to float
        if all(is_convertible_to_float(value) for value in values):
            # If they can, store them as floats
            float_columns[column] = [float(value) for value in values]
    return float_columns

def correct_column_to_int(data, column_name):
    if column_name not in data:
        print(f"Colonna '{column_name}' non trovata.")
        return

    corrected_column = []
    for value in data[column_name]:
        try:
            # Convert float values to int, only if they are whole numbers (i.e., no decimal part)
            float_value = float(value)
            if float_value.is_integer():  # Only convert if it is a whole number
                corrected_column.append(int(float_value))  # Convert to int
            else:
                corrected_column.append(float_value)  # Leave as float if it has a decimal part
        except ValueError:
            corrected_column.append(value)  # Leave non-numeric values unchanged

    data[column_name] = corrected_column
    print(f"Colonna '{column_name}' corretta in tipo int.")

def write_dict_to_csv(file_path, data):
    try:
        # Open the file in write mode to overwrite the existing file
        with open(file_path, 'w', newline='') as file:
            # Create a CSV writer using the column names as fieldnames
            writer = csv.DictWriter(file, fieldnames=data.keys())
            writer.writeheader()

            # Prepare the rows by keeping the data as a dictionary format
            rows = [{key: data[key][i] for key in data} for i in range(len(next(iter(data.values()))))]

            # Write the rows to the CSV file
            writer.writerows(rows)
        print(f"File aggiornato salvato come '{file_path}'")
    except Exception as e:
        print(f"Errore nel salvataggio del file: {e}")

import csv
from datetime import datetime

def convert_columns_to_datetime(file_path, datetime_columns):
    
    possible_formats = [
        "%Y-%m-%d %H:%M:%S",  # Standard ISO format
        "%m/%d/%Y %I:%M:%S %p",  # Format with AM/PM
        "%m/%d/%Y %H:%M:%S",  # Format with 24-hour clock
        "%Y-%m-%d"  # Date-only format
    ]

    def try_parse_date(date_string):
        """
        Attempts to parse a date string using multiple formats.
        Returns the parsed datetime object or None if parsing fails.
        """
        for fmt in possible_formats:
            try:
                return datetime.strptime(date_string, fmt)
            except ValueError:
                continue
        return None

    try:
        # Read the file and store data in memory
        with open(file_path, mode='r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            rows = list(reader)  # Read all rows
            fieldnames = reader.fieldnames

        if not fieldnames:
            print(f"File {file_path} is empty or invalid.")
            return

        # Convert specified columns to datetime
        for row in rows:
            for column in datetime_columns:
                if column in row and row[column]:  # Check if the column exists and is not empty
                    parsed_date = try_parse_date(row[column])
                    if parsed_date:
                        row[column] = parsed_date.strftime("%Y-%m-%d %H:%M:%S")  # Standardize format
                    else:
                        print(f"Skipping invalid date format in column '{column}': {row[column]}")

        # Write the modified data back to the same file
        with open(file_path, mode='w', encoding='utf-8', newline='') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        print(f"File '{file_path}' updated successfully with datetime conversion.")

    except Exception as e:
        print(f"Error processing file '{file_path}': {e}")


# Processing each input file
convert_columns_to_datetime(path_c, columns)

for e in input_files:
    print(f"\nElaborando il file: {e}")
    data = read_csv_to_dict(e)
    
    if data:
        # Identify columns with float values
        float_columns = check_float_columns(data)
        print("Colonne con valori float trovate:", list(float_columns.keys()))
        
        # Convert identified float columns to int
        for column in float_columns:
            correct_column_to_int(data, column)

        # Save updated data back to the same file
        write_dict_to_csv(e, data)

