#!/usr/bin/env python3
"""
Enhanced Periodization System with Adaptive Deloading
Supports adaptive deload triggers based on fatigue indicators with 2:1 fallback option.

Features:
- Adaptive deload triggers based on TSS, TSB, subjective feedback, and historical context
- Optional 2:1 deload pattern (2 weeks build, 1 week deload)
- Deload intensity and volume adjustments
- Integration with existing comment-aware coaching
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from enum import Enum
import statistics

# Import the base periodization system
from enhanced_periodization_py36 import (
    EnhancedPeriodization, PeriodizationPhilosophy, CoachingApproach,
    TrainingDistribution, PhaseParameters
)

class DeloadTrigger(Enum):
    """Reasons why a deload might be triggered."""
    NONE = "none"
    TSS_OVERREACH = "tss_overreach"
    NEGATIVE_TSB = "negative_tsb"
    SUBJECTIVE_FATIGUE = "subjective_fatigue"
    SCHEDULED_2_1 = "scheduled_2_1"
    PHASE_TRANSITION = "phase_transition"
    PRE_EVENT = "pre_event"

class DeloadType(Enum):
    """Types of deload weeks."""
    NONE = "none"
    LIGHT = "light"          # 70-80% volume, maintain some intensity
    MODERATE = "moderate"    # 60-70% volume, reduce intensity
    HEAVY = "heavy"          # 50-60% volume, minimal intensity

class AdaptiveDeloadPeriodization(EnhancedPeriodization):
    """Enhanced periodization with adaptive deloading capabilities."""
    
    def __init__(self, athlete_ftp, base_weekly_tss=350, 
                 philosophy=PeriodizationPhilosophy.HYBRID,
                 coaching_approach=CoachingApproach.TRADITIONAL_PERIODIZATION,
                 enable_2_1_fallback=True, deload_threshold_multiplier=1.2):
        
        super().__init__(athlete_ftp, base_weekly_tss, philosophy, coaching_approach)
        
        # Deload configuration
        self.enable_2_1_fallback = enable_2_1_fallback
        self.deload_threshold_multiplier = deload_threshold_multiplier  # TSS threshold for adaptive deload
        self.weeks_since_deload = 0  # Track weeks since last deload
        self.last_deload_date = None
        
        # Adaptive deload thresholds
        self.adaptive_thresholds = {
            'tss_percentile_trigger': 90,  # Trigger if recent TSS above 90th percentile
            'negative_tsb_days': 7,        # Trigger if TSB negative for 7+ days
            'high_rpe_threshold': 8,       # Trigger if average RPE/comments indicate high fatigue
            'consecutive_hard_weeks': 3    # Max consecutive weeks above threshold before forced deload
        }
        
        # Race awareness attributes (will be set externally)
        self.upcoming_races = []
        self.next_a_race = None
        self.days_to_a_race = None
        self.race_aware_mode = False
    
    def should_deload(self, historical_context=None, recent_comments=None, current_tsb=None) -> Tuple[bool, DeloadTrigger, DeloadType]:
        """
        Determine if a deload is needed based on adaptive triggers or 2:1 schedule.
        Race-aware: Avoids deloads that would interfere with A-race preparation.
        
        Returns: (should_deload, trigger_reason, deload_type)
        """
        
        # RACE-AWARE DELOAD RESTRICTION
        # Check if we should avoid deload due to A-race proximity
        if self.race_aware_mode and self.days_to_a_race is not None:
            if self.days_to_a_race <= 35:  # Within 5 weeks of A-race
                # Override deload recommendations to preserve race preparation
                return False, DeloadTrigger.NONE, DeloadType.NONE
        
        # Check 2:1 fallback pattern first
        if self.enable_2_1_fallback and self.weeks_since_deload >= 2:
            return True, DeloadTrigger.SCHEDULED_2_1, DeloadType.LIGHT
        
        # Adaptive triggers (if we have data)
        if historical_context:
            # Check TSS overreach
            tss_trigger, tss_deload_type = self._check_tss_overreach(historical_context)
            if tss_trigger:
                return True, DeloadTrigger.TSS_OVERREACH, tss_deload_type
        
        # Check TSB (Training Stress Balance)
        if current_tsb is not None and current_tsb < -50:  # Very negative TSB
            return True, DeloadTrigger.NEGATIVE_TSB, DeloadType.MODERATE
        elif current_tsb is not None and current_tsb < -30:  # Moderately negative TSB
            return True, DeloadTrigger.NEGATIVE_TSB, DeloadType.LIGHT
        
        # Check subjective fatigue indicators
        if recent_comments:
            fatigue_trigger, fatigue_deload_type = self._check_subjective_fatigue(recent_comments)
            if fatigue_trigger:
                return True, DeloadTrigger.SUBJECTIVE_FATIGUE, fatigue_deload_type
        
        # Check consecutive hard weeks (safety valve)
        if self.weeks_since_deload >= self.adaptive_thresholds['consecutive_hard_weeks']:
            return True, DeloadTrigger.TSS_OVERREACH, DeloadType.MODERATE
        
        return False, DeloadTrigger.NONE, DeloadType.NONE
    
    def _check_tss_overreach(self, historical_context) -> Tuple[bool, DeloadType]:
        """Check if recent training load indicates overreach."""
        if not historical_context or 'recent_activities' not in historical_context:
            return False, DeloadType.NONE
        
        recent_activities = historical_context['recent_activities']
        load_stats = historical_context['load_statistics']
        
        if not recent_activities or len(recent_activities) < 3:
            return False, DeloadType.NONE
        
        # Calculate recent load patterns
        recent_loads = [activity['load'] for activity in recent_activities[:7]]  # Last 7 activities
        recent_avg_load = statistics.mean(recent_loads)
        
        # Check against percentile thresholds
        percentile_90 = load_stats['percentile_90']
        percentile_95 = load_stats['percentile_95']
        
        # Trigger conditions
        if recent_avg_load > percentile_95:
            return True, DeloadType.HEAVY  # Exceptional recent load
        elif recent_avg_load > percentile_90:
            # Check if consistently high
            high_load_count = sum(1 for load in recent_loads if load > percentile_90)
            if high_load_count >= 5:  # 5+ of last 7 sessions above 90th percentile
                return True, DeloadType.MODERATE
            elif high_load_count >= 3:  # 3+ above 90th percentile
                return True, DeloadType.LIGHT
        
        return False, DeloadType.NONE
    
    def _check_subjective_fatigue(self, recent_comments) -> Tuple[bool, DeloadType]:
        """Analyze recent workout comments for fatigue indicators."""
        if not recent_comments:
            return False, DeloadType.NONE
        
        # Fatigue keywords and their severity scores
        fatigue_keywords = {
            # High fatigue (score 3)
            'exhausted': 3, 'destroyed': 3, 'dead legs': 3, 'completely spent': 3,
            'struggled': 3, 'could barely': 3, 'felt terrible': 3, 'very hard': 3,
            
            # Moderate fatigue (score 2)
            'tired': 2, 'fatigued': 2, 'heavy legs': 2, 'tough': 2, 'difficult': 2,
            'challenging': 2, 'felt hard': 2, 'low energy': 2, 'sluggish': 2,
            
            # Light fatigue (score 1)
            'bit tired': 1, 'slightly off': 1, 'not great': 1, 'ok but': 1,
            'average': 1, 'meh': 1, 'decent': 1
        }
        
        # Recovery/positive keywords (negative scores)
        positive_keywords = {
            'felt good': -2, 'felt great': -3, 'strong': -2, 'excellent': -3,
            'easy': -1, 'comfortable': -2, 'smooth': -2, 'fresh': -3,
            'ready for more': -3, 'could have done more': -2
        }
        
        # Combine all keywords
        all_keywords = {**fatigue_keywords, **positive_keywords}
        
        # Analyze recent comments
        total_fatigue_score = 0
        comment_count = 0
        
        for comment in recent_comments[:10]:  # Last 10 comments
            if not comment:
                continue
                
            comment_lower = comment.lower()
            comment_score = 0
            
            for keyword, score in all_keywords.items():
                if keyword in comment_lower:
                    comment_score += score
            
            total_fatigue_score += comment_score
            comment_count += 1
        
        if comment_count == 0:
            return False, DeloadType.NONE
        
        average_fatigue_score = total_fatigue_score / comment_count
        
        # Trigger thresholds
        if average_fatigue_score >= 2.5:
            return True, DeloadType.HEAVY
        elif average_fatigue_score >= 1.5:
            return True, DeloadType.MODERATE
        elif average_fatigue_score >= 0.8:
            return True, DeloadType.LIGHT
        
        return False, DeloadType.NONE
    
    def apply_deload_adjustments(self, phase_params, deload_type):
        """Apply deload adjustments to phase parameters."""
        if deload_type == DeloadType.NONE:
            return phase_params
        
        # Deload multipliers
        deload_multipliers = {
            DeloadType.LIGHT: {
                'tss_multiplier': 0.75,      # 75% of normal TSS
                'intensity_reduction': 0.9,  # 90% of normal intensity distribution
                'recovery_increase': 1.2     # 20% more recovery emphasis
            },
            DeloadType.MODERATE: {
                'tss_multiplier': 0.65,      # 65% of normal TSS
                'intensity_reduction': 0.8,  # 80% of normal intensity distribution
                'recovery_increase': 1.4     # 40% more recovery emphasis
            },
            DeloadType.HEAVY: {
                'tss_multiplier': 0.55,      # 55% of normal TSS
                'intensity_reduction': 0.7,  # 70% of normal intensity distribution
                'recovery_increase': 1.6     # 60% more recovery emphasis
            }
        }
        
        multipliers = deload_multipliers[deload_type]
        
        # Adjust TSS target
        adjusted_tss_multiplier = phase_params.weekly_tss_multiplier * multipliers['tss_multiplier']
        
        # Adjust intensity distribution (reduce high intensity zones)
        original_dist = phase_params.intensity_distribution
        intensity_factor = multipliers['intensity_reduction']
        
        # Redistribute intensity: reduce Z4-5+, increase Z1-2
        intensity_reduction = 1 - intensity_factor
        high_intensity_reduction = (original_dist.zone_4 + original_dist.zone_5_plus) * intensity_reduction
        
        adjusted_dist = TrainingDistribution(
            zone_1=original_dist.zone_1 + (high_intensity_reduction * 0.3),
            zone_2=original_dist.zone_2 + (high_intensity_reduction * 0.7),
            zone_3=original_dist.zone_3 * intensity_factor,
            zone_4=original_dist.zone_4 * intensity_factor,
            zone_5_plus=original_dist.zone_5_plus * intensity_factor
        )
        
        # Ensure distribution sums to 1.0
        total = adjusted_dist.zone_1 + adjusted_dist.zone_2 + adjusted_dist.zone_3 + adjusted_dist.zone_4 + adjusted_dist.zone_5_plus
        adjusted_dist.zone_1 /= total
        adjusted_dist.zone_2 /= total
        adjusted_dist.zone_3 /= total
        adjusted_dist.zone_4 /= total
        adjusted_dist.zone_5_plus /= total
        
        # Create adjusted phase parameters
        adjusted_params = PhaseParameters(
            intensity_distribution=adjusted_dist,
            weekly_tss_multiplier=adjusted_tss_multiplier,
            key_workout_types=self._get_deload_workout_types(phase_params.key_workout_types, deload_type),
            adaptation_focus=f"DELOAD WEEK: {phase_params.adaptation_focus}",
            recovery_emphasis=phase_params.recovery_emphasis * multipliers['recovery_increase'],
            progression_rate=0.0  # No progression during deload
        )
        
        return adjusted_params
    
    def _get_deload_workout_types(self, normal_workouts, deload_type):
        """Adjust workout types for deload week."""
        if deload_type == DeloadType.LIGHT:
            # Keep some structure but reduce intensity
            return ["easy_endurance", "recovery_spins"] + [w for w in normal_workouts if w not in ["vo2_intervals", "neuromuscular"]]
        
        elif deload_type == DeloadType.MODERATE:
            # Focus on aerobic maintenance
            return ["easy_endurance", "recovery_spins", "easy_group_rides", "cross_training"]
        
        elif deload_type == DeloadType.HEAVY:
            # Minimal structured training
            return ["recovery_spins", "easy_endurance", "cross_training", "massage", "complete_rest"]
        
        return normal_workouts
    
    def get_adaptive_phase_parameters(self, phase, event_type=None, historical_context=None, 
                                    recent_comments=None, current_tsb=None):
        """Get phase parameters with adaptive deload adjustments applied."""
        
        # Get base phase parameters
        base_params = self.get_phase_parameters(phase, event_type)
        
        # Check if deload is needed
        should_deload, trigger, deload_type = self.should_deload(historical_context, recent_comments, current_tsb)
        
        if should_deload:
            # Apply deload adjustments
            adjusted_params = self.apply_deload_adjustments(base_params, deload_type)
            
            # Reset weeks since deload counter
            self.weeks_since_deload = 0
            self.last_deload_date = datetime.now()
            
            return adjusted_params, trigger, deload_type
        else:
            # Increment weeks since deload
            self.weeks_since_deload += 1
            return base_params, DeloadTrigger.NONE, DeloadType.NONE
    
    def generate_adaptive_workout_prescription(self, phase, event_type=None, historical_context=None,
                                             recent_comments=None, current_tsb=None):
        """Generate workout prescription with adaptive deload considerations."""
        
        # Get adaptive phase parameters
        phase_params, trigger, deload_type = self.get_adaptive_phase_parameters(
            phase, event_type, historical_context, recent_comments, current_tsb
        )
        
        # Generate base prescription
        prescription = self.generate_workout_prescription_from_params(phase_params)
        
        # Add deload information
        prescription['deload_status'] = {
            'is_deload_week': deload_type != DeloadType.NONE,
            'deload_trigger': trigger.value,
            'deload_type': deload_type.value,
            'weeks_since_deload': self.weeks_since_deload,
            'fallback_2_1_enabled': self.enable_2_1_fallback
        }
        
        return prescription, phase_params
    
    def generate_workout_prescription_from_params(self, phase_params):
        """Generate workout prescription from phase parameters."""
        weekly_tss = int(self.base_weekly_tss * phase_params.weekly_tss_multiplier)
        
        # Calculate zone durations based on distribution
        dist = phase_params.intensity_distribution
        
        # Estimate time in each zone
        zone_tss_rates = {
            "zone_1": 40,
            "zone_2": 60,
            "zone_3": 85,
            "zone_4": 100,
            "zone_5_plus": 120
        }
        
        total_training_time = 0
        zone_times = {}
        
        for zone, percentage in [("zone_1", dist.zone_1), ("zone_2", dist.zone_2), 
                                ("zone_3", dist.zone_3), ("zone_4", dist.zone_4), 
                                ("zone_5_plus", dist.zone_5_plus)]:
            zone_tss = weekly_tss * percentage
            zone_time_hours = zone_tss / zone_tss_rates[zone]
            zone_times[zone] = zone_time_hours
            total_training_time += zone_time_hours
        
        # Generate workouts
        workouts = self._generate_specific_workouts(phase_params, zone_times)
        
        return {
            "weekly_tss": weekly_tss,
            "total_hours": round(total_training_time, 1),
            "intensity_distribution": {
                "zone_1": "{:.1%}".format(dist.zone_1),
                "zone_2": "{:.1%}".format(dist.zone_2),
                "zone_3": "{:.1%}".format(dist.zone_3),
                "zone_4": "{:.1%}".format(dist.zone_4),
                "zone_5_plus": "{:.1%}".format(dist.zone_5_plus)
            },
            "zone_time_hours": {k: round(v, 1) for k, v in zone_times.items()},
            "key_workouts": workouts,
            "adaptation_focus": phase_params.adaptation_focus,
            "recovery_emphasis": phase_params.recovery_emphasis,
            "progression_rate": phase_params.progression_rate
        }
    
    def get_deload_coaching_context(self, phase, deload_info):
        """Generate coaching context that includes deload information."""
        
        base_context = self.get_coaching_context_for_claude(phase, [])
        
        if deload_info['is_deload_week']:
            deload_context = f"""
