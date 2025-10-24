import requests
import json
import base64
from datetime import datetime
from dotenv import load_dotenv
import os
from pathlib import Path
import re

# Load environment variables from .env file
# First check current directory, then check ai-intervals-coach directory
env_paths = [
    Path('.env'),
    Path.home() / 'ai-intervals-coach' / '.env'
]

loaded = False
for env_path in env_paths:
    if env_path.exists():
        load_dotenv(env_path)
        loaded = True
        print(f"✓ Loaded .env from: {env_path}")
        break

if not loaded:
    print("Warning: No .env file found. Checking environment variables...")
    load_dotenv()  # Try to load from environment

# Configuration
ATHLETE_ID = "0"  # Use 0 as athlete ID - Intervals.icu maps this to your personal athlete ID
API_KEY = os.getenv('INTERVALS_API_KEY')
BASE_URL = "https://intervals.icu/api/v1/athlete"
ZONE_TYPE = "HR"  # Can be "HR" or "Pace"

if not API_KEY:
    raise ValueError("INTERVALS_API_KEY not found in .env file. Please check your configuration.")

# Encode "API_KEY:api_key" in Base64 for the Authorization header
def encode_auth(api_key):
    token = f"API_KEY:{api_key}".encode("utf-8")
    return base64.b64encode(token).decode("utf-8")

HEADERS = {
    "Authorization": f"Basic {encode_auth(API_KEY)}",
    "Content-Type": "application/json"
}

# Load training data from JSON file
def load_trainings(file_path):
    with open(file_path, "r") as file:
        return json.load(file)

# Convert duration values handling time (m, s) and distance (km)
def convert_duration(duration):
    # Handle interval notation like "2 x 20m" or "6 x 3m"
    if " x " in str(duration):
        parts = str(duration).split(" x ")
        repeat_count = int(parts[0].strip())
        duration_str = parts[1].strip()
        single_duration = convert_duration(duration_str)
        return repeat_count * single_duration
    
    # Convert to string and extract only the numeric part and unit
    duration_str = str(duration).strip()
    
    # Extract just the number and unit (ignore everything after spaces or other chars)
    # Handle formats like "30s", "15m", "5km"
    match = re.match(r'^(\d+\.?\d*)\s*(km|m|s)?', duration_str)
    
    if not match:
        print(f"Warning: Could not parse duration '{duration_str}', using 60 seconds as default")
        return 60  # Default to 1 minute
    
    num_str = match.group(1)
    unit = match.group(2) if match.group(2) else ""
    
    try:
        num_value = float(num_str)
        
        if unit == "km":
            return int(num_value * 1000)  # Convert km to meters
        elif unit == "m":
            return int(num_value * 60)  # Convert minutes to seconds
        elif unit == "s":
            return int(num_value)  # Keep seconds as is
        else:
            # No unit, assume seconds
            return int(num_value)
    except (ValueError, AttributeError) as e:
        print(f"Warning: Error converting '{duration_str}' to duration: {e}, using 60 seconds")
        return 60

# Expand repeated intervals into separate blocks
def expand_repeats(steps):
    expanded_steps = []
    for step in steps:
        # Check if description matches pattern like "6x" or "3x" (number followed by x)
        if "description" in step:
            desc = step["description"].strip()
            # Only match if it's a number followed by 'x' at the end (like "6x")
            import re
            if re.match(r'^\d+x$', desc):
                try:
                    repeat_count = int(desc.replace("x", ""))
                    for _ in range(repeat_count):
                        expanded_steps.extend(steps[steps.index(step) + 1:steps.index(step) + 3])
                    continue
                except (ValueError, IndexError):
                    pass  # If parsing fails, just treat as normal step
        
        if "duration" in step:
            expanded_steps.append(step)
    return expanded_steps

# Format training data for API submission
def format_training_data(trainings):
    formatted_data = []
    for training in trainings["trainings"]:
        # Handle NOTE category items without steps
        if "category" in training and training["category"] == "NOTE":
            formatted_data.append({
                "start_date_local": training["date"] + "T00:00:00",
                "category": "NOTE",
                "name": training["name"],
                "description": training.get("description", "")
            })
            continue
        
        # Handle workout items with steps
        if "steps" not in training:
            print(f"Warning: Skipping training '{training['name']}' - no steps defined")
            continue
            
        description_lines = []
        expanded_steps = expand_repeats(training["steps"])

        for step in expanded_steps:
            try:
                desc_line = f"- {step.get('duration', '??')} in {step.get('zone', '??')}"
                if "cadence" in step:
                    desc_line += f" ({step['cadence']})"
                description_lines.append(desc_line)
            except Exception as e:
                print(f"Error formatting step: {step}")
                print(f"Error: {e}")
                raise

        # Calculate moving time with better error handling
        moving_time = 0
        for step in expanded_steps:
            try:
                moving_time += convert_duration(step["duration"])
            except Exception as e:
                print(f"Error parsing duration '{step['duration']}' in workout '{training['name']}': {e}")
                print(f"Full step: {step}")
                raise
        
        formatted_data.append({
            "start_date_local": training["date"] + "T00:00:00",
            "category": "WORKOUT",
            "name": training["name"],
            "description": "\n".join(description_lines).strip(),
            "type": "Ride" if "Bike" in training["name"] else "Run" if "Run" in training["name"] else "Swim",
            "moving_time": moving_time,
            "steps": expanded_steps
        })
    return formatted_data

# Upload training data to Intervals.icu
def upload_trainings(data):
    url = f"{BASE_URL}/{ATHLETE_ID}/events/bulk"
    response = requests.post(url, headers=HEADERS, json=data)
    if response.status_code == 200:
        print("✓ Trainings uploaded successfully.")
        print(f"  Uploaded {len(data)} workout(s) to your Intervals.icu calendar.")
    else:
        print(f"✗ Failed to upload trainings. Status code: {response.status_code}")
        print(response.text)

# Main function
def main():
    import traceback
    try:
        trainings = load_trainings("trainings.json")
        formatted_data = format_training_data(trainings)
        print(f"Uploading {len(formatted_data)} workout(s) to Intervals.icu...")
        upload_trainings(formatted_data)
    except FileNotFoundError:
        print("Error: 'trainings.json' file not found in the current directory.")
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format in trainings.json - {e}")
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()
