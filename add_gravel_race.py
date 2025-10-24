#!/usr/bin/env python3
"""
Add October 5th, 2025 gravel race to intervals.icu calendar
"""

import requests
import os
from datetime import datetime

def add_race_to_calendar():
    """Add the October 5th gravel race to intervals.icu"""
    
    # Load API key from environment
    api_key = os.getenv('INTERVALS_API_KEY', 'fedzxtxm5pa4fnp07buu52t4')
    
    # Race details
    race_data = {
        'category': 'RACE',
        'name': '4-Hour Gravel Race',
        'description': 'Gravel race - 4 hour endurance event. Target goal race for October training block.',
        'start_date_local': '2025-10-05T08:00:00',  # 8 AM start time
        'type': 'Ride',
        'icu_training_load': 250,  # Estimated TSS for 4-hour gravel race
        'tags': ['race', 'gravel', 'endurance', 'A-race']
    }
    
    # API endpoint
    url = "https://intervals.icu/api/v1/athlete/0/events"
    auth = ('API_KEY', api_key)
    
    try:
        response = requests.post(url, auth=auth, json=race_data)
        response.raise_for_status()
        
        print("✅ Successfully added 4-Hour Gravel Race to your intervals.icu calendar!")
        print("   📅 Date: October 5th, 2025")
        print("   🏁 Type: Gravel Race (4 hours)")
        print("   🎯 Status: A-Race (Priority Event)")
        print("")
        print("Now your AI coach will consider this race in all training recommendations!")
        
        return True
        
    except requests.RequestException as e:
        print(f"❌ Error adding race to calendar: {e}")
        return False

if __name__ == "__main__":
    print("🏁 Adding October 5th Gravel Race to intervals.icu calendar...")
    print("")
    
    success = add_race_to_calendar()
    
    if success:
        print("")
        print("🎯 Next Steps:")
        print("   1. Run the race-aware AI coach: python3 claude_coach_py36.py")
        print("   2. Your coach will now prioritize race preparation!")
        print("   3. All training recommendations will consider the 17-day timeline")
    else:
        print("❌ Please check your API key and try again")