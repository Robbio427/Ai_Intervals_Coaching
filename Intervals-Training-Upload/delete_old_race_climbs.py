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

print("Fetching all events...")
events_url = f"{base_url}/events?oldest=2025-11-01&newest=2026-04-30"
response = requests.get(events_url, auth=auth)

if response.status_code != 200:
    print(f"Failed to fetch events: {response.status_code}")
    exit(1)

events = response.json()
print(f"Found {len(events)} total events")

# Group events by date
events_by_date = {}
for event in events:
    event_date = event.get('start_date_local', '').split('T')[0]
    if event_date in saturday_dates:
        if event_date not in events_by_date:
            events_by_date[event_date] = []
        events_by_date[event_date].append(event)

print(f"\nFound workouts on Saturday dates:")
for date in sorted(events_by_date.keys()):
    print(f"\n{date}: {len(events_by_date[date])} workouts")
    for i, event in enumerate(events_by_date[date]):
        print(f"  [{i}] ID: {event['id']}, Name: {event.get('name', 'Unnamed')}")
        # Check if it has structured steps
        if 'workout_doc' in event and event['workout_doc']:
            steps = event['workout_doc'].get('steps', [])
            print(f"      Steps: {len(steps)}")

# For each date with duplicates, keep the one with the most steps (newest structured version)
# and delete the others
print("\n" + "="*60)
print("Deleting old versions (keeping the one with most steps)...")
print("="*60)

deleted_count = 0
for date, events_list in sorted(events_by_date.items()):
    if len(events_list) > 1:
        # Sort by number of steps, descending (most steps first)
        events_list.sort(key=lambda e: len(e.get('workout_doc', {}).get('steps', [])), reverse=True)
        
        # Keep the first one (most steps), delete the rest
        to_keep = events_list[0]
        to_delete = events_list[1:]
        
        print(f"\n{date}:")
        print(f"  Keeping: {to_keep.get('name')} ({len(to_keep.get('workout_doc', {}).get('steps', []))} steps)")
        
        for event in to_delete:
            event_id = event['id']
            event_name = event.get('name', 'Unnamed')
            event_steps = len(event.get('workout_doc', {}).get('steps', []))
            
            delete_url = f"{base_url}/events/{event_id}"
            delete_response = requests.delete(delete_url, auth=auth)
            
            if delete_response.status_code == 204:
                print(f"  ✓ Deleted: {event_name} ({event_steps} steps)")
                deleted_count += 1
            else:
                print(f"  ✗ Failed: {event_name}")
                print(f"    Status: {delete_response.status_code}")
                print(f"    Response: {delete_response.text}")
    else:
        print(f"\n{date}: Only 1 workout, nothing to delete")

print(f"\n✓ Deleted {deleted_count} old workout versions")
