#!/usr/bin/env python3
"""
Debug race events detection - see what's in your calendar
"""

import os
import requests
from datetime import datetime, timedelta

def debug_race_events():
    """Debug what events are in your intervals.icu calendar"""
    
    api_key = os.getenv('INTERVALS_API_KEY', 'fedzxtxm5pa4fnp07buu52t4')
    auth = ('API_KEY', api_key)
    
    # Get events for next 90 days
    today = datetime.now().strftime("%Y-%m-%d")
    future = (datetime.now() + timedelta(days=90)).strftime("%Y-%m-%d")
    
    url = "https://intervals.icu/api/v1/athlete/0/events"
    params = {"oldest": today, "newest": future}
    
    print("🔍 DEBUGGING: What events are in your intervals.icu calendar?")
    print("=" * 70)
    print(f"Searching from {today} to {future}")
    
    try:
        response = requests.get(url, auth=auth, params=params)
        response.raise_for_status()
        events = response.json()
        
        print(f"\n✅ Found {len(events)} total events in your calendar:")
        
        if not events:
            print("❌ No events found. You need to add your October 5th race!")
            print("\nTo fix this:")
            print("1. Go to intervals.icu")
            print("2. Click on October 5th, 2025 in the calendar") 
            print("3. Add Event -> Category: RACE -> Name: 4-Hour Gravel Race")
            return
        
        # Analyze each event
        races = []
        workouts = []
        other_events = []
        
        for event in events:
            category = event.get('category', 'Unknown')
            name = event.get('name', 'Unnamed')
            date = event.get('start_date_local', '')[:10]
            
            print(f"\n📅 {date} | {category} | {name}")
            
            if category.startswith('RACE'):
                races.append(event)
                print("   🏁 -> Detected as PRIORITY RACE EVENT")
            elif category == 'WORKOUT':
                workouts.append(event)
                # Check if it's race-related
                name_lower = name.lower()
                if any(phrase in name_lower for phrase in ['race simulation', 'race rehearsal', 'race prep']):
                    races.append(event)
                    print("   🏁 -> Detected as RACE PREPARATION WORKOUT")
                else:
                    print("   🏋️ -> Regular workout")
            elif category in ['EVENT', 'NOTE']:
                other_events.append(event)
                # Check for race keywords
                name_lower = name.lower()
                if any(word in name_lower for word in ['race', 'fondo', 'century', 'gravel race']):
                    races.append(event)
                    print("   🏁 -> Detected as RACE-LIKE EVENT")
                else:
                    print("   📝 -> Other event/note")
            else:
                print(f"   ❓ -> Unknown category: {category}")
        
        print(f"\n🏁 RACE DETECTION SUMMARY:")
        print(f"   True RACE events: {len([e for e in races if e.get('category', '').startswith('RACE')])}")  
        print(f"   Race-like events: {len([e for e in races if not e.get('category', '').startswith('RACE')])}") 
        print(f"   Total race-related: {len(races)}")
        print(f"   Regular workouts: {len(workouts) - len([e for e in races if e.get('category') == 'WORKOUT'])}")
        print(f"   Other events: {len(other_events) - len([e for e in races if e.get('category') in ['EVENT', 'NOTE']])}")
        
        if races:
            print("\n✅ Your AI coach WILL detect these as races:")
            for race in races:
                race_date = race.get('start_date_local', '')[:10]
                race_name = race.get('name', 'Unnamed')
                race_type = race.get('category', 'Unknown')
                
                try:
                    race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                    days_until = (race_datetime - datetime.now()).days
                    print(f"   🏁 {race_name} ({race_type}) - {days_until} days away")
                except:
                    print(f"   🏁 {race_name} ({race_type}) - {race_date}")
        else:
            print("\n❌ NO RACES DETECTED!")
            print("   Your AI coach will use general training recommendations.")
            print("   Add your October 5th race to get race-specific guidance!")
    
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    debug_race_events()