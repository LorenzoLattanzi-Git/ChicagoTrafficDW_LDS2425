import importlib
import subprocess
import sys

def install_package_vscode(package_name):
    """
    Installs a package using pip if it is not already installed, specifically for use in Visual Studio.
    
    Args:
        package_name (str): Name of the package to install and import.
    """
    try:
        # Check if the package is already installed
        importlib.import_module(package_name)
        print(f"'{package_name}' is already installed.")
    except ImportError:
        # If not installed, install the package
        print(f"'{package_name}' is not installed. Installing now...")
        
        # Use subprocess to run pip install within Visual Studio's Python environment
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        
        print(f"'{package_name}' has been installed.")
        
        # Import the package again to use it immediately
        globals()[package_name] = importlib.import_module(package_name)
        print(f"'{package_name}' imported successfully.")

# Example usage
install_package_vscode('geopandas')  # Replace 'geopandas' with the name of any other library
install_package_vscode('h3')         # Install 'h3' if not available








import pandas as pd
import geopandas as gpd
import numpy as np
import h3
import seaborn as sns
import matplotlib.pyplot as plt



def load_data(crashes_path, people_path, vehicles_path):
    """
    Loads the CSV files for crashes, people, and vehicles into pandas DataFrames.
    """
    crashes_df = pd.read_csv(crashes_path)
    people_df = pd.read_csv(people_path)
    vehicles_df = pd.read_csv(vehicles_path)
    return crashes_df, people_df, vehicles_df

def find_common_fields(crashes_df, people_df, vehicles_df):
    """
    Finds and prints the common columns shared between the three DataFrames.
    """
    print("\n--- Common Fields Across Tables ---")
    
    # Get the sets of column names for each DataFrame
    crashes_fields = set(crashes_df.columns)
    people_fields = set(people_df.columns)
    vehicles_fields = set(vehicles_df.columns)
    
    # Find common fields across all three DataFrames
    common_fields_all = crashes_fields.intersection(people_fields, vehicles_fields)
    print(f"Common fields across all tables: {common_fields_all}")
    
    # Find pairwise common fields for additional insight
    common_fields_crashes_people = crashes_fields.intersection(people_fields)
    common_fields_crashes_vehicles = crashes_fields.intersection(vehicles_fields)
    common_fields_people_vehicles = people_fields.intersection(vehicles_fields)
    
    print("\nPairwise Common Fields:")
    print(f"Crashes & People common fields: {common_fields_crashes_people}")
    print(f"Crashes & Vehicles common fields: {common_fields_crashes_vehicles}")
    print(f"People & Vehicles common fields: {common_fields_people_vehicles}")
    
    return common_fields_all

def filter_common_records(crashes_df, people_df, vehicles_df):
    """
    Filters each DataFrame to retain only records with common 'RD_NO' and 'CRASH_DATE' values
    across all three DataFrames. Returns the filtered DataFrames.
    """
    print("\n--- Filtering for Common Records by 'RD_NO' and 'CRASH_DATE' ---")
    
    # Get the common RD_NO and CRASH_DATE pairs across all three DataFrames
    common_pairs = set(zip(crashes_df['RD_NO'], crashes_df['CRASH_DATE'])).intersection(
        zip(people_df['RD_NO'], people_df['CRASH_DATE']),
        zip(vehicles_df['RD_NO'], vehicles_df['CRASH_DATE'])
    )
    
    # Convert the common pairs to a DataFrame to use for filtering
    common_pairs_df = pd.DataFrame(common_pairs, columns=['RD_NO', 'CRASH_DATE'])
    
    # Merge each DataFrame with common_pairs_df on 'RD_NO' and 'CRASH_DATE' to filter records
    crashes_df_common = crashes_df.merge(common_pairs_df, on=['RD_NO', 'CRASH_DATE'], how='inner')
    people_df_common = people_df.merge(common_pairs_df, on=['RD_NO', 'CRASH_DATE'], how='inner')
    vehicles_df_common = vehicles_df.merge(common_pairs_df, on=['RD_NO', 'CRASH_DATE'], how='inner')
    
    # Display the number of records retained in each DataFrame
    print(f"Number of common 'RD_NO' and 'CRASH_DATE' across all files: {len(common_pairs)}")
    print(f"Crashes DataFrame records with common 'RD_NO' and 'CRASH_DATE': {crashes_df_common.shape[0]}")
    print(f"People DataFrame records with common 'RD_NO' and 'CRASH_DATE': {people_df_common.shape[0]}")
    print(f"Vehicles DataFrame records with common 'RD_NO' and 'CRASH_DATE': {vehicles_df_common.shape[0]}")
    
    return crashes_df_common, people_df_common, vehicles_df_common


