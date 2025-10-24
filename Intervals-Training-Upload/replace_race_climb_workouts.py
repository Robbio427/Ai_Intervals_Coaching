import os
import requests
from dotenv import load_dotenv
from datetime import datetime
import json

# Load environment variables
load_dotenv('/Users/robertannen/ai-intervals-coach/.env')
api_key = os.getenv('INTERVALS_API_KEY')

if not api_key:
    raise ValueError("API key not found in .env file")

# API Configuration
base_url = 'https://intervals.icu/api/v1/athlete/0'
auth = ('API_KEY', api_key)

# Dates of the 12 complex Saturday workouts
saturday_dates = [
    "2025-11-22",
    "2025-12-06",
    "2025-12-27",
    "2026-01-03",
    "2026-01-17",
    "2026-01-24",
    "2026-02-07",
    "2026-02-14",
    "2026-02-28",
    "2026-03-07",
    "2026-03-21",
    "2026-03-28"
]

print("=" * 60)
print("STEP 1: Deleting existing race climb workouts")
print("=" * 60)

# Fetch existing events for the date range
# Get events from Nov 2025 to April 2026
events_url = f"{base_url}/events?oldest=2025-11-01&newest=2026-04-30"
response = requests.get(events_url, auth=auth)

if response.status_code == 200:
    events = response.json()
    print(f"\nFound {len(events)} total events in calendar")
    
    # Find events on those specific dates
    to_delete = []
    for event in events:
        event_date = event.get('start_date_local', '').split('T')[0]
        if event_date in saturday_dates:
            to_delete.append({
                'id': event['id'],
                'date': event_date,
                'name': event.get('name', 'Unnamed')
            })
    
    print(f"\nFound {len(to_delete)} workouts to delete on target Saturday dates:")
    for workout in to_delete:
        print(f"  {workout['date']}: {workout['name']}")
    
    # Delete each one
    deleted_count = 0
    for workout in to_delete:
        delete_url = f"{base_url}/events/{workout['id']}"
        delete_response = requests.delete(delete_url, auth=auth)
        if delete_response.status_code == 204:
            print(f"✓ Deleted: {workout['date']} - {workout['name']}")
            deleted_count += 1
        else:
            print(f"✗ Failed to delete: {workout['date']} - {workout['name']}")
            print(f"  Status: {delete_response.status_code}, Response: {delete_response.text}")
    
    print(f"\n✓ Deleted {deleted_count} workouts")
else:
    print(f"✗ Failed to fetch events: {response.status_code}")
    exit(1)

print("\n" + "=" * 60)
print("STEP 2: Uploading new structured race climb workouts")
print("=" * 60)

# Load the structured workouts
with open('race_climb_workouts_structured.json', 'r') as f:
    data = json.load(f)
    structured_workouts = data['trainings']

print(f"\nLoaded {len(structured_workouts)} structured workouts")

def convert_duration_to_seconds(duration_str):
    """Convert duration string like '30m' or '15s' or '2.5m' to seconds"""
    duration_str = duration_str.strip().lower()
    
    if 'm' in duration_str:
        minutes = float(duration_str.replace('m', ''))
        return int(minutes * 60)
    elif 's' in duration_str:
        return int(duration_str.replace('s', ''))
    elif 'h' in duration_str:
        hours = float(duration_str.replace('h', ''))
        return int(hours * 3600)
    else:
        raise ValueError(f"Cannot parse duration: {duration_str}")

def upload_workout(workout):
    """Upload a single workout to Intervals.icu"""
    
    # Convert steps to Intervals.icu format
    steps = []
    for step in workout['steps']:
        # Extract power from description (e.g., "190W warm-up" -> 190)
        power_match = re.search(r'(\d+)W', step['description'])
        power_watts = int(power_match.group(1)) if power_match else None
        
        steps.append({
            "duration": convert_duration_to_seconds(step['duration']),
            "power": power_watts,
            "text": step['description']
        })
    
    # Calculate total duration
    total_duration = sum(convert_duration_to_seconds(s['duration']) for s in workout['steps'])
    
    # Create workout payload
    # Use ISO 8601 format with time
    workout_payload = {
        "category": "WORKOUT",
        "type": "Ride",
        "start_date_local": f"{workout['date']}T06:00:00",
        "name": workout['name'],
        "description": f"Structured race climb workout with {len(workout['steps'])} interval steps",
        "workout_doc": {
            "steps": steps
        }
    }
    
    # Upload
    create_url = f"{base_url}/events"
    response = requests.post(create_url, json=workout_payload, auth=auth)
    
    return response

# Upload each workout
uploaded_count = 0
failed_count = 0

for workout in structured_workouts:
    response = upload_workout(workout)
    
    if response.status_code == 200:
        print(f"✓ Uploaded: {workout['date']} - {workout['name']} ({len(workout['steps'])} steps)")
        uploaded_count += 1
    else:
        print(f"✗ Failed: {workout['date']} - {workout['name']}")
        print(f"  Status: {response.status_code}")
        print(f"  Response: {response.text}")
        failed_count += 1

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print(f"Deleted: {deleted_count} old workouts")
print(f"Uploaded: {uploaded_count} new structured workouts")
print(f"Failed: {failed_count} uploads")
print(f"\n✓ Race climb workouts have been replaced with structured versions!")
