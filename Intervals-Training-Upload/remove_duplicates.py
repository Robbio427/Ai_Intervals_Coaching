import requests
import base64
from dotenv import load_dotenv
import os
from pathlib import Path
from collections import defaultdict

# Load environment variables
load_dotenv(Path.home() / 'ai-intervals-coach' / '.env')
API_KEY = os.getenv('INTERVALS_API_KEY')
ATHLETE_ID = "0"
BASE_URL = "https://intervals.icu/api/v1/athlete"

def encode_auth(api_key):
    token = f"API_KEY:{api_key}".encode("utf-8")
    return base64.b64encode(token).decode("utf-8")

HEADERS = {
    "Authorization": f"Basic {encode_auth(API_KEY)}",
    "Content-Type": "application/json"
}

def get_all_workouts():
    """Get all workout events"""
    url = f"{BASE_URL}/{ATHLETE_ID}/events"
    params = {"oldest": "2025-11-01", "newest": "2026-05-01"}
    response = requests.get(url, headers=HEADERS, params=params)
    if response.status_code == 200:
        events = response.json()
        return [e for e in events if e.get('category') == 'WORKOUT' and 'Bike' in e.get('name', '')]
    return []

def delete_event(event_id):
    """Delete a specific event"""
    url = f"{BASE_URL}/{ATHLETE_ID}/events/{event_id}"
    response = requests.delete(url, headers=HEADERS)
    return response.status_code == 200

def main():
    print("Fetching all bike workouts...")
    workouts = get_all_workouts()
    print(f"Found {len(workouts)} total bike workouts")
    
    # Group by date and name
    workouts_by_date = defaultdict(list)
    for workout in workouts:
        date = workout.get('start_date_local', '')[:10]
        name = workout.get('name', '')
        key = f"{date}|{name}"
        workouts_by_date[key].append(workout)
    
    # Find duplicates
    duplicates_to_delete = []
    for key, workout_list in workouts_by_date.items():
        if len(workout_list) > 1:
            # Keep the first one, delete the rest
            duplicates_to_delete.extend(workout_list[1:])
    
    if not duplicates_to_delete:
        print("\n✓ No duplicates found!")
        return
    
    print(f"\nFound {len(duplicates_to_delete)} duplicate workouts to delete")
    print("\nSample duplicates:")
    for workout in duplicates_to_delete[:10]:
        date = workout.get('start_date_local', '')[:10]
        name = workout.get('name', '')
        print(f"  - {date}: {name}")
    if len(duplicates_to_delete) > 10:
        print(f"  ... and {len(duplicates_to_delete) - 10} more")
    
    # Ask for confirmation
    print(f"\n⚠️  This will DELETE {len(duplicates_to_delete)} duplicate workouts.")
    print("One workout will be kept for each date.")
    response = input("Are you sure you want to proceed? (yes/no): ")
    
    if response.lower() != 'yes':
        print("Cancelled.")
        return
    
    # Delete duplicates
    print("\nDeleting duplicate workouts...")
    deleted_count = 0
    failed_count = 0
    
    for workout in duplicates_to_delete:
        event_id = workout.get('id')
        date = workout.get('start_date_local', '')[:10]
        name = workout.get('name', '')
        
        if delete_event(event_id):
            deleted_count += 1
            if deleted_count % 10 == 0:
                print(f"  Deleted {deleted_count}/{len(duplicates_to_delete)}...")
        else:
            failed_count += 1
            print(f"  ✗ Failed: {date} - {name}")
    
    print(f"\n✓ Successfully deleted {deleted_count} duplicate workouts")
    if failed_count > 0:
        print(f"  {failed_count} deletions failed")
    
    # Verify
    print("\nVerifying...")
    remaining = get_all_workouts()
    print(f"Remaining bike workouts: {len(remaining)}")
    print("Expected: 119 workouts (24 weeks of training)")

if __name__ == "__main__":
    main()
