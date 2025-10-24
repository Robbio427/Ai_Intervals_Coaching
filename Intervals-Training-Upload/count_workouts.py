import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/Users/robertannen/ai-intervals-coach/.env')
api_key = os.getenv('INTERVALS_API_KEY')

# API Configuration
base_url = 'https://intervals.icu/api/v1/athlete/0'
auth = ('API_KEY', api_key)

# Fetch events in the training plan date range
events_url = f"{base_url}/events?oldest=2025-11-03&newest=2026-04-26"
response = requests.get(events_url, auth=auth)

if response.status_code != 200:
    print(f"Failed to fetch events: {response.status_code}")
    exit(1)

events = response.json()

# Filter for workouts (type = Ride)
workouts = [e for e in events if e.get('type') == 'Ride']

print(f"Total workouts in date range (Nov 3, 2025 - Apr 26, 2026): {len(workouts)}")
print(f"Expected: 119")

if len(workouts) == 119:
    print("✓ Count matches!")
else:
    print(f"⚠ Difference: {len(workouts) - 119}")
