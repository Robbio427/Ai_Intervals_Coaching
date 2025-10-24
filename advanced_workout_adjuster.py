#!/usr/bin/env python3
"""
Advanced Workout Adjuster
Looks at planned workout for the following day and adjusts intensity/duration of intervals
based on previous day's workout feedback (Intensity, Load, RPE, Feel).
"""

import sys
import os
from datetime import datetime, timedelta
import json
import re
from typing import Dict, List, Optional

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from ai_intervals_coach import IntervalsClient
from dotenv import load_dotenv

# Load environment
load_dotenv()

class WorkoutType(object):
    """Types of workouts."""
    EASY_ENDURANCE = "Easy Endurance"
    TEMPO = "Tempo" 
    THRESHOLD = "Threshold"
    VO2_MAX = "VO2 Max"
    CLIMBING = "Climbing"
    RECOVERY = "Recovery"
    RACE_PACE = "Race Pace"

class AdjustmentDirection(object):
    """Direction of workout adjustment."""
    MUCH_EASIER = "Much Easier"
    EASIER = "Easier"
    MAINTAIN = "Maintain"
    HARDER = "Harder"
    MUCH_HARDER = "Much Harder"

class WorkoutMetrics(object):
    """Previous workout metrics for adjustment."""
    def __init__(self, intensity=None, load=None, rpe=None, feel=None, duration=None, power=None, workout_type=None):
        self.intensity = intensity  # Training Stress Score or similar
        self.load = load           # Training Load 
        self.rpe = rpe             # RPE 1-10 scale
        self.feel = feel           # Feel 1-5 scale (1=best, 5=worst)
        self.duration = duration   # Minutes
        self.power = power         # Average power
        self.type = workout_type   # WorkoutType

class IntervalAdjustment(object):
    """Specific interval adjustment."""
    def __init__(self, original_power, adjusted_power, original_duration, adjusted_duration, reason):
        self.original_power = original_power
        self.adjusted_power = adjusted_power
        self.original_duration = original_duration
        self.adjusted_duration = adjusted_duration
        self.reason = reason

class PlannedWorkout(object):
    """Represents a planned workout with intervals."""
    def __init__(self, name, description, intervals, total_duration, estimated_tss):
        self.name = name
        self.description = description
        self.intervals = intervals  # List of intervals
        self.total_duration = total_duration
        self.estimated_tss = estimated_tss

class Interval(object):
    """Represents a single interval."""
    def __init__(self, power, duration, description=""):
        self.power = power          # Target power in watts
        self.duration = duration    # Duration in minutes
        self.description = description

