import csv


# Define the hierarchy for injury severity
INJURY_HIERARCHY = [
    ('FATAL', 'INJURIES_FATAL'),
    ('INCAPACITATING INJURY', 'INJURIES_INCAPACITATING'),
    ('NONINCAPACITATING INJURY', 'INJURIES_NON_INCAPACITATING'),
    ('REPORTED, NOT EVIDENT', 'INJURIES_REPORTED_NOT_EVIDENT'),
    ('NO INDICATION OF INJURY', 'INJURIES_NO_INDICATION')
]

# Function to determine the most severe injury based on column values
def determine_most_severe_injury(row):
    for injury_type, column in INJURY_HIERARCHY:
        if float(row[column]) > 0:
            # Return both the injury type and the column value for debugging
            return injury_type, row[column]
    return 'NO INDICATION OF INJURY', '0.0'  # Default to 'NO INDICATION' if all values are zero or missing

# Read data from CSV, process, and fill missing values
def fill_missing_injury_values(input_file, output_file):
    with open(input_file, 'r') as csv_file:
        reader = csv.DictReader(csv_file)
        data = list(reader)
        fieldnames = reader.fieldnames
    
    # Fill missing values for 'MOST_SEVERE_INJURY'
    for row in data:
        original_value = row['MOST_SEVERE_INJURY']
        if original_value == '' or original_value.lower() == 'nan':
            filled_value, hierarchy_value = determine_most_severe_injury(row)
            print(f"Original: {original_value}, Filled: {filled_value} (Hierarchy Column Value: {hierarchy_value})")
            row['MOST_SEVERE_INJURY'] = filled_value
    
    # Write the updated data back to a new CSV file
    with open(output_file, 'w', newline='') as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
def main():
    crashes_in = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/Data/Crashes_.csv"
    crashes_out = r"C:/Users/AMMINISTRATORE/Desktop/Guido\Unipi/DSS/DSL/Progetto/Data/Crashes_.csv"
    # Run the function with the input and output file paths
    fill_missing_injury_values(crashes_in, crashes_out)

main()

