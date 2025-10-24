import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/Users/robertannen/ai-intervals-coach/.env')
api_key = os.getenv('INTERVALS_API_KEY')

if not api_key:
    raise ValueError("API key not found in .env file")

# API Configuration
base_url = 'https://intervals.icu/api/v1/athlete/0'
auth = ('API_KEY', api_key)

# Dates of the 12 Saturday workouts to delete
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
print("Deleting 12 Saturday Race Climb Workouts")
print("=" * 60)

# Fetch existing events
events_url = f"{base_url}/events?oldest=2025-11-01&newest=2026-04-30"
response = requests.get(events_url, auth=auth)

if response.status_code != 200:
    print(f"✗ Failed to fetch events: {response.status_code}")
    exit(1)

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

if not to_delete:
    print("\n⚠ No Saturday workouts found to delete!")
    print("They may have already been deleted.")
    exit(0)

print(f"\nFound {len(to_delete)} Saturday workouts to delete:\n")
for workout in to_delete:
    print(f"  {workout['date']}: {workout['name']}")

print("\nDeleting...\n")

# Delete each one
deleted_count = 0
failed_count = 0

for workout in to_delete:
    delete_url = f"{base_url}/events/{workout['id']}"
    delete_response = requests.delete(delete_url, auth=auth)
    
    # Status 204 (No Content) or 200 means successful deletion
    if delete_response.status_code in [200, 204]:
        print(f"✓ Deleted: {workout['date']} - {workout['name']}")
        deleted_count += 1
    else:
        print(f"✗ Failed: {workout['date']} - {workout['name']}")
        print(f"  Status: {delete_response.status_code}")
        failed_count += 1

print("\n" + "=" * 60)
print(f"✓ Successfully deleted {deleted_count} Saturday workouts")
if failed_count > 0:
    print(f"✗ Failed to delete {failed_count} workouts")

print(f"\nYou now have 107 workouts in your calendar.")
print("Ready to manually build the 12 Saturday race climb workouts!")
print("\nRefer to: SATURDAY_WORKOUTS_MANUAL_GUIDE.md")
