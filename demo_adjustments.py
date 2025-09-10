#!/usr/bin/env python3
"""
Demo: Advanced Workout Adjuster Scenarios
Shows how the system adjusts intervals based on different fatigue levels.
"""

import sys
import os
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from advanced_workout_adjuster import AdvancedWorkoutAdjuster, WorkoutMetrics, Interval, PlannedWorkout

def create_example_workout():
    """Create example threshold workout."""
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
    
    adjuster = AdvancedWorkoutAdjuster()
    estimated_tss = adjuster._calculate_estimated_tss(intervals)
    
    return PlannedWorkout(
        name="4 x 8min Threshold Intervals",
        description="Threshold workout with 4 x 8-minute intervals at FTP",
        intervals=intervals,
        total_duration=total_duration,
        estimated_tss=estimated_tss
    )

def demo_scenarios():
    """Demo different fatigue scenarios."""
    
    adjuster = AdvancedWorkoutAdjuster()
    planned_workout = create_example_workout()
    
    scenarios = [
        {
            "name": "Well Recovered (Low Fatigue)",
            "metrics": WorkoutMetrics(
                intensity=45,  # Low TSS
                load=50,
                rpe=2,         # Very easy RPE
                feel=5,        # Excellent feel
                duration=90,
                power=160,
                workout_type="Recovery"
            )
        },
        {
            "name": "Normal Recovery", 
            "metrics": WorkoutMetrics(
                intensity=85,  # Moderate TSS
                load=85,
                rpe=5,         # Moderate RPE
                feel=3,        # OK feel
                duration=120,
                power=200,
                workout_type="Tempo"
            )
        },
        {
            "name": "Elevated Fatigue",
            "metrics": WorkoutMetrics(
                intensity=120, # High TSS
                load=125,
                rpe=7,         # Hard RPE
                feel=2,        # Poor feel
                duration=150,
                power=250,
                workout_type="Threshold"
            )
        },
        {
            "name": "High Fatigue (Need Recovery)",
            "metrics": WorkoutMetrics(
                intensity=180, # Very high TSS
                load=175,
                rpe=9,         # Very hard RPE
                feel=1,        # Terrible feel
                duration=180,
                power=280,
                workout_type="VO2 Max"
            )
        }
    ]
    
    print("🧠 ADVANCED WORKOUT ADJUSTER - DEMO SCENARIOS")
    print("=" * 80)
    print("Original Planned Workout: 4 x 8min @ 275W (Zone 4)")
    print("TSS: {}, Duration: {} min".format(planned_workout.estimated_tss, planned_workout.total_duration))
    print("\n" + "=" * 80)
    
    for i, scenario in enumerate(scenarios, 1):
        print("\n📊 SCENARIO {}: {}".format(i, scenario["name"]))
        print("-" * 60)
        
        metrics = scenario["metrics"]
        fatigue_score = adjuster.calculate_fatigue_score(metrics)
        
        print("Previous Workout: TSS={}, RPE={}/10, Feel={}/5".format(
            metrics.intensity, metrics.rpe, metrics.feel))
        print("Fatigue Score: {}/10".format(fatigue_score))
        
        # Get adjustment factors
        intensity_factor, duration_factor, reason = adjuster._get_adjustment_factors(fatigue_score, metrics)
        
        print("Adjustments: Intensity {}%, Duration {}%".format(
            int((intensity_factor - 1) * 100), int((duration_factor - 1) * 100)))
        print("Reason: {}".format(reason))
        
        # Show adjusted intervals (only the work intervals)
        work_intervals = [interval for interval in planned_workout.intervals if interval.power > 200]
        
        print("\nInterval Adjustments:")
        for j, interval in enumerate(work_intervals, 1):
            adjusted_power = int(interval.power * intensity_factor)
            adjusted_duration = int(interval.duration * duration_factor)
            
            # Apply bounds
            adjusted_power = max(150, min(int(adjuster.ftp * 1.2), adjusted_power))
            adjusted_duration = max(1, min(30, adjusted_duration))
            
            power_change = adjusted_power - interval.power
            duration_change = adjusted_duration - interval.duration
            
            print("  {}x{}min: {}W → {}W ({:+}W), {}min → {}min ({:+}min)".format(
                j, interval.duration, interval.power, adjusted_power, power_change,
                interval.duration, adjusted_duration, duration_change))
        
        # Calculate new TSS
        adjusted_intervals = []
        for interval in planned_workout.intervals:
            if interval.power > 200:
                adjusted_power = max(150, min(int(adjuster.ftp * 1.2), int(interval.power * intensity_factor)))
                adjusted_duration = max(1, min(30, int(interval.duration * duration_factor)))
                adjusted_intervals.append(Interval(adjusted_power, adjusted_duration, interval.description))
            else:
                adjusted_intervals.append(interval)
        
        new_tss = adjuster._calculate_estimated_tss(adjusted_intervals)
        new_duration = sum(interval.duration for interval in adjusted_intervals)
        
        print("New Workout: TSS {} ({:+}), Duration {} min ({:+} min)".format(
            new_tss, new_tss - planned_workout.estimated_tss,
            new_duration, new_duration - planned_workout.total_duration))
        
        # Recommendation
        if fatigue_score >= 8:
            print("💡 Recommendation: Consider recovery ride or rest day instead")
        elif fatigue_score >= 6.5:
            print("💡 Recommendation: Reduced intensity, monitor RPE closely")
        elif fatigue_score <= 3:
            print("💡 Recommendation: Good day to push harder if feeling strong")
        else:
            print("💡 Recommendation: Execute as planned, maintain good form")
        
        print("-" * 60)
    
    print("\n🎯 KEY TAKEAWAYS:")
    print("✅ System intelligently scales intervals based on fatigue")
    print("✅ Preserves workout structure while optimizing intensity")
    print("✅ Prevents overtraining while maintaining progression")
    print("✅ Perfect for gravel race training periodization")

if __name__ == "__main__":
    demo_scenarios()
