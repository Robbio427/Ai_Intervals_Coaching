#!/usr/bin/env python3
"""
Claude AI Workout Coach (Python 3.6+ Compatible)
Uses Claude AI via HTTP requests to provide expert cycling coaching analysis.

Usage:
    python claude_coach_py36.py [--date YYYY-MM-DD] [--activity-id ID]
    
Requirements:
    pip install requests
"""

import requests
import json
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import argparse

# Fix for UnicodeEncodeError on some systems/environments
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

class ClaudeWorkoutCoach:
    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0"):
        self.intervals_api_key = intervals_api_key
        self.anthropic_api_key = anthropic_api_key
        self.athlete_id = athlete_id
        self.base_url = "https://intervals.icu/api/v1"
        self.auth = ("API_KEY", intervals_api_key)
        self.claude_api_url = "https://api.anthropic.com/v1/messages"
        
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
    
    def get_power_records(self, activity: Dict) -> Optional[Dict]:
        """Get power curve records and personal bests for an activity
        
        Power records are stored in the 'icu_achievements' array with type 'BEST_POWER'
        """
        # Check for achievements (PRs) in icu_achievements
        if activity.get('icu_achievements'):
            achievements = activity['icu_achievements']
            records = {}
            
            for achievement in achievements:
                if achievement.get('type') == 'BEST_POWER':
                    duration = achievement.get('secs')
                    watts = achievement.get('watts')
                    if duration and watts:
                        records[str(duration)] = {
                            'watts': watts,
                            'is_record': True,
                            'type': 'BEST_POWER'
                        }
            
            if records:
                return records
        
        print("[INFO] No power record data available for this activity")
        return None
    
    def get_upcoming_races(self, days_ahead: int = 90) -> Optional[List[Dict]]:
        """Get upcoming races and events from intervals.icu"""
        today = datetime.now().strftime("%Y-%m-%d")
        future = (datetime.now() + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/events"
        params = {"oldest": today, "newest": future}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            events = response.json()
            
            # Filter for race events with A/B/C priority differentiation
            races = []
            a_races = []  # A priority races (deserve full taper)
            b_races = []  # B priority races (consider but don't taper)
            c_races = []  # C priority races (minimal consideration)
            other_events = []  # Race-like events
            
            for event in events:
                event_type = event.get('category', '').upper()
                event_name = event.get('name', '').lower()
                
                # Categorize races by priority level
                if event_type == 'RACE_A':
                    event['race_priority'] = 'A'
                    a_races.append(event)
                elif event_type == 'RACE_B':
                    event['race_priority'] = 'B'
                    b_races.append(event)
                elif event_type == 'RACE_C':
                    event['race_priority'] = 'C'
                    c_races.append(event)
                elif event_type == 'RACE':  # Generic race - assume A priority
                    event['race_priority'] = 'A'
                    a_races.append(event)
                # Race-like events (no priority, just awareness)
                elif (event_type in ['EVENT', 'NOTE'] and 
                      any(race_word in event_name for race_word in 
                          ['race', 'fondo', 'century', 'gran fondo', 'gravel race', 'criterium', 
                           'time trial', 'triathlon', 'cyclocross', 'mountain bike race'])):
                    event['race_priority'] = 'Event'
                    other_events.append(event)
                # Race preparation workouts
                elif (event_type == 'WORKOUT' and 
                      any(race_phrase in event_name for race_phrase in 
                          ['race simulation', 'race rehearsal', 'race prep', 'a-race', 
                           'race day preparation', 'event simulation'])):
                    event['race_priority'] = 'Prep'
                    other_events.append(event)
            
            # Combine with priority: A races first (get full taper), then B, then C, then events
            races = a_races + b_races + c_races + other_events
            
            return races if races else None
        except requests.RequestException as e:
            print(f"Error fetching upcoming events: {e}")
            return None
    
    def prepare_workout_data_for_claude(self, activity: Dict, prescribed: Optional[Dict] = None, 
                                      athlete: Optional[Dict] = None, fitness_data: Optional[List] = None,
                                      upcoming_races: Optional[List[Dict]] = None,
                                      power_records: Optional[Dict] = None) -> str:
        """Prepare comprehensive workout data for Claude analysis"""
        
        data_summary = """
ATHLETE PROFILE:
- Name: {}
- Weight: {} kg
- Current FTP: {}W
- Resting HR: {} bpm
- Max HR: {} bpm

WORKOUT COMPLETED:
- Name: {}
- Date: {}
- Duration: {}h {}m
- Distance: {:.1f} km
- Weather: {}°C

POWER METRICS:
- Average Power: {}W
- Weighted Power: {}W
- Max Power: {}W
- Variability Index: {}
- Intensity Factor: {:.2f}

HEART RATE DATA:
- Average HR: {} bpm
- Max HR: {} bpm
- HR Recovery: {} bpm in 60s

TRAINING LOAD & FATIGUE:
- Training Load: {} TSS
- Work Above FTP: {:.1f} kJ
- Time Above FTP: {} minutes
- W'bal Depletion: {} J
- W'bal Remaining: {}%

POWER ZONE DISTRIBUTION:""".format(
            athlete.get('name', 'Unknown') if athlete else 'Unknown',
            activity.get('icu_weight', 'Unknown'),
            activity.get('icu_ftp', 275),
            athlete.get('icu_resting_hr', 'Unknown') if athlete else 'Unknown',
            activity.get('athlete_max_hr', 'Unknown'),
            activity['name'],
            activity['start_date_local'][:10],
            activity['moving_time'] // 3600,
            (activity['moving_time'] % 3600) // 60,
            activity['distance'] / 1000,
            activity.get('average_temp', 'Unknown'),
            activity['icu_average_watts'],
            activity['icu_weighted_avg_watts'],
            activity.get('p_max', 'Unknown'),
            activity.get('icu_variability_index', 'Unknown'),
            activity.get('icu_intensity', 0) / 100 if activity.get('icu_intensity') else 0,
            activity['average_heartrate'],
            activity['max_heartrate'],
            activity.get('icu_hrr', {}).get('hrr', 'Unknown') if activity.get('icu_hrr') else 'Unknown',
            activity['icu_training_load'],
            activity.get('icu_joules_above_ftp', 0) / 1000,
            activity.get('TimeAboveFTP', 'Unknown'),
            activity.get('icu_max_wbal_depletion', 'Unknown'),
            activity.get('PercentWmin', 'Unknown')
        )
        
        # Add power zone times
        if activity.get('icu_zone_times'):
            for zone in activity['icu_zone_times']:
                time_mins = zone['secs'] / 60
                percentage = (time_mins / (activity['moving_time'] / 60)) * 100
                data_summary += "\n- {}: {:.1f}min ({:.1f}%)".format(zone['id'], time_mins, percentage)
        
        data_summary += "\n\nINTERVALS COMPLETED:"
        
        # Add interval summary
        if activity.get('interval_summary'):
            for interval in activity['interval_summary']:
                data_summary += "\n- {}".format(interval)
        
        data_summary += """

SUBJECTIVE MEASURES:
- Feel Rating: {}/5 (1=best, 5=worst)
- RPE: {}/10
- Session Comments: {}

PHYSIOLOGICAL METRICS:
- Polarization Index: {}
- Decoupling: {}%
- Efficiency Factor: {}
- Power/HR Ratio: {}""".format(
            activity.get('feel', 'Not recorded'),
            activity.get('icu_rpe', 'Not recorded'),
            activity.get('comments', 'None'),
            activity.get('polarization_index', 'Unknown'),
            activity.get('decoupling', 'Unknown'),
            activity.get('icu_efficiency_factor', 'Unknown'),
            activity.get('icu_power_hr', 'Unknown')
        )
        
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
            data_summary += """

PRESCRIBED WORKOUT:
- Target Load: {} TSS
- Compliance: {}%
- Workout Structure: {}""".format(
                prescribed.get('icu_training_load', 'Unknown'),
                activity.get('compliance', 'Unknown'),
                prescribed.get('description', 'Not available')
            )
        
        # Add recent fitness trend
        if fitness_data:
            latest_fitness = fitness_data[-1] if fitness_data else {}
            ctl = latest_fitness.get('ctl', 0)
            atl = latest_fitness.get('atl', 0)
            data_summary += """

RECENT FITNESS METRICS:
- Current CTL (Fitness): {:.1f}
- Current ATL (Fatigue): {:.1f}
- Current TSB (Form): {:.1f}
- Ramp Rate: {:.2f} TSS/day""".format(
                ctl,
                atl,
                ctl - atl,
                latest_fitness.get('rampRate', 0)
            )
        
        # Add upcoming races context - CRITICAL for race preparation
        if upcoming_races:
            data_summary += "\n\n[RACE] UPCOMING RACES & EVENTS:"
            a_race_found = False
            
            for race in upcoming_races[:5]:  # Show up to 5 upcoming races
                race_date = race.get('start_date_local', '')[:10]
                race_name = race.get('name', 'Unnamed Event')
                race_type = race.get('category', 'Event')
                race_priority = race.get('race_priority', 'Unknown')
                
                # Calculate days until race
                try:
                    race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                    today = datetime.now()
                    days_until = (race_datetime - today).days
                    
                    data_summary += "\n- {} [{}] ({}) - {} - {} DAYS TO GO".format(
                        race_name, race_priority, race_type, race_date, days_until
                    )
                    
                    # Add urgency context ONLY for A priority races
                    if race_priority == 'A':
                        a_race_found = True
                        if days_until <= 7:
                            data_summary += " [APPLY] A-RACE WEEK - FULL TAPER MODE"
                        elif days_until <= 14:
                            data_summary += " [TARGET] A-RACE FINAL PREP - START TAPER"
                        elif days_until <= 21:
                            data_summary += "  A-RACE PEAK TRAINING"
                        elif days_until <= 42:
                            data_summary += " [PROGRESS] A-RACE BUILD PHASE"
                    elif race_priority == 'B':
                        data_summary += " 🥈 B-RACE - MAINTAIN TRAINING, NO TAPER"
                    elif race_priority == 'C':
                        data_summary += " 🥉 C-RACE - TRAINING THROUGH EVENT"
                    elif race_priority == 'Event':
                        data_summary += " [SCHEDULE] EVENT - AWARENESS ONLY"
                        
                except ValueError:
                    data_summary += "\n- {} [{}] ({}) - {}".format(race_name, race_priority, race_type, race_date)
            
            # Add coaching guidance based on race priorities
            if a_race_found:
                data_summary += "\n\n[WARNING] CRITICAL: A-RACE DETECTED - Apply full periodization and tapering strategies!"
                data_summary += "\n[TARGET] COACHING PRIORITY: All training must support A-race performance and recovery timeline."
            else:
                data_summary += "\n\n[NOTE] NOTE: Only B/C races or events detected - maintain training consistency, no tapering needed."
                data_summary += "\n COACHING FOCUS: Use B/C races as training opportunities within overall program."
        
        return data_summary
    
    def get_claude_analysis(self, workout_data: str) -> str:
        """Get comprehensive workout analysis from Claude"""
        
        coaching_prompt = """You are a world-class cycling coach with expertise in power-based training, exercise physiology, and performance optimization. You have a reputation for being HONEST, DIRECT, and SPECIFIC in your assessments - you don't sugarcoat or give generic praise.

Your coaching style:
- Call out what you see - if it's an endurance ride, say so. If it's high-intensity with PR efforts, RECOGNIZE IT.
- Be specific about intervals, efforts, and training stimulus
- Identify personal bests and breakthrough performances when they occur
- Point out discrepancies (e.g., workout labeled "endurance" but contains hard 5-min efforts)
- Don't be overly agreeable - give honest assessment of execution, pacing, and training load
- Focus on WHAT ACTUALLY HAPPENED, not what the workout title suggests

**CRITICAL: Look for personal best power outputs at key durations (60s, 90s, 120s, 5min, etc.). These are SIGNIFICANT achievements that dramatically change the workout's nature and training stimulus!**

Analyze this workout data and provide a comprehensive coaching assessment:

{}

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

🏁 RACE/EVENT READINESS & PERIODIZATION
=======================================
[CRITICAL: Race priority system in effect - see race data above for A/B/C classifications]

**A-RACE PRIORITY (Full Periodization)**:
- ONLY A-RACES get full taper and peak strategies
- A-race <7 days: FULL TAPER - reduce volume 50-70%, maintain intensity openers
- A-race 7-14 days: START TAPER - reduce volume 30-40%, final race prep
- A-race 14-21 days: PEAK PHASE - race-specific intervals, avoid overreaching
- A-race 21-42 days: BUILD PHASE - develop race-specific fitness systems
- A-race >42 days: BASE/BUILD - general preparation phase

**B-RACE HANDLING (Training Through)**:
- B-races are TRAINING OPPORTUNITIES - maintain normal training
- Use B-races to practice race tactics, fueling, pacing
- NO TAPER for B-races - continue scheduled training
- Slight reduction in training 1-2 days before B-race only
- Resume normal training immediately after B-race

**C-RACE HANDLING (Full Training Through)**:
- C-races are TRAINING SESSIONS in race format
- NO changes to training schedule for C-races
- Use as high-intensity training sessions
- No recovery time needed beyond normal training recovery

Use the latest training science, including:
- Polarized training principles
- Critical power/W' balance modeling
- Heart rate variability and autonomic stress
- Neuromuscular power development  
- Fatigue monitoring techniques
- SMART periodization (only peak for A-races)

Be specific, actionable, and honest in your assessment. Include both strengths and areas for improvement. 

[WARNING] CRITICAL: If upcoming races are present, ALL recommendations must align with race preparation timeline!""".format(workout_data)

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.anthropic_api_key,
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": "claude-3-7-sonnet-20250219",
            "max_tokens": 2000,
            "temperature": 0.3,
            "messages": [{
                "role": "user",
                "content": coaching_prompt
            }]
        }
        
        try:
            response = requests.post(self.claude_api_url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result["content"][0]["text"]
        except requests.RequestException as e:
            return "[ERROR] Error getting Claude analysis: {}".format(e)
        except (KeyError, IndexError) as e:
            return "[ERROR] Error parsing Claude response: {}".format(e)
    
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
        
        print("✅ Found workout: {}".format(activity['name']))
        print("🔄 Fetching additional context...")
        
        # Get additional context
        athlete = self.get_athlete_profile()
        fitness_data = self.get_recent_fitness_data()
        
        # Get power records to identify PRs - CRITICAL!
        print("⚡ Checking for personal records...")
        power_records = self.get_power_records(activity) if activity else None
        
        # Get upcoming races - CRITICAL for race preparation!
        print("[RACE] Checking for upcoming races...")
        upcoming_races = self.get_upcoming_races(days_ahead=90)
        
        if upcoming_races:
            print("\n[TARGET] RACE-FOCUSED ANALYSIS ENABLED!")
            for race in upcoming_races[:2]:
                race_date = race.get('start_date_local', '')[:10]
                race_name = race.get('name', 'Unnamed Event')
                try:
                    race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                    days_until = (race_datetime - datetime.now()).days
                    print(f"   [RACE] {race_name} - {days_until} days away")
                except:
                    print(f"   [RACE] {race_name} - {race_date}")
        else:
            print("   No upcoming races detected - general training focus")
        
        # Get prescribed workout if available
        prescribed = None
        if activity.get('paired_event_id'):
            prescribed = self.get_prescribed_workout(activity['paired_event_id'])
        
        print("\n🤖 Sending data to Claude AI for expert analysis...")
        
        # Prepare data for Claude - now includes race context AND power records!
        workout_data = self.prepare_workout_data_for_claude(activity, prescribed, athlete, fitness_data, upcoming_races, power_records)
        
        # Get Claude's analysis
        analysis = self.get_claude_analysis(workout_data)
        
        # Display results
        print("\n" + "="*60)
        print("[SMART] CLAUDE AI COACHING ANALYSIS")
        print("="*60)
        print(analysis)
        print("="*60)
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = "claude_analysis_{}.txt".format(timestamp)
        with open(filename, 'w') as f:
            f.write("CLAUDE AI CYCLING COACH ANALYSIS\n")
            f.write("="*40 + "\n\n")
            f.write("Workout: {}\n".format(activity['name']))
            f.write("Date: {}\n".format(activity['start_date_local'][:10]))
            f.write("Analysis Date: {}\n\n".format(datetime.now().strftime('%Y-%m-%d %H:%M')))
            f.write(analysis)
        
        print("\n[REPORT] Full analysis saved to: {}".format(filename))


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
        print("[ERROR] Intervals.icu API key required.")
        print("Set INTERVALS_API_KEY env var or use --intervals-key")
        print("Get your key from: https://intervals.icu/settings")
        sys.exit(1)
    
    if not claude_key:
        print("[ERROR] Claude/Anthropic API key required.")
        print("Set ANTHROPIC_API_KEY env var or use --claude-key")
        print("Get your key from: https://console.anthropic.com/")
        sys.exit(1)
    
    # Run analysis
    coach = ClaudeWorkoutCoach(intervals_key, claude_key)
    coach.run_analysis(args.activity_id, args.date)


if __name__ == "__main__":
    main()
