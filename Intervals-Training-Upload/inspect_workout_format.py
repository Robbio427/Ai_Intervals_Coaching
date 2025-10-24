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

# Get a simple workout to see the format
events_url = f"{base_url}/events?oldest=2025-11-03&newest=2025-11-10"
response = requests.get(events_url, auth=auth)

if response.status_code == 200:
    events = response.json()
    
    # Find a workout with a workout_doc
    for event in events:
        if event.get('type') == 'Ride' and 'workout_doc' in event and event['workout_doc']:
            print("Sample workout structure:")
            print(json.dumps(event, indent=2))
            break
else:
    print(f"Failed to fetch: {response.status_code}")
