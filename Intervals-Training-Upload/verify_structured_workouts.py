import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/Users/robertannen/ai-intervals-coach/.env')
api_key = os.getenv('INTERVALS_API_KEY')

# API Configuration
base_url = 'https://intervals.icu/api/v1/athlete/0'
auth = ('API_KEY', api_key)

# Check a few workouts to verify structure
test_dates = ["2025-11-22", "2026-02-28", "2026-03-28"]  # Beginning, middle TTE, end TTE

events_url = f"{base_url}/events?oldest=2025-11-01&newest=2026-04-30"
response = requests.get(events_url, auth=auth)

if response.status_code != 200:
    print(f"Failed to fetch events: {response.status_code}")
    exit(1)

events = response.json()

print("Verifying structured workouts:")
print("=" * 80)

for test_date in test_dates:
    print(f"\n{test_date}:")
    
    # Find workout on this date
    workout = None
    for event in events:
        event_date = event.get('start_date_local', '').split('T')[0]
        if event_date == test_date:
            workout = event
            break
    
    if workout:
        print(f"  Name: {workout.get('name')}")
        
        if 'workout_doc' in workout and workout['workout_doc']:
            steps = workout['workout_doc'].get('steps', [])
            print(f"  Total steps: {len(steps)}")
            
            # Show first few steps
            print(f"\n  First 8 steps:")
            for i, step in enumerate(steps[:8]):
                duration_sec = step.get('duration', 0)
                duration_min = duration_sec / 60
                text = step.get('text', 'No description')
                print(f"    Step {i+1}: {duration_min:.1f}min - {text}")
            
            if len(steps) > 8:
                print(f"    ... ({len(steps) - 8} more steps)")
        else:
            print("  WARNING: No workout_doc found!")
    else:
        print(f"  No workout found on this date")

print("\n" + "=" * 80)
print("\n✓ Verification complete")
