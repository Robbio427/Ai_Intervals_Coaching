#!/usr/bin/env python3
"""
Example script demonstrating comprehensive fitness analysis for 60-mile mountainous gravel race preparation.

This script shows how to use the AthleteAnalyzer class to:
1. Load athlete data from Intervals.icu
2. Perform comprehensive fitness analysis
3. Generate gravel-specific assessments
4. Create readiness scoring
5. Generate visualization charts
6. Produce a detailed fitness report

Usage:
    python examples/gravel_race_analysis.py

Requirements:
    - INTERVALS_API_KEY environment variable set
    - INTERVALS_ATHLETE_ID environment variable set
    - Python packages: numpy, matplotlib, pandas, pyyaml, requests
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv(Path(__file__).parent.parent / ".env")

# Add the source directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ai_intervals_coach import AthleteAnalyzer, Config


def main():
    """Run comprehensive gravel race fitness analysis."""
    
    print("🚴 AI Intervals Coach - Gravel Race Fitness Analysis")
    print("=" * 60)
    
    # Check for required environment variables
    if not os.getenv('INTERVALS_API_KEY') or not os.getenv('INTERVALS_ATHLETE_ID'):
        print("❌ Missing required environment variables:")
        print("   INTERVALS_API_KEY - Your Intervals.icu API key")
        print("   INTERVALS_ATHLETE_ID - Your athlete ID from Intervals.icu")
        print("\\n💡 Create a .env file or set these environment variables to continue.")
        return
    
    try:
        # Initialize the analyzer
        print("🔧 Initializing AthleteAnalyzer...")
        config = Config()
        analyzer = AthleteAnalyzer(config)
        
        # Load data from Intervals.icu
        print("📡 Fetching data from Intervals.icu (last 90 days)...")
        analyzer.load_data(days_back=90)
        
        if not analyzer.activities:
            print("⚠️  No activities found. Check your API credentials and athlete ID.")
            return
        
        # Perform comprehensive fitness analysis
        print("🔍 Analyzing fitness level...")
        assessment = analyzer.analyze_fitness_level()
        
        # Display key metrics
        print("\\n📊 FITNESS OVERVIEW")
        print("-" * 30)
        print(f"Current CTL (Fitness): {assessment.current_ctl or 'N/A'}")
        print(f"Current ATL (Fatigue): {assessment.current_atl or 'N/A'}")
        print(f"Current TSB (Form): {assessment.current_tsb or 'N/A'}")
        print(f"Readiness Level: {assessment.readiness_level.value}")
        print(f"Form Status: {assessment.form_status}")
        
        # Display climbing analysis
        print("\\n🏔️  CLIMBING ANALYSIS")
        print("-" * 30)
        climbing = assessment.climbing_analysis
        print(f"20-min Power: {climbing.power_at_20min or 'N/A'} W")
        print(f"Power-to-Weight (20min): {climbing.power_to_weight_20min or 'N/A'} W/kg")
        print(f"Climbing Grade: {climbing.get_climbing_grade()}")
        print(f"Estimated FTP: {climbing.climbing_ftp_estimate or 'N/A'} W")
        
        # Display endurance analysis  
        print("\\n⏱️  ENDURANCE ANALYSIS")
        print("-" * 30)
        endurance = assessment.endurance_analysis
        print(f"Sub-Threshold Power: {endurance.sub_threshold_power or 'N/A'} W")
        print(f"Endurance Ratio: {endurance.endurance_ratio or 'N/A'}")
        print(f"Endurance Grade: {endurance.endurance_grade}")
        
        # Display power zone distribution
        print("\\n⚡ POWER ZONE DISTRIBUTION (Last 4 Weeks)")
        print("-" * 50)
        zones = assessment.power_zone_distribution
        from ai_intervals_coach.athlete_analyzer import PowerZone
        
        for zone in PowerZone:
            percentage = zones.get_zone_percentage(zone)
            print(f"{zone.value}: {percentage:.1f}%")
        
        # Display top training recommendations
        print("\\n🎯 TOP TRAINING RECOMMENDATIONS")
        print("-" * 40)
        for i, rec in enumerate(assessment.training_recommendations[:5], 1):
            print(f"{i}. {rec}")
        
        if len(assessment.training_recommendations) > 5:
            print(f"   ... and {len(assessment.training_recommendations) - 5} more recommendations")
        
        # Generate comprehensive report
        print("\\n📄 Generating comprehensive report...")
        report = analyzer.generate_comprehensive_report()
        
        # Save report to file
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        report_file = output_dir / "gravel_race_fitness_report.md"
        with open(report_file, 'w') as f:
            f.write(report)
        
        print(f"✅ Report saved to: {report_file}")
        
        # Generate charts if matplotlib is available
        try:
            print("📈 Generating fitness charts...")
            charts = analyzer.generate_fitness_charts(save_path=str(output_dir))
            
            if charts:
                print(f"✅ Charts saved to: {output_dir}")
                print("   - ctl_atl_tsb_chart.png")
                print("   - power_zone_distribution.png")
        except Exception as e:
            print(f"⚠️  Could not generate charts: {e}")
            print("   Install matplotlib to enable chart generation")
        
        # Summary and next steps
        print("\\n🎉 ANALYSIS COMPLETE!")
        print("-" * 30)
        print(f"Your current readiness level: {assessment.readiness_level.value}")
        
        if assessment.readiness_level.value == "Base Building Needed":
            print("🎯 Focus: Build aerobic base with consistent Zone 2 training")
        elif assessment.readiness_level.value == "Build Phase Ready":
            print("🎯 Focus: Add intensity and climbing-specific workouts")
        elif assessment.readiness_level.value == "Peak Phase Ready":
            print("🎯 Focus: Race-specific training and practice")
        else:
            print("🎯 Focus: Maintain fitness and prepare for race day")
        
        print(f"\\n📖 Full report available in: {report_file}")
        print("\\n🚴 Ready to crush that 60-mile mountainous gravel race!")
        
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        print("\\nTroubleshooting tips:")
        print("1. Check your API credentials are correct")
        print("2. Ensure you have recent training data in Intervals.icu") 
        print("3. Verify your internet connection")
        print("4. Install required dependencies: pip install numpy matplotlib pandas pyyaml requests")


if __name__ == "__main__":
    main()
