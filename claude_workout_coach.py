#!/usr/bin/env python3
"""
Claude AI Workout Coach
Uses Claude AI to provide expert cycling coaching analysis of your intervals.icu workouts.

Usage:
    python claude_workout_coach.py [--date YYYY-MM-DD] [--activity-id ID]
    
Requirements:
    pip install requests anthropic
"""

import requests
import json
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import argparse

try:
    from anthropic import Anthropic
except ImportError:
    print("❌ Please install the Anthropic library: pip install anthropic")
    sys.exit(1)

class ClaudeWorkoutCoach:
    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0"):
        self.intervals_api_key = intervals_api_key
        self.anthropic_api_key = anthropic_api_key
        self.athlete_id = athlete_id
        self.base_url = "https://intervals.icu/api/v1"
        self.auth = ("API_KEY", intervals_api_key)
        self.claude = Anthropic(api_key=anthropic_api_key)
        
    def get_athlete_profile(self) -> Optional[Dict]:
        """Get athlete profile for context"""
        url = f"{self.base_url}/athlete/{self.athlete_id}"
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching athlete profile: {e}")
            return None
    
    def get_latest_activity(self, days_back: int = 7) -> Optional[Dict]:
        """Get the most recent activity"""
        oldest = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities"
        params = {"limit": 1, "oldest": oldest}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            activities = response.json()
            return activities[0] if activities else None
        except requests.RequestException as e:
            print(f"Error fetching activities: {e}")
            return None
    
    def get_activity_by_id(self, activity_id: str) -> Optional[Dict]:
        """Get specific activity by ID"""
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities/{activity_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            activities = response.json()
            # The direct endpoint returns a list with one item
            return activities[0] if activities else None
        except requests.RequestException as e:
            print(f"Error fetching activity {activity_id}: {e}")
            return None
    
    def get_prescribed_workout(self, event_id: int) -> Optional[Dict]:
        """Get the prescribed workout details"""
        url = f"{self.base_url}/athlete/{self.athlete_id}/events/{event_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching prescribed workout: {e}")
            return None
    
    def get_recent_fitness_data(self) -> Optional[List[Dict]]:
        """Get recent fitness metrics (CTL/ATL/TSB)"""
        oldest = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        newest = datetime.now().strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/wellness"
        params = {"oldest": oldest, "newest": newest}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching fitness data: {e}")
            return None
    
    def prepare_workout_data_for_claude(self, activity: Dict, prescribed: Optional[Dict] = None, 
                                      athlete: Optional[Dict] = None, fitness_data: Optional[List] = None,
                                      power_records: Optional[Dict] = None) -> str:
        """Prepare comprehensive workout data for Claude analysis"""
        
        data_summary = f"""
ATHLETE PROFILE:
- Name: {athlete.get('name', 'Unknown') if athlete else 'Unknown'}
- Weight: {activity.get('icu_weight', 'Unknown')} kg
- Current FTP: {activity.get('icu_ftp', 275)}W
- Resting HR: {athlete.get('icu_resting_hr', 'Unknown') if athlete else 'Unknown'} bpm
- Max HR: {activity.get('athlete_max_hr', 'Unknown')} bpm

WORKOUT COMPLETED:
- Name: {activity['name']}
- Date: {activity['start_date_local'][:10]}
- Duration: {activity['moving_time'] // 3600}h {(activity['moving_time'] % 3600) // 60}m
- Distance: {activity['distance'] / 1000:.1f} km
- Weather: {activity.get('average_temp', 'Unknown')}°C

POWER METRICS:
- Average Power: {activity['icu_average_watts']}W
- Weighted Power: {activity['icu_weighted_avg_watts']}W
- Max Power: {activity.get('p_max', 'Unknown')}W
- Variability Index: {activity.get('icu_variability_index', 'Unknown')}
- Intensity Factor: {activity.get('icu_intensity', 0) / 100:.2f} if activity.get('icu_intensity') else 'Unknown'

HEART RATE DATA:
- Average HR: {activity['average_heartrate']} bpm
- Max HR: {activity['max_heartrate']} bpm
- HR Recovery: {activity.get('icu_hrr', {}).get('hrr', 'Unknown')} bpm in 60s

TRAINING LOAD & FATIGUE:
- Training Load: {activity['icu_training_load']} TSS
- Work Above FTP: {activity.get('icu_joules_above_ftp', 0) / 1000:.1f} kJ
- Time Above FTP: {activity.get('TimeAboveFTP', 'Unknown')} minutes
- W'bal Depletion: {activity.get('icu_max_wbal_depletion', 'Unknown')} J
- W'bal Remaining: {activity.get('PercentWmin', 'Unknown')}%

POWER ZONE DISTRIBUTION:"""
        
        # Add power zone times
        if activity.get('icu_zone_times'):
            for zone in activity['icu_zone_times']:
                time_mins = zone['secs'] / 60
                percentage = (time_mins / (activity['moving_time'] / 60)) * 100
                data_summary += f"\n- {zone['id']}: {time_mins:.1f}min ({percentage:.1f}%)"
        
        data_summary += f"""

INTERVALS COMPLETED:"""
        
        # Add interval summary
        if activity.get('interval_summary'):
            for interval in activity['interval_summary']:
                data_summary += f"\n- {interval}"
        
        data_summary += f"""

SUBJECTIVE MEASURES:
- Feel Rating: {activity.get('feel', 'Not recorded')}/5 (1=best, 5=worst)
- RPE: {activity.get('icu_rpe', 'Not recorded')}/10
- Session Comments: {activity.get('comments', 'None')}

PHYSIOLOGICAL METRICS:
- Polarization Index: {activity.get('polarization_index', 'Unknown')}
- Decoupling: {activity.get('decoupling', 'Unknown')}%
- Efficiency Factor: {activity.get('icu_efficiency_factor', 'Unknown')}
- Power/HR Ratio: {activity.get('icu_power_hr', 'Unknown')}"""
        
        # Add personal best / power record information - CRITICAL FOR IDENTIFYING PRs!
        if power_records:
            pr_list = []
            # Check for records in key durations
            for duration in [5, 10, 12, 20, 30, 60, 90, 120, 180, 300, 600, 1200]:
                duration_str = str(duration)
                if duration_str in power_records:
                    record_info = power_records[duration_str]
                    if record_info.get('is_record', False):
                        power_value = record_info.get('watts', 0)
                        pr_list.append(f"{duration}s: {power_value:.0f}W (NEW PR!)")
            
            if pr_list:
                data_summary += "\n\n*** PERSONAL RECORDS SET IN THIS WORKOUT ***\n"
                data_summary += "\n".join([f"- {pr}" for pr in pr_list])
                data_summary += "\n*** THIS WORKOUT CONTAINS SIGNIFICANT BREAKTHROUGH EFFORTS! ***"
            else:
                data_summary += "\n\nNo personal records set in this workout."
        
        # Add prescribed workout if available
        if prescribed:
            data_summary += f"""

PRESCRIBED WORKOUT:
- Target Load: {prescribed.get('icu_training_load', 'Unknown')} TSS
- Compliance: {activity.get('compliance', 'Unknown')}%
- Workout Structure: {prescribed.get('description', 'Not available')}"""
        
        # Add recent fitness trend
        if fitness_data:
            latest_fitness = fitness_data[-1] if fitness_data else {}
            data_summary += f"""

RECENT FITNESS METRICS:
- Current CTL (Fitness): {latest_fitness.get('ctl', 'Unknown'):.1f}
- Current ATL (Fatigue): {latest_fitness.get('atl', 'Unknown'):.1f}
- Current TSB (Form): {latest_fitness.get('ctl', 0) - latest_fitness.get('atl', 0):.1f}
- Ramp Rate: {latest_fitness.get('rampRate', 'Unknown'):.2f} TSS/day"""
        
        return data_summary
    
    def get_claude_analysis(self, workout_data: str) -> str:
        """Get comprehensive workout analysis from Claude"""
        
        coaching_prompt = f"""You are a world-class cycling coach with expertise in power-based training, exercise physiology, and performance optimization. You have a reputation for being HONEST, DIRECT, and SPECIFIC in your assessments - you don't sugarcoat or give generic praise.

Your coaching style:
- Call out what you see - if it's an endurance ride, say so. If it's high-intensity with PR efforts, RECOGNIZE IT.
- Be specific about intervals, efforts, and training stimulus
- Identify personal bests and breakthrough performances when they occur
- Point out discrepancies (e.g., workout labeled "endurance" but contains hard 5-min efforts)
- Don't be overly agreeable - give honest assessment of execution, pacing, and training load
- Focus on WHAT ACTUALLY HAPPENED, not what the workout title suggests

**CRITICAL: Look for personal best power outputs at key durations (60s, 90s, 120s, 5min, etc.). These are SIGNIFICANT achievements that dramatically change the workout's nature and training stimulus!**

Analyze this workout data and provide a comprehensive coaching assessment:

{workout_data}

Please provide your analysis in the following structure:

🎯 WORKOUT ANALYSIS SUMMARY
==========================
[Brief 2-3 sentence overview - ACCURATELY describe what type of session this ACTUALLY was based on the data, NOT just the workout name]

📊 KEY PERFORMANCE INSIGHTS
===========================
[Analyze the key metrics - power, HR, load, efficiency, etc. BE SPECIFIC about intervals and efforts]

⚡ POWER ANALYSIS
================
[Deep dive into power data - identify hard efforts, PRs, breakthrough performances, actual zones trained]
[IF PERSONAL RECORDS WERE SET: Explicitly call out the PRs with specific durations and watts]
[Assess neuromuscular capacity, threshold work, and training stimulus]

❤️ PHYSIOLOGICAL ASSESSMENT  
============================
[Heart rate analysis, fatigue indicators, recovery metrics - be honest about cardiovascular stress]

📋 WORKOUT EXECUTION
====================
[If prescribed workout available, compare prescribed vs actual. Point out deviations.]
[If no prescribed workout, assess the actual training stimulus delivered]

🔋 FATIGUE & RECOVERY ANALYSIS
==============================
[W'bal, decoupling, subjective feel - give HONEST recovery recommendations based on actual load]

🎯 COACHING RECOMMENDATIONS
===========================
[Specific, actionable, HONEST advice for:]
- Immediate recovery needs (be realistic about the actual training stimulus)
- Next training session adjustments
- Medium-term training focus areas
- Technical or tactical improvements

📈 PERFORMANCE TRAJECTORY
=========================
[Based on fitness metrics, PRs, and trends - be direct about progress or lack thereof]

🏁 RACE/EVENT READINESS
=======================
[If applicable, assess readiness for upcoming events or goals]

Use the latest training science, including concepts like:
- Polarized training principles
- Critical power/W' balance modeling
- Heat rate variability and autonomic stress
- Neuromuscular power development
- Fatigue monitoring techniques
- Periodization strategies

Be specific, actionable, and honest in your assessment. Include both strengths and areas for improvement."""

        try:
            response = self.claude.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=2000,
                temperature=0.3,
                messages=[{
                    "role": "user",
                    "content": coaching_prompt
                }]
            )
            return response.content[0].text
        except Exception as e:
            return f"❌ Error getting Claude analysis: {e}"
    
    def run_analysis(self, activity_id: Optional[str] = None, date: Optional[str] = None) -> None:
        """Run complete Claude-powered workout analysis"""
        print("🔄 Fetching workout data from intervals.icu...")
        
        # Get activity
        if activity_id:
            activity = self.get_activity_by_id(activity_id)
        else:
            activity = self.get_latest_activity()
        
        if not activity:
            print("❌ No activity found")
            return
        
        print(f"✅ Found workout: {activity['name']}")
        print("🔄 Fetching additional context...")
        
        # Get additional context
        athlete = self.get_athlete_profile()
        fitness_data = self.get_recent_fitness_data()
        
        # Get power records to identify PRs - CRITICAL!
        print("⚡ Checking for personal records...")
        power_records = self.get_power_records(activity) if activity else None
        
        # Get prescribed workout if available
        prescribed = None
        if activity.get('paired_event_id'):
            prescribed = self.get_prescribed_workout(activity['paired_event_id'])
        
        print("🤖 Sending data to Claude AI for expert analysis...")
        
        # Prepare data for Claude - now includes power records!
        workout_data = self.prepare_workout_data_for_claude(activity, prescribed, athlete, fitness_data, power_records)
        
        # Get Claude's analysis
        analysis = self.get_claude_analysis(workout_data)
        
        # Display results
        print("\n" + "="*60)
        print("🧠 CLAUDE AI COACHING ANALYSIS")
        print("="*60)
        print(analysis)
        print("="*60)
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"claude_analysis_{timestamp}.txt"
        with open(filename, 'w') as f:
            f.write("CLAUDE AI CYCLING COACH ANALYSIS\n")
            f.write("="*40 + "\n\n")
            f.write(f"Workout: {activity['name']}\n")
            f.write(f"Date: {activity['start_date_local'][:10]}\n")
            f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
            f.write(analysis)
        
        print(f"\n📄 Full analysis saved to: {filename}")


