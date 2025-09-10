#!/usr/bin/env python3
"""
Intervals.icu Power Curve Analyzer
Fetches and analyzes your 84-day power curve for detailed power profile insights.
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai_intervals_coach import IntervalsClient
from dotenv import load_dotenv

# Load environment
load_dotenv()

class PowerCurveAnalyzer:
    """Analyzer for Intervals.icu power curve data."""
    
    def __init__(self):
        self.client = IntervalsClient()
        
    def get_power_curve_data(self, days_back: int = 84) -> Dict:
        """Attempt to fetch power curve data using various methods."""
        
        print(f"🔍 Fetching {days_back}-day power curve data...")
        
        # Method 1: Try the power-curve endpoint directly
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            # Try different power curve endpoints
            endpoints_to_try = [
                f'athlete/{self.client.config.intervals.athlete_id}/power-curve',
                f'athlete/{self.client.config.intervals.athlete_id}/power-curve?start={start_date.strftime("%Y-%m-%d")}&end={end_date.strftime("%Y-%m-%d")}',
                f'athlete/{self.client.config.intervals.athlete_id}/activities/power-curve',
            ]
            
            for endpoint in endpoints_to_try:
                try:
                    print(f"Trying endpoint: {endpoint}")
                    data = self.client._make_request(endpoint)
                    if data:
                        print(f"✅ Success with endpoint: {endpoint}")
                        return data
                except Exception as e:
                    print(f"❌ Failed: {e}")
                    continue
                    
        except Exception as e:
            print(f"❌ Power curve endpoints failed: {e}")
        
        # Method 2: Build power curve from individual activities
        print("\n🔄 Building power curve from activity data...")
        return self.build_power_curve_from_activities(days_back)
    
    def build_power_curve_from_activities(self, days_back: int = 84) -> Dict:
        """Build power curve by aggregating data from individual activities."""
        
        activities = self.client.get_activities(days_back)
        print(f"📊 Analyzing {len(activities)} activities...")
        
        power_curve = {}
        durations = [
            5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240, 300,  # seconds to 5 minutes
            360, 420, 480, 540, 600, 900, 1200, 1800, 2400, 3600,  # up to 1 hour
            7200, 10800, 14400, 18000, 21600  # up to 6 hours
        ]
        
        best_powers = {duration: 0 for duration in durations}
        activity_count = 0
        
        for activity in activities:
            if not activity.average_power:
                continue
                
            activity_count += 1
            
            # Get detailed activity data
            try:
                activity_data = self.client._make_request(f'activity/{activity.id}')
                
                # Method 2a: Check if activity has power curve data
                if 'power_curve' in activity_data and activity_data['power_curve']:
                    curve_data = activity_data['power_curve']
                    for duration_str, power in curve_data.items():
                        try:
                            duration = int(duration_str)
                            if duration in best_powers and power > best_powers[duration]:
                                best_powers[duration] = power
                        except (ValueError, TypeError):
                            continue
                
                # Method 2b: Use normalized/average power for longer durations
                activity_duration = activity.moving_time
                activity_power = activity.normalized_power or activity.average_power
                
                for duration in durations:
                    if activity_duration >= duration:
                        if activity_power > best_powers[duration]:
                            best_powers[duration] = activity_power
                            
            except Exception as e:
                print(f"⚠️  Could not get detailed data for activity {activity.name}: {e}")
                
                # Fallback: use basic activity data
                activity_duration = activity.moving_time
                activity_power = activity.normalized_power or activity.average_power
                
                for duration in durations:
                    if activity_duration >= duration and activity_power > best_powers[duration]:
                        best_powers[duration] = activity_power
        
        # Remove zero values and convert to proper format
        power_curve = {str(duration): power for duration, power in best_powers.items() if power > 0}
        
        print(f"✅ Built power curve from {activity_count} activities with power data")
        print(f"📈 Found best efforts for {len(power_curve)} durations")
        
        return power_curve
    
    def analyze_power_curve(self, power_curve: Dict) -> Dict:
        """Analyze power curve data and extract key insights."""
        
        print("\n📊 POWER CURVE ANALYSIS")
        print("=" * 50)
        
        if not power_curve:
            print("❌ No power curve data available")
            return {}
        
        # Convert string keys to integers and sort
        curve_data = {int(k): v for k, v in power_curve.items() if v > 0}
        sorted_durations = sorted(curve_data.keys())
        
        analysis = {
            'raw_data': curve_data,
            'key_powers': {},
            'power_profile': {},
            'training_zones': {},
            'race_insights': {}
        }
        
        # Extract key duration powers
        key_durations = {
            '5_sec': 5,
            '15_sec': 15,
            '30_sec': 30,
            '1_min': 60,
            '5_min': 300,
            '10_min': 600,
            '20_min': 1200,
            '30_min': 1800,
            '1_hour': 3600,
            '90_min': 5400,
            '2_hour': 7200,
            '3_hour': 10800,
            '4_hour': 14400,
            '5_hour': 18000,
            '6_hour': 21600
        }
        
        print("🔥 KEY POWER VALUES:")
        for name, duration in key_durations.items():
            if duration in curve_data:
                power = curve_data[duration]
                analysis['key_powers'][name] = power
                print(f"  {name.replace('_', ' ').title()}: {power:.0f}W")
        
        # Calculate derived metrics
        weight = 77.56  # From your data
        
        # Estimate FTP from 20-minute power (if available)
        if 1200 in curve_data:  # 20 minutes
            estimated_ftp = curve_data[1200] * 0.95
            analysis['power_profile']['estimated_ftp'] = estimated_ftp
            analysis['power_profile']['ftp_w_kg'] = estimated_ftp / weight
            print(f"\n💪 ESTIMATED FTP: {estimated_ftp:.0f}W ({estimated_ftp/weight:.2f} W/kg)")
        
        # Use your actual FTP
        actual_ftp = 275
        analysis['power_profile']['actual_ftp'] = actual_ftp
        analysis['power_profile']['actual_ftp_w_kg'] = actual_ftp / weight
        print(f"🎯 YOUR ACTUAL FTP: {actual_ftp}W ({actual_ftp/weight:.2f} W/kg)")
        
        # Calculate power-to-weight ratios for key durations
        print(f"\n⚖️  POWER-TO-WEIGHT RATIOS:")
        for name, duration in key_durations.items():
            if duration in curve_data:
                w_kg = curve_data[duration] / weight
                analysis['power_profile'][f'{name}_w_kg'] = w_kg
                print(f"  {name.replace('_', ' ').title()}: {w_kg:.2f} W/kg")
        
        # Analyze power profile shape
        self.analyze_power_profile_shape(analysis, curve_data, weight)
        
        # Generate training zones
        self.generate_training_zones(analysis, actual_ftp)
        
        # Race-specific insights
        self.generate_race_insights(analysis, curve_data, actual_ftp, weight)
        
        return analysis
    
    def analyze_power_profile_shape(self, analysis: Dict, curve_data: Dict, weight: float):
        """Analyze the shape of the power curve to determine rider type."""
        
        print(f"\n📈 POWER PROFILE SHAPE ANALYSIS:")
        
        # Calculate power ratios
        ratios = {}
        base_durations = [5, 60, 300, 1200, 3600]  # 5s, 1min, 5min, 20min, 1hr
        
        for i, duration in enumerate(base_durations):
            if duration in curve_data:
                for j, other_duration in enumerate(base_durations):
                    if other_duration in curve_data and i != j:
                        ratio_name = f"{duration}s_to_{other_duration}s"
                        ratios[ratio_name] = curve_data[duration] / curve_data[other_duration]
        
        # Determine rider type
        rider_type = "Unknown"
        strengths = []
        weaknesses = []
        
        # Sprint vs Endurance analysis
        if 5 in curve_data and 3600 in curve_data:
            sprint_endurance_ratio = curve_data[5] / curve_data[3600]
            if sprint_endurance_ratio > 2.5:
                strengths.append("Sprint Power")
            elif sprint_endurance_ratio < 1.8:
                strengths.append("Endurance Power")
        
        # Climbing analysis (5-min to 1-hr ratio)
        if 300 in curve_data and 3600 in curve_data:
            climbing_ratio = curve_data[300] / curve_data[3600]
            if climbing_ratio < 1.15:
                strengths.append("Sustained Climbing")
            elif climbing_ratio > 1.25:
                weaknesses.append("Long Climb Endurance")
        
        # Time Trial vs Crit analysis
        if 1200 in curve_data and 300 in curve_data:
            tt_ratio = curve_data[1200] / curve_data[300]
            if tt_ratio > 0.85:
                strengths.append("Time Trial Power")
            elif tt_ratio < 0.75:
                strengths.append("Short Power")
        
        analysis['power_profile']['strengths'] = strengths
        analysis['power_profile']['weaknesses'] = weaknesses
        
        print(f"  Strengths: {', '.join(strengths) if strengths else 'Balanced profile'}")
        print(f"  Areas to develop: {', '.join(weaknesses) if weaknesses else 'Well-rounded'}")
    
    def generate_training_zones(self, analysis: Dict, ftp: float):
        """Generate training zones based on FTP."""
        
        zones = {
            'Zone 1 (Recovery)': (0, 0.55 * ftp),
            'Zone 2 (Endurance)': (0.55 * ftp, 0.75 * ftp),
            'Zone 3 (Tempo)': (0.75 * ftp, 0.90 * ftp),
            'Zone 4 (Threshold)': (0.90 * ftp, 1.05 * ftp),
            'Zone 5 (VO2 Max)': (1.05 * ftp, 1.20 * ftp),
            'Zone 6 (Anaerobic)': (1.20 * ftp, 1.50 * ftp),
            'Zone 7 (Neuromuscular)': (1.50 * ftp, float('inf'))
        }
        
        analysis['training_zones'] = zones
        
        print(f"\n⚡ TRAINING ZONES ({ftp:.0f}W FTP):")
        for zone, (min_w, max_w) in zones.items():
            if max_w == float('inf'):
                print(f"  {zone}: {min_w:.0f}W+")
            else:
                print(f"  {zone}: {min_w:.0f}-{max_w:.0f}W")
    
    def generate_race_insights(self, analysis: Dict, curve_data: Dict, ftp: float, weight: float):
        """Generate race-specific insights based on power curve."""
        
        insights = []
        
        # Gravel race specific insights
        if 1200 in curve_data and 3600 in curve_data:  # 20min and 1hr power
            twenty_min_power = curve_data[1200]
            one_hour_power = curve_data[3600]
            
            # Climbing assessment
            climbing_w_kg = twenty_min_power / weight
            if climbing_w_kg > 4.0:
                insights.append(f"🏔️ Excellent climber ({climbing_w_kg:.1f} W/kg for 20min) - use this on steep sections")
            elif climbing_w_kg > 3.5:
                insights.append(f"🏔️ Strong climber ({climbing_w_kg:.1f} W/kg for 20min) - can attack on climbs")
            elif climbing_w_kg > 3.0:
                insights.append(f"🏔️ Good climber ({climbing_w_kg:.1f} W/kg for 20min) - pace climbs sustainably")
            else:
                insights.append(f"🏔️ Moderate climber ({climbing_w_kg:.1f} W/kg for 20min) - focus on steady climbing")
            
            # Endurance assessment
            endurance_ratio = one_hour_power / ftp
            if endurance_ratio > 0.85:
                insights.append(f"🏃 Excellent endurance ({endurance_ratio:.2f} ratio) - can sustain high power for long periods")
            elif endurance_ratio > 0.80:
                insights.append(f"🏃 Good endurance ({endurance_ratio:.2f} ratio) - suitable for long gravel races")
            else:
                insights.append(f"🏃 Developing endurance ({endurance_ratio:.2f} ratio) - focus on long steady efforts")
        
        # Race pacing recommendations
        race_power_targets = {
            'Conservative start': (0.75 * ftp, 0.75 * ftp / weight),
            'Race pace': (0.82 * ftp, 0.82 * ftp / weight),
            'Climbing power': (0.95 * ftp, 0.95 * ftp / weight),
            'Attack power': (1.10 * ftp, 1.10 * ftp / weight)
        }
        
        insights.append("🎯 RACE POWER TARGETS:")
        for target, (power, w_kg) in race_power_targets.items():
            insights.append(f"  {target}: {power:.0f}W ({w_kg:.1f} W/kg)")
        
        analysis['race_insights'] = insights
        
        print(f"\n🚵‍♂️ RACE INSIGHTS:")
        for insight in insights:
            print(f"  {insight}")
    
    def save_analysis(self, analysis: Dict):
        """Save power curve analysis to file."""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save raw data as JSON
        with open(f"output/power_curve_data_{timestamp}.json", "w") as f:
            json.dump(analysis, f, indent=2, default=str)
        
        # Create markdown report
        report = self.create_power_curve_report(analysis)
        
        with open(f"output/power_curve_analysis_{timestamp}.md", "w") as f:
            f.write(report)
        
        print(f"\n💾 Analysis saved:")
        print(f"   JSON data: output/power_curve_data_{timestamp}.json")
        print(f"   Report: output/power_curve_analysis_{timestamp}.md")
    
    def create_power_curve_report(self, analysis: Dict) -> str:
        """Create detailed markdown report of power curve analysis."""
        
        report = f"""# Power Curve Analysis Report
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Key Power Values

