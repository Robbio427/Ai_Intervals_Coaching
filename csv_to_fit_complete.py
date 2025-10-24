#!/usr/bin/env python3
"""
Complete CSV to FIT File Converter

This script converts CSV data back to FIT files using the official Garmin FIT Python SDK.
It handles common CSV formats from FitCSVTool and creates proper FIT activity files.

Requirements:
- Python 3.6+
- garmin-fit-sdk package (will be installed automatically)

Usage:
    python3 csv_to_fit_complete.py input.csv output.fit
"""

import csv
import sys
import os
import argparse
import subprocess
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional

def install_fit_sdk():
    """Install the Garmin FIT SDK if not already installed."""
    try:
        from garmin_fit_sdk import Encoder, Profile, Utils, Stream, Decoder
        print("✓ garmin-fit-sdk is already installed")
        return True
    except ImportError:
        print("Installing garmin-fit-sdk package...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "garmin-fit-sdk"])
            print("✓ Successfully installed garmin-fit-sdk")
            # Import again to verify
            from garmin_fit_sdk import Encoder, Profile, Utils
            return True
        except Exception as e:
            print(f"✗ Failed to install garmin-fit-sdk: {e}")
            print("Try running: pip3 install garmin-fit-sdk")
            return False

def parse_timestamp(timestamp_str):
    """Convert various timestamp formats to FIT timestamp."""
    from garmin_fit_sdk import Utils
    
    if not timestamp_str:
        return None
        
    # Handle different timestamp formats
    try:
        # Try parsing as integer (FIT timestamp)
        if str(timestamp_str).isdigit():
            return int(timestamp_str)
        
        # Try parsing as ISO format datetime
        if 'T' in str(timestamp_str):
            dt = datetime.fromisoformat(str(timestamp_str).replace('Z', '+00:00'))
            return Utils.convert_date_to_datetime(dt)
        
        # Try parsing as common date formats
        for fmt in ['%Y-%m-%d %H:%M:%S', '%m/%d/%Y %H:%M:%S', '%d/%m/%Y %H:%M:%S']:
            try:
                dt = datetime.strptime(str(timestamp_str), fmt)
                return Utils.convert_date_to_datetime(dt)
            except ValueError:
                continue
                
    except Exception:
        pass
    
    return None

def parse_csv_records(csv_file_path: str) -> List[Dict[str, Any]]:
    """Parse CSV file and return cleaned record data."""
    records = []
    
    with open(csv_file_path, 'r', newline='', encoding='utf-8') as csvfile:
        # Detect CSV format
        sample = csvfile.read(1024)
        csvfile.seek(0)
        sniffer = csv.Sniffer()
        delimiter = ','
        try:
            delimiter = sniffer.sniff(sample).delimiter
        except:
            pass  # Use default comma
        
        reader = csv.DictReader(csvfile, delimiter=delimiter)
        
        for row_num, row in enumerate(reader, 1):
            clean_row = {}
            
            for key, value in row.items():
                if not key or not value or not str(value).strip():
                    continue
                    
                clean_key = key.strip().lower().replace(' ', '_')
                clean_value = str(value).strip()
                
                # Skip empty or invalid values
                if clean_value in ['', 'null', 'NULL', 'N/A', 'n/a', '--']:
                    continue
                
                # Convert numeric values
                try:
                    if '.' in clean_value:
                        clean_row[clean_key] = float(clean_value)
                    else:
                        clean_row[clean_key] = int(clean_value)
                except ValueError:
                    clean_row[clean_key] = clean_value
            
            if clean_row:
                records.append(clean_row)
    
    print(f"✓ Parsed {len(records)} records from CSV")
    return records

def map_csv_to_fit_fields(csv_record: Dict[str, Any]) -> Dict[str, Any]:
    """Map CSV fields to FIT record message fields."""
    fit_record = {}
    
    # Common field mappings (adjust these based on your CSV format)
    field_mappings = {
        # Time fields
        'timestamp': 'timestamp',
        'time': 'timestamp',
        
        # GPS fields  
        'position_lat': 'position_lat',
        'position_long': 'position_long',
        'lat': 'position_lat',
        'lon': 'position_long',
        'latitude': 'position_lat',
        'longitude': 'position_long',
        
        # Sensor data
        'heart_rate': 'heart_rate',
        'hr': 'heart_rate',
        'cadence': 'cadence',
        'power': 'power',
        'speed': 'speed',
        'enhanced_speed': 'enhanced_speed',
        'distance': 'distance',
        'altitude': 'altitude',
        'enhanced_altitude': 'enhanced_altitude',
        'elevation': 'altitude',
        'temperature': 'temperature',
        'temp': 'temperature',
        
        # Additional fields
        'grade': 'grade',
        'resistance': 'resistance',
        'calories': 'calories',
    }
    
    for csv_field, fit_field in field_mappings.items():
        if csv_field in csv_record:
            value = csv_record[csv_field]
            
            # Special handling for timestamps
            if fit_field == 'timestamp':
                parsed_time = parse_timestamp(value)
                if parsed_time:
                    fit_record[fit_field] = parsed_time
            
            # Special handling for GPS coordinates (convert to semicircles if needed)
            elif fit_field in ['position_lat', 'position_long']:
                if isinstance(value, (int, float)) and -180 <= value <= 180:
                    # Convert degrees to semicircles
                    fit_record[fit_field] = int(value * (2**31 / 180))
            
            # Numeric fields
            elif isinstance(value, (int, float)):
                fit_record[fit_field] = value
    
    return fit_record

def create_fit_file(records: List[Dict[str, Any]], output_file: str) -> bool:
    """Create a FIT activity file from CSV records."""
    try:
        from garmin_fit_sdk import Encoder, Profile, Utils
        
        if not records:
            print("✗ No records to process")
            return False
        
        print(f"Creating FIT file with {len(records)} records...")
        
        # Initialize encoder
        encoder = Encoder()
        
        # Get timestamps for activity timing
        start_time = None
        end_time = None
        
        # Find valid timestamps in records
        for record in records:
            fit_record = map_csv_to_fit_fields(record)
            if 'timestamp' in fit_record:
                if start_time is None:
                    start_time = fit_record['timestamp']
                end_time = fit_record['timestamp']
        
        # Use current time if no timestamps found
        if start_time is None:
            current_time = Utils.convert_date_to_datetime(datetime.now())
            start_time = current_time
            end_time = current_time + len(records)  # Assume 1 second per record
        
        # 1. File ID message (required)
        file_id_mesg = {
            'mesg_num': Profile.MesgNum.FILE_ID,
            'type': Profile.FileType.ACTIVITY,
            'manufacturer': Profile.Manufacturer.DEVELOPMENT,
            'product': 0,
            'serial_number': 12345,
            'time_created': start_time
        }
        encoder.write_mesg(file_id_mesg)
        
        # 2. Device Info message (recommended)
        device_info_mesg = {
            'mesg_num': Profile.MesgNum.DEVICE_INFO,
            'device_index': Profile.DeviceIndex.CREATOR,
            'manufacturer': Profile.Manufacturer.DEVELOPMENT,
            'product': 0,
            'product_name': 'CSV to FIT Converter',
            'serial_number': 12345,
            'software_version': 1.0,
            'timestamp': start_time
        }
        encoder.write_mesg(device_info_mesg)
        
        # 3. Timer start event (recommended)
        timer_start_mesg = {
            'mesg_num': Profile.MesgNum.EVENT,
            'timestamp': start_time,
            'event': Profile.Event.TIMER,
            'event_type': Profile.EventType.START
        }
        encoder.write_mesg(timer_start_mesg)
        
        # 4. Record messages (main data)
        valid_records = 0
        for record in records:
            fit_record = map_csv_to_fit_fields(record)
            
            if fit_record:  # Only write non-empty records
                fit_record['mesg_num'] = Profile.MesgNum.RECORD
                encoder.write_mesg(fit_record)
                valid_records += 1
        
        print(f"✓ Wrote {valid_records} record messages")
        
        # 5. Timer stop event (recommended)
        timer_stop_mesg = {
            'mesg_num': Profile.MesgNum.EVENT,
            'timestamp': end_time,
            'event': Profile.Event.TIMER,
            'event_type': Profile.EventType.STOP
        }
        encoder.write_mesg(timer_stop_mesg)
        
        # 6. Lap message (required)
        lap_mesg = {
            'mesg_num': Profile.MesgNum.LAP,
            'message_index': 0,
            'timestamp': end_time,
            'start_time': start_time,
            'total_elapsed_time': end_time - start_time if isinstance(end_time - start_time, (int, float)) else valid_records,
            'total_timer_time': end_time - start_time if isinstance(end_time - start_time, (int, float)) else valid_records,
        }
        encoder.write_mesg(lap_mesg)
        
        # 7. Session message (required)
        session_mesg = {
            'mesg_num': Profile.MesgNum.SESSION,
            'message_index': 0,
            'timestamp': end_time,
            'start_time': start_time,
            'total_elapsed_time': end_time - start_time if isinstance(end_time - start_time, (int, float)) else valid_records,
            'total_timer_time': end_time - start_time if isinstance(end_time - start_time, (int, float)) else valid_records,
            'sport': Profile.Sport.GENERIC,
            'sub_sport': Profile.SubSport.GENERIC,
            'first_lap_index': 0,
            'num_laps': 1
        }
        encoder.write_mesg(session_mesg)
        
        # 8. Activity message (required)
        activity_mesg = {
            'mesg_num': Profile.MesgNum.ACTIVITY,
            'timestamp': end_time,
            'total_timer_time': end_time - start_time if isinstance(end_time - start_time, (int, float)) else valid_records,
            'num_sessions': 1,
            'type': Profile.Activity.MANUAL,
            'event': Profile.Event.ACTIVITY,
            'event_type': Profile.EventType.STOP
        }
        encoder.write_mesg(activity_mesg)
        
        # Close encoder and get FIT data
        fit_data = encoder.close()
        
        # Write to file
        with open(output_file, 'wb') as f:
            f.write(fit_data)
        
        print(f"✓ Successfully created FIT file: {output_file}")
        print(f"  File size: {len(fit_data)} bytes")
        return True
        
    except Exception as e:
        print(f"✗ Error creating FIT file: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    parser = argparse.ArgumentParser(
        description='Convert CSV data to FIT file format',
        epilog='Example: python3 csv_to_fit_complete.py activity.csv my_activity.fit'
    )
    parser.add_argument('input_csv', help='Input CSV file path')
    parser.add_argument('output_fit', help='Output FIT file path')
    parser.add_argument('--install-sdk', action='store_true', 
                       help='Install garmin-fit-sdk package if needed')
    
    args = parser.parse_args()
    
    print("CSV to FIT Converter")
    print("=" * 20)
    
    # Check if input file exists
    if not os.path.exists(args.input_csv):
        print(f"✗ Input file '{args.input_csv}' not found")
        return 1
    
    # Install FIT SDK
    if not install_fit_sdk():
        return 1
    
    try:
        # Parse CSV data
        records = parse_csv_records(args.input_csv)
        
        if not records:
            print("✗ No valid data found in CSV file")
            return 1
        
        # Show sample of available fields
        if records:
            sample_fields = list(records[0].keys())[:10]  # First 10 fields
            print(f"✓ Available CSV fields: {sample_fields}{'...' if len(records[0]) > 10 else ''}")
        
        # Create FIT file
        if create_fit_file(records, args.output_fit):
            print(f"✓ Conversion completed successfully!")
            return 0
        else:
            return 1
            
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())