DELOAD WEEK ALERT:
=================
This is a DELOAD WEEK - adjust training recommendations accordingly!

Deload Details:
- Trigger: {deload_info['deload_trigger']}
- Deload Type: {deload_info['deload_type']}
- Weeks Since Last Deload: {deload_info['weeks_since_deload']}
- 2:1 Pattern Enabled: {deload_info['fallback_2_1_enabled']}

DELOAD COACHING PRIORITIES:
1. RECOVERY is the primary goal this week
2. Reduce training stress to allow adaptation
3. Maintain some movement but avoid pushing limits
4. Focus on sleep, nutrition, and stress management
5. Prepare body for next training phase

DELOAD MODIFICATIONS SHOULD:
- Reduce volume and intensity as prescribed
- Emphasize Zone 1-2 activities
- Include more recovery-focused activities
- Avoid high-intensity sessions unless prescribed
- Consider massage, stretching, easy skills work
"""
            return base_context + deload_context
        
        else:
            non_deload_context = f"""
PROGRESSIVE TRAINING WEEK:
=========================
This is NOT a deload week - continue progressive overload.

Training Status:
- Weeks Since Last Deload: {deload_info['weeks_since_deload']}
- 2:1 Pattern Enabled: {deload_info['fallback_2_1_enabled']}
- Next Scheduled Deload: {'Week ' + str(3 - deload_info['weeks_since_deload']) if deload_info['fallback_2_1_enabled'] and deload_info['weeks_since_deload'] < 2 else 'Adaptive based on fatigue indicators'}

