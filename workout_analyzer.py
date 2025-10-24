#!/usr/bin/env python3
"""
Intervals.icu Workout Analyzer
Compares prescribed workouts vs actual execution and provides coaching feedback.

Usage:
    python workout_analyzer.py [--date YYYY-MM-DD] [--activity-id ID]
    
Requirements:
    pip install requests tabulate
"""

import requests
import json
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import argparse

# Import power curve integration
try:
    from power_curve_integration import PowerCurveIntegrator
    POWER_CURVE_AVAILABLE = True
except ImportError:
    POWER_CURVE_AVAILABLE = False

class IntervalsICUAnalyzer:
    def __init__(self, api_key: str, athlete_id: str = "0"):
        self.api_key = api_key
        self.athlete_id = athlete_id
        self.base_url = "https://intervals.icu/api/v1"
        self.auth = ("API_KEY", api_key)
        
        # Initialize power curve integrator if available
        self.power_integrator = None
        if POWER_CURVE_AVAILABLE:
            try:
                self.power_integrator = PowerCurveIntegrator()
            except Exception as e:
                print(f"⚠️  Could not initialize power curve integration: {e}")
        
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
    
    def parse_intervals(self, interval_summary: List[str]) -> Dict[str, List]:
        """Parse interval summary into structured data"""
        intervals = {
            'warmup': [],
            'main': [],
            'neuromuscular': [],
            'cooldown': []
        }
        
        for interval in interval_summary:
            # Extract duration and power
            parts = interval.split()
            if len(parts) >= 2:
                duration_str = parts[1]
                power_str = parts[2] if len(parts) > 2 else "0w"
                
                # Parse power value
                power = int(power_str.replace('w', '')) if power_str.endswith('w') else 0
                
                # Categorize intervals
                if power > 400:
                    intervals['neuromuscular'].append({'duration': duration_str, 'power': power})
                elif 'h' in duration_str or ('m' in duration_str and int(duration_str.split('m')[0]) > 30):
                    intervals['main'].append({'duration': duration_str, 'power': power})
                elif power < 100:
                    intervals['cooldown'].append({'duration': duration_str, 'power': power})
                else:
                    intervals['warmup'].append({'duration': duration_str, 'power': power})
        
        return intervals
    
    def analyze_power_zones(self, activity: Dict) -> Dict:
        """Analyze time in power zones"""
        zone_times = activity.get('icu_zone_times', [])
        ftp = activity.get('icu_ftp', 275)
        
        analysis = {
            'ftp': ftp,
            'zones': {},
            'polarization_index': activity.get('polarization_index', 0)
        }
        
        for zone in zone_times:
            zone_id = zone['id']
            time_mins = round(zone['secs'] / 60, 1)
            analysis['zones'][zone_id] = time_mins
            
        return analysis
    
    def generate_coaching_feedback(self, activity: Dict, prescribed: Optional[Dict] = None) -> str:
        """Generate detailed coaching feedback with power curve integration"""
        feedback = []
        
        # Header
        feedback.append("🎯 WORKOUT ANALYSIS REPORT")
        feedback.append("=" * 50)
        feedback.append(f"Workout: {activity['name']}")
        feedback.append(f"Date: {activity['start_date_local'][:10]}")
        feedback.append(f"Duration: {activity['moving_time'] // 3600}h {(activity['moving_time'] % 3600) // 60}m")
        if self.power_integrator:
            feedback.append(f"Analysis: Based on 84-day power curve ✅")
        feedback.append("")
        
        # Key metrics
        feedback.append("📊 KEY METRICS:")
        feedback.append(f"• Average Power: {activity['icu_average_watts']}W")
        feedback.append(f"• Weighted Power: {activity['icu_weighted_avg_watts']}W")
        feedback.append(f"• Training Load: {activity['icu_training_load']} TSS")
        feedback.append(f"• Average HR: {activity['average_heartrate']} bpm")
        feedback.append(f"• Feel: {activity.get('feel', 'N/A')}/5 (1=best, 5=worst)")
        feedback.append(f"• RPE: {activity.get('icu_rpe', 'N/A')}/10")
        
        # Power curve assessment
        if self.power_integrator and activity['icu_average_watts']:
            assessment = self.power_integrator.get_workout_assessment({
                'average_power': activity['icu_average_watts'],
                'duration_seconds': activity['moving_time']
            })
            
            if assessment.get('power_comparison'):
                feedback.append(f"• Power Curve Performance: {assessment['power_comparison']}% of {assessment['curve_reference']} capability")
                feedback.append(f"• Assessment: {assessment['assessment']}")
        
        feedback.append("")
        
        # Power analysis
        power_zones = self.analyze_power_zones(activity)
        feedback.append("⚡ POWER ZONE DISTRIBUTION:")
        for zone, time in power_zones['zones'].items():
            if time > 0:
                percentage = (time / (activity['moving_time'] / 60)) * 100
                feedback.append(f"• {zone}: {time}min ({percentage:.1f}%)")
        feedback.append("")
        
        # Interval analysis
        intervals = self.parse_intervals(activity.get('interval_summary', []))
        
        if intervals['neuromuscular']:
            feedback.append("🔥 NEUROMUSCULAR POWER:")
            max_power = max([i['power'] for i in intervals['neuromuscular']])
            avg_power = sum([i['power'] for i in intervals['neuromuscular']]) / len(intervals['neuromuscular'])
            feedback.append(f"• Peak Interval: {max_power}W")
            feedback.append(f"• Average Sprint Power: {avg_power:.0f}W")
            feedback.append(f"• Power-to-Weight: {max_power / (activity['icu_weight'] or 77.6):.1f} W/kg")
            if max_power > 450:
                feedback.append("✅ EXCELLENT: Race-winning sprint power!")
            elif max_power > 350:
                feedback.append("✅ GOOD: Strong neuromuscular capacity")
            else:
                feedback.append("⚠️  FOCUS AREA: Develop sprint power")
            feedback.append("")
        
        # Compliance analysis
        if prescribed:
            compliance = activity.get('compliance', 100)
            feedback.append("📋 WORKOUT COMPLIANCE:")
            feedback.append(f"• Completion: {compliance:.0f}%")
            if compliance > 120:
                feedback.append("⚠️  You exceeded prescribed load significantly")
            elif compliance > 105:
                feedback.append("✅ Slightly above target - good execution")
            elif compliance >= 95:
                feedback.append("✅ PERFECT: Right on target")
            elif compliance >= 85:
                feedback.append("⚠️  Slightly under target")
            else:
                feedback.append("❌ INCOMPLETE: Significantly under prescribed load")
            feedback.append("")
        
        # Fatigue analysis
        w_bal_remaining = activity.get('PercentWmin', 50)
        feedback.append("🔋 FATIGUE ANALYSIS:")
        feedback.append(f"• W'bal Remaining: {w_bal_remaining:.1f}%")
        if w_bal_remaining > 60:
            feedback.append("✅ You had more in the tank - consider harder efforts")
        elif w_bal_remaining > 40:
            feedback.append("✅ Good fatigue management")
        elif w_bal_remaining > 20:
            feedback.append("⚠️  High fatigue - monitor recovery")
        else:
            feedback.append("❌ Severe fatigue - ensure adequate recovery")
        feedback.append("")
        
        # Recommendations
        feedback.append("🎯 COACHING RECOMMENDATIONS:")
        feel_score = activity.get('feel')
        if feel_score and feel_score <= 2:
            feedback.append("• You felt good - ready for progression")
            feedback.append("• Consider increasing interval duration or intensity")
        elif feel_score and feel_score >= 4:
            feedback.append("• Tough day - focus on recovery")
            feedback.append("• Next session should be easier/shorter")
        
        if activity.get('polarization_index', 0) < 0.5:
            feedback.append("• Good polarized training distribution")
        else:
            feedback.append("• Consider more easy aerobic volume")
        
        # Time above FTP analysis
        time_above_ftp = activity.get('TimeAboveFTP', 0)
        if time_above_ftp > 20:
            feedback.append(f"• Excellent threshold stimulus: {time_above_ftp:.1f}min above FTP")
        elif time_above_ftp > 10:
            feedback.append(f"• Good threshold work: {time_above_ftp:.1f}min above FTP")
        
        # Power curve-based training recommendations
        if self.power_integrator:
            pc_recommendations = self.power_integrator.get_training_recommendations()
            if pc_recommendations:
                feedback.append("• Based on 84-day power curve:")
                for rec in pc_recommendations[:2]:  # Limit to top 2 recommendations
                    feedback.append(f"  → {rec}")
        
        return "\n".join(feedback)
    
    def run_analysis(self, activity_id: Optional[str] = None, date: Optional[str] = None) -> None:
        """Run complete workout analysis"""
        print("🔄 Fetching workout data...")
        
        # Get activity
        if activity_id:
            activity = self.get_activity_by_id(activity_id)
        else:
            activity = self.get_latest_activity()
        
        if not activity:
            print("❌ No activity found")
            return
        
        # Get prescribed workout if available
        prescribed = None
        if activity.get('paired_event_id'):
            prescribed = self.get_prescribed_workout(activity['paired_event_id'])
        
        # Generate and display analysis
        feedback = self.generate_coaching_feedback(activity, prescribed)
        print(feedback)
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"workout_analysis_{timestamp}.txt"
        with open(filename, 'w') as f:
            f.write(feedback)
        print(f"\n📄 Analysis saved to: {filename}")


def main():
    parser = argparse.ArgumentParser(description='Analyze intervals.icu workouts')
    parser.add_argument('--activity-id', help='Specific activity ID to analyze')
    parser.add_argument('--date', help='Date to find activity (YYYY-MM-DD)')
    parser.add_argument('--api-key', help='Intervals.icu API key (or set INTERVALS_API_KEY env var)')
    
    args = parser.parse_args()
    
    # Get API key
    import os
    api_key = args.api_key or os.getenv('INTERVALS_API_KEY')
    if not api_key:
        print("❌ API key required. Set INTERVALS_API_KEY env var or use --api-key")
        print("Get your API key from: https://intervals.icu/settings")
        sys.exit(1)
    
    # Run analysis
    analyzer = IntervalsICUAnalyzer(api_key)
    analyzer.run_analysis(args.activity_id, args.date)


if __name__ == "__main__":
    main()