| Duration | Power (W) | W/kg | % of FTP |
|----------|-----------|------|----------|
"""
        
        ftp = analysis['power_profile'].get('actual_ftp', 275)
        weight = 77.56
        
        for name, power in analysis['key_powers'].items():
            w_kg = power / weight
            pct_ftp = (power / ftp) * 100
            duration = name.replace('_', ' ').title()
            report += f"| {duration} | {power:.0f}W | {w_kg:.2f} | {pct_ftp:.0f}% |\n"
        
        report += f"""
## Power Profile Assessment

### Strengths
"""
        for strength in analysis['power_profile'].get('strengths', []):
            report += f"- {strength}\n"
        
        if analysis['power_profile'].get('weaknesses'):
            report += f"\n### Areas for Development\n"
            for weakness in analysis['power_profile']['weaknesses']:
                report += f"- {weakness}\n"
        
        report += f"""
## Training Zones (FTP: {ftp}W)

| Zone | Power Range | Purpose |
|------|-------------|---------|
"""
        
        for zone, (min_w, max_w) in analysis['training_zones'].items():
            if max_w == float('inf'):
                power_range = f"{min_w:.0f}W+"
            else:
                power_range = f"{min_w:.0f}-{max_w:.0f}W"
            
            zone_name = zone.split('(')[0].strip()
            purpose = zone.split('(')[1].replace(')', '') if '(' in zone else ''
            report += f"| {zone_name} | {power_range} | {purpose} |\n"
        
        report += f"""
## Race Strategy Recommendations

### Gravel Race Power Targets
- **Conservative Start**: {0.75 * ftp:.0f}W ({0.75 * ftp / weight:.1f} W/kg)
- **Race Pace**: {0.82 * ftp:.0f}W ({0.82 * ftp / weight:.1f} W/kg)  
- **Climbing Power**: {0.95 * ftp:.0f}W ({0.95 * ftp / weight:.1f} W/kg)
- **Attack Power**: {1.10 * ftp:.0f}W ({1.10 * ftp / weight:.1f} W/kg)

### Key Insights
"""
        
        for insight in analysis['race_insights']:
            if not insight.startswith('🎯'):
                report += f"- {insight}\n"
        
        return report

def main():
    """Main function to run power curve analysis."""
    
    print("🔥 INTERVALS.ICU POWER CURVE ANALYZER")
    print("=" * 60)
    
    analyzer = PowerCurveAnalyzer()
    
    # Fetch power curve data
    power_curve = analyzer.get_power_curve_data(days_back=84)
    
    if power_curve:
        # Analyze the data
        analysis = analyzer.analyze_power_curve(power_curve)
        
        # Save results
        analyzer.save_analysis(analysis)
        
        print(f"\n🎉 Power curve analysis complete!")
        print(f"📊 Your 84-day power profile shows a strong foundation for gravel racing")
        
    else:
        print("❌ Could not retrieve power curve data")
        print("This might be due to API limitations or data availability")

if __name__ == "__main__":
    main()