Continue building fitness with appropriate progressive overload while monitoring for signs of overreach.
"""
            return base_context + non_deload_context
    
    def set_upcoming_races(self, races_data):
        """Set race data for race-aware deload planning."""
        self.upcoming_races = races_data or []
        self.race_aware_mode = len(self.upcoming_races) > 0
        
        # Find next A-race
        a_races = [race for race in self.upcoming_races if race.get('race_priority') == 'A']
        if a_races:
            self.next_a_race = a_races[0]
            race_date = self.next_a_race.get('start_date_local', '')[:10]
            try:
                race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                self.days_to_a_race = (race_datetime - datetime.now()).days
            except ValueError:
                self.days_to_a_race = None
    
    def get_race_aware_deload_rationale(self) -> str:
        """Get explanation of race-aware deload decisions."""
        if not self.race_aware_mode:
            return "No upcoming A-races - standard deload triggers apply."
        
        race_name = self.next_a_race.get('name', 'A-Race')
        
        if self.days_to_a_race and self.days_to_a_race <= 35:
            return f"""RACE-AWARE DELOAD OVERRIDE: {race_name} in {self.days_to_a_race} days
            
Deload restrictions in effect:
            - Within 5 weeks of A-race preparation window
            - Maintaining training stimulus for race readiness
            - Using recovery modulation instead of full deloads
            - Race preparation takes priority over fatigue management
            
