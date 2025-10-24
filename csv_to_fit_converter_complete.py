#!/usr/bin/env python3
"""
Complete CSV to FIT File Converter using FitCSVTool

This script converts regular CSV data to the FIT CSV format required by FitCSVTool,
then uses FitCSVTool to encode the CSV into a proper FIT binary file.

Usage:
    python3 csv_to_fit_converter_complete.py input.csv output.fit [--activity-type TYPE]

Features:
- Converts standard CSV data to FIT CSV format
- Automatically creates required FIT message structure
- Supports activity, course, and workout file types
- Uses FitCSVTool for reliable FIT encoding

Requirements:
- Python 3.6+
- FitCSVTool.jar (from Garmin FIT SDK)
- Java Runtime Environment
"""

import csv
import sys
import os
import argparse
import subprocess
import tempfile
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional, Tuple

# Path to FitCSVTool - adjust this to match your installation
FITCSVTOOL_PATH = "/Users/robertannen/Downloads/FitSDKRelease_21.171.00/java/FitCSVTool.jar"

def check_requirements():
    """Check if Java and FitCSVTool are available."""
    # Check Java
    try:
        result = subprocess.run(['java', '-version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        if result.returncode != 0:
            print("❌ Java not found. Please install Java Runtime Environment.")
            return False
    except FileNotFoundError:
        print("❌ Java not found. Please install Java Runtime Environment.")
        return False
    
    # Check FitCSVTool
    if not os.path.exists(FITCSVTOOL_PATH):
        print(f"❌ FitCSVTool not found at: {FITCSVTOOL_PATH}")
        print("Please adjust FITCSVTOOL_PATH in the script or install FIT SDK")
        return False
    
    print("✅ Requirements check passed")
    return True

def parse_regular_csv(csv_file_path: str) -> List[Dict[str, Any]]:
    """Parse a regular CSV file and return cleaned records."""
    records = []
    
    with open(csv_file_path, 'r', newline='', encoding='utf-8') as csvfile:
        # Auto-detect CSV format
        sample = csvfile.read(1024)
        csvfile.seek(0)
        sniffer = csv.Sniffer()
        delimiter = ','
        try:
            delimiter = sniffer.sniff(sample).delimiter
        except:
            pass
        
        reader = csv.DictReader(csvfile, delimiter=delimiter)
        
        for row in reader:
            clean_row = {}
            for key, value in row.items():
                if key and value and str(value).strip():
                    clean_key = key.strip().lower().replace(' ', '_')
                    clean_value = str(value).strip()
                    
                    # Skip empty values
                    if clean_value in ['', 'null', 'NULL', 'N/A', '--']:
                        continue
                    
                    # Convert numeric values
                    try:
                        if '.' in clean_value:
                            clean_row[clean_key] = float(clean_value)
                        elif clean_value.isdigit() or (clean_value.startswith('-') and clean_value[1:].isdigit()):
                            clean_row[clean_key] = int(clean_value)
                        else:
                            clean_row[clean_key] = clean_value
                    except ValueError:
                        clean_row[clean_key] = clean_value
            
            if clean_row:
                records.append(clean_row)
    
    print(f"✅ Parsed {len(records)} records from CSV")
    if records:
        sample_fields = list(records[0].keys())[:8]
        print(f"📝 Sample fields: {sample_fields}{'...' if len(records[0]) > 8 else ''}")
    
    return records

def create_fit_timestamp(timestamp_value=None) -> int:
    """Create a FIT timestamp (seconds since FIT epoch: 1989-12-31 00:00:00 UTC)."""
    FIT_EPOCH = datetime(1989, 12, 31, 0, 0, 0, tzinfo=timezone.utc)
    
    if timestamp_value is None:
        current_time = datetime.now(timezone.utc)
    elif isinstance(timestamp_value, (int, float)):
        # Assume it's already a timestamp
        return int(timestamp_value)
    elif isinstance(timestamp_value, str):
        try:
            # Try parsing various datetime formats
            for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S', '%m/%d/%Y %H:%M:%S']:
                try:
                    current_time = datetime.strptime(timestamp_value, fmt)
                    current_time = current_time.replace(tzinfo=timezone.utc)
                    break
                except ValueError:
                    continue
            else:
                current_time = datetime.now(timezone.utc)
        except:
            current_time = datetime.now(timezone.utc)
    else:
        current_time = datetime.now(timezone.utc)
    
    # Convert to FIT timestamp (seconds since FIT epoch)
    fit_timestamp = int((current_time - FIT_EPOCH).total_seconds())
    return fit_timestamp

def create_fit_csv_content(records: List[Dict[str, Any]], activity_type: str = "activity") -> str:
    """Create FIT CSV format content from regular CSV records."""
    lines = []
    
    # CSV Header
    header_fields = ["Type", "Local Number", "Message"]
    for i in range(1, 21):  # Support up to 20 fields per message
        header_fields.extend([f"Field {i}", f"Value {i}", f"Units {i}"])
    lines.append(",".join(header_fields))
    
    # Determine timestamps
    start_time = create_fit_timestamp()
    current_time = start_time
    
    # 1. File ID Message (Required)
    lines.append("Definition,0,file_id,type,1,,manufacturer,1,,product,1,,time_created,1,,serial_number,1,,")
    
    file_type_map = {"activity": "4", "course": "6", "workout": "5"}
    file_type_value = file_type_map.get(activity_type.lower(), "4")
    
    lines.append(f'Data,0,file_id,type,"{file_type_value}",,manufacturer,"255",,product,"0",,time_created,"{start_time}",,serial_number,"12345",,')
    
    # 2. Device Info Message (Recommended)
    lines.append("Definition,1,device_info,device_index,1,,manufacturer,1,,product,1,,product_name,13,,serial_number,1,,software_version,1,,timestamp,1,,")
    lines.append(f'Data,1,device_info,device_index,"0",,manufacturer,"255",,product,"0",,product_name,"CSV to FIT Converter",,serial_number,"12345",,software_version,"1.0",,timestamp,"{start_time}",s,')
    
    # 3. Determine record fields from data
    if not records:
        print("❌ No records to convert")
        return ""
    
    # Map common CSV fields to FIT fields
    field_mappings = {
        'timestamp': ('timestamp', '1', 's'),
        'time': ('timestamp', '1', 's'),
        'heart_rate': ('heart_rate', '1', 'bpm'),
        'hr': ('heart_rate', '1', 'bpm'),
        'cadence': ('cadence', '1', 'rpm'),
        'power': ('power', '1', 'watts'),
        'speed': ('speed', '1', 'm/s'),
        'enhanced_speed': ('enhanced_speed', '1', 'm/s'),
        'distance': ('distance', '1', 'm'),
        'altitude': ('altitude', '1', 'm'),
        'enhanced_altitude': ('enhanced_altitude', '1', 'm'),
        'elevation': ('altitude', '1', 'm'),
        'temperature': ('temperature', '1', 'C'),
        'temp': ('temperature', '1', 'C'),
        'position_lat': ('position_lat', '1', 'semicircles'),
        'position_long': ('position_long', '1', 'semicircles'),
        'latitude': ('position_lat', '1', 'semicircles'),
        'longitude': ('position_long', '1', 'semicircles'),
        'lat': ('position_lat', '1', 'semicircles'),
        'lon': ('position_long', '1', 'semicircles'),
        'grade': ('grade', '1', '%'),
        'calories': ('calories', '1', 'kcal')
    }
    
    # Find available fields in the data
    available_fields = []
    sample_record = records[0]
    
    for csv_field, (fit_field, field_type, units) in field_mappings.items():
        if csv_field in sample_record:
            available_fields.append((fit_field, field_type, units))
    
    # Always include timestamp if not present
    has_timestamp = any(field[0] == 'timestamp' for field in available_fields)
    if not has_timestamp:
        available_fields.insert(0, ('timestamp', '1', 's'))
    
    print(f"📊 Mapped fields: {[field[0] for field in available_fields]}")
    
    # Create Record Definition
    definition_parts = ["Definition,2,record"]
    for fit_field, field_type, units in available_fields:
        definition_parts.extend([fit_field, field_type, ""])
    lines.append(",".join(definition_parts) + ",")
    
    # Create Record Data
    record_count = 0
    for record in records:
        data_parts = ["Data,2,record"]
        
        for fit_field, field_type, units in available_fields:
            if fit_field == 'timestamp':
                if 'timestamp' in record or 'time' in record:
                    ts_value = record.get('timestamp', record.get('time'))
                    timestamp_val = create_fit_timestamp(ts_value)
                else:
                    timestamp_val = current_time
                    current_time += 1  # Increment by 1 second
                
                data_parts.extend([fit_field, f'"{timestamp_val}"', units])
            else:
                # Find the original CSV field name for this FIT field
                csv_field_name = None
                for csv_key, (mapped_fit, _, _) in field_mappings.items():
                    if mapped_fit == fit_field and csv_key in record:
                        csv_field_name = csv_key
                        break
                
                if csv_field_name and csv_field_name in record:
                    value = record[csv_field_name]
                    
                    # Special handling for GPS coordinates
                    if fit_field in ['position_lat', 'position_long'] and isinstance(value, (int, float)):
                        # Convert degrees to semicircles if needed
                        if -180 <= value <= 180:
                            value = int(value * (2**31 / 180))
                    
                    data_parts.extend([fit_field, f'"{value}"', units])
                else:
                    data_parts.extend([fit_field, '""', ""])
        
        lines.append(",".join(data_parts) + ",")
        record_count += 1
    
    print(f"✅ Created {record_count} record messages")
    
    # Add required closing messages for activity files
    if activity_type.lower() == "activity":
        end_time = current_time - 1
        
        # Session Message
        lines.append("Definition,3,session,message_index,1,,timestamp,1,,start_time,1,,total_elapsed_time,1,,total_timer_time,1,,sport,1,,sub_sport,1,,")
        lines.append(f'Data,3,session,message_index,"0",,timestamp,"{end_time}",s,start_time,"{start_time}",s,total_elapsed_time,"{end_time - start_time}",s,total_timer_time,"{end_time - start_time}",s,sport,"0",,sub_sport,"0",,')
        
        # Activity Message
        lines.append("Definition,4,activity,timestamp,1,,total_timer_time,1,,num_sessions,1,,type,1,,")
        lines.append(f'Data,4,activity,timestamp,"{end_time}",s,total_timer_time,"{end_time - start_time}",s,num_sessions,"1",,type,"0",,')
    
    return "\n".join(lines)

def convert_csv_to_fit(input_csv: str, output_fit: str, activity_type: str = "activity") -> bool:
    """Convert regular CSV to FIT file using FitCSVTool."""
    try:
        # Parse the input CSV
        records = parse_regular_csv(input_csv)
        if not records:
            print("❌ No valid records found in CSV")
            return False
        
        # Create FIT CSV content
        fit_csv_content = create_fit_csv_content(records, activity_type)
        
        # Write to temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as temp_file:
            temp_file.write(fit_csv_content)
            temp_csv_path = temp_file.name
        
        print(f"📄 Created temporary FIT CSV: {temp_csv_path}")
        
        # Use FitCSVTool to encode CSV to FIT
        cmd = ['java', '-jar', FITCSVTOOL_PATH, '-c', temp_csv_path, output_fit]
        
        print(f"🔄 Running: java -jar FitCSVTool.jar -c {os.path.basename(temp_csv_path)} {output_fit}")
        
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        
        # Clean up temporary file
        os.unlink(temp_csv_path)
        
        if result.returncode == 0:
            print(f"✅ Successfully created FIT file: {output_fit}")
            if os.path.exists(output_fit):
                file_size = os.path.getsize(output_fit)
                print(f"📊 File size: {file_size} bytes")
            return True
        else:
            print(f"❌ FitCSVTool failed: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    parser = argparse.ArgumentParser(
        description='Convert regular CSV data to FIT file format using FitCSVTool',
        epilog='''Examples:
  python3 csv_to_fit_converter_complete.py data.csv activity.fit
  python3 csv_to_fit_converter_complete.py workout.csv workout.fit --activity-type workout
  python3 csv_to_fit_converter_complete.py course.csv route.fit --activity-type course'''
    )
    
    parser.add_argument('input_csv', help='Input CSV file with fitness data')
    parser.add_argument('output_fit', help='Output FIT file path')
    parser.add_argument('--activity-type', choices=['activity', 'course', 'workout'], 
                       default='activity', help='Type of FIT file to create (default: activity)')
    
    args = parser.parse_args()
    
    print("🏃 CSV to FIT File Converter")
    print("=" * 35)
    
    # Check if input file exists
    if not os.path.exists(args.input_csv):
        print(f"❌ Input file not found: {args.input_csv}")
        return 1
    
    # Check requirements
    if not check_requirements():
        return 1
    
    # Perform conversion
    if convert_csv_to_fit(args.input_csv, args.output_fit, args.activity_type):
        print("\n🎉 Conversion completed successfully!")
        print(f"📁 Output file: {args.output_fit}")
        return 0
    else:
        print("\n💥 Conversion failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())