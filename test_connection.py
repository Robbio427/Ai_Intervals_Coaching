#!/usr/bin/env python3
"""
Simple test script to verify Intervals.icu API connection.
"""
import os
import sys
from pathlib import Path

# Add the source directory to the path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai_intervals_coach.config import Config
from ai_intervals_coach.intervals_client import IntervalsClient


def test_connection():
    """Test basic API connection."""
    print("🔧 Testing Intervals.icu API connection...")
    
    try:
        # Load configuration
        config = Config()
        config.validate()
        print(f"✅ Configuration loaded")
        print(f"   API Key: {config.intervals.api_key[:10]}...")
        print(f"   Athlete ID: {config.intervals.athlete_id}")
        print(f"   Base URL: {config.intervals.base_url}")
        
        # Create client
        client = IntervalsClient(config)
        print(f"✅ Client created")
        
        # Test athlete info
        print("📡 Fetching athlete info...")
        athlete_info = client.get_athlete_info()
        print(f"✅ Athlete info retrieved:")
        print(f"   Name: {athlete_info.get('name', 'Unknown')}")
        print(f"   Weight: {athlete_info.get('weight_kg', 'Unknown')} kg")
        
        # Test recent activities (just 5)
        print("📡 Fetching recent activities...")
        activities = client.get_activities(days_back=7)
        print(f"✅ Found {len(activities)} activities in last 7 days")
        
        if activities:
            latest = activities[0]
            print(f"   Latest: {latest.name}")
            print(f"   Type: {latest.type}")
            print(f"   Power: {latest.average_power or 'N/A'} W")
        
        # Test wellness data
        print("📡 Fetching wellness data...")
        wellness = client.get_wellness_data(days_back=7)
        print(f"✅ Found {len(wellness)} wellness entries")
        
        if wellness:
            latest_wellness = wellness[-1]
            print(f"   Latest CTL: {latest_wellness.ctl}")
            print(f"   Latest TSB: {latest_wellness.tsb}")
        
        print("\\n🎉 API connection test successful!")
        return True
        
    except Exception as e:
        print(f"❌ API connection test failed: {e}")
        print("\\nTroubleshooting:")
        print("1. Check your API key is correct")
        print("2. Verify your athlete ID matches your account")
        print("3. Ensure you have internet connection")
        print("4. Check if Intervals.icu is accessible")
        return False


if __name__ == "__main__":
    test_connection()
