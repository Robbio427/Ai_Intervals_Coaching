import requests
import base64
from dotenv import load_dotenv
import os
from pathlib import Path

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
    params = {"oldest": "2025-11-10", "newest": "2026-05-01"}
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
    
    # Group by date
    by_date = {}
    for w in workouts:
        date = w.get('start_date_local', '')[:10]
        if date not in by_date:
            by_date[date] = []
        by_date[date].append(w)
    
    # For each date, keep only the workout with the HIGHEST ID (most recent upload)
    to_delete = []
    for date, workout_list in by_date.items():
        if len(workout_list) > 1:
            # Sort by ID descending, keep first (highest ID), delete rest
            sorted_workouts = sorted(workout_list, key=lambda x: x.get('id', 0), reverse=True)
            to_delete.extend(sorted_workouts[1:])  # Delete all except the first (newest)
    
    if not to_delete:
        print("\n✓ No duplicates found!")
        return
    
    print(f"\nFound {len(to_delete)} old/duplicate workouts to delete")
    print("\nKeeping the MOST RECENT upload for each date")
    print("\nSample workouts to delete:")
    for workout in to_delete[:10]:
        date = workout.get('start_date_local', '')[:10]
        name = workout.get('name', '')
        wid = workout.get('id')
        print(f"  - {date}: {name} (ID: {wid})")
    if len(to_delete) > 10:
        print(f"  ... and {len(to_delete) - 10} more")
    
    # Ask for confirmation
    print(f"\n⚠️  This will DELETE {len(to_delete)} old/duplicate workouts.")
    print(f"The most recent upload will be kept for each date.")
    print(f"Expected to keep: 119 workouts")
    response = input("\nAre you sure you want to proceed? (yes/no): ")
    
    if response.lower() != 'yes':
        print("Cancelled.")
        return
    
    # Delete old workouts
    print("\nDeleting old/duplicate workouts...")
    deleted_count = 0
    failed_count = 0
    
    for workout in to_delete:
        event_id = workout.get('id')
        
        if delete_event(event_id):
            deleted_count += 1
            if deleted_count % 25 == 0:
                print(f"  Deleted {deleted_count}/{len(to_delete)}...")
        else:
            failed_count += 1
    
    print(f"\n✓ Successfully deleted {deleted_count} old/duplicate workouts")
    if failed_count > 0:
        print(f"  {failed_count} deletions failed")
    
    # Verify
    print("\nVerifying...")
    remaining = get_all_workouts()
    print(f"Remaining bike workouts: {len(remaining)}")
    print("Expected: 119 workouts (24 weeks of training)")
    
    if len(remaining) == 119:
        print("\n✓✓✓ Perfect! Your calendar now has exactly 119 workouts!")
    elif len(remaining) < 119:
        print(f"\n⚠️ Warning: Only {len(remaining)} workouts remain (expected 119)")
    else:
        print(f"\n⚠️ Warning: {len(remaining)} workouts remain (expected 119)")
        print("You may need to run this script again to remove remaining duplicates")

if __name__ == "__main__":
    main()