def analyze_missing_values(df, df_name):
    
    "Analyzes missing values in a DataFrame and prints columns with missing data."
    
    missing_values = df.isnull().sum()
    missing_data = missing_values[missing_values > 0]
    
    print(f"\n--- Missing Values in {df_name} DataFrame ---")
    if not missing_data.empty:
        print(missing_data)
    else:
        print("No missing values.")
    
    # Detailed suggestions for handling missing values
    print("\nSuggestions for filling missing values:")
    for column, missing_count in missing_data.items():
        print(f"Column '{column}' has {missing_count} missing values.")
        if df[column].dtype in ['float64', 'int64']:
            print(f"Consider filling with median ({df[column].median()}) or mean ({df[column].mean()})")
        elif df[column].dtype == 'object':
            print(f"Consider filling with mode ({df[column].mode()[0]}) or 'Unknown'")
        print()

def column_summary(df, df_name):
    """
    Provides a detailed summary of each column's data type, unique values, and range (if applicable).
    """
    print(f"\n--- Column Summary for {df_name} ---")
    for column in df.columns:
        unique_values = df[column].nunique()
        data_type = df[column].dtype
        print(f"Column: {column}")
        print(f" - Data Type: {data_type}")
        print(f" - Unique Values: {unique_values}")
        if data_type in ['int64', 'float64']:
            print(f" - Range: {df[column].min()} to {df[column].max()}")
        elif data_type == 'object' and unique_values < 10:
            print(f" - Categories: {df[column].unique()}")
        print()

def evaluate_external_integration(crashes_df):
    """
    Evaluates the feasibility of integrating external spatial data.
    Checks if latitude and longitude columns exist, assesses missing data, and suggests spatial encoding options.
    """
    print("\n--- External Data Integration ---")
    
    if 'LATITUDE' in crashes_df.columns and 'LONGITUDE' in crashes_df.columns:
        # Check for missing values in latitude and longitude
        missing_lat = crashes_df['LATITUDE'].isnull().sum()
        missing_lon = crashes_df['LONGITUDE'].isnull().sum()
        total_records = crashes_df.shape[0]
        
        if missing_lat > 0 or missing_lon > 0:
            print(f"Note: {missing_lat} records have missing latitude, and {missing_lon} have missing longitude.")
            print(f"Percentage of records missing location data: {((missing_lat + missing_lon) / (2 * total_records)) * 100:.2f}%")
        
        # Out-of-bound check for latitude and longitude
        if not ((crashes_df['LATITUDE'].between(-90, 90)) & (crashes_df['LONGITUDE'].between(-180, 180))).all():
            print("Warning: Some latitude or longitude values are out of valid geographic bounds (-90 to 90 for latitudes, -180 to 180 for longitudes).")
        
        # Spatial encoding feasibility
        print("Latitude and Longitude columns are available. Spatial encoding (e.g., H3, S2) is feasible.")
        print("Recommended encoding level may vary based on spatial scale; consider resolutions around 9-12 for urban data with H3.")
        
        # Suggestions for integrating external data
        print("Additional external data (e.g., weather or road properties) can be integrated based on location and time if available.")
    
    else:
        print("Latitude and Longitude columns are missing. External spatial integration may be limited.")


def main():
    # Paths to the data files
    crashes_path = "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Crashes.csv"
    people_path = "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/People.csv"
    vehicles_path = "C:/Users/AMMINISTRATORE/Desktop/Guido/Unipi/DSS/DSL/Progetto/Data/Vehicles.csv"
    
    # Load data
    crashes_df, people_df, vehicles_df = load_data(crashes_path, people_path, vehicles_path)
    
    # Identify common fields
    common_fields_all = find_common_fields(crashes_df, people_df, vehicles_df)
    
    # Filter for common records across files
    crashes_df_common, people_df_common, vehicles_df_common = filter_common_records(crashes_df, people_df, vehicles_df)
    
    # Analyze missing values in each filtered DataFrame
    analyze_missing_values(crashes_df_common, "Filtered Crashes")
    analyze_missing_values(people_df_common, "Filtered People")
    analyze_missing_values(vehicles_df_common, "Filtered Vehicles")
    
    # Column summaries for each filtered DataFrame
    column_summary(crashes_df_common, "Filtered Crashes")
    column_summary(people_df_common, "Filtered People")
    column_summary(vehicles_df_common, "Filtered Vehicles")
    
    # Evaluate potential for external data integration
    evaluate_external_integration(crashes_df_common)

# Run the main function
main()





