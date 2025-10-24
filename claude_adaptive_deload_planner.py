#!/usr/bin/env python3
"""
Claude AI Training Plan Adjuster with Adaptive Deloading
Combines comprehensive workout analysis with adaptive deloading and periodization-aware coaching.

Usage:
    python3 claude_adaptive_deload_planner.py [--activity-id ID] [--enable-2-1] [--disable-adaptive]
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
from adaptive_deload_periodization import AdaptiveDeloadPeriodization, PeriodizationPhilosophy, CoachingApproach

class ClaudeAdaptiveDeloadPlanner(MasterClaudeCoach):
    """Enhanced Claude coach with adaptive deloading and periodization."""
    
    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0",
                 athlete_ftp: int = 275, base_weekly_tss: int = 350, 
                 philosophy: PeriodizationPhilosophy = PeriodizationPhilosophy.HYBRID,
                 enable_2_1_fallback: bool = True):
        super().__init__(intervals_api_key, anthropic_api_key, athlete_id)
        
        # Initialize adaptive deload periodization system
        self.periodization = AdaptiveDeloadPeriodization(
            athlete_ftp=athlete_ftp,
            base_weekly_tss=base_weekly_tss,
            philosophy=philosophy,
            coaching_approach=CoachingApproach.TRADITIONAL_PERIODIZATION,
            enable_2_1_fallback=enable_2_1_fallback
        )
        
        self.athlete_ftp = athlete_ftp
        self.current_phase = None
        
        # Race awareness attributes
        self.upcoming_races = None
        self.next_a_race = None
        self.days_to_a_race = None
        self.race_aware_mode = False
    
    def set_current_phase(self, phase_name: str):
        """Set the current training phase for periodization context."""
        try:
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
    
    def analyze_race_context_for_deloading(self):
        """Analyze upcoming races to adjust deload timing."""
        print("🏁 Analyzing race context for deload planning...")
        
        # Get upcoming races using inherited method from MasterClaudeCoach
        self.upcoming_races = self.get_upcoming_races(days_ahead=120)  # Look ahead 4 months
        
        if not self.upcoming_races:
            print("   No upcoming races detected - normal deload scheduling")
            self.race_aware_mode = False
            return
        
        # Find next A-race
        a_races = [race for race in self.upcoming_races if race.get('race_priority') == 'A']
        
        if a_races:
            self.next_a_race = a_races[0]  # Earliest A-race
            race_date = self.next_a_race.get('start_date_local', '')[:10]
            race_name = self.next_a_race.get('name', 'A-Race')
            
            try:
                race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                self.days_to_a_race = (race_datetime - datetime.now()).days
                self.race_aware_mode = True
                
                print(f"🎯 A-RACE DETECTED: {race_name} - {self.days_to_a_race} days away")
                print("   Deload timing will be adjusted to avoid race preparation interference")
                
            except ValueError:
                print(f"⚠️  Could not parse race date: {race_date}")
                self.race_aware_mode = False
        else:
            print("   Only B/C races detected - normal deload scheduling")
            self.race_aware_mode = False
    
    def should_avoid_deload_for_race(self) -> Tuple[bool, str]:
        """Check if deload should be avoided due to A-race proximity."""
        if not self.race_aware_mode or not self.days_to_a_race:
            return False, "No race considerations"
        
        race_name = self.next_a_race.get('name', 'A-Race')
        
        # Avoid deloads in critical race preparation periods
        if self.days_to_a_race <= 14:
            return True, f"RACE PREPARATION: {race_name} in {self.days_to_a_race} days - avoid deload to maintain race fitness"
        elif self.days_to_a_race <= 28:
            return True, f"FINAL BUILD: {race_name} in {self.days_to_a_race} days - maintain training momentum"
        
        # If deload would occur too close to race (within 21 days), avoid it
        # Assuming typical deload is 1 week, check if deload + recovery would interfere
        if self.days_to_a_race <= 35:  # 2 weeks deload + 3 weeks to race
            return True, f"RACE PROXIMITY: {race_name} in {self.days_to_a_race} days - deload would interfere with final preparation"
        
        return False, f"Safe to deload - {race_name} is {self.days_to_a_race} days away"
    
    def get_race_aware_deload_context(self) -> str:
        """Generate race-aware deload context for Claude."""
        if not self.race_aware_mode:
            return "\n📝 NO A-RACES DETECTED - Standard deload timing can be applied."
        
        avoid_deload, reason = self.should_avoid_deload_for_race()
        race_name = self.next_a_race.get('name', 'A-Race')
        
        context = f"\n\n🏁 RACE-AWARE DELOAD PLANNING:\n"
        context += f"🎯 Next A-Race: {race_name} - {self.days_to_a_race} days away\n"
        
        if avoid_deload:
            context += "🚫 DELOAD RESTRICTION: " + reason + "\n"
            context += "⚡ ALTERNATIVE: Use recovery modulation instead of full deload\n"
            context += "🎯 PRIORITY: Maintain training stimulus for race preparation\n"
        else:
            context += "✅ DELOAD SAFE: " + reason + "\n"
            context += "📅 POST-DELOAD: Plan recovery to align with race build phase\n"
        
        # Show B/C races for awareness
        b_c_races = [race for race in self.upcoming_races if race.get('race_priority') in ['B', 'C']]
        if b_c_races:
            context += f"📋 {len(b_c_races)} B/C race(s) detected - can train through these events\n"
        
        context += "\n⚠️ CRITICAL: All deload decisions must consider A-race preparation timeline!"
        return context
    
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
    
    def extract_recent_comments(self, historical_context):
        """Extract recent workout comments for subjective fatigue analysis."""
        if not historical_context or 'recent_activities' not in historical_context:
            return []
        
        comments = []
        for activity in historical_context['recent_activities']:
            # Try to get activity details to extract comments
            if 'id' in activity:
                try:
                    url = f"{self.base_url}/athlete/{self.athlete_id}/activities/{activity['id']}"
                    response = requests.get(url, auth=self.auth)
                    if response.status_code == 200:
                        activity_detail = response.json()
                        if 'description' in activity_detail and activity_detail['description']:
                            comments.append(activity_detail['description'])
                except:
                    pass  # Skip if we can't get detailed activity info
        
        return comments[:10]  # Last 10 comments
    
    def get_current_tsb(self):
        """Get current Training Stress Balance (TSB) from intervals.icu."""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            url = f"{self.base_url}/athlete/{self.athlete_id}/wellness"
            params = {"oldest": today, "newest": today}
            
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            wellness_data = response.json()
            
            if wellness_data and len(wellness_data) > 0:
                return wellness_data[0].get('tsb', None)
        except:
            pass
        
        return None
    
    def get_adaptive_deload_claude_analysis(self, analysis_data: str, planned_workouts: List[Dict], 
                                          historical_context: Dict, recent_comments: List[str], 
                                          current_tsb: Optional[float]) -> str:
        """Get Claude's training plan adjustments with adaptive deloading context."""
        
        # Get adaptive periodization with deload considerations
        if not self.current_phase:
            self.current_phase = self.periodization.TrainingPhase.BASE_3
        
        # Generate adaptive workout prescription
        prescription, phase_params = self.periodization.generate_adaptive_workout_prescription(
            self.current_phase, historical_context=historical_context, 
            recent_comments=recent_comments, current_tsb=current_tsb
        )
        
        # Get deload-aware coaching context
        deload_context = self.periodization.get_deload_coaching_context(
            self.current_phase, prescription['deload_status']
        )
        
        # Get race-aware deload context
        race_deload_context = self.get_race_aware_deload_context()
        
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
        
        # Create deload status summary for Claude
        deload_status = prescription['deload_status']
        deload_summary = f"""
🔄 ADAPTIVE DELOAD STATUS:
=========================
Is Deload Week: {deload_status['is_deload_week']}
Deload Trigger: {deload_status['deload_trigger']}
Deload Type: {deload_status['deload_type']}
Weeks Since Last Deload: {deload_status['weeks_since_deload']}
2:1 Pattern Enabled: {deload_status['fallback_2_1_enabled']}
Current TSB: {current_tsb if current_tsb else 'Unknown'}

TARGET TRAINING LOAD (Adaptive):
- Weekly TSS Target: {prescription['weekly_tss']}
- Total Training Hours: {prescription['total_hours']}
- Recovery Emphasis: {prescription['recovery_emphasis']:.1f}x normal
"""
        
        # Enhanced planning prompt with adaptive deloading
        planning_prompt = f"""You are an expert cycling coach with deep training periodization knowledge and adaptive deload expertise. Based on your comprehensive analysis of the athlete's recent workout and current state, provide specific training plan adjustments that respect adaptive deloading decisions.

CRITICAL COACHING PRINCIPLES:
1. RESPECT ADAPTIVE DELOAD DECISIONS - If this is a deload week, prioritize recovery over progression
2. Balance immediate recovery needs with appropriate training stimulus
3. Pay special attention to subjective feedback in workout comments
4. Support the adaptive deload system's fatigue management decisions
5. Maintain long-term training progression while respecting short-term recovery needs
6. PRIORITIZE A-RACE PREPARATION - Adjust deload timing to support race goals

{race_deload_context}

{deload_context}

{deload_summary}

CURRENT PHASE PRESCRIPTION (Adaptive):
Philosophy: {prescription.get('philosophy', 'hybrid')}
Adaptation Focus: {prescription['adaptation_focus']}

INTENSITY DISTRIBUTION TARGETS (Adaptive):
- Zone 1 (Recovery): {prescription['intensity_distribution']['zone_1']}
- Zone 2 (Aerobic): {prescription['intensity_distribution']['zone_2']}
- Zone 3 (Tempo): {prescription['intensity_distribution']['zone_3']}
- Zone 4 (Threshold): {prescription['intensity_distribution']['zone_4']}
- Zone 5+ (VO2max+): {prescription['intensity_distribution']['zone_5_plus']}

RECOMMENDED WORKOUT TYPES (Adaptive):
{chr(10).join(f"- {workout['name']}: {workout['description']}" for workout in prescription['key_workouts'])}

PREVIOUS COMPREHENSIVE ANALYSIS:
{analysis_data}{comment_emphasis}

CURRENT PLANNED WORKOUTS (Next 7 days):
{planned_workouts_text}

Based on your comprehensive analysis above, provide SPECIFIC training plan modifications that respect the adaptive deload system's decisions. Consider:

1. Does the current plan align with the adaptive deload recommendation?
2. Are the planned workouts appropriate for the current deload status?
3. How should workout comments influence deload-aware adjustments?
4. Does the weekly TSS target match the adaptive recommendation?

🔄 ADAPTIVE DELOAD-AWARE TRAINING PLAN ADJUSTMENTS
=================================================

For EACH planned workout above, provide specific modifications following this format:

**WORKOUT 1 - [Date] - [Current Name]:**
- Modification: [KEEP AS-IS / REDUCE INTENSITY / REDUCE VOLUME / REPLACE / CANCEL]
- New TSS Target: [Number] (from [original])
- Intensity Changes: [Specific power/zone adjustments]
- Volume Changes: [Duration modifications]  
- Workout Type: [Recovery/Endurance/Tempo/Threshold/VO2/etc.]
- Deload Alignment: [How this aligns with current deload status]
- Zone Distribution Impact: [How this affects weekly zone distribution]
- Progressive/Recovery Element: [How this balances progression with recovery needs]
- Comment Influence: [How workout comments influenced this decision]
- Rationale: [Why this change based on analysis and adaptive deload context]

IMPORTANT: Use exactly these modification types: KEEP AS-IS, REDUCE INTENSITY, REDUCE VOLUME, REPLACE, or CANCEL

**WORKOUT 2 - [Date] - [Current Name]:**
[Same format...]

🎯 ADAPTIVE DELOAD-ALIGNED WEEKLY ADJUSTMENTS
============================================
- Target Weekly TSS: [Number] (aligned with adaptive target of {prescription['weekly_tss']})
- Deload Status Compliance: [How well plan aligns with deload recommendations]
- Fatigue Management Priority: [Recovery vs. progression emphasis]
- Key Priority Sessions: [Which workouts are most important given deload status]
- Recovery Requirements: [Specific to adaptive deload recommendations]

📈 ADAPTIVE TRAINING STRATEGY
============================
- Current Deload Status: {deload_status['deload_type']} ({deload_status['deload_trigger']})
- Fitness Development Priority: [Primary goal given deload status]
- Progression Strategy: [How to progress while respecting deload decisions]
- Fatigue Monitoring: [What to watch for in upcoming training]
- Next Week Planning: [How this week sets up future training]

📅 DELOAD SYSTEM STATUS & RECOMMENDATIONS  
=========================================
- Adaptive Triggers Active: [List current fatigue indicators]
- 2:1 Fallback Status: [Weeks until scheduled deload if enabled]
- Recovery Indicators: [What to monitor for deload exit criteria]
- Training Readiness: [Assessment of readiness to resume progressive training]

💬 COMMENT-DRIVEN DELOAD INSIGHTS
================================
[Analyze how workout comments support or contradict the adaptive deload decision]
- Subjective Fatigue Alignment: [Do comments match deload trigger?]
- Recovery Readiness: [Signs of recovery in recent comments]
- Mental/Physical State: [Athlete's overall condition from comments]

⚠️ ADAPTIVE DELOAD-CRITICAL MODIFICATIONS
========================================
[Any urgent changes needed based on deload system recommendations]

🔧 DELOAD-APPROPRIATE WORKOUT PRESCRIPTIONS
==========================================
[For any workouts marked as REPLACE, provide detailed new workout structure appropriate for deload status]

Example deload-appropriate workouts:
{chr(10).join(f"- {workout['name']}: {workout['structure']}" for workout in prescription['key_workouts'])}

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
    
    def run_adaptive_deload_enhanced_planning(self, activity_id: Optional[str] = None, 
                                            days_ahead: int = 7, apply_changes: bool = False) -> None:
        """Run complete adaptive deload-enhanced training plan adjustment."""
        
        print("🎯 ADAPTIVE DELOAD-ENHANCED CLAUDE AI TRAINING PLANNER")
        print("=" * 70)
        print("Analyzing current state with adaptive deloading and periodization...")
        
        if not self.current_phase:
            print("⚠️  No training phase set, using BASE_3 as default")
            self.current_phase = self.periodization.TrainingPhase.BASE_3
        
        # Show current periodization settings
        base_prescription = self.periodization.generate_workout_prescription(self.current_phase)
        print(f"\n📊 CURRENT PERIODIZATION SETTINGS:")
        print(f"   Phase: {self.current_phase.value}")
        print(f"   Philosophy: {base_prescription['philosophy']}")
        print(f"   Base Weekly TSS Target: {base_prescription['weekly_tss']}")
        print(f"   2:1 Deload Fallback: {self.periodization.enable_2_1_fallback}")
        print(f"   Weeks Since Last Deload: {self.periodization.weeks_since_deload}")
        
        # Step 0: Get historical training context
        print("\n📈 STEP 0: Fetching 180-day historical training context...")
        historical_context = self.get_historical_training_context(180)
        
        if historical_context:
            load_stats = historical_context['load_statistics']
            print(f"✅ Analyzed {historical_context['total_activities']} activities ({historical_context['analysis_period']})")
            print(f"   📊 Load baseline: {load_stats['mean']:.1f} TSS average, {load_stats['percentile_95']:.1f} TSS 95th percentile")
        else:
            print("⚠️ Could not fetch historical context - proceeding without baseline data")
        
        # Step 0.5: Get recent comments and TSB for adaptive deload
        print("\n🔍 STEP 0.5: Analyzing fatigue indicators for adaptive deload...")
        recent_comments = []
        if historical_context:
            recent_comments = self.extract_recent_comments(historical_context)
            print(f"   📝 Extracted {len(recent_comments)} recent workout comments")
        
        current_tsb = self.get_current_tsb()
        if current_tsb is not None:
            print(f"   📊 Current TSB: {current_tsb:.1f}")
        else:
            print("   ⚠️ Could not fetch current TSB")
        
        # Check adaptive deload decision
        should_deload, trigger, deload_type = self.periodization.should_deload(
            historical_context, recent_comments, current_tsb
        )
        
        if should_deload:
            print(f"   🔄 DELOAD TRIGGERED: {trigger.value} -> {deload_type.value}")
        else:
            print(f"   ⚡ PROGRESSIVE TRAINING: Continue building (week {self.periodization.weeks_since_deload + 1})")
        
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
        
        # Step 3: Get adaptive deload-enhanced Claude recommendations
        print(f"\n🤖 STEP 3: Getting adaptive deload-enhanced Claude recommendations...")
        training_plan_analysis = self.get_adaptive_deload_claude_analysis(
            claude_data, planned_workouts, historical_context, recent_comments, current_tsb
        )
        
        # Display the recommendations
        print("\n" + "=" * 80)
        print("🎯 ADAPTIVE DELOAD-ENHANCED TRAINING PLAN RECOMMENDATIONS")
        print("=" * 80)
        print(training_plan_analysis)
        print("=" * 80)
        
        # Save analysis to file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"adaptive_deload_analysis_{timestamp}.txt"
        with open(filename, 'w') as f:
            f.write("ADAPTIVE DELOAD-ENHANCED TRAINING PLAN ANALYSIS\n")
            f.write("=" * 60 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Phase: {self.current_phase.value if self.current_phase else 'Unknown'}\n")
            f.write(f"Deload Status: {'DELOAD WEEK' if should_deload else 'PROGRESSIVE'}\n")
            if should_deload:
                f.write(f"Deload Trigger: {trigger.value}\n")
                f.write(f"Deload Type: {deload_type.value}\n")
            f.write(f"Weeks Since Last Deload: {self.periodization.weeks_since_deload}\n\n")
            f.write(training_plan_analysis)
        
        print(f"\n💾 Analysis saved to: {filename}")

def main():
    """Main function to run the adaptive deload-enhanced training planner."""
    parser = argparse.ArgumentParser(description="Adaptive Deload-Enhanced Claude AI Training Planner")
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
    parser.add_argument("--enable-2-1", action="store_true", default=True, help="Enable 2:1 deload fallback pattern")
    parser.add_argument("--disable-adaptive", action="store_true", help="Disable adaptive deload triggers")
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
    planner = ClaudeAdaptiveDeloadPlanner(
        intervals_api_key=intervals_api_key,
        anthropic_api_key=anthropic_api_key,
        athlete_ftp=args.ftp,
        base_weekly_tss=args.weekly_tss,
        philosophy=philosophy,
        enable_2_1_fallback=args.enable_2_1 and not args.disable_adaptive
    )
    
    # Set training phase
    planner.set_current_phase(args.phase)
    
    # Run the analysis
    planner.run_adaptive_deload_enhanced_planning(
        activity_id=args.activity_id,
        days_ahead=args.days_ahead,
        apply_changes=args.apply_changes
    )

if __name__ == "__main__":
    main()