#!/usr/bin/env python3
"""
CSV to FIT File Converter

This script converts CSV data (like from FitCSVTool output) back to FIT files
using the official Garmin FIT Python SDK.

Requirements:
- Python 3.6+
- garmin-fit-sdk package

Usage:
    python3 csv_to_fit_converter.py input.csv output.fit

CSV Format Expected:
The CSV should contain fitness activity data with columns like:
- timestamp, heart_rate, cadence, speed, power, distance, altitude, etc.
"""

import csv
import sys
import os
import argparse
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional

def install_fit_sdk():
    """Install the Garmin FIT SDK if not already installed."""
    try:
        import garmin_fit_sdk
        return True
    except ImportError:
        print("Installing garmin-fit-sdk package...")
        import subprocess
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "garmin-fit-sdk"])
            print("Successfully installed garmin-fit-sdk")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Failed to install garmin-fit-sdk: {e}")
            return False

def parse_csv_data(csv_file_path: str) -> List[Dict[str, Any]]:
    """Parse CSV file and return list of record dictionaries."""
    records = []
    
    with open(csv_file_path, 'r', newline='', encoding='utf-8') as csvfile:
        # Try to detect the CSV format
        sample = csvfile.read(1024)
        csvfile.seek(0)
        sniffer = csv.Sniffer()
        delimiter = sniffer.sniff(sample).delimiter
        
        reader = csv.DictReader(csvfile, delimiter=delimiter)
        
        for row in reader:
            # Clean and convert the row data
            clean_row = {}
            for key, value in row.items():
                if key and value and value.strip():  # Skip empty values
                    clean_key = key.strip().lower()
                    clean_value = value.strip()
                    
                    # Try to convert to appropriate data type
                    if clean_value.replace('.', '').replace('-', '').isdigit():
                        try:
                            if '.' in clean_value:
                                clean_row[clean_key] = float(clean_value)
                            else:
                                clean_row[clean_key] = int(clean_value)
                        except ValueError:
                            clean_row[clean_key] = clean_value
                    else:
                        clean_row[clean_key] = clean_value
            
            if clean_row:  # Only add non-empty rows
                records.append(clean_row)
    
    return records

def create_fit_file(records: List[Dict[str, Any]], output_file: str):
    """Create a FIT file from the parsed CSV records."""
    
    # This is a basic structure - you'll need to adapt this based on your CSV format
    # and what type of FIT file you want to create (activity, course, workout, etc.)
    
    print(f"Creating FIT file from {len(records)} records...")
    print("Note: This is a basic implementation. You may need to customize it based on your specific CSV format.")
    print("Available fields in your CSV:")
    if records:
        print(f"  {list(records[0].keys())}")
    
    # For now, create a simple example FIT file
    # You would need to implement the actual encoding logic here
    # using the garmin_fit_sdk Encoder class
    
    print(f"\\nTo create a proper FIT file, you'll need to:")
    print("1. Map your CSV columns to FIT message fields")
    print("2. Use the garmin_fit_sdk Encoder class")
    print("3. Write the appropriate message types (FILE_ID, DEVICE_INFO, RECORD, LAP, SESSION, ACTIVITY)")
    
    # Example of what the structure would look like:
    example_code = '''
    from garmin_fit_sdk import Encoder, Profile, Utils
    
    encoder = Encoder()
    
    # File ID message (required)
    encoder.write_mesg({
        'mesg_num': Profile.MesgNum.FILE_ID,
        'type': 'activity',
        'manufacturer': 'development',
        'product': 0,
        'time_created': Utils.convert_date_to_datetime(datetime.now())
    })
    
    # Record messages (your CSV data)
    for record in records:
        record_mesg = {'mesg_num': Profile.MesgNum.RECORD}
        
        # Map your CSV fields to FIT fields
        if 'timestamp' in record:
            record_mesg['timestamp'] = record['timestamp']
        if 'heart_rate' in record:
            record_mesg['heart_rate'] = record['heart_rate']
        # ... add more field mappings
        
        encoder.write_mesg(record_mesg)
    
    # Close and write file
    fit_data = encoder.close()
    with open(output_file, 'wb') as f:
        f.write(fit_data)
    '''
    
    print("Example implementation structure:")
    print(example_code)

def main():
    parser = argparse.ArgumentParser(description='Convert CSV data to FIT file format')
    parser.add_argument('input_csv', help='Input CSV file path')
    parser.add_argument('output_fit', help='Output FIT file path')
    parser.add_argument('--install-sdk', action='store_true', 
                       help='Install garmin-fit-sdk package if needed')
    
    args = parser.parse_args()
    
    # Check if input file exists
    if not os.path.exists(args.input_csv):
        print(f"Error: Input file '{args.input_csv}' not found")
        return 1
    
    # Install FIT SDK if requested
    if args.install_sdk or '--install-sdk' in sys.argv:
        if not install_fit_sdk():
            return 1
    
    try:
        # Parse the CSV data
        records = parse_csv_data(args.input_csv)
        
        if not records:
            print("Error: No valid data found in CSV file")
            return 1
        
        print(f"Parsed {len(records)} records from CSV")
        
        # Create the FIT file
        create_fit_file(records, args.output_fit)
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())