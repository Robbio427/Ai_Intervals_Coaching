import os
import requests
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv('/Users/robertannen/ai-intervals-coach/.env')
api_key = os.getenv('INTERVALS_API_KEY')

# API Configuration
base_url = 'https://intervals.icu/api/v1/athlete/0'
auth = ('API_KEY', api_key)

# Check one Saturday workout
events_url = f"{base_url}/events?oldest=2025-11-20&newest=2025-11-25"
response = requests.get(events_url, auth=auth)

if response.status_code == 200:
    events = response.json()
    
    for event in events:
        if event.get('start_date_local', '').startswith('2025-11-22'):
            print(f"Workout: {event.get('name')}")
            print(f"Date: {event.get('start_date_local')}")
            
            if 'workout_doc' in event and event['workout_doc']:
                steps = event['workout_doc'].get('steps', [])
                print(f"\nTotal steps: {len(steps)}")
                print("\nFirst 10 steps with power values:\n")
                
                for i, step in enumerate(steps[:10], 1):
                    duration = step.get('duration', 0) / 60  # Convert to minutes
                    text = step.get('text', 'No description')
                    power = step.get('power', {})
                    
                    if power:
                        power_val = power.get('value')
                        power_units = power.get('units')
                        print(f"  Step {i}: {duration:.1f}min @ {power_val}{power_units[0].upper() if power_units else '?'} - {text}")
                    else:
                        print(f"  Step {i}: {duration:.1f}min - {text} (no power)")
                
                if len(steps) > 10:
                    print(f"\n  ... ({len(steps) - 10} more steps)")
            else:
                print("\n⚠ WARNING: No workout_doc found!")
            break
else:
    print(f"Failed to fetch: {response.status_code}")
