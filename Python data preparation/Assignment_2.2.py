from geopy.geocoders import Nominatim
import csv
import re

# Function to load data directly from CSV
def load_data(file_path):
    data = []
    with open(file_path, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            data.append(row)
    return data

# Function to replace abbreviations in the street name
def standardize_street_name(street_name):
    substitutions = {
        r"\bST\b": "Street",
        r"\bOB\b": "Outbound",
        r"\bIB\b": "Inbound",
        r"\bRD\b": "Road",
        r"\bEXPY\b": "Expressway",
        r"\bSD\b": "Street Drive",
        r"\bBLVD\b": "Boulevard",
        r"\bDR\b": "Drive",
        r"\bSB\b": "Southbound",
        r"\bNB\b":"Northbound",
        r"\bPL\b": "Place",
        r"\bAVE\b": "Avenue",
        r"\bXPRS\b": "Express"
    }
    for abbrev, full_form in substitutions.items():
        street_name = re.sub(abbrev, full_form, street_name)
    return street_name

# Function to geocode the street name and number to lat/lon using Geopy
def get_lat_lon_from_street(street_name, street_number):
    geolocator = Nominatim(user_agent="_geocoder")
    standardized_street_name = standardize_street_name(street_name)
    address = f"{street_number} {standardized_street_name}, Chicago, USA"
    location = geolocator.geocode(address)
    
    if location:
        return location.latitude, location.longitude
    else:
        print(f"Address not found: {address}")
        return None, None

# Function to fill missing LATITUDE, LONGITUDE, and LOCATION based on street name and number
def fill_missing_latlon(row):
    # Check if latitude or longitude is missing
    if not row['LATITUDE'] or not row['LONGITUDE']:
        lat, lon = get_lat_lon_from_street(row['STREET_NAME'], row['STREET_NO'])
        if lat is not None and lon is not None:
            row['LATITUDE'] = lat
            row['LONGITUDE'] = lon
            row['LOCATION'] = f"POINT({lon} {lat})"  # Set LOCATION based on new lat/lon
    elif not row['LOCATION'] and row['LATITUDE'] and row['LONGITUDE']:
        # If LOCATION is missing but LATITUDE and LONGITUDE exist, create LOCATION
        row['LOCATION'] = f"POINT({row['LONGITUDE']} {row['LATITUDE']})"
    return row

# Function to apply fill_missing_latlon to each row in the dataset
def apply_to_data(data):
    initial_missing_lat = sum(1 for row in data if not row['LATITUDE'])
    initial_missing_lon = sum(1 for row in data if not row['LONGITUDE'])
    initial_missing_location = sum(1 for row in data if not row['LOCATION'])
    
    filled_lat_count = 0
    filled_lon_count = 0
    filled_location_count = 0

    # Apply filling process
    for row in data:
        original_lat = row['LATITUDE'] = float(row['LATITUDE']) if row['LATITUDE'] else None
        original_lon = row['LONGITUDE'] = float(row['LONGITUDE']) if row['LONGITUDE'] else None
        original_location = row['LOCATION']

        # Fill in missing lat/lon and location
        row = fill_missing_latlon(row)

        # Track changes in LATITUDE, LONGITUDE, and LOCATION specifically
        if original_lat is None and row['LATITUDE'] is not None:
            filled_lat_count += 1
        if original_lon is None and row['LONGITUDE'] is not None:
            filled_lon_count += 1
        if original_location is None and row['LOCATION'] is not None:
            filled_location_count += 1

    # Print initial missing and filled counts
    print(f"Initial missing LATITUDE values: {initial_missing_lat}")
    print(f"Initial missing LONGITUDE values: {initial_missing_lon}")
    print(f"Initial missing LOCATION values: {initial_missing_location}")
    print(f"Filled missing LATITUDE values: {filled_lat_count}")
    print(f"Filled missing LONGITUDE values: {filled_lon_count}")
    print(f"Filled missing LOCATION values: {filled_location_count}")

# Function to save the updated data back to CSV
def save_data(file_path, data):
    fieldnames = data[0].keys()
    with open(file_path, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

def main():
    # Path to the data file
    crashes_path = r"C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Crashes_.csv"
    
    # Load data
    data = load_data(crashes_path)
    
    # Process data to fill missing LATITUDE, LONGITUDE, and LOCATION
    apply_to_data(data)
    
    # Save the updated data back to the same CSV file
    save_data(crashes_path, data)

# Run the main function
main()