Alternative fatigue management:
            - Reduce intensity within workouts rather than skip sessions
            - Emphasize recovery between sessions
            - Monitor subjective feedback closely
            - Plan proper taper closer to race date"""
        else:
            return f"Safe deload window - {race_name} is {self.days_to_a_race} days away, allowing normal deload timing."
    
    def get_race_aware_deload_coaching_context(self, phase, deload_info):
        """Generate race-aware deload coaching context."""
        
        # Get base context
        base_context = self.get_deload_coaching_context(phase, deload_info)
        
        if not self.race_aware_mode:
            return base_context + "\n\n📝 NO A-RACES DETECTED - Standard deload protocols apply."
        
        race_context = "\n\n🏁 RACE-AWARE DELOAD CONSIDERATIONS:\n"
        race_name = self.next_a_race.get('name', 'A-Race')
        
        if self.days_to_a_race and self.days_to_a_race <= 35:
            race_context += f"🎯 A-RACE PROXIMITY: {race_name} in {self.days_to_a_race} days\n"
            race_context += "🚫 DELOAD RESTRICTED: Race preparation takes priority\n"
            race_context += "⚡ ALTERNATIVE STRATEGY: Use recovery modulation instead\n"
            race_context += "🎯 MAINTAIN STIMULUS: Keep training quality for race readiness\n"
        else:
            race_context += f"✅ SAFE DELOAD WINDOW: {race_name} is {self.days_to_a_race} days away\n"
            race_context += "📅 PLAN POST-DELOAD: Ensure recovery aligns with race build\n"
        
        # Show B/C races for context
        b_c_races = [race for race in self.upcoming_races if race.get('race_priority') in ['B', 'C']]
        if b_c_races:
            race_context += f"📋 {len(b_c_races)} B/C race(s) upcoming - can train through these\n"
        
        race_context += "\n⚠️ CRITICAL: All deload decisions must consider A-race timeline!"
        
        return base_context + race_context

# Example usage and testing
if __name__ == "__main__":
    # Initialize adaptive deload periodization
    adaptive_periodization = AdaptiveDeloadPeriodization(
        athlete_ftp=275,
        base_weekly_tss=350,
        philosophy=PeriodizationPhilosophy.HYBRID,
        enable_2_1_fallback=True
    )
    
    # Simulate some training data
    mock_historical_context = {
        'recent_activities': [
            {'load': 180, 'date': '2024-09-15'},
            {'load': 165, 'date': '2024-09-14'},
            {'load': 195, 'date': '2024-09-13'},
            {'load': 175, 'date': '2024-09-12'},
            {'load': 160, 'date': '2024-09-11'},
        ],
        'load_statistics': {
            'percentile_90': 170,
            'percentile_95': 185,
            'mean': 140
        }
    }
    
    mock_comments = [
        "Felt really tired today, legs were heavy",
        "Struggled to hit the power targets",
        "Exhausted after this workout",
        "Dead legs, could barely finish"
    ]
    
    # Test adaptive deload
    current_phase = adaptive_periodization.TrainingPhase.BASE_3
    
    print("🎯 ADAPTIVE DELOAD PERIODIZATION TEST")
    print("=" * 50)
    
    # Test 1: Normal week
    adaptive_periodization.weeks_since_deload = 1
    prescription, params = adaptive_periodization.generate_adaptive_workout_prescription(
        current_phase, historical_context=mock_historical_context
    )
    
    print(f"Week 2 after deload:")
    print(f"  Weekly TSS: {prescription['weekly_tss']}")
    print(f"  Is Deload: {prescription['deload_status']['is_deload_week']}")
    print(f"  Adaptation Focus: {prescription['adaptation_focus']}")
    
    # Test 2: Trigger 2:1 deload
    adaptive_periodization.weeks_since_deload = 2
    prescription, params = adaptive_periodization.generate_adaptive_workout_prescription(
        current_phase, historical_context=mock_historical_context
    )
    
    print(f"\nWeek 3 (2:1 trigger):")
    print(f"  Weekly TSS: {prescription['weekly_tss']}")
    print(f"  Is Deload: {prescription['deload_status']['is_deload_week']}")
    print(f"  Deload Trigger: {prescription['deload_status']['deload_trigger']}")
    print(f"  Deload Type: {prescription['deload_status']['deload_type']}")
    print(f"  Adaptation Focus: {prescription['adaptation_focus']}")
    
    # Test 3: Adaptive trigger (fatigue comments)
    adaptive_periodization.weeks_since_deload = 1
    prescription, params = adaptive_periodization.generate_adaptive_workout_prescription(
        current_phase, recent_comments=mock_comments
    )
    
    print(f"\nAdaptive trigger (fatigue comments):")
    print(f"  Weekly TSS: {prescription['weekly_tss']}")
    print(f"  Is Deload: {prescription['deload_status']['is_deload_week']}")
    print(f"  Deload Trigger: {prescription['deload_status']['deload_trigger']}")
    print(f"  Deload Type: {prescription['deload_status']['deload_type']}")
    print(f"  Recovery Emphasis: {prescription['recovery_emphasis']:.1f}")