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

# Get events for the first week (should have simple workouts)
events_url = f"{base_url}/events?oldest=2025-11-03&newest=2025-11-09"
response = requests.get(events_url, auth=auth)

if response.status_code == 200:
    events = response.json()
    
    print(f"Found {len(events)} events in first week\n")
    
    # Show the first ride workout
    for event in events:
        if event.get('type') == 'Ride':
            print(f"Workout: {event.get('name')}")
            print(f"Date: {event.get('start_date_local')}")
            
            if 'workout_doc' in event and event['workout_doc']:
                print("\nworkout_doc:")
                print(json.dumps(event['workout_doc'], indent=2))
            else:
                print("\nNo workout_doc found")
            
            print("\n" + "="*60 + "\n")
            break
else:
    print(f"Failed to fetch: {response.status_code}")
