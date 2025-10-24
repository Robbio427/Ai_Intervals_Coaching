#!/usr/bin/env python3
"""
Smart Workout Adjuster
Adjusts next day's workout based on previous workout's Intensity, Load, RPE, and Feel.
"""

import sys
import os
from datetime import datetime, timedelta

# Add src to path
import os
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

class WorkoutAdjustment(object):
    """Recommended workout adjustments."""
    def __init__(self, direction, intensity_change, volume_change, recovery_recommended, reasons, next_workout_type, specific_recommendations):
        self.direction = direction
        self.intensity_change = intensity_change    # Percentage change in intensity
        self.volume_change = volume_change         # Percentage change in volume
        self.recovery_recommended = recovery_recommended
        self.reasons = reasons
        self.next_workout_type = next_workout_type
        self.specific_recommendations = specific_recommendations

class WorkoutAdjuster:
    """Intelligent workout adjustment system."""
    
    def __init__(self):
        self.client = IntervalsClient()
        self.ftp = 275  # Your actual FTP
        
    def get_latest_workout_metrics(self):
        """Fetch latest workout metrics from Intervals.icu."""
        
        print("📡 Fetching latest workout data...")
        
        activities = self.client.get_activities(days_back=2)
        
        if not activities:
            print("❌ No recent activities found")
            return None
            
        latest_activity = activities[0]
        print("📊 Analyzing: {}".format(latest_activity.name))
        
        # Get detailed activity data
        try:
            activity_data = self.client._make_request(f'activity/{latest_activity.id}')
            
            metrics = WorkoutMetrics(
                intensity=activity_data.get('icu_training_load'),
                load=activity_data.get('power_load') or activity_data.get('hr_load'),
                rpe=activity_data.get('icu_rpe') or activity_data.get('session_rpe'),
                feel=activity_data.get('feel'),
                duration=latest_activity.moving_time // 60 if latest_activity.moving_time else None,
                power=latest_activity.average_power,
                workout_type=self._classify_workout_type(activity_data, latest_activity)
            )
            
            print("✅ Extracted metrics:")
            print("   Intensity (TSS): {}".format(metrics.intensity))
            print("   Load: {}".format(metrics.load))
            print("   RPE: {}".format(metrics.rpe))
            print("   Feel: {}".format(metrics.feel))
            print("   Duration: {} min".format(metrics.duration))
            print("   Power: {}W".format(metrics.power))
            print("   Type: {}".format(metrics.type if metrics.type else 'Unknown'))
            
            return metrics
            
        except Exception as e:
            print("❌ Error fetching detailed metrics: {}".format(e))
            return None
    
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
    
    def calculate_adjustment(self, metrics):
        """Calculate workout adjustment based on previous workout metrics."""
        
        print("\n🧠 CALCULATING WORKOUT ADJUSTMENT")
        print("=" * 50)
        
        adjustment = WorkoutAdjustment(
            direction=AdjustmentDirection.MAINTAIN,
            intensity_change=0.0,
            volume_change=0.0,
            recovery_recommended=False,
            reasons=[],
            next_workout_type=WorkoutType.EASY_ENDURANCE,
            specific_recommendations=[]
        )
        
        # Score-based adjustment logic
        fatigue_score = self._calculate_fatigue_score(metrics)
        stress_score = self._calculate_stress_score(metrics)
        
        print("📊 Fatigue Score: {}/10".format(fatigue_score))
        print("📊 Stress Score: {}/10".format(stress_score))
        
        # Determine adjustment direction
        total_score = fatigue_score + stress_score
        
        if total_score >= 16:  # Very high fatigue/stress
            adjustment.direction = AdjustmentDirection.MUCH_EASIER
            adjustment.intensity_change = -40
            adjustment.volume_change = -30
            adjustment.recovery_recommended = True
            adjustment.next_workout_type = WorkoutType.RECOVERY
            adjustment.reasons.append("High fatigue and stress levels")
            
        elif total_score >= 13:  # High fatigue/stress
            adjustment.direction = AdjustmentDirection.EASIER
            adjustment.intensity_change = -25
            adjustment.volume_change = -15
            adjustment.next_workout_type = WorkoutType.EASY_ENDURANCE
            adjustment.reasons.append("Elevated fatigue levels")
            
        elif total_score >= 10:  # Moderate fatigue/stress
            adjustment.direction = AdjustmentDirection.EASIER
            adjustment.intensity_change = -10
            adjustment.volume_change = -5
            adjustment.reasons.append("Moderate fatigue - slight reduction")
            
        elif total_score <= 4:  # Very low fatigue/stress
            # CRITICAL CONSTRAINT: Only allow increases if Feel = 1 (strong)
            if metrics.feel is not None and metrics.feel == 1:
                adjustment.direction = AdjustmentDirection.HARDER
                adjustment.intensity_change = +15
                adjustment.volume_change = +10
                adjustment.reasons.append("Low fatigue + Feel=1 (strong) - can increase intensity")
            else:
                adjustment.direction = AdjustmentDirection.MAINTAIN
                adjustment.intensity_change = 0
                adjustment.volume_change = 0
                adjustment.reasons.append("Low fatigue but Feel≠1 - maintain intensity (no increase without Feel=1)")

        elif total_score <= 6:  # Low fatigue/stress
            # CRITICAL CONSTRAINT: Only allow increases if Feel = 1 (strong)
            if metrics.feel is not None and metrics.feel == 1:
                adjustment.direction = AdjustmentDirection.HARDER
                adjustment.intensity_change = +10
                adjustment.volume_change = +5
                adjustment.reasons.append("Good recovery + Feel=1 (strong) - slight increase")
            else:
                adjustment.direction = AdjustmentDirection.MAINTAIN
                adjustment.intensity_change = 0
                adjustment.volume_change = 0
                adjustment.reasons.append("Good recovery but Feel≠1 - maintain intensity (no increase without Feel=1)")
        
        else:  # Normal range (7-9)
            adjustment.direction = AdjustmentDirection.MAINTAIN
            adjustment.reasons.append("Normal fatigue levels - maintain plan")
        
        # Additional specific adjustments
        self._apply_specific_adjustments(metrics, adjustment)
        
        return adjustment
    
    def _calculate_fatigue_score(self, metrics):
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
            if metrics.feel <= 2:  # Terrible/Bad feel
                score += 2
            elif metrics.feel == 3:  # OK feel
                score += 0
            elif metrics.feel >= 4:  # Good/Excellent feel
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
    
    def _calculate_stress_score(self, metrics):
        """Calculate stress score (1-10, higher = more stress)."""
        
        score = 5.0  # Baseline
        
        # Load contribution
        if metrics.load:
            if metrics.load >= 120:
                score += 2
            elif metrics.load >= 80:
                score += 1
            elif metrics.load <= 40:
                score -= 1
        
        # Duration contribution
        if metrics.duration:
            if metrics.duration >= 240:  # >4 hours
                score += 2
            elif metrics.duration >= 120:  # >2 hours
                score += 1
            elif metrics.duration <= 45:  # <45 min
                score -= 1
        
        # Workout type contribution
        if metrics.type:
            if metrics.type in [WorkoutType.VO2_MAX, WorkoutType.THRESHOLD]:
                score += 1
            elif metrics.type in [WorkoutType.RECOVERY, WorkoutType.EASY_ENDURANCE]:
                score -= 1
        
        return max(1, min(10, score))
    
    def _apply_specific_adjustments(self, metrics, adjustment):
        """Apply specific adjustments based on workout type and context."""
        
        # Consecutive day logic (simplified - could check multiple days)
        if metrics.type in [WorkoutType.THRESHOLD, WorkoutType.VO2_MAX]:
            adjustment.specific_recommendations.append("After high-intensity work - prioritize recovery or easy endurance")
            if adjustment.next_workout_type not in [WorkoutType.RECOVERY, WorkoutType.EASY_ENDURANCE]:
                adjustment.next_workout_type = WorkoutType.EASY_ENDURANCE
        
        # RPE-specific adjustments
        if metrics.rpe and metrics.rpe >= 8:
            adjustment.specific_recommendations.append("High RPE indicates need for easier session")
            adjustment.recovery_recommended = True
        
        # Feel-specific adjustments  
        if metrics.feel and metrics.feel <= 2:
            adjustment.specific_recommendations.append("Poor feel score - reduce intensity significantly")
            adjustment.intensity_change = min(adjustment.intensity_change, -20)
        
        # Power-specific adjustments
        if metrics.power and self.ftp:
            if_factor = metrics.power / self.ftp
            if if_factor > 1.0:
                adjustment.specific_recommendations.append("High intensity factor ({:.2f}) - plan recovery".format(if_factor))
        
        # Volume adjustments
        if metrics.duration and metrics.duration > 180:  # >3 hours
            adjustment.specific_recommendations.append("Long session completed - reduce volume tomorrow")
            adjustment.volume_change = min(adjustment.volume_change, -10)
    
    def generate_next_workout(self, adjustment, base_plan=None):
        """Generate specific next workout based on adjustment."""
        
        print("\n🏋️‍♂️ GENERATING NEXT WORKOUT")
        print("=" * 50)
        
        # Base workout templates
        workout_templates = {
            WorkoutType.RECOVERY: {
                'duration': 60,
                'intensity': 0.50,  # % of FTP
                'structure': 'Easy spin',
                'zones': ['Zone 1'],
                'tss_target': 25
            },
            WorkoutType.EASY_ENDURANCE: {
                'duration': 120,
                'intensity': 0.65,
                'structure': 'Steady endurance',
                'zones': ['Zone 2'],
                'tss_target': 60
            },
            WorkoutType.TEMPO: {
                'duration': 90,
                'intensity': 0.82,
                'structure': '3 x 15min @ tempo',
                'zones': ['Zone 2', 'Zone 3'],
                'tss_target': 85
            },
            WorkoutType.THRESHOLD: {
                'duration': 75,
                'intensity': 0.95,
                'structure': '4 x 8min @ threshold',
                'zones': ['Zone 2', 'Zone 4'],
                'tss_target': 95
            },
            WorkoutType.CLIMBING: {
                'duration': 90,
                'intensity': 0.88,
                'structure': '5 x 6min climbing intervals',
                'zones': ['Zone 2', 'Zone 4'],
                'tss_target': 90
            },
            WorkoutType.RACE_PACE: {
                'duration': 100,
                'intensity': 0.82,
                'structure': 'Race pace blocks',
                'zones': ['Zone 2', 'Zone 3'],
                'tss_target': 75
            }
        }
        
        base_workout = workout_templates.get(adjustment.next_workout_type, workout_templates[WorkoutType.EASY_ENDURANCE])
        
        # Apply adjustments
        adjusted_duration = int(base_workout['duration'] * (1 + adjustment.volume_change / 100))
        adjusted_intensity = base_workout['intensity'] * (1 + adjustment.intensity_change / 100)
        adjusted_tss = int(base_workout['tss_target'] * (1 + (adjustment.intensity_change + adjustment.volume_change) / 200))
        
        # Ensure sensible bounds
        adjusted_duration = max(30, min(300, adjusted_duration))
        adjusted_intensity = max(0.4, min(1.2, adjusted_intensity))
        adjusted_tss = max(15, min(200, adjusted_tss))
        
        adjusted_power = int(self.ftp * adjusted_intensity)
        
        next_workout = {
            'type': adjustment.next_workout_type,
            'duration': adjusted_duration,
            'target_power': adjusted_power,
            'target_intensity': f"{adjusted_intensity:.2f} IF",
            'estimated_tss': adjusted_tss,
            'structure': base_workout['structure'],
            'zones': base_workout['zones'],
            'adjustment_applied': adjustment.direction,
            'reasons': adjustment.reasons,
            'specific_recommendations': adjustment.specific_recommendations
        }
        
        print("📋 NEXT WORKOUT PLAN:")
        print("   Type: {}".format(next_workout['type']))
        print("   Duration: {} minutes".format(next_workout['duration']))
        print("   Target Power: {}W".format(next_workout['target_power']))
        print("   Target Intensity: {}".format(next_workout['target_intensity']))
        print("   Estimated TSS: {}".format(next_workout['estimated_tss']))
        print("   Structure: {}".format(next_workout['structure']))
        print("   Adjustment: {}".format(next_workout['adjustment_applied']))
        
        return next_workout
    
    def save_workout_recommendation(self, workout, adjustment):
        """Save workout recommendation to file."""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        report = """# Smart Workout Adjustment
Generated: {}

## Previous Workout Analysis
**Adjustment Direction**: {}

### Reasons for Adjustment:
""".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), adjustment.direction)
        for reason in adjustment.reasons:
            report += "- {}\n".format(reason)
        
        report += f"""
### Specific Recommendations:
"""
        for rec in adjustment.specific_recommendations:
            report += "- {}\n".format(rec)
        
        report += """
## Next Workout Plan

**Type**: {}
**Duration**: {} minutes  
**Target Power**: {}W ({})
**Estimated TSS**: {}
**Structure**: {}

### Training Zones:
""".format(workout['type'], workout['duration'], workout['target_power'], workout['target_intensity'], workout['estimated_tss'], workout['structure'])
        for zone in workout['zones']:
            report += "- {}\n".format(zone)
        
        if adjustment.recovery_recommended:
            report += """
## Recovery Recommended
Your previous workout metrics indicate elevated fatigue. Prioritize:
- Adequate sleep (8+ hours)
- Proper nutrition and hydration
- Light movement/stretching
- Monitor RPE and feel for next workout
"""
        
        report += """
## Power Targets (275W FTP)
- **Zone 1**: 0-151W (Recovery)
- **Zone 2**: 151-206W (Endurance)  
- **Zone 3**: 206-248W (Tempo)
- **Zone 4**: 248-289W (Threshold)
- **Zone 5**: 289-330W (VO2 Max)

## Next Workout Execution
1. Warm up with 15-20 minutes in Zone 1-2
2. Execute main set as prescribed
3. Cool down with 10-15 minutes easy
4. Log RPE and Feel for tomorrow's adjustment
"""
        
        filename = "output/workout_adjustment_{}.md".format(timestamp)
        with open(filename, "w") as f:
            f.write(report)
        
        print("\n💾 Workout recommendation saved: {}".format(filename))

def main():
    """Main function for workout adjustment."""
    
    print("🧠 SMART WORKOUT ADJUSTER")
    print("=" * 60)
    print("Analyzing previous workout to optimize next training session...")
    
    adjuster = WorkoutAdjuster()
    
    # Get latest workout metrics
    metrics = adjuster.get_latest_workout_metrics()
    
    if not metrics:
        print("❌ Could not retrieve workout metrics")
        print("💡 Make sure your recent workout has RPE and Feel data logged")
        return
    
    # Calculate adjustment
    adjustment = adjuster.calculate_adjustment(metrics)
    
    # Generate next workout
    next_workout = adjuster.generate_next_workout(adjustment)
    
    # Save recommendation
    adjuster.save_workout_recommendation(next_workout, adjustment)
    
    print("\n🎯 SUMMARY:")
    print("Previous workout analysis complete!")
    print("Next workout adjusted: {}".format(adjustment.direction))
    print("Recommended: {} for {} minutes".format(next_workout['type'], next_workout['duration']))
    
    if adjustment.recovery_recommended:
        print("🛌 Recovery prioritized based on fatigue indicators")

if __name__ == "__main__":
    main()
