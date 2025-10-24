import requests
import json
import base64
from dotenv import load_dotenv
import os
from pathlib import Path
from datetime import datetime

# Load environment variables
env_paths = [
    Path('.env'),
    Path.home() / 'ai-intervals-coach' / '.env'
]

for env_path in env_paths:
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✓ Loaded .env from: {env_path}")
        break

# Configuration
ATHLETE_ID = "0"
API_KEY = os.getenv('INTERVALS_API_KEY')
BASE_URL = "https://intervals.icu/api/v1/athlete"

if not API_KEY:
    raise ValueError("INTERVALS_API_KEY not found in .env file")

# Encode credentials
def encode_auth(api_key):
    token = f"API_KEY:{api_key}".encode("utf-8")
    return base64.b64encode(token).decode("utf-8")

HEADERS = {
    "Authorization": f"Basic {encode_auth(API_KEY)}",
    "Content-Type": "application/json"
}

def get_events(start_date, end_date):
    """Get all events in a date range"""
    url = f"{BASE_URL}/{ATHLETE_ID}/events"
    params = {
        "oldest": start_date,
        "newest": end_date
    }
    response = requests.get(url, headers=HEADERS, params=params)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error fetching events: {response.status_code}")
        print(response.text)
        return []

def delete_event(event_id):
    """Delete a specific event"""
    url = f"{BASE_URL}/{ATHLETE_ID}/events/{event_id}"
    response = requests.delete(url, headers=HEADERS)
    if response.status_code == 200:
        return True
    else:
        print(f"Error deleting event {event_id}: {response.status_code}")
        print(f"Response: {response.text}")
        return None

def main():
    # Date ranges for OLD workouts to delete
    # Week 1 old: Nov 3-9, 2025
    # Race week old: Apr 19-18, 2026 (but this is invalid, should be Apr 14-18)
    
    print("Fetching workouts to delete...")
    print("\n1. Fetching old Week 1 workouts (Nov 3-9, 2025)...")
    old_week1 = get_events("2025-11-03", "2025-11-09")
    
    print("2. Fetching old race week workouts (Apr 19-25, 2026)...")
    old_race_week = get_events("2026-04-19", "2026-04-25")
    
    # Filter for WORKOUT category only
    old_workouts = []
    for event in old_week1 + old_race_week:
        if event.get('category') == 'WORKOUT' and 'Bike' in event.get('name', ''):
            old_workouts.append(event)
    
    if not old_workouts:
        print("\n✓ No old workouts found to delete!")
        return
    
    print(f"\nFound {len(old_workouts)} old workouts to delete:")
    for workout in old_workouts:
        date = workout.get('start_date_local', 'Unknown date')[:10]
        name = workout.get('name', 'Unknown')
        print(f"  - {date}: {name}")
    
    # Ask for confirmation
    print(f"\n⚠️  This will DELETE {len(old_workouts)} workouts from your calendar.")
    response = input("Are you sure you want to proceed? (yes/no): ")
    
    if response.lower() != 'yes':
        print("Cancelled.")
        return
    
    # Delete workouts
    print("\nDeleting workouts...")
    deleted_count = 0
    for workout in old_workouts:
        event_id = workout.get('id')
        date = workout.get('start_date_local', 'Unknown')[:10]
        name = workout.get('name', 'Unknown')
        
        result = delete_event(event_id)
        if result:
            deleted_count += 1
            print(f"  ✓ Deleted: {date} - {name}")
        else:
            print(f"  ✗ Failed: {date} - {name}")
    
    print(f"\n✓ Successfully deleted {deleted_count} out of {len(old_workouts)} workouts")

if __name__ == "__main__":
    main()
