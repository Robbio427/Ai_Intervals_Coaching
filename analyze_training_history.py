#!/usr/bin/env python3
"""
Analyze 180 days of training history from Intervals.icu
Focus on Load (TSS) and IF (Intensity Factor) patterns
"""

import os
import sys
import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
import statistics
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_intervals_data(api_key: str, athlete_id: str, days_back: int = 180) -> List[Dict[Any, Any]]:
    """Fetch training data from Intervals.icu for the specified period."""
    
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    # Format dates for API
    start_str = start_date.strftime('%Y-%m-%d')
    end_str = end_date.strftime('%Y-%m-%d')
    
    # API endpoint for activities
    url = f"https://intervals.icu/api/v1/athlete/{athlete_id}/activities"
    
    # Parameters
    params = {
        'oldest': start_str,
        'newest': end_str
    }
    
    # Headers with authentication
    auth = ('API_KEY', api_key)
    headers = {'accept': 'application/json'}
    
    try:
        response = requests.get(url, params=params, auth=auth, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return []

def analyze_load_and_if(activities: List[Dict[Any, Any]]) -> Dict[str, Any]:
    """Analyze Load (TSS) and IF patterns from activities."""
    
    # Filter activities with Load and IF data
    valid_activities = []
    for activity in activities:
        if activity.get('icu_training_load') and activity.get('icu_intensity'):
            valid_activities.append({
                'date': activity.get('start_date_local', '').split('T')[0],
                'name': activity.get('name', 'Untitled'),
                'type': activity.get('type', 'Unknown'),
                'load': float(activity['icu_training_load']),
                'if': float(activity['icu_intensity']) / 100.0,  # Convert percentage to decimal
                'moving_time': activity.get('moving_time', 0),
                'distance': activity.get('distance', 0)
            })
    
    if not valid_activities:
        return {"error": "No activities with Load and IF data found"}
    
    # Sort by date (most recent first)
    valid_activities.sort(key=lambda x: x['date'], reverse=True)
    
    # Extract Load and IF values
    loads = [a['load'] for a in valid_activities]
    ifs = [a['if'] for a in valid_activities]
    
    # Calculate statistics
    load_stats = {
        'mean': statistics.mean(loads),
        'median': statistics.median(loads),
        'stdev': statistics.stdev(loads) if len(loads) > 1 else 0,
        'min': min(loads),
        'max': max(loads),
        'percentile_75': sorted(loads)[int(len(loads) * 0.75)],
        'percentile_90': sorted(loads)[int(len(loads) * 0.90)],
        'percentile_95': sorted(loads)[int(len(loads) * 0.95)]
    }
    
    if_stats = {
        'mean': statistics.mean(ifs),
        'median': statistics.median(ifs),
        'stdev': statistics.stdev(ifs) if len(ifs) > 1 else 0,
        'min': min(ifs),
        'max': max(ifs),
        'percentile_75': sorted(ifs)[int(len(ifs) * 0.75)],
        'percentile_90': sorted(ifs)[int(len(ifs) * 0.90)],
        'percentile_95': sorted(ifs)[int(len(ifs) * 0.95)]
    }
    
    # Get recent workouts (last 7 days)
    recent_activities = [a for a in valid_activities if 
                        (datetime.now() - datetime.strptime(a['date'], '%Y-%m-%d')).days <= 7]
    
    return {
        'total_activities': len(valid_activities),
        'recent_activities': recent_activities[:5],  # Last 5 activities
        'load_statistics': load_stats,
        'if_statistics': if_stats,
        'analysis_period': f"{valid_activities[-1]['date']} to {valid_activities[0]['date']}"
    }

def print_analysis(analysis: Dict[str, Any]):
    """Print formatted analysis results."""
    
    if "error" in analysis:
        print(f"❌ {analysis['error']}")
        return
    
    print("🔍 TRAINING LOAD & INTENSITY ANALYSIS (Last 180 Days)")
    print("=" * 60)
    print(f"📅 Analysis Period: {analysis['analysis_period']}")
    print(f"📊 Total Activities: {analysis['total_activities']}")
    print()
    
    # Load Statistics
    load_stats = analysis['load_statistics']
    print("📈 LOAD (TSS) STATISTICS:")
    print(f"  Mean: {load_stats['mean']:.1f}")
    print(f"  Median: {load_stats['median']:.1f}")
    print(f"  Std Dev: {load_stats['stdev']:.1f}")
    print(f"  Range: {load_stats['min']:.1f} - {load_stats['max']:.1f}")
    print(f"  75th Percentile: {load_stats['percentile_75']:.1f}")
    print(f"  90th Percentile: {load_stats['percentile_90']:.1f}")
    print(f"  95th Percentile: {load_stats['percentile_95']:.1f}")
    print()
    
    # IF Statistics
    if_stats = analysis['if_statistics']
    print("⚡ INTENSITY FACTOR (IF) STATISTICS:")
    print(f"  Mean: {if_stats['mean']:.3f}")
    print(f"  Median: {if_stats['median']:.3f}")
    print(f"  Std Dev: {if_stats['stdev']:.3f}")
    print(f"  Range: {if_stats['min']:.3f} - {if_stats['max']:.3f}")
    print(f"  75th Percentile: {if_stats['percentile_75']:.3f}")
    print(f"  90th Percentile: {if_stats['percentile_90']:.3f}")
    print(f"  95th Percentile: {if_stats['percentile_95']:.3f}")
    print()
    
    # Recent Activities
    print("🕒 RECENT ACTIVITIES (Last 5):")
    for i, activity in enumerate(analysis['recent_activities'], 1):
        load_percentile = "?"
        if_percentile = "?"
        
        # Calculate rough percentile position
        if activity['load'] >= load_stats['percentile_95']:
            load_percentile = "95th+ (Very High)"
        elif activity['load'] >= load_stats['percentile_90']:
            load_percentile = "90-95th (High)"
        elif activity['load'] >= load_stats['percentile_75']:
            load_percentile = "75-90th (Above Average)"
        elif activity['load'] >= load_stats['median']:
            load_percentile = "50-75th (Average)"
        else:
            load_percentile = "Below 50th (Low)"
            
        if activity['if'] >= if_stats['percentile_95']:
            if_percentile = "95th+ (Very High)"
        elif activity['if'] >= if_stats['percentile_90']:
            if_percentile = "90-95th (High)"
        elif activity['if'] >= if_stats['percentile_75']:
            if_percentile = "75-90th (Above Average)"
        elif activity['if'] >= if_stats['median']:
            if_percentile = "50-75th (Average)"
        else:
            if_percentile = "Below 50th (Low)"
        
        print(f"  {i}. {activity['date']} - {activity['name'][:40]}")
        print(f"     Type: {activity['type']}")
        print(f"     Load: {activity['load']:.1f} ({load_percentile})")
        print(f"     IF: {activity['if']:.3f} ({if_percentile})")
        print(f"     Duration: {activity['moving_time']//3600}h {(activity['moving_time']%3600)//60}m")
        print()

def main():
    """Main execution function."""
    
    # Get credentials from environment
    api_key = os.getenv('INTERVALS_API_KEY')
    athlete_id = os.getenv('INTERVALS_ATHLETE_ID', '0')  # Use '0' as default (maps to personal athlete ID)
    
    if not api_key:
        print("❌ Error: INTERVALS_API_KEY not found in environment variables")
        print("Please ensure your .env file contains your Intervals.icu API key")
        sys.exit(1)
    
    print("🔄 Fetching training data from Intervals.icu...")
    
    # Fetch data
    activities = get_intervals_data(api_key, athlete_id, days_back=180)
    
    if not activities:
        print("❌ No data retrieved. Please check your API credentials and connection.")
        sys.exit(1)
    
    # Analyze data
    analysis = analyze_load_and_if(activities)
    
    # Print results
    print_analysis(analysis)
    
    # Save raw data for further analysis if needed
    with open('training_history_raw.json', 'w') as f:
        json.dump(activities, f, indent=2)
    
    print(f"💾 Raw data saved to 'training_history_raw.json'")

if __name__ == "__main__":
    main()