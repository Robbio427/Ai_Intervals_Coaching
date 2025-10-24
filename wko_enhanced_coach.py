#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WKO-Enhanced AI Intervals Coach
Integrates Tim Cusick's WKO training methodology with Claude AI coaching.

Key WKO Principles Implemented:
1. Power Duration Curve Testing Protocols
2. Capacity vs Power Balance Assessment
3. Progressive Overload with Ramp Rate Management
4. Phase-Appropriate Training Modalities
5. Tim Cusick's Periodization Methodology

Usage:
    python wko_enhanced_coach.py [--activity-id ID] [--enable-wko-analysis]
"""

import sys
import os
from datetime import datetime, timedelta

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Periodization Planner"))

try:
    from master_claude_coach import MasterClaudeCoach
    from unified_periodization import UnifiedPeriodization, TrainingPhase, EventType, PeriodizationPhilosophy
    from dotenv import load_dotenv
    load_dotenv()
except ImportError as e:
    print(f"[ERROR] Import failed: {e}")
    print("[WARNING] Some functionality may be limited")

class WKOEnhancedCoach(MasterClaudeCoach):
    """Enhanced AI coach that integrates WKO training methodology."""

    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0"):
        super().__init__(intervals_api_key, anthropic_api_key, athlete_id)

        # Initialize WKO periodization system
        self.wko_planner = UnifiedPeriodization(
            athlete_ftp=self.ftp,
            base_weekly_tss=600,
            philosophy=PeriodizationPhilosophy.HYBRID,
            enable_adaptive_deload=True,
            intervals_api_key=intervals_api_key,
            athlete_id=athlete_id
        )

        # WKO-specific tracking
        self.current_training_phase = TrainingPhase.BASE_2  # Default
        self.last_power_curve_update = None
        self.capacity_power_assessment = None

        print("[WKO] Initialized WKO-Enhanced AI Coach")
        print(f"[WKO] Power curve integration: {'✓' if intervals_api_key else '✗'}")

    def analyze_workout_with_wko_insights(self, activity_id=None):
        """Comprehensive workout analysis with WKO methodology integration."""

        print("\n[WKO] WKO-ENHANCED WORKOUT ANALYSIS")
        print("=" * 60)

        # Step 1: Get comprehensive workout data (from parent class)
        comprehensive_data = self.get_comprehensive_workout_data(activity_id)
        if not comprehensive_data:
            print("[ERROR] Could not fetch workout data")
            return None

        activity = comprehensive_data['activity']
        print(f"[SUCCESS] Analyzing workout: {activity['name']}")

        # Step 2: WKO Power Curve Analysis
        print("\n[WKO] STEP 1: Power Duration Curve Analysis")
        power_curve_analysis = self._analyze_power_curve_performance(activity, comprehensive_data)

        # Step 3: Capacity vs Power Assessment
        print("\n[WKO] STEP 2: Capacity vs Power Balance Assessment")
        self.capacity_power_assessment = self.wko_planner.assess_capacity_vs_power_balance()
        self._display_capacity_power_assessment()

        # Step 4: Training Phase Analysis
        print("\n[WKO] STEP 3: Training Phase & Periodization Analysis")
        phase_analysis = self._analyze_current_training_phase(comprehensive_data)

        # Step 5: WKO Testing Recommendations
        print("\n[WKO] STEP 4: WKO Testing Protocol Recommendations")
        testing_recommendations = self._generate_wko_testing_recommendations()

        # Step 6: Enhanced Claude Analysis with WKO Context
        print("\n[WKO] STEP 5: Claude AI Analysis with WKO Methodology")
        wko_enhanced_data = self._prepare_wko_enhanced_data_for_claude(
            comprehensive_data, power_curve_analysis, self.capacity_power_assessment,
            phase_analysis, testing_recommendations
        )

        claude_analysis = self._get_wko_enhanced_claude_analysis(wko_enhanced_data)

        # Display comprehensive results
        self._display_wko_enhanced_results(claude_analysis)

        # Save detailed WKO report
        self._save_wko_enhanced_report(comprehensive_data, power_curve_analysis,
                                     self.capacity_power_assessment, claude_analysis)

        return {
            'workout_data': comprehensive_data,
            'power_curve_analysis': power_curve_analysis,
            'capacity_power_assessment': self.capacity_power_assessment,
            'phase_analysis': phase_analysis,
            'testing_recommendations': testing_recommendations,
            'claude_analysis': claude_analysis
        }

    def _analyze_power_curve_performance(self, activity, comprehensive_data):
        """Analyze workout performance against 84-day power curve."""

        analysis = {
            'power_curve_available': bool(self.wko_planner.power_curve_84d),
            'key_duration_performance': {},
            'curve_adherence': 'unknown',
            'testing_opportunities': []
        }

        if self.wko_planner.power_curve_84d:
            # Compare workout peaks to power curve expectations
            workout_power = activity.get('icu_weighted_avg_watts', 0)
            workout_duration_minutes = activity.get('moving_time', 0) // 60

            # Get expected power for workout duration
            if workout_duration_minutes >= 60:
                expected_power = self.wko_planner.get_power_for_duration("60min")
                duration_label = "60min"
            elif workout_duration_minutes >= 20:
                expected_power = self.wko_planner.get_power_for_duration("20min")
                duration_label = "20min"
            elif workout_duration_minutes >= 5:
                expected_power = self.wko_planner.get_power_for_duration("5min")
                duration_label = "5min"
            else:
                expected_power = self.wko_planner.get_power_for_duration("1min")
                duration_label = "1min"

            performance_ratio = workout_power / expected_power if expected_power > 0 else 0

            analysis['key_duration_performance'] = {
                'workout_duration_min': workout_duration_minutes,
                'workout_power': workout_power,
                'expected_power': expected_power,
                'performance_ratio': performance_ratio,
                'duration_label': duration_label
            }

            # Assess curve adherence
            if performance_ratio >= 1.02:
                analysis['curve_adherence'] = 'above_curve'
                analysis['testing_opportunities'].append(f"Consider updating {duration_label} power curve - performed above expectation")
            elif performance_ratio >= 0.95:
                analysis['curve_adherence'] = 'on_curve'
            else:
                analysis['curve_adherence'] = 'below_curve'

        print(f"   [POWER] Curve Status: {'Available' if analysis['power_curve_available'] else 'Using FTP estimates'}")
        if analysis['key_duration_performance']:
            perf = analysis['key_duration_performance']
            print(f"   [ANALYSIS] {perf['duration_label']}: {perf['workout_power']}w vs {perf['expected_power']}w expected ({perf['performance_ratio']:.2f}x)")

        return analysis

    def _display_capacity_power_assessment(self):
        """Display capacity vs power assessment results."""

        if not self.capacity_power_assessment:
            return

        assessment = self.capacity_power_assessment
        print(f"   [BALANCE] Type: {assessment['balance_type']}")
        print(f"   [CAPACITY] Aerobic Capacity Score: {assessment['aerobic_capacity_score']}/10")
        print(f"   [POWER] Anaerobic Power Score: {assessment['anaerobic_power_score']}/10")
        print(f"   [FOCUS] {assessment['training_recommendation']}")

    def _analyze_current_training_phase(self, comprehensive_data):
        """Analyze current training phase based on recent training and upcoming races."""

        upcoming_races = comprehensive_data.get('upcoming_races', [])
        recent_activities = comprehensive_data.get('recent_activities', [])

        # Determine training phase based on race timeline
        if upcoming_races:
            race_date = upcoming_races[0].get('start_date_local', '')[:10]
            try:
                race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                days_to_race = (race_datetime - datetime.now()).days

                if days_to_race <= 14:
                    self.current_training_phase = TrainingPhase.PEAK
                elif days_to_race <= 42:
                    self.current_training_phase = TrainingPhase.BUILD_2
                elif days_to_race <= 84:
                    self.current_training_phase = TrainingPhase.BUILD_1
                else:
                    self.current_training_phase = TrainingPhase.BASE_3

            except ValueError:
                self.current_training_phase = TrainingPhase.BASE_2

        # Get phase-specific parameters from WKO system
        phase_params = self.wko_planner.get_phase_parameters(self.current_training_phase)

        analysis = {
            'current_phase': self.current_training_phase,
            'phase_philosophy': self.wko_planner.set_philosophy_for_phase(self.current_training_phase),
            'phase_params': phase_params,
            'days_to_race': days_to_race if upcoming_races else None,
            'race_context': bool(upcoming_races)
        }

        print(f"   [PHASE] Current Phase: {self.current_training_phase.value.replace('_', ' ').title()}")
        print(f"   [PHILOSOPHY] Training Philosophy: {analysis['phase_philosophy'].value.title()}")
        if analysis['days_to_race']:
            print(f"   [RACE] Days to A-Race: {analysis['days_to_race']}")

        return analysis

    def _generate_wko_testing_recommendations(self):
        """Generate WKO testing protocol recommendations."""

        # Check if structured testing is recommended
        if not self.last_power_curve_update or \
           (datetime.now() - self.last_power_curve_update).days > 90:

            # Recommend comprehensive testing
            testing_protocol = self.wko_planner.generate_wko_testing_protocol("comprehensive")
        else:
            # Recommend maintenance testing
            testing_protocol = self.wko_planner.generate_wko_testing_protocol("maintenance")

        print(f"   [TESTING] Recommended: {testing_protocol['protocol_name']}")
        if 'total_days' in testing_protocol:
            print(f"   [SCHEDULE] Duration: {testing_protocol['total_days']} days")

        return testing_protocol

    def _prepare_wko_enhanced_data_for_claude(self, comprehensive_data, power_curve_analysis,
                                            capacity_power_assessment, phase_analysis, testing_recommendations):
        """Prepare comprehensive data with WKO methodology context for Claude."""

        # Get base data from parent class
        base_data = self.prepare_comprehensive_data_for_claude(comprehensive_data)

        # Add WKO-specific analysis
        wko_context = f"""

WKO TRAINING METHODOLOGY ANALYSIS:
==================================

POWER DURATION CURVE ANALYSIS:
- 84-day Power Curve: {'✓ Available' if power_curve_analysis['power_curve_available'] else '✗ Using FTP estimates'}
- Workout Performance vs Curve: {power_curve_analysis.get('curve_adherence', 'unknown')}"""

        if power_curve_analysis.get('key_duration_performance'):
            perf = power_curve_analysis['key_duration_performance']
            wko_context += f"""
- {perf['duration_label']} Performance: {perf['workout_power']}w vs {perf['expected_power']}w expected ({perf['performance_ratio']:.2f}x)"""

        wko_context += f"""

CAPACITY vs POWER ASSESSMENT (Tim Cusick Methodology):
- Balance Type: {capacity_power_assessment['balance_type']}
- Aerobic Capacity Score: {capacity_power_assessment['aerobic_capacity_score']}/10
- Anaerobic Power Score: {capacity_power_assessment['anaerobic_power_score']}/10
- Training Focus: {capacity_power_assessment['training_recommendation']}

PERIODIZATION ANALYSIS:
- Current Training Phase: {phase_analysis['current_phase'].value.replace('_', ' ').title()}
- Training Philosophy: {phase_analysis['phase_philosophy'].value.title()}
- Adaptation Focus: {phase_analysis['phase_params'].adaptation_focus}"""

        if phase_analysis.get('days_to_race'):
            wko_context += f"""
- Days to A-Race: {phase_analysis['days_to_race']} (Race-aware periodization active)"""

        wko_context += f"""

WKO TESTING RECOMMENDATIONS:
- Protocol: {testing_recommendations['protocol_name']}
- Purpose: Maintain accurate power duration curve for optimal training prescription"""

        return base_data + wko_context

    def _get_wko_enhanced_claude_analysis(self, wko_enhanced_data):
        """Get Claude analysis with WKO methodology context."""

        wko_coaching_prompt = f"""You are an expert cycling coach with deep knowledge of WKO training methodology,
Tim Cusick's periodization approach, and power duration curve analysis. You have access to comprehensive
workout data enhanced with WKO-specific insights.

KEY WKO PRINCIPLES TO APPLY:
1. Power Duration Curve Testing - Use structured and unstructured testing protocols
2. Capacity vs Power Balance - Assess and train based on athlete's profile
3. Progressive Overload - Volume AND time-in-zone progression with appropriate recovery
4. Periodization Philosophy - Match training modality to current phase
5. Ramp Rate Management - Monitor training load progression carefully

COMPREHENSIVE WKO-ENHANCED WORKOUT DATA:
{wko_enhanced_data}

Provide a comprehensive analysis following this structure:

[WKO] POWER DURATION CURVE ASSESSMENT
===================================
[Analyze performance against power curve, testing opportunities, model accuracy]

[WKO] CAPACITY vs POWER BALANCE ANALYSIS
=======================================
[Assess current balance and training implications based on Tim Cusick's methodology]

[WKO] PERIODIZATION & PHASE ANALYSIS
==================================
[Evaluate current training phase, philosophy alignment, and progression strategy]

[WKO] TRAINING LOAD & RAMP RATE ANALYSIS
======================================
[Assess volume progression, recovery balance, and overload management]

[WKO] INTEGRATED COACHING RECOMMENDATIONS
=======================================
[Specific recommendations combining WKO methodology with workout feedback]
- Immediate recovery needs (next 24-48 hours)
- Next training sessions (power targets, durations, zone focus)
- Weekly training adjustments
- Testing protocol recommendations
- Medium-term periodization adjustments

[WKO] RACE PREPARATION STRATEGY (if applicable)
=============================================
[Race-specific recommendations based on WKO peaking methodology]

Use Tim Cusick's terminology and concepts throughout. Be specific with power targets,
durations, and training zones based on the athlete's 84-day power curve data."""

        # Use parent class method to get Claude response
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.anthropic_api_key,
            "anthropic-version": "2023-06-01"
        }

        data = {
            "model": "claude-3-7-sonnet-20250219",
            "max_tokens": 3500,
            "temperature": 0.3,
            "messages": [{
                "role": "user",
                "content": wko_coaching_prompt
            }]
        }

        try:
            import requests
            response = requests.post(self.claude_api_url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result["content"][0]["text"]
        except Exception as e:
            return f"[ERROR] Error getting WKO-enhanced Claude analysis: {e}"

    def _display_wko_enhanced_results(self, claude_analysis):
        """Display comprehensive WKO-enhanced analysis results."""

        print("\n" + "=" * 80)
        print("[WKO] WKO-ENHANCED AI COACHING ANALYSIS")
        print("=" * 80)
        print(claude_analysis)
        print("=" * 80)

    def _save_wko_enhanced_report(self, comprehensive_data, power_curve_analysis,
                                capacity_power_assessment, claude_analysis):
        """Save comprehensive WKO-enhanced coaching report."""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"wko_enhanced_analysis_{timestamp}.txt"

        with open(filename, 'w') as f:
            f.write("WKO-ENHANCED AI INTERVALS COACH - COMPREHENSIVE ANALYSIS\n")
            f.write("=" * 65 + "\n\n")
            f.write(f"Workout: {comprehensive_data['activity']['name']}\n")
            f.write(f"Date: {comprehensive_data['activity']['start_date_local'][:10]}\n")
            f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")

            f.write("WKO METHODOLOGY INTEGRATION:\n")
            f.write("✓ Power Duration Curve Analysis\n")
            f.write("✓ Capacity vs Power Assessment\n")
            f.write("✓ Tim Cusick Periodization Principles\n")
            f.write("✓ Progressive Overload with Recovery Balance\n")
            f.write("✓ Phase-Appropriate Training Modalities\n\n")

            f.write("POWER CURVE ANALYSIS:\n")
            f.write(f"- Curve Available: {power_curve_analysis['power_curve_available']}\n")
            f.write(f"- Performance vs Curve: {power_curve_analysis.get('curve_adherence', 'unknown')}\n")
            if power_curve_analysis.get('key_duration_performance'):
                perf = power_curve_analysis['key_duration_performance']
                f.write(f"- {perf['duration_label']}: {perf['workout_power']}w vs {perf['expected_power']}w ({perf['performance_ratio']:.2f}x)\n")
            f.write("\n")

            f.write("CAPACITY vs POWER ASSESSMENT:\n")
            f.write(f"- Balance Type: {capacity_power_assessment['balance_type']}\n")
            f.write(f"- Aerobic Capacity: {capacity_power_assessment['aerobic_capacity_score']}/10\n")
            f.write(f"- Anaerobic Power: {capacity_power_assessment['anaerobic_power_score']}/10\n")
            f.write(f"- Focus: {capacity_power_assessment['training_recommendation']}\n\n")

            f.write("WKO-ENHANCED CLAUDE ANALYSIS:\n")
            f.write("-" * 40 + "\n")
            f.write(claude_analysis)

        print(f"\n[WKO] Complete WKO-enhanced report saved to: {filename}")

def main():
    import argparse

    parser = argparse.ArgumentParser(description='WKO-Enhanced AI Intervals Coach')
    parser.add_argument('--activity-id', help='Specific activity ID to analyze')
    parser.add_argument('--intervals-key', help='Intervals.icu API key')
    parser.add_argument('--claude-key', help='Anthropic/Claude API key')

    args = parser.parse_args()

    # Get API keys
    intervals_key = args.intervals_key or os.getenv('INTERVALS_API_KEY')
    claude_key = args.claude_key or os.getenv('ANTHROPIC_API_KEY')

    if not intervals_key:
        print("[ERROR] Intervals.icu API key required for WKO integration")
        print("Set INTERVALS_API_KEY env var or use --intervals-key")
        sys.exit(1)

    if not claude_key:
        print("[ERROR] Claude/Anthropic API key required")
        print("Set ANTHROPIC_API_KEY env var or use --claude-key")
        sys.exit(1)

    # Initialize WKO-Enhanced Coach
    coach = WKOEnhancedCoach(intervals_key, claude_key)

    # Run comprehensive analysis
    coach.analyze_workout_with_wko_insights(args.activity_id)

if __name__ == "__main__":
    main()