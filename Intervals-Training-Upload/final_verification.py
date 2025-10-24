import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/Users/robertannen/ai-intervals-coach/.env')
api_key = os.getenv('INTERVALS_API_KEY')

# API Configuration
base_url = 'https://intervals.icu/api/v1/athlete/0'
auth = ('API_KEY', api_key)

# Dates of the 12 Saturday workouts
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

print("=" * 80)
print("FINAL VERIFICATION: Saturday Race Climb Workouts")
print("=" * 80)

# Fetch events
events_url = f"{base_url}/events?oldest=2025-11-01&newest=2026-04-30"
response = requests.get(events_url, auth=auth)

if response.status_code != 200:
    print(f"✗ Failed to fetch events: {response.status_code}")
    exit(1)

events = response.json()

# Check each Saturday
print("\nChecking all 12 Saturday workouts:\n")

all_good = True
for date in saturday_dates:
    # Find workout on this date
    workout = None
    for event in events:
        event_date = event.get('start_date_local', '').split('T')[0]
        if event_date == date:
            workout = event
            break
    
    if not workout:
        print(f"✗ {date}: NO WORKOUT FOUND")
        all_good = False
        continue
    
    # Check workout structure
    name = workout.get('name', 'Unnamed')
    has_doc = 'workout_doc' in workout and workout['workout_doc']
    
    if not has_doc:
        print(f"✗ {date}: {name} - NO workout_doc")
        all_good = False
        continue
    
    steps = workout['workout_doc'].get('steps', [])
    steps_with_power = sum(1 for s in steps if 'power' in s and s['power'])
    
    status = "✓" if steps_with_power > 0 else "✗"
    print(f"{status} {date}: {len(steps):2d} steps, {steps_with_power:2d} with power - {name}")
    
    if steps_with_power == 0:
        all_good = False

print("\n" + "=" * 80)

# Count total workouts
total_workouts = len([e for e in events if e.get('type') == 'Ride' and 
                      e.get('start_date_local', '').split('T')[0] >= '2025-11-03' and
                      e.get('start_date_local', '').split('T')[0] <= '2026-04-26'])

print(f"\nTotal workouts in training plan: {total_workouts}")
print(f"Expected: 119")

if all_good and total_workouts == 119:
    print("\n✓✓✓ ALL CHECKS PASSED! ✓✓✓")
    print("All 12 Saturday race climb workouts are properly structured")
    print("with individual interval steps and power targets!")
else:
    print("\n⚠ SOME ISSUES FOUND - see details above")