def main():
    parser = argparse.ArgumentParser(description='Claude AI Workout Coach - Expert cycling analysis')
    parser.add_argument('--activity-id', help='Specific activity ID to analyze')
    parser.add_argument('--date', help='Date to find activity (YYYY-MM-DD)')
    parser.add_argument('--intervals-key', help='Intervals.icu API key')
    parser.add_argument('--claude-key', help='Anthropic/Claude API key')
    
    args = parser.parse_args()
    
    # Get API keys
    intervals_key = args.intervals_key or os.getenv('INTERVALS_API_KEY')
    claude_key = args.claude_key or os.getenv('ANTHROPIC_API_KEY')
    
    if not intervals_key:
        print("❌ Intervals.icu API key required.")
        print("Set INTERVALS_API_KEY env var or use --intervals-key")
        print("Get your key from: https://intervals.icu/settings")
        sys.exit(1)
    
    if not claude_key:
        print("❌ Claude/Anthropic API key required.")
        print("Set ANTHROPIC_API_KEY env var or use --claude-key")
        print("Get your key from: https://console.anthropic.com/")
        sys.exit(1)
    
    # Run analysis
    coach = ClaudeWorkoutCoach(intervals_key, claude_key)
    coach.run_analysis(args.activity_id, args.date)


if __name__ == "__main__":
    main()