class AdvancedWorkoutAdjuster(object):
    """Advanced workout adjustment system that modifies planned workouts."""
    
    def __init__(self):
        self.client = IntervalsClient()
        self.ftp = 275  # Your actual FTP
        # Race awareness attributes
        self.intervals_api_key = os.getenv('INTERVALS_API_KEY')
        self.base_url = "https://intervals.icu/api/v1"
        self.auth = ("API_KEY", self.intervals_api_key) if self.intervals_api_key else None
        self.athlete_id = "0"
    
    def get_upcoming_races(self, days_ahead: int = 90) -> Optional[List[Dict]]:
        """Get upcoming races and events from intervals.icu"""
        if not self.auth:
            return None
            
        from datetime import datetime, timedelta
        import requests
        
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
        except Exception as e:
            print(f"Error fetching upcoming events: {e}")
            return None
        
    def get_latest_workout_metrics(self):
        """Fetch latest workout metrics from Intervals.icu."""
        
        print(" Fetching latest workout data...")
        
        activities = self.client.get_activities(days_back=2)
        
        if not activities:
            print("[ERROR] No recent activities found")
            return None
            
        latest_activity = activities[0]
        print("[ANALYSIS] Analyzing: {}".format(latest_activity.name))
        
        # Get detailed activity data
        try:
            activity_data = self.client._make_request('activity/{}'.format(latest_activity.id))
            
            metrics = WorkoutMetrics(
                intensity=activity_data.get('icu_training_load'),
                load=activity_data.get('power_load') or activity_data.get('hr_load'),
                rpe=activity_data.get('icu_rpe') or activity_data.get('session_rpe'),
                feel=activity_data.get('feel'),
                duration=latest_activity.moving_time // 60 if latest_activity.moving_time else None,
                power=latest_activity.average_power,
                workout_type=self._classify_workout_type(activity_data, latest_activity)
            )
            
            print("[SUCCESS] Extracted metrics:")
            print("   Intensity (TSS): {}".format(metrics.intensity))
            print("   Load: {}".format(metrics.load))
            print("   RPE: {}".format(metrics.rpe))
            print("   Feel: {}".format(metrics.feel))
            print("   Duration: {} min".format(metrics.duration))
            print("   Power: {}W".format(metrics.power))
            print("   Type: {}".format(metrics.type if metrics.type else 'Unknown'))
            
            return metrics
            
        except Exception as e:
            print("[ERROR] Error fetching detailed metrics: {}".format(e))
            return None
    
    def get_planned_workout(self):
        """Fetch or simulate planned workout for next day."""
        
        print("\n[SCHEDULE] Looking for planned workout for next day...")
        
        # Try to get planned workout from Intervals.icu
        try:
            tomorrow = datetime.now() + timedelta(days=1)
            date_str = tomorrow.strftime("%Y-%m-%d")
            
            # Check for planned workouts using correct endpoint
            params = {
                'oldest': date_str,
                'newest': date_str
            }
            planned_workouts = self.client._make_request('athlete/0/events', params)
            
            if planned_workouts and len(planned_workouts) > 0:
                for workout in planned_workouts:
                    if workout.get('start_date_local', '').startswith(date_str) and workout.get('category') == 'WORKOUT':
                        print(f"[SUCCESS] Found planned workout: {workout.get('name', 'Unnamed')}")
                        return self._parse_intervals_workout(workout)
                
        except Exception as e:
            print("[WARNING]  Could not fetch planned workout from Intervals.icu: {}".format(e))
        
        # If no planned workout found, ask user for workout details
        print("\n No planned workout found in Intervals.icu for tomorrow.")

        # Check if running in GUI mode (no interactive terminal)
        import sys
        try:
            if not sys.stdin.isatty():
                # GUI mode - automatically use example workout
                print("[GUI] Running in GUI mode - using example workout automatically")
                print("[NOTE] Using example planned workout (4 x 8min threshold intervals)...")
                return self._get_example_planned_workout()
        except:
            # Any error - default to example workout
            print("[NOTE] Running in non-interactive mode - using example workout...")
            return self._get_example_planned_workout()

        # Interactive terminal mode
        print("Would you like to:")
        print("1. Enter your actual planned workout manually")
        print("2. Use example workout (4 x 8min threshold intervals)")

        choice = input("\nEnter choice (1 or 2): ").strip()

        if choice == "1":
            return self._get_manual_workout_input()
        else:
            print("[NOTE] Using example planned workout...")
            return self._get_example_planned_workout()
    
    def _get_manual_workout_input(self):
        """Get workout details manually from user input."""
        
        print("\n Enter your planned workout details:")
        workout_name = input("Workout name: ").strip() or "Custom Workout"
        
        intervals = []
        
        # Warm-up
        print("\n1. Warm-up:")
        warmup_power = int(input("   Power (W) [default: 150]: ").strip() or "150")
        warmup_duration = int(input("   Duration (min) [default: 15]: ").strip() or "15")
        intervals.append(Interval(warmup_power, warmup_duration, "Warm-up"))
        
        # Main intervals
        print("\n2. Main work intervals:")
        num_intervals = int(input("   Number of work intervals: "))
        work_power = int(input("   Work power (W): "))
        work_duration = int(input("   Work duration (min): "))
        recovery_power = int(input("   Recovery power (W) [default: 180]: ").strip() or "180")
        recovery_duration = int(input("   Recovery duration (min) [default: 3]: ").strip() or "3")
        
        for i in range(num_intervals):
            intervals.append(Interval(work_power, work_duration, f"Interval {i+1}"))
            if i < num_intervals - 1:  # Don't add recovery after last interval
                intervals.append(Interval(recovery_power, recovery_duration, "Recovery"))
        
        # Cool-down
        print("\n3. Cool-down:")
        cooldown_power = int(input("   Power (W) [default: 150]: ").strip() or "150")
        cooldown_duration = int(input("   Duration (min) [default: 15]: ").strip() or "15")
        intervals.append(Interval(cooldown_power, cooldown_duration, "Cool-down"))
        
        total_duration = sum(interval.duration for interval in intervals)
        estimated_tss = self._calculate_estimated_tss(intervals)
        
        print(f"\n Workout created: {workout_name}")
        print(f"  Total duration: {total_duration} minutes")
        print(f"  Estimated TSS: {estimated_tss}")
        
        return PlannedWorkout(
            name=workout_name,
            description="User-entered workout",
            intervals=intervals,
            total_duration=total_duration,
            estimated_tss=estimated_tss
        )
    
    def _get_example_planned_workout(self):
        """Generate example planned workout for demonstration."""
        
        # Example: Threshold workout with 4 x 8min intervals
        intervals = [
            Interval(150, 15, "Warm-up - Zone 2"),
            Interval(275, 8, "Threshold Interval 1 - Zone 4"),
            Interval(180, 3, "Recovery - Zone 2"),
            Interval(275, 8, "Threshold Interval 2 - Zone 4"),
            Interval(180, 3, "Recovery - Zone 2"),
            Interval(275, 8, "Threshold Interval 3 - Zone 4"),
            Interval(180, 3, "Recovery - Zone 2"),
            Interval(275, 8, "Threshold Interval 4 - Zone 4"),
            Interval(150, 15, "Cool-down - Zone 2")
        ]
        
        total_duration = sum(interval.duration for interval in intervals)
        estimated_tss = self._calculate_estimated_tss(intervals)
        
        return PlannedWorkout(
            name="4 x 8min Threshold Intervals",
            description="Threshold workout with 4 x 8-minute intervals at FTP",
            intervals=intervals,
            total_duration=total_duration,
            estimated_tss=estimated_tss
        )
    
    def _parse_intervals_workout(self, workout_data):
        """Parse workout from Intervals.icu format."""
        
        name = workout_data.get('name', 'Intervals.icu Workout')
        description = workout_data.get('description', '')
        total_duration = workout_data.get('moving_time', 0) // 60  # Convert to minutes
        estimated_tss = workout_data.get('icu_training_load', 0)
        
        intervals = []
        
        # Parse workout_doc if available
        workout_doc = workout_data.get('workout_doc', {})
        if workout_doc and 'steps' in workout_doc:
            intervals = self._parse_workout_steps(workout_doc['steps'])
        
        if not intervals:
            print("[WARNING]  Could not parse workout structure, using basic info")
            # Fallback: create a single interval representing the whole workout
            if workout_doc and 'average_watts' in workout_doc:
                avg_watts = workout_doc['average_watts']
                intervals = [Interval(avg_watts, total_duration, "Full workout")]
        
        return PlannedWorkout(
            name=name,
            description=description,
            intervals=intervals,
            total_duration=total_duration,
            estimated_tss=estimated_tss
        )
    
    def _parse_workout_steps(self, steps, step_prefix=""):
        """Parse workout steps recursively to create intervals."""
        intervals = []
        
        for i, step in enumerate(steps):
            # Handle repeated steps (reps)
            if 'reps' in step:
                reps = step['reps']
                rep_steps = step.get('steps', [])
                for rep in range(reps):
                    rep_intervals = self._parse_workout_steps(rep_steps, f"{step_prefix}Rep {rep+1} ")
                    intervals.extend(rep_intervals)
            else:
                # Single step
                power, duration, description = self._parse_single_step(step, i+1, step_prefix)
                if power and duration:
                    intervals.append(Interval(power, duration//60, description))
        
        return intervals
    
    def _parse_single_step(self, step, step_num, prefix=""):
        """Parse a single workout step."""
        duration = step.get('duration', 0)
        
        # Parse power
        power_data = step.get('power', {})
        if not power_data:
            return None, None, None
        
        # Handle different power formats
        if 'value' in power_data:
            power = power_data['value']
        elif 'start' in power_data and 'end' in power_data:
            # Use average of start and end
            power = (power_data['start'] + power_data['end']) / 2
        else:
            return None, None, None
        
        # Convert percentage to watts if needed
        units = power_data.get('units', 'w')
        if units == '%ftp':
            power = int(power * self.ftp / 100)
        elif units == 'w':
            power = int(power)
        
        description = f"{prefix}Step {step_num}"
        if power >= 300:
            description += " - High Intensity"
        elif power >= 200:
            description += " - Moderate Intensity"  
        else:
            description += " - Easy/Recovery"
        
        return power, duration, description
    
    def _classify_workout_type(self, activity_data, activity):
        """Classify the workout type based on activity data."""
        
        # Check activity name/description for keywords
        name = activity.name.lower() if activity.name else ''
        description = activity_data.get('description', '')
        if description:
            description = description.lower()
        else:
            description = ''
        
        # Keyword classification
        if any(word in name for word in ['recovery', 'easy', 'z1', 'zone 1']):
            return WorkoutType.RECOVERY
        elif any(word in name for word in ['tempo', 'z3', 'zone 3']):
            return WorkoutType.TEMPO
        elif any(word in name for word in ['threshold', 'ftp', 'z4', 'zone 4']):
            return WorkoutType.THRESHOLD
        elif any(word in name for word in ['vo2', 'z5', 'zone 5', 'intervals']):
            return WorkoutType.VO2_MAX
        elif any(word in name for word in ['climb', 'hill', 'mountain']):
            return WorkoutType.CLIMBING
        elif any(word in name for word in ['race', 'pace']):
            return WorkoutType.RACE_PACE
        
        # Power-based classification
        if activity.average_power and self.ftp:
            intensity_factor = activity.average_power / self.ftp
            
            if intensity_factor < 0.60:
                return WorkoutType.RECOVERY
            elif intensity_factor < 0.75:
                return WorkoutType.EASY_ENDURANCE
            elif intensity_factor < 0.90:
                return WorkoutType.TEMPO
            elif intensity_factor < 1.05:
                return WorkoutType.THRESHOLD
            else:
                return WorkoutType.VO2_MAX
        
        # Duration-based fallback
        duration_hours = activity.moving_time / 3600 if activity.moving_time else 0
        
        if duration_hours > 3:
            return WorkoutType.EASY_ENDURANCE
        elif duration_hours < 1:
            return WorkoutType.VO2_MAX
        else:
            return WorkoutType.TEMPO
    
    def calculate_fatigue_score(self, metrics):
        """Calculate fatigue score (1-10, higher = more fatigued)."""
        
        score = 5.0  # Baseline
        
        # RPE contribution (0-4 points)
        if metrics.rpe:
            if metrics.rpe >= 9:
                score += 3
            elif metrics.rpe >= 7:
                score += 2
            elif metrics.rpe >= 5:
                score += 1
            elif metrics.rpe <= 3:
                score -= 1
        
        # Feel contribution (0-3 points)
        if metrics.feel:
            if metrics.feel >= 4:  # Terrible/Bad feel (4-5)
                score += 2
            elif metrics.feel == 3:  # OK feel
                score += 0
            elif metrics.feel <= 2:  # Good/Excellent feel (1-2)
                score -= 1
        
        # Intensity contribution (0-3 points)
        if metrics.intensity:
            if metrics.intensity >= 150:  # Very high TSS
                score += 2
            elif metrics.intensity >= 100:  # High TSS
                score += 1
            elif metrics.intensity <= 50:  # Low TSS
                score -= 1
        
        return max(1, min(10, score))
    
    def adjust_planned_workout(self, metrics, planned_workout):
        """Adjust planned workout based on previous day metrics."""
        
        print("\n[MODIFY] ADJUSTING PLANNED WORKOUT")
        print("=" * 60)
        print("Original: {}".format(planned_workout.name))
        print("Duration: {} minutes, Estimated TSS: {}".format(
            planned_workout.total_duration, planned_workout.estimated_tss))
        
        fatigue_score = self.calculate_fatigue_score(metrics)
        print("[ANALYSIS] Fatigue Score: {}/10".format(fatigue_score))
        
        # Determine adjustment factors
        intensity_factor, duration_factor, adjustment_reason = self._get_adjustment_factors(fatigue_score, metrics)
        
        print("  Adjustment: Intensity {}%, Duration {}%".format(
            int((intensity_factor - 1) * 100), int((duration_factor - 1) * 100)))
        print("[NOTE] Reason: {}".format(adjustment_reason))
        
        # Apply adjustments to intervals
        adjusted_intervals = []
        interval_adjustments = []
        
        for i, interval in enumerate(planned_workout.intervals):
            # Only adjust work intervals (typically >200W), not recovery
            if interval.power > 200:
                adjusted_power = int(interval.power * intensity_factor)
                adjusted_duration = int(interval.duration * duration_factor)
                
                # Ensure power stays within reasonable bounds
                adjusted_power = max(150, min(int(self.ftp * 1.2), adjusted_power))
                adjusted_duration = max(1, min(30, adjusted_duration))
                
                interval_adjustments.append(IntervalAdjustment(
                    original_power=interval.power,
                    adjusted_power=adjusted_power,
                    original_duration=interval.duration,
                    adjusted_duration=adjusted_duration,
                    reason=adjustment_reason
                ))
                
                adjusted_intervals.append(Interval(
                    power=adjusted_power,
                    duration=adjusted_duration,
                    description=interval.description
                ))
            else:
                # Keep recovery intervals unchanged
                adjusted_intervals.append(interval)
        
        # Create adjusted workout
        new_total_duration = sum(interval.duration for interval in adjusted_intervals)
        new_estimated_tss = self._calculate_estimated_tss(adjusted_intervals)
        
        adjusted_workout = PlannedWorkout(
            name="{} (Adjusted)".format(planned_workout.name),
            description="Adjusted based on previous day feedback",
            intervals=adjusted_intervals,
            total_duration=new_total_duration,
            estimated_tss=new_estimated_tss
        )
        
        return adjusted_workout, interval_adjustments
    
    def _get_adjustment_factors(self, fatigue_score, metrics):
        """Get intensity and duration adjustment factors."""

        # CRITICAL CONSTRAINT: Only allow increases if Feel = 1 (strong)
        can_increase = metrics.feel is not None and metrics.feel == 1

        # Base adjustment on fatigue score
        if fatigue_score >= 8:  # High fatigue
            return 0.8, 0.85, "High fatigue - significant reduction"
        elif fatigue_score >= 6.5:  # Moderate-high fatigue
            return 0.9, 0.95, "Moderate-high fatigue - moderate reduction"
        elif fatigue_score >= 4.5:  # Normal fatigue
            return 1.0, 1.0, "Normal fatigue - maintain as planned"
        elif fatigue_score >= 3:  # Low fatigue
            if can_increase:
                return 1.05, 1.0, "Low fatigue + Feel=1 (strong) - slight intensity increase"
            else:
                return 1.0, 1.0, "Low fatigue but Feel≠1 - maintain intensity (no increase without Feel=1)"
        else:  # Very low fatigue
            if can_increase:
                return 1.1, 1.05, "Very low fatigue + Feel=1 (strong) - increase intensity and volume"
            else:
                return 1.0, 1.0, "Very low fatigue but Feel≠1 - maintain intensity (no increase without Feel=1)"
        
        # Additional specific adjustments
        if metrics.rpe and metrics.rpe >= 8:
            return 0.85, 0.9, "High RPE - reduce intensity significantly"
        elif metrics.feel and metrics.feel >= 4:
            return 0.8, 0.85, "Poor feel - prioritize recovery"
    
    def _calculate_estimated_tss(self, intervals):
        """Calculate estimated TSS for intervals."""
        
        total_tss = 0
        for interval in intervals:
            if interval.power and self.ftp:
                intensity_factor = interval.power / self.ftp
                interval_tss = (interval.duration / 60.0) * intensity_factor * intensity_factor * 100
                total_tss += interval_tss
        
        return int(total_tss)
    
    def display_workout_comparison(self, original_workout, adjusted_workout, interval_adjustments):
        """Display comparison between original and adjusted workouts."""
        
        print("\n[ANALYSIS] WORKOUT COMPARISON")
        print("=" * 60)
        
        print("ORIGINAL WORKOUT:")
        print("  Name: {}".format(original_workout.name))
        print("  Duration: {} min".format(original_workout.total_duration))
        print("  Estimated TSS: {}".format(original_workout.estimated_tss))
        
        print("\nADJUSTED WORKOUT:")
        print("  Name: {}".format(adjusted_workout.name))
        print("  Duration: {} min ({:+} min)".format(
            adjusted_workout.total_duration, 
            adjusted_workout.total_duration - original_workout.total_duration))
        print("  Estimated TSS: {} ({:+})".format(
            adjusted_workout.estimated_tss,
            adjusted_workout.estimated_tss - original_workout.estimated_tss))
        
        if interval_adjustments:
            print("\n[MODIFY] INTERVAL ADJUSTMENTS:")
            for i, adj in enumerate(interval_adjustments, 1):
                power_change = adj.adjusted_power - adj.original_power
                duration_change = adj.adjusted_duration - adj.original_duration
                
                print("  Interval {}: {}W → {}W ({:+}W), {}min → {}min ({:+}min)".format(
                    i, adj.original_power, adj.adjusted_power, power_change,
                    adj.original_duration, adj.adjusted_duration, duration_change))
        
        print("\n[STRUCTURE] DETAILED INTERVALS:")
        for i, interval in enumerate(adjusted_workout.intervals, 1):
            zone = self._get_power_zone(interval.power)
            print("  {}: {}W for {}min - {} ({})".format(
                i, interval.power, interval.duration, interval.description, zone))
    
    def _get_power_zone(self, power):
        """Get power zone for given wattage."""
        if power <= 151:
            return "Zone 1"
        elif power <= 206:
            return "Zone 2"
        elif power <= 248:
            return "Zone 3"
        elif power <= 289:
            return "Zone 4"
        else:
            return "Zone 5"
    
    def save_adjusted_workout(self, original_workout, adjusted_workout, interval_adjustments, metrics):
        """Save the adjusted workout to file."""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        report = """# Advanced Workout Adjustment
Generated: {}

## Previous Day Analysis
- **Intensity (TSS)**: {}
- **Load**: {}
- **RPE**: {}/10
- **Feel**: {}/5
- **Duration**: {} minutes
- **Power**: {}W
- **Fatigue Score**: {}/10

## Original Planned Workout
**{}**
- Duration: {} minutes
- Estimated TSS: {}

### Original Intervals:
""".format(
    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    metrics.intensity, metrics.load, metrics.rpe, metrics.feel,
    metrics.duration, metrics.power,
    self.calculate_fatigue_score(metrics),
    original_workout.name, original_workout.total_duration, original_workout.estimated_tss
)

        for i, interval in enumerate(original_workout.intervals, 1):
            report += "{}. {}W for {}min - {}\n".format(
                i, interval.power, interval.duration, interval.description)

        report += """
## Adjusted Workout
**{}**
- Duration: {} minutes ({:+} min)
- Estimated TSS: {} ({:+})

### Adjusted Intervals:
""".format(
    adjusted_workout.name, adjusted_workout.total_duration,
    adjusted_workout.total_duration - original_workout.total_duration,
    adjusted_workout.estimated_tss,
    adjusted_workout.estimated_tss - original_workout.estimated_tss
)

        for i, interval in enumerate(adjusted_workout.intervals, 1):
            zone = self._get_power_zone(interval.power)
            report += "{}. {}W for {}min - {} ({})\n".format(
                i, interval.power, interval.duration, interval.description, zone)

        if interval_adjustments:
            report += "\n## Key Changes Made:\n"
            for i, adj in enumerate(interval_adjustments, 1):
                power_change = adj.adjusted_power - adj.original_power
                duration_change = adj.adjusted_duration - adj.original_duration
                report += "- Interval {}: Power {:+}W, Duration {:+}min ({})\n".format(
                    i, power_change, duration_change, adj.reason)

        report += """
## Power Zones (275W FTP)
- **Zone 1**: 0-151W (Recovery)
- **Zone 2**: 151-206W (Endurance)
- **Zone 3**: 206-248W (Tempo)
- **Zone 4**: 248-289W (Threshold)
- **Zone 5**: 289-330W (VO2 Max)

## Execution Notes
1. Complete warm-up as specified
2. Execute adjusted intervals with target power/duration
3. Monitor RPE during work intervals
4. Log feel and RPE post-workout for tomorrow's adjustment
5. Focus on maintaining good form throughout
"""

        filename = "output/advanced_workout_adjustment_{}.md".format(timestamp)
        with open(filename, "w") as f:
            f.write(report)
        
        print("\n Adjusted workout saved: {}".format(filename))
        
        # Also save as JSON for programmatic use
        workout_data = {
            "date": datetime.now().isoformat(),
            "fatigue_score": self.calculate_fatigue_score(metrics),
            "original_workout": {
                "name": original_workout.name,
                "duration": original_workout.total_duration,
                "tss": original_workout.estimated_tss,
                "intervals": [{"power": i.power, "duration": i.duration, "description": i.description} 
                            for i in original_workout.intervals]
            },
            "adjusted_workout": {
                "name": adjusted_workout.name,
                "duration": adjusted_workout.total_duration,
                "tss": adjusted_workout.estimated_tss,
                "intervals": [{"power": i.power, "duration": i.duration, "description": i.description} 
                            for i in adjusted_workout.intervals]
            },
            "adjustments": [{"original_power": a.original_power, "adjusted_power": a.adjusted_power,
                           "original_duration": a.original_duration, "adjusted_duration": a.adjusted_duration,
                           "reason": a.reason} for a in interval_adjustments]
        }
        
        json_filename = "output/advanced_workout_adjustment_{}.json".format(timestamp)
        with open(json_filename, "w") as f:
            json.dump(workout_data, f, indent=2)
        
        print("[REPORT] Workout data saved: {}".format(json_filename))

def main():
    """Main function for advanced workout adjustment."""
    
    print("[SMART] ADVANCED WORKOUT ADJUSTER")
    print("=" * 70)
    print("Analyzing previous workout and adjusting planned intervals...")
    
    adjuster = AdvancedWorkoutAdjuster()
    
    # Get latest workout metrics
    print("STEP 1: Analyze Previous Workout")
    metrics = adjuster.get_latest_workout_metrics()
    
    if not metrics:
        print("[ERROR] Could not retrieve workout metrics")
        print("[TIP] Make sure your recent workout has RPE and Feel data logged")
        return
    
    # Get upcoming races - CRITICAL for race preparation!
    print("\n[RACE] Checking for upcoming races...")
    upcoming_races = adjuster.get_upcoming_races(days_ahead=90)
    
    race_context = {'has_upcoming_race': False}
    if upcoming_races:
        print(f"\n[TARGET] RACE-FOCUSED ANALYSIS ENABLED!")
        for race in upcoming_races[:2]:
            race_date = race.get('start_date_local', '')[:10]
            race_name = race.get('name', 'Unnamed Event')
            try:
                race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                days_until = (race_datetime - datetime.now()).days
                print(f"   [RACE] {race_name} - {days_until} days away")
                
                # Store race context for adjustments
                race_context = {
                    'has_upcoming_race': True,
                    'race_name': race_name,
                    'days_until': days_until,
                    'race_phase': 'taper' if days_until <= 7 else 'final_prep' if days_until <= 14 else 'peak' if days_until <= 21 else 'build'
                }
            except Exception:
                print(f"   [RACE] {race_name} - {race_date}")
    else:
        print("   No upcoming races detected - general training focus")
    
    # Get planned workout
    print("\nSTEP 2: Fetch Planned Workout")
    planned_workout = adjuster.get_planned_workout()
    
    # Adjust the workout with race awareness
    print("\nSTEP 3: Apply Intelligent Race-Aware Adjustments")
    
    # Apply race-aware fatigue adjustment if applicable
    if race_context['has_upcoming_race']:
        race_phase = race_context['race_phase']
        days_until = race_context['days_until']
        
        print(f"   [RACE] Race context: {race_phase.upper()} phase - {days_until} days to race")
        print("   [WARNING] Applying race-specific workout adjustments...")
        
        # Store original fatigue calculation
        original_fatigue_calc = adjuster.calculate_fatigue_score
        
        # Create race-aware fatigue calculation
        def race_aware_fatigue_score(metrics):
            base_score = original_fatigue_calc(metrics)
            
            # More conservative adjustments during race preparation
            if race_phase == 'taper' and days_until <= 7:
                # Be very conservative in race week - prioritize freshness
                return min(base_score + 1.5, 10)  # Increase fatigue score to reduce intensity
            elif race_phase == 'final_prep' and days_until <= 14:
                # Moderate conservation in final prep - avoid overreaching  
                return min(base_score + 0.5, 10)
            elif race_phase == 'peak' and days_until <= 21:
                # Standard adjustments but slight bias toward recovery
                return min(base_score + 0.2, 10)
            
            return base_score
        
        # Override fatigue calculation for race awareness
        adjuster.calculate_fatigue_score = race_aware_fatigue_score
        
        adjusted_workout, interval_adjustments = adjuster.adjust_planned_workout(metrics, planned_workout)
        
        # Restore original calculation
        adjuster.calculate_fatigue_score = original_fatigue_calc
    else:
        # Standard adjustment when no races
        adjusted_workout, interval_adjustments = adjuster.adjust_planned_workout(metrics, planned_workout)
    
    # Display comparison
    adjuster.display_workout_comparison(planned_workout, adjusted_workout, interval_adjustments)
    
    # Save results
    print("\nSTEP 4: Save Adjusted Workout")
    adjuster.save_adjusted_workout(planned_workout, adjusted_workout, interval_adjustments, metrics)
    
    print("\n[TARGET] SUMMARY:")
    print("[SUCCESS] Previous workout analyzed")
    print("[SUCCESS] Planned workout adjusted based on fatigue")
    print("[SUCCESS] Detailed comparison and execution plan generated")
    print("[SUCCESS] Ready for tomorrow's optimized training session!")

if __name__ == "__main__":
    main()
