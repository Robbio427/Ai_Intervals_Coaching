#!/usr/bin/env python3
"""
Test script to demonstrate the race-aware coaching data
"""

import os
from claude_coach_py36 import ClaudeWorkoutCoach

def test_race_awareness():
    """Test the race-aware coaching functionality"""
    
    # Initialize coach
    api_key = os.getenv('INTERVALS_API_KEY', 'fedzxtxm5pa4fnp07buu52t4')
    coach = ClaudeWorkoutCoach(api_key, "dummy_key")
    
    print("🏁 Testing Race-Aware AI Coach")
    print("=" * 50)
    
    # Get latest activity
    activity = coach.get_latest_activity()
    if not activity:
        print("❌ No recent activity found")
        return
    
    print(f"📊 Latest Activity: {activity['name']}")
    
    # Get race context
    print("\n🔍 Checking for upcoming races...")
    upcoming_races = coach.get_upcoming_races()
    
    if upcoming_races:
        print(f"✅ Found {len(upcoming_races)} upcoming race(s):")
        for race in upcoming_races:
            print(f"   🏁 {race.get('name', 'Unnamed')} - {race.get('start_date_local', '')[:10]}")
    else:
        print("❌ No upcoming races detected")
    
    # Get additional context
    athlete = coach.get_athlete_profile()
    fitness_data = coach.get_recent_fitness_data()
    
    # Show what data would be sent to Claude
    print("\n📋 RACE-AWARE COACHING DATA:")
    print("=" * 50)
    
    workout_data = coach.prepare_workout_data_for_claude(
        activity, None, athlete, fitness_data, upcoming_races
    )
    
    print(workout_data)
    
    print("\n" + "=" * 50)
    print("✅ This comprehensive race-aware data would be sent to Claude AI")
    print("🎯 Your coach now considers race timeline in ALL recommendations!")

if __name__ == "__main__":
    test_race_awareness()