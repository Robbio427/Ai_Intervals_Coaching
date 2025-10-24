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

# Get events for Nov 22
events_url = f"{base_url}/events?oldest=2025-11-20&newest=2025-11-25"
response = requests.get(events_url, auth=auth)

if response.status_code == 200:
    events = response.json()
    
    for event in events:
        if event.get('start_date_local', '').startswith('2025-11-22'):
            print("Saturday Nov 22 workout structure:")
            print(json.dumps(event, indent=2))
            print("\n\n")
            
            # Show just the workout_doc if it exists
            if 'workout_doc' in event and event['workout_doc']:
                print("workout_doc structure:")
                print(json.dumps(event['workout_doc'], indent=2))
            break
else:
    print(f"Failed to fetch: {response.status_code}")
