import pandas as pd
import sys
import os

def check_dataset(file_path):
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    try:
        df = pd.read_excel(file_path)
        print(f"File: {file_path}")
        print("-" * 30)
        print(f"Columns: {df.columns.tolist()}")
        print(f"Total Rows: {len(df)}")
        print("\n--- First 5 Rows ---")
        print(df.head())
        
        print("\n--- Value Frequencies ---")
        for col in df.columns:
            print(f"\n[{col}]")
            print(df[col].value_counts())
            
        # Specific check for my Bayesian Network requirements
        required_nodes = {"Smoking", "AirQuality", "Genetics", "Asthma", 
                          "Bronchitis", "Dyspnea", "Cough"}
        missing = required_nodes - set(df.columns)
        if missing:
            print(f"\n!!! WARNING: Missing required nodes: {missing}")
        else:
            print("\n[SUCCESS] All required columns for the Bayesian Network are present.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_dataset("synthetic_health_data.xlsx")
