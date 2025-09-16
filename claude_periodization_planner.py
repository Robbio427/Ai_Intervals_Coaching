#!/usr/bin/env python3
"""
Enhanced Claude AI Training Plan Adjuster with Periodization Integration
Combines comprehensive workout analysis with periodization-aware coaching recommendations.

Usage:
    python claude_periodization_planner.py [--activity-id ID] [--days-ahead 7] [--phase BASE_3] [--philosophy HYBRID]
"""

import requests
import json
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import argparse
import re

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

try:
    from ai_intervals_coach import IntervalsClient
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  Some imports not available - basic functionality will still work")

from master_claude_coach import MasterClaudeCoach
from enhanced_periodization_py36 import EnhancedPeriodization, PeriodizationPhilosophy, CoachingApproach

class ClaudePeriodizationPlanner(MasterClaudeCoach):
    """Enhanced Claude coach with periodization-aware training plan adjustments."""
    
    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0",
                 athlete_ftp: int = 275, base_weekly_tss: int = 350, 
                 philosophy: PeriodizationPhilosophy = PeriodizationPhilosophy.HYBRID):
        super().__init__(intervals_api_key, anthropic_api_key, athlete_id)
        
        # Initialize periodization system
        self.periodization = EnhancedPeriodization(
            athlete_ftp=athlete_ftp,
            base_weekly_tss=base_weekly_tss,
            philosophy=philosophy,
            coaching_approach=CoachingApproach.TRADITIONAL_PERIODIZATION
        )
        
        self.athlete_ftp = athlete_ftp
        self.current_phase = None  # Will be set based on goals or user input
    
    def set_current_phase(self, phase_name: str):
        """Set the current training phase for periodization context."""
        try:
            # Map string phase names to enum values
            phase_mapping = {
                'BASE_1': self.periodization.TrainingPhase.BASE_1,
                'BASE_2': self.periodization.TrainingPhase.BASE_2, 
                'BASE_3': self.periodization.TrainingPhase.BASE_3,
                'BUILD_1': self.periodization.TrainingPhase.BUILD_1,
                'BUILD_2': self.periodization.TrainingPhase.BUILD_2,
                'PEAK': self.periodization.TrainingPhase.PEAK,
                'RECOVERY': self.periodization.TrainingPhase.RECOVERY,
                'MAINTENANCE': self.periodization.TrainingPhase.MAINTENANCE
            }
            
            if phase_name.upper() in phase_mapping:
                self.current_phase = phase_mapping[phase_name.upper()]
                print(f"✅ Set training phase to: {self.current_phase.value}")
            else:
                print(f"⚠️  Unknown phase '{phase_name}', using BASE_3 as default")
                self.current_phase = self.periodization.TrainingPhase.BASE_3
                
        except Exception as e:
            print(f"⚠️  Error setting phase: {e}, using BASE_3 as default")
            self.current_phase = self.periodization.TrainingPhase.BASE_3
    
    def get_planned_workouts_extended(self, days_ahead: int = 7) -> List[Dict]:
        """Get detailed planned workouts for the next N days."""
        today = datetime.now()
        future = today + timedelta(days=days_ahead)
        
        url = f"{self.base_url}/athlete/{self.athlete_id}/events"
        params = {
            "oldest": today.strftime("%Y-%m-%d"),
            "newest": future.strftime("%Y-%m-%d")
        }
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            events = response.json()
            
            workouts = []
            for event in events:
                if event.get('category') == 'WORKOUT':
                    # Get detailed workout info
                    detailed_workout = self.get_detailed_workout(event['id'])
                    if detailed_workout:
                        workouts.append(detailed_workout)
                    else:
                        workouts.append(event)
            
            return workouts
        except requests.RequestException as e:
            print(f"Error fetching planned workouts: {e}")
            return []
    
    def get_detailed_workout(self, workout_id: str) -> Optional[Dict]:
        """Get detailed workout information including structure."""
        url = f"{self.base_url}/athlete/{self.athlete_id}/events/{workout_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching detailed workout {workout_id}: {e}")
            return None
    
    def get_periodization_enhanced_claude_analysis(self, analysis_data: str, planned_workouts: List[Dict]) -> str:
        """Get Claude's training plan adjustments with periodization context."""
        
        # Get periodization context
        if not self.current_phase:
            self.current_phase = self.periodization.TrainingPhase.BASE_3  # Default
        
        periodization_context = self.periodization.get_coaching_context_for_claude(self.current_phase)
        workout_prescription = self.periodization.generate_workout_prescription(self.current_phase)
        
        # Format planned workouts for Claude
        planned_workouts_text = ""
        for i, workout in enumerate(planned_workouts, 1):
            date = workout['start_date_local'][:10]
            name = workout.get('name', 'Unnamed')
            tss = workout.get('icu_training_load', 'Unknown')
            description = workout.get('description', 'No description')[:100]
            
            planned_workouts_text += f"""
WORKOUT {i}:
- Date: {date}
- Name: {name}
- Planned TSS: {tss}
- Description: {description}"""
        
        # Extract comment analysis for emphasis
        comment_emphasis = ""
        if "COMMENT ANALYSIS:" in analysis_data:
            comment_start = analysis_data.find("COMMENT ANALYSIS:")
            comment_end = analysis_data.find("\n\nRULE-BASED COACHING INSIGHTS:", comment_start)
            if comment_end > comment_start:
                comment_section = analysis_data[comment_start:comment_end]
                comment_emphasis = f"\n\n🗣️ CRITICAL: PAY SPECIAL ATTENTION TO WORKOUT COMMENTS:\n{comment_section}\n"
        
        # Enhanced planning prompt with periodization
        planning_prompt = f"""You are an expert cycling coach with deep training periodization knowledge. Based on your comprehensive analysis of the athlete's recent workout and current state, provide specific training plan adjustments that align with their current periodization phase.

CRITICAL COACHING PRINCIPLES:
1. Respect the current periodization phase and its specific adaptation goals
2. Balance immediate recovery needs with PROGRESSIVE OVERLOAD for continued fitness development
3. Pay special attention to subjective feedback in workout comments
4. Maintain appropriate intensity distribution for the current training phase
5. Support the weekly progression rate specified for this phase

{periodization_context}

CURRENT PHASE WORKOUT PRESCRIPTION:
Weekly TSS Target: {workout_prescription['weekly_tss']}
Total Training Hours: {workout_prescription['total_hours']}
Philosophy: {workout_prescription['philosophy']}
Adaptation Focus: {workout_prescription['adaptation_focus']}

INTENSITY DISTRIBUTION TARGETS:
- Zone 1 (Recovery): {workout_prescription['intensity_distribution']['zone_1']}
- Zone 2 (Aerobic): {workout_prescription['intensity_distribution']['zone_2']}
- Zone 3 (Tempo): {workout_prescription['intensity_distribution']['zone_3']}
- Zone 4 (Threshold): {workout_prescription['intensity_distribution']['zone_4']}
- Zone 5+ (VO2max+): {workout_prescription['intensity_distribution']['zone_5_plus']}

RECOMMENDED WORKOUT TYPES FOR THIS PHASE:
{chr(10).join(f"- {workout['name']}: {workout['description']}" for workout in workout_prescription['key_workouts'])}

PREVIOUS COMPREHENSIVE ANALYSIS:
{analysis_data}{comment_emphasis}

CURRENT PLANNED WORKOUTS (Next 7 days):
{planned_workouts_text}

Based on your comprehensive analysis above, provide SPECIFIC training plan modifications that align with the current periodization phase. Consider the following:

1. Does the current plan align with the target intensity distribution?
2. Are the planned workouts appropriate for the adaptation focus?
3. Does the weekly TSS target match the phase requirements?
4. How do workout comments influence periodization-aware adjustments?

🔄 PERIODIZATION-ALIGNED TRAINING PLAN ADJUSTMENTS
=================================================

For EACH planned workout above, provide specific modifications following this format:

**WORKOUT 1 - [Date] - [Current Name]:**
- Modification: [KEEP AS-IS / REDUCE INTENSITY / REDUCE VOLUME / REPLACE / CANCEL]
- New TSS Target: [Number] (from [original])
- Intensity Changes: [Specific power/zone adjustments]
- Volume Changes: [Duration modifications]  
- Workout Type: [Recovery/Endurance/Tempo/Threshold/VO2/etc.]
- Periodization Alignment: [How this aligns with current phase goals]
- Zone Distribution Impact: [How this affects weekly zone distribution]
- Progressive Element: [How this contributes to phase-specific adaptation]
- Comment Influence: [How workout comments influenced this decision]
- Rationale: [Why this change based on analysis and periodization context]

IMPORTANT: Use exactly these modification types: KEEP AS-IS, REDUCE INTENSITY, REDUCE VOLUME, REPLACE, or CANCEL

**WORKOUT 2 - [Date] - [Current Name]:**
[Same format...]

🎯 PERIODIZATION-ALIGNED WEEKLY ADJUSTMENTS
==========================================
- Target Weekly TSS: [Number] (aligned with phase target of {workout_prescription['weekly_tss']})
- Actual vs Target Zone Distribution: [Compare planned vs phase targets]
- Phase Progression Status: [On track / Behind / Ahead of phase goals]
- Key Priority Sessions: [Which workouts support phase adaptation focus]
- Recovery Requirements: [Specific to current phase recovery emphasis: {workout_prescription['recovery_emphasis']}]

📈 PHASE-SPECIFIC PROGRESSIVE OVERLOAD STRATEGY
=============================================
- Current Phase Focus: {workout_prescription['adaptation_focus']}
- Fitness Development Priority: [Primary adaptation being targeted]
- Progressive Elements Maintained: [How training stimulus supports phase goals]
- Volume/Intensity Balance: [Alignment with phase progression rate]
- Zone Distribution Optimization: [How to better align with phase targets]
- Next Week Preparation: [Setting up for continued phase progression]

📅 PERIODIZATION STATUS & RECOMMENDATIONS  
=========================================
- Current Phase: {self.current_phase.value if self.current_phase else 'Unknown'} ({workout_prescription['philosophy']} approach)
- Phase Duration Remaining: [Estimate based on typical phase length]
- Adaptation Timeline: [When athlete should be ready for next phase]
- Phase Transition Readiness: [Signs to look for before advancing]

💬 COMMENT-DRIVEN PERIODIZATION INSIGHTS
========================================
[Summarize how workout comments align with or contradict phase expectations]
- Subjective Fatigue vs Phase Recovery Emphasis: [Analysis]
- Motivation Alignment with Phase Goals: [Assessment] 
- Physical Readiness for Phase Workouts: [Evaluation]

⚠️ PERIODIZATION-CRITICAL MODIFICATIONS
======================================
[Any urgent changes needed based on phase misalignment or comment insights]

🔧 PHASE-SPECIFIC WORKOUT PRESCRIPTIONS
======================================
[For any workouts marked as REPLACE, provide detailed new workout structure aligned with phase]

Example phase-appropriate workouts:
{chr(10).join(f"- {workout['name']}: {workout['structure']}" for workout in workout_prescription['key_workouts'])}

Be specific with power targets, durations, and training zones. Reference the athlete's FTP of {self.athlete_ftp}W for all recommendations.

IMPORTANT: For workout structures, use this exact format for easy copy/paste into intervals.icu:
- 25m 180-220w (25 minutes at 180-220 watts)
- 8m 275w (8 minutes at 275 watts)  
- 4m 100w (4 minutes at 100 watts)

For repetitions, use:
4x
- 8m 275w
- 4m 100w

Use watts (not % FTP) and lowercase 'm' for minutes, lowercase 'w' for watts."""

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.anthropic_api_key,
            "anthropic-version": "2023-06-01"
        }

        data = {
            "model": "claude-3-sonnet-20240229",
            "max_tokens": 4000,
            "messages": [
                {"role": "user", "content": planning_prompt}
            ]
        }

        try:
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=data
            )
            response.raise_for_status()
            
            result = response.json()
            return result["content"][0]["text"]
            
        except requests.RequestException as e:
            print(f"Error calling Claude API: {e}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            return f"Error getting Claude analysis: {str(e)}"
    
    def run_periodization_enhanced_planning(self, activity_id: Optional[str] = None, 
                                          days_ahead: int = 7, apply_changes: bool = False) -> None:
        """Run complete periodization-enhanced training plan adjustment."""
        
        print("🎯 PERIODIZATION-ENHANCED CLAUDE AI TRAINING PLANNER")
        print("=" * 70)
        print("Analyzing current state with periodization context...")
        
        if not self.current_phase:
            print("⚠️  No training phase set, using BASE_3 as default")
            self.current_phase = self.periodization.TrainingPhase.BASE_3
        
        # Show current periodization settings
        prescription = self.periodization.generate_workout_prescription(self.current_phase)
        print(f"\n📊 CURRENT PERIODIZATION SETTINGS:")
        print(f"   Phase: {self.current_phase.value}")
        print(f"   Philosophy: {prescription['philosophy']}")
        print(f"   Weekly TSS Target: {prescription['weekly_tss']}")
        print(f"   Adaptation Focus: {prescription['adaptation_focus']}")
        
        # Step 0: Get historical training context
        print("\n📈 STEP 0: Fetching 180-day historical training context...")
        historical_context = self.get_historical_training_context(180)
        
        if historical_context:
            load_stats = historical_context['load_statistics']
            print(f"✅ Analyzed {historical_context['total_activities']} activities ({historical_context['analysis_period']})")
            print(f"   📊 Load baseline: {load_stats['mean']:.1f} TSS average, {load_stats['percentile_95']:.1f} TSS 95th percentile")
        else:
            print("⚠️ Could not fetch historical context - proceeding without baseline data")
        
        # Step 1: Get comprehensive analysis
        print("\n📊 STEP 1: Running comprehensive workout analysis...")
        comprehensive_data = self.get_comprehensive_workout_data(activity_id)
        
        if not comprehensive_data:
            print("❌ Could not fetch workout data")
            return
        
        claude_data = self.prepare_comprehensive_data_for_claude(comprehensive_data)
        
        # Add historical context to Claude data if available
        if historical_context:
            claude_data += f"\n\nHISTORICAL TRAINING CONTEXT (180-day analysis):\n"
            claude_data += f"=" * 50 + "\n"
            claude_data += f"Total activities analyzed: {historical_context['total_activities']}\n"
            claude_data += f"Analysis period: {historical_context['analysis_period']}\n\n"
            
            load_stats = historical_context['load_statistics']
            claude_data += f"LOAD (TSS) STATISTICS:\n"
            claude_data += f"- Mean: {load_stats['mean']:.1f} TSS\n"
            claude_data += f"- Median: {load_stats['median']:.1f} TSS\n"
            claude_data += f"- 95th percentile: {load_stats['percentile_95']:.1f} TSS\n"
            claude_data += f"- Maximum: {load_stats['max']:.1f} TSS\n\n"
        
        # Step 2: Get planned workouts
        print(f"\n📅 STEP 2: Fetching planned workouts for next {days_ahead} days...")
        planned_workouts = self.get_planned_workouts_extended(days_ahead)
        
        if not planned_workouts:
            print("❌ No planned workouts found")
            return
        
        print(f"✅ Found {len(planned_workouts)} planned workouts")
        for workout in planned_workouts:
            date = workout['start_date_local'][:10]
            name = workout.get('name', 'Unnamed')
            tss = workout.get('icu_training_load', 'Unknown')
            print(f"   - {date}: {name} ({tss} TSS)")
        
        # Step 3: Get periodization-enhanced Claude recommendations
        print(f"\n🤖 STEP 3: Getting periodization-enhanced Claude recommendations...")
        training_plan_analysis = self.get_periodization_enhanced_claude_analysis(claude_data, planned_workouts)
        
        # Display the recommendations
        print("\n" + "=" * 80)
        print("🎯 PERIODIZATION-ENHANCED TRAINING PLAN RECOMMENDATIONS")
        print("=" * 80)
        print(training_plan_analysis)
        print("=" * 80)
        
        # Save analysis to file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"periodization_analysis_{timestamp}.txt"
        with open(filename, 'w') as f:
            f.write("PERIODIZATION-ENHANCED TRAINING PLAN ANALYSIS\n")
            f.write("=" * 60 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Phase: {self.current_phase.value if self.current_phase else 'Unknown'}\n")
            f.write(f"Philosophy: {prescription['philosophy']}\n\n")
            f.write(training_plan_analysis)
        
        print(f"\n💾 Analysis saved to: {filename}")

def main():
    """Main function to run the periodization-enhanced training planner."""
    parser = argparse.ArgumentParser(description="Periodization-Enhanced Claude AI Training Planner")
    parser.add_argument("--activity-id", help="Specific activity ID to analyze")
    parser.add_argument("--days-ahead", type=int, default=7, help="Days of planned workouts to fetch")
    parser.add_argument("--phase", default="BASE_3", 
                       choices=['BASE_1', 'BASE_2', 'BASE_3', 'BUILD_1', 'BUILD_2', 'PEAK', 'RECOVERY', 'MAINTENANCE'],
                       help="Current training phase")
    parser.add_argument("--philosophy", default="HYBRID",
                       choices=['POLARIZED', 'PYRAMIDAL', 'THRESHOLD', 'HYBRID'],
                       help="Periodization philosophy")
    parser.add_argument("--ftp", type=int, default=275, help="Athlete's current FTP")
    parser.add_argument("--weekly-tss", type=int, default=350, help="Base weekly TSS target")
    parser.add_argument("--apply-changes", action="store_true", help="Apply changes to intervals.icu")
    
    args = parser.parse_args()
    
    # Get API keys from environment variables
    intervals_api_key = os.getenv("INTERVALS_API_KEY")
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not intervals_api_key or not anthropic_api_key:
        print("❌ Missing API keys. Please set INTERVALS_API_KEY and ANTHROPIC_API_KEY environment variables")
        return
    
    # Map string philosophy to enum
    philosophy_mapping = {
        'POLARIZED': PeriodizationPhilosophy.POLARIZED,
        'PYRAMIDAL': PeriodizationPhilosophy.PYRAMIDAL,
        'THRESHOLD': PeriodizationPhilosophy.THRESHOLD,
        'HYBRID': PeriodizationPhilosophy.HYBRID
    }
    
    philosophy = philosophy_mapping[args.philosophy]
    
    # Initialize planner
    planner = ClaudePeriodizationPlanner(
        intervals_api_key=intervals_api_key,
        anthropic_api_key=anthropic_api_key,
        athlete_ftp=args.ftp,
        base_weekly_tss=args.weekly_tss,
        philosophy=philosophy
    )
    
    # Set training phase
    planner.set_current_phase(args.phase)
    
    # Run the analysis
    planner.run_periodization_enhanced_planning(
        activity_id=args.activity_id,
        days_ahead=args.days_ahead,
        apply_changes=args.apply_changes
    )

if __name__ == "__main__":
    main()