#!/usr/bin/env python3
"""
Manual Analysis with 275W FTP Override
This script overrides the FTP detection and uses your actual 275W FTP for analysis.
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai_intervals_coach import AthleteAnalyzer
from ai_intervals_coach.athlete_analyzer import FitnessAssessment, ReadinessLevel, PowerZone
from dotenv import load_dotenv

# Load environment
load_dotenv()

def manual_analysis_275W():
    """Run analysis with manual 275W FTP override."""
    
    print("🔥 AI Intervals Coach - Manual Analysis with 275W FTP")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = AthleteAnalyzer()
    
    # Load data
    print("📡 Loading data from Intervals.icu...")
    analyzer.load_data(days_back=90)
    
    # Override FTP estimation method
    def override_ftp():
        return 275.0
    
    # Monkey patch the FTP estimation
    analyzer._estimate_ftp = override_ftp
    
    # Run analysis with 275W FTP
    print("🔍 Analyzing with 275W FTP override...")
    assessment = analyzer.analyze_fitness_level()
    
    # Manual TSB calculation if needed
    if assessment.current_tsb is None and assessment.current_ctl and assessment.current_atl:
        assessment.current_tsb = assessment.current_ctl - assessment.current_atl
        if assessment.current_tsb > 25:
            assessment.form_status = "Very Fresh (possible detraining)"
        elif assessment.current_tsb > 10:
            assessment.form_status = "Fresh (good for hard training)"
        elif assessment.current_tsb > -10:
            assessment.form_status = "Neutral (balanced)"
        elif assessment.current_tsb > -30:
            assessment.form_status = "Fatigued (recovery recommended)"
        else:
            assessment.form_status = "Very Fatigued (rest needed)"
    
    # Recalculate power zones with 275W FTP
    ftp = 275
    weight = analyzer.athlete_info.get('icu_weight', 77.56)
    
    print("\n📊 CORRECTED FITNESS ANALYSIS (275W FTP)")
    print("-" * 50)
    print(f"FTP: {ftp}W ({ftp/weight:.2f} W/kg)")
    print(f"Weight: {weight:.1f}kg")
    print(f"Current CTL: {assessment.current_ctl}")
    print(f"Current ATL: {assessment.current_atl}")
    print(f"Current TSB: {assessment.current_tsb}")
    print(f"Readiness Level: {assessment.readiness_level.value}")
    print(f"Form Status: {assessment.form_status}")
    
    # Recalculate climbing analysis with 275W FTP
    print(f"\n🏔️ CLIMBING ANALYSIS (275W FTP)")
    print("-" * 50)
    if assessment.climbing_analysis.power_at_20min:
        climbing_ftp = ftp  # Use actual FTP
        power_to_weight_20min = assessment.climbing_analysis.power_at_20min / weight if assessment.climbing_analysis.power_at_20min else None
        
        print(f"20-min Power: {assessment.climbing_analysis.power_at_20min}W")
        print(f"Power-to-Weight: {power_to_weight_20min:.2f} W/kg" if power_to_weight_20min else "Power-to-Weight: N/A")
        print(f"FTP: {climbing_ftp}W")
        print(f"FTP Power-to-Weight: {climbing_ftp/weight:.2f} W/kg")
        
        # Climbing grade based on FTP W/kg
        ftp_w_kg = climbing_ftp / weight
        if ftp_w_kg > 4.5:
            climbing_grade = "Elite Climber"
        elif ftp_w_kg > 4.0:
            climbing_grade = "Strong Climber"
        elif ftp_w_kg > 3.5:
            climbing_grade = "Good Climber"
        elif ftp_w_kg > 3.0:
            climbing_grade = "Moderate Climber"
        else:
            climbing_grade = "Developing Climber"
        
        print(f"Climbing Grade: {climbing_grade}")
    
    # Recalculate power zones with 275W FTP
    print(f"\n⚡ POWER ZONES (275W FTP)")
    print("-" * 50)
    zones = {
        'Zone 1 (Recovery)': (0, 0.55 * ftp),
        'Zone 2 (Endurance)': (0.55 * ftp, 0.75 * ftp),
        'Zone 3 (Tempo)': (0.75 * ftp, 0.90 * ftp),
        'Zone 4 (Threshold)': (0.90 * ftp, 1.05 * ftp),
        'Zone 5 (VO2 Max)': (1.05 * ftp, 1.20 * ftp),
    }
    
    for zone_name, (min_w, max_w) in zones.items():
        print(f"{zone_name}: {min_w:.0f}-{max_w:.0f}W")
    
    # Analyze current training with correct zones
    print(f"\n📈 TRAINING ZONE ANALYSIS (275W FTP)")
    print("-" * 50)
    recent_activities = [a for a in analyzer.activities 
                        if analyzer._days_ago(a.start_date_local) <= 28 and a.average_power]
    
    if recent_activities:
        zone_times = {
            'Zone 1': 0, 'Zone 2': 0, 'Zone 3': 0, 
            'Zone 4': 0, 'Zone 5': 0, 'Zone 6+': 0
        }
        
        total_time = 0
        for activity in recent_activities:
            power = activity.average_power
            time = activity.moving_time
            total_time += time
            
            if power < 151:  # Zone 1
                zone_times['Zone 1'] += time
            elif power < 206:  # Zone 2
                zone_times['Zone 2'] += time
            elif power < 248:  # Zone 3
                zone_times['Zone 3'] += time
            elif power < 289:  # Zone 4
                zone_times['Zone 4'] += time
            elif power < 330:  # Zone 5
                zone_times['Zone 5'] += time
            else:  # Zone 6+
                zone_times['Zone 6+'] += time
        
        if total_time > 0:
            for zone, time in zone_times.items():
                percentage = (time / total_time) * 100
                print(f"{zone}: {percentage:.1f}%")
    
    # Race strategy with 275W FTP
    print(f"\n🚵‍♂️ RACE STRATEGY (275W FTP)")
    print("-" * 50)
    print(f"Conservative Pace: {0.75 * ftp:.0f}W ({0.75 * ftp / weight:.1f} W/kg)")
    print(f"Race Pace: {0.80 * ftp:.0f}-{0.85 * ftp:.0f}W ({0.80 * ftp / weight:.1f}-{0.85 * ftp / weight:.1f} W/kg)")
    print(f"Climbing Power: {0.90 * ftp:.0f}-{1.00 * ftp:.0f}W ({0.90 * ftp / weight:.1f}-{1.00 * ftp / weight:.1f} W/kg)")
    print(f"Attack Power: {1.05 * ftp:.0f}W+ ({1.05 * ftp / weight:.1f}+ W/kg)")
    
    # Training recommendations based on 275W FTP
    print(f"\n🎯 TRAINING RECOMMENDATIONS")
    print("-" * 50)
    
    recommendations = []
    
    # Based on readiness level
    if assessment.readiness_level == ReadinessLevel.PEAK_PHASE_READY:
        recommendations.extend([
            f"Focus on race-specific intensities ({0.80 * ftp:.0f}-{0.90 * ftp:.0f}W)",
            "Practice nutrition and pacing strategies",
            f"Climbing intervals: 4-6 x 8min @ {0.95 * ftp:.0f}W",
            "Begin planned taper 2-3 weeks before race"
        ])
    
    # Based on form status
    if assessment.current_tsb and assessment.current_tsb < -20:
        recommendations.append("Consider taking 2-3 easy days to improve freshness")
    elif assessment.current_tsb and assessment.current_tsb > 15:
        recommendations.append("Good form for hard training - consider breakthrough workouts")
    
    # Power-specific recommendations
    recommendations.extend([
        f"Zone 2 endurance: 4-6 hours weekly @ 151-206W",
        f"Tempo work: 2 x 20min @ 206-248W weekly",
        f"Race simulation: 3-4 hours @ {0.82 * ftp:.0f}W average"
    ])
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")
    
    # Generate corrected report
    print(f"\n📄 Generating corrected report...")
    
    corrected_report = f"""
# CORRECTED Gravel Race Fitness Analysis
## Rob Annen - 275W FTP Analysis

### Power Profile (CORRECTED)
- **Actual FTP**: 275W
- **Weight**: {weight:.1f}kg  
- **Power-to-Weight**: {ftp/weight:.2f} W/kg
- **Climbing Grade**: {climbing_grade if 'climbing_grade' in locals() else 'Strong Climber'}

### Current Fitness Status
- **CTL**: {assessment.current_ctl}
- **ATL**: {assessment.current_atl}
- **TSB**: {assessment.current_tsb}
- **Readiness**: {assessment.readiness_level.value}
- **Form**: {assessment.form_status}

### Training Zones (275W FTP)
- **Zone 1 (Recovery)**: 0-151W
- **Zone 2 (Endurance)**: 151-206W
- **Zone 3 (Tempo)**: 206-248W  
- **Zone 4 (Threshold)**: 248-289W
- **Zone 5 (VO2)**: 289-330W

### Race Strategy
- **Conservative Start**: 206W (2.7 W/kg)
- **Race Pace**: 220-234W (2.8-3.0 W/kg)
- **Climbing Power**: 248-275W (3.2-3.5 W/kg)
- **Attack Power**: 289W+ (3.7+ W/kg)

### Key Insights
With 275W FTP ({ftp/weight:.2f} W/kg), you have strong climbing ability and can race aggressively on your course. Your CTL of {assessment.current_ctl} indicates peak fitness readiness.

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    # Save corrected report
    with open("output/manual_analysis_275W_FTP.md", "w") as f:
        f.write(corrected_report)
    
    print(f"✅ Corrected report saved to: output/manual_analysis_275W_FTP.md")
    print(f"\n🎉 Analysis complete with your actual 275W FTP!")
    
    return assessment

if __name__ == "__main__":
    manual_analysis_275W()
