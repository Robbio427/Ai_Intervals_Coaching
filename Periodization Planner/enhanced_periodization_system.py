#!/usr/bin/env python3
"""
Enhanced Periodization System for AI Intervals Coach
Supports multiple coaching philosophies: Polarized, Pyramidal, and Hybrid approaches

Builds upon the concept_periodization_module.py with practical coaching methodologies.
"""

from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import statistics

class PeriodizationPhilosophy(Enum):
    """Different training distribution philosophies."""
    POLARIZED = "polarized"          # 80/20 approach - mostly easy, some very hard
    PYRAMIDAL = "pyramidal"          # Traditional - decreasing volume as intensity increases
    THRESHOLD = "threshold"          # Sweet spot/tempo focused
    HYBRID = "hybrid"                # Adaptive combination based on phase

class CoachingApproach(Enum):
    """Overall coaching methodologies."""
    TRADITIONAL_PERIODIZATION = "traditional"      # Classic base->build->peak
    REVERSE_PERIODIZATION = "reverse"              # High intensity first
    BLOCK_PERIODIZATION = "block"                  # Focused training blocks
    CONJUGATE = "conjugate"                        # Multiple qualities simultaneously

@dataclass
class TrainingDistribution:
    """Defines intensity distribution for a training philosophy."""
    zone_1: float
    zone_2: float
    zone_3: float
    zone_4: float
    zone_5_plus: float
    
    def validate(self) -> bool:
        """Ensure distribution adds up to 1.0"""
        return abs(sum([self.zone_1, self.zone_2, self.zone_3, self.zone_4, self.zone_5_plus]) - 1.0) < 0.01

# Pre-defined training distributions
TRAINING_DISTRIBUTIONS = {
    PeriodizationPhilosophy.POLARIZED: {
        "base": TrainingDistribution(0.05, 0.75, 0.05, 0.10, 0.05),
        "build": TrainingDistribution(0.05, 0.70, 0.05, 0.10, 0.10),
        "peak": TrainingDistribution(0.10, 0.60, 0.05, 0.15, 0.10)
    },
    PeriodizationPhilosophy.PYRAMIDAL: {
        "base": TrainingDistribution(0.10, 0.65, 0.15, 0.08, 0.02),
        "build": TrainingDistribution(0.08, 0.55, 0.20, 0.12, 0.05),
        "peak": TrainingDistribution(0.05, 0.50, 0.25, 0.15, 0.05)
    },
    PeriodizationPhilosophy.THRESHOLD: {
        "base": TrainingDistribution(0.10, 0.60, 0.20, 0.08, 0.02),
        "build": TrainingDistribution(0.05, 0.50, 0.25, 0.18, 0.02),
        "peak": TrainingDistribution(0.05, 0.45, 0.20, 0.25, 0.05)
    }
}

@dataclass
class PhaseParameters:
    """Parameters that define how a training phase should be executed."""
    intensity_distribution: TrainingDistribution
    weekly_tss_multiplier: float
    key_workout_types: List[str]
    adaptation_focus: str
    recovery_emphasis: float
    progression_rate: float

class EnhancedPeriodization:
    """Enhanced periodization system with multiple coaching philosophies."""
    
    def __init__(self, 
                 athlete_ftp: int, 
                 base_weekly_tss: int = 350,
                 philosophy: PeriodizationPhilosophy = PeriodizationPhilosophy.HYBRID,
                 coaching_approach: CoachingApproach = CoachingApproach.TRADITIONAL_PERIODIZATION):
        
        self.athlete_ftp = athlete_ftp
        self.base_weekly_tss = base_weekly_tss
        self.philosophy = philosophy
        self.coaching_approach = coaching_approach
        
        # Initialize with concept_periodization_module classes
        from concept_periodization_module import TrainingPhase, EventType, GoalEvent, TrainingBlock
        self.TrainingPhase = TrainingPhase
        self.EventType = EventType
        self.GoalEvent = GoalEvent
        self.TrainingBlock = TrainingBlock
        
        self.goal_events: List[GoalEvent] = []
        self.training_blocks: List[TrainingBlock] = []
        
        # Race awareness attributes
        self.upcoming_races: List[Dict] = []
        self.next_a_race: Optional[Dict] = None
        self.days_to_a_race: Optional[int] = None
        self.race_aware_mode: bool = False
        
        # Planning start date support
        self.planning_start_date: datetime = datetime.now()
        self.custom_start_date: bool = False
    
    def set_philosophy_for_phase(self, phase: 'TrainingPhase') -> PeriodizationPhilosophy:
        """Determine which philosophy to use for a specific training phase."""
        if self.philosophy != PeriodizationPhilosophy.HYBRID:
            return self.philosophy
        
        # Hybrid approach: adapt philosophy based on phase
        hybrid_mapping = {
            self.TrainingPhase.BASE_1: PeriodizationPhilosophy.POLARIZED,
            self.TrainingPhase.BASE_2: PeriodizationPhilosophy.PYRAMIDAL,
            self.TrainingPhase.BASE_3: PeriodizationPhilosophy.THRESHOLD,
            self.TrainingPhase.BUILD_1: PeriodizationPhilosophy.THRESHOLD,
            self.TrainingPhase.BUILD_2: PeriodizationPhilosophy.POLARIZED,
            self.TrainingPhase.PEAK: PeriodizationPhilosophy.POLARIZED,
            self.TrainingPhase.RECOVERY: PeriodizationPhilosophy.POLARIZED,
            self.TrainingPhase.MAINTENANCE: PeriodizationPhilosophy.PYRAMIDAL
        }
        
        return hybrid_mapping.get(phase, PeriodizationPhilosophy.PYRAMIDAL)
    
    def get_phase_parameters(self, phase: 'TrainingPhase', event_type: Optional['EventType'] = None) -> PhaseParameters:
        """Get detailed parameters for a specific training phase."""
        
        # Determine philosophy for this phase
        phase_philosophy = self.set_philosophy_for_phase(phase)
        
        # Get base distribution
        phase_name = "base"
        if phase in [self.TrainingPhase.BUILD_1, self.TrainingPhase.BUILD_2]:
            phase_name = "build"
        elif phase == self.TrainingPhase.PEAK:
            phase_name = "peak"
        
        base_distribution = TRAINING_DISTRIBUTIONS[phase_philosophy][phase_name]
        
        # Adjust for event type if specified
        if event_type:
            base_distribution = self._adjust_distribution_for_event(base_distribution, event_type)
        
        # Define phase-specific parameters
        phase_params = {
            self.TrainingPhase.BASE_1: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=0.85,
                key_workout_types=["aerobic_endurance", "recovery_spins", "easy_group_rides"],
                adaptation_focus="Aerobic capacity and fat oxidation",
                recovery_emphasis=0.8,  # Less recovery needed
                progression_rate=0.05   # 5% weekly increase
            ),
            
            self.TrainingPhase.BASE_2: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=0.95,
                key_workout_types=["tempo_intervals", "aerobic_endurance", "climbing_endurance"],
                adaptation_focus="Aerobic power and muscular endurance",
                recovery_emphasis=0.9,
                progression_rate=0.04
            ),
            
            self.TrainingPhase.BASE_3: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=1.05,
                key_workout_types=["sweet_spot", "threshold_intervals", "tempo_builds"],
                adaptation_focus="Lactate threshold and sustainable power",
                recovery_emphasis=1.0,
                progression_rate=0.03
            ),
            
            self.TrainingPhase.BUILD_1: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=1.1,
                key_workout_types=["threshold_intervals", "over_unders", "race_simulation"],
                adaptation_focus="FTP improvement and race-specific power",
                recovery_emphasis=1.2,
                progression_rate=0.02
            ),
            
            self.TrainingPhase.BUILD_2: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=1.15,
                key_workout_types=["vo2_intervals", "short_power", "neuromuscular"],
                adaptation_focus="VO2max and peak power capabilities",
                recovery_emphasis=1.4,
                progression_rate=0.01
            ),
            
            self.TrainingPhase.PEAK: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=0.75,
                key_workout_types=["race_openers", "short_efforts", "skill_work"],
                adaptation_focus="Peak freshness and race-specific skills",
                recovery_emphasis=1.8,
                progression_rate=-0.1  # Taper
            ),
            
            self.TrainingPhase.RECOVERY: PhaseParameters(
                intensity_distribution=TrainingDistribution(0.15, 0.80, 0.05, 0.00, 0.00),
                weekly_tss_multiplier=0.5,
                key_workout_types=["recovery_spins", "easy_endurance", "cross_training"],
                adaptation_focus="Physical and mental recovery",
                recovery_emphasis=2.0,
                progression_rate=0.0
            )
        }
        
        return phase_params.get(phase, phase_params[self.TrainingPhase.BASE_2])
    
    def _adjust_distribution_for_event(self, base_distribution: TrainingDistribution, event_type: 'EventType') -> TrainingDistribution:
        """Adjust training distribution based on target event type."""
        
        # Event-specific adjustments
        adjustments = {
            self.EventType.CRITERIUM: {"zone_5_plus": 0.05, "zone_4": -0.02, "zone_2": -0.03},
            self.EventType.TIME_TRIAL: {"zone_4": 0.08, "zone_3": 0.02, "zone_2": -0.10},
            self.EventType.GRAN_FONDO: {"zone_2": 0.10, "zone_3": 0.05, "zone_4": -0.15},
            self.EventType.CLIMBING: {"zone_4": 0.05, "zone_3": 0.03, "zone_1": -0.08},
            self.EventType.STAGE_RACE: {"zone_2": 0.05, "zone_3": 0.03, "zone_5_plus": -0.08}
        }
        
        if event_type not in adjustments:
            return base_distribution
        
        # Apply adjustments
        adj = adjustments[event_type]
        new_dist = TrainingDistribution(
            zone_1=max(0, base_distribution.zone_1 + adj.get("zone_1", 0)),
            zone_2=max(0, base_distribution.zone_2 + adj.get("zone_2", 0)),
            zone_3=max(0, base_distribution.zone_3 + adj.get("zone_3", 0)),
            zone_4=max(0, base_distribution.zone_4 + adj.get("zone_4", 0)),
            zone_5_plus=max(0, base_distribution.zone_5_plus + adj.get("zone_5_plus", 0))
        )
        
        # Normalize to ensure sum = 1.0
        total = new_dist.zone_1 + new_dist.zone_2 + new_dist.zone_3 + new_dist.zone_4 + new_dist.zone_5_plus
        if total > 0:
            new_dist.zone_1 /= total
            new_dist.zone_2 /= total
            new_dist.zone_3 /= total
            new_dist.zone_4 /= total
            new_dist.zone_5_plus /= total
        
        return new_dist
    
    def generate_workout_prescription(self, phase: 'TrainingPhase', event_type: Optional['EventType'] = None) -> Dict:
        """Generate specific workout prescriptions for a training phase."""
        
        phase_params = self.get_phase_parameters(phase, event_type)
        weekly_tss = int(self.base_weekly_tss * phase_params.weekly_tss_multiplier)
        
        # Calculate zone durations based on distribution
        dist = phase_params.intensity_distribution
        
        # Estimate time in each zone (assuming different TSS/hour for each zone)
        zone_tss_rates = {
            "zone_1": 40,   # TSS per hour
            "zone_2": 60,
            "zone_3": 85,
            "zone_4": 100,
            "zone_5_plus": 120
        }
        
        # Calculate time distribution
        total_training_time = 0
        zone_times = {}
        
        for zone, percentage in [("zone_1", dist.zone_1), ("zone_2", dist.zone_2), 
                                ("zone_3", dist.zone_3), ("zone_4", dist.zone_4), 
                                ("zone_5_plus", dist.zone_5_plus)]:
            zone_tss = weekly_tss * percentage
            zone_time_hours = zone_tss / zone_tss_rates[zone]
            zone_times[zone] = zone_time_hours
            total_training_time += zone_time_hours
        
        # Generate specific workouts based on key workout types
        workouts = self._generate_specific_workouts(phase_params, zone_times)
        
        return {
            "philosophy": self.set_philosophy_for_phase(phase).value,
            "weekly_tss": weekly_tss,
            "total_hours": round(total_training_time, 1),
            "intensity_distribution": {
                "zone_1": f"{dist.zone_1:.1%}",
                "zone_2": f"{dist.zone_2:.1%}",
                "zone_3": f"{dist.zone_3:.1%}",
                "zone_4": f"{dist.zone_4:.1%}",
                "zone_5_plus": f"{dist.zone_5_plus:.1%}"
            },
            "zone_time_hours": {k: round(v, 1) for k, v in zone_times.items()},
            "key_workouts": workouts,
            "adaptation_focus": phase_params.adaptation_focus,
            "recovery_emphasis": phase_params.recovery_emphasis
        }
    
    def _generate_specific_workouts(self, phase_params: PhaseParameters, zone_times: Dict[str, float]) -> List[Dict]:
        """Generate specific workout structures."""
        
        workouts = []
        
        # Map workout types to specific structures
        workout_templates = {
            "aerobic_endurance": {
                "name": "Aerobic Endurance",
                "structure": f"2h {int(self.athlete_ftp * 0.65)}-{int(self.athlete_ftp * 0.75)}w",
                "description": "Steady aerobic base building"
            },
            "sweet_spot": {
                "name": "Sweet Spot Intervals",
                "structure": f"3x\n- 20m {int(self.athlete_ftp * 0.88)}-{int(self.athlete_ftp * 0.94)}w\n- 5m {int(self.athlete_ftp * 0.5)}w",
                "description": "Sweet spot power development"
            },
            "threshold_intervals": {
                "name": "Threshold Intervals",
                "structure": f"4x\n- 8m {int(self.athlete_ftp * 0.95)}-{int(self.athlete_ftp * 1.05)}w\n- 4m {int(self.athlete_ftp * 0.5)}w",
                "description": "Lactate threshold development"
            },
            "vo2_intervals": {
                "name": "VO2max Intervals",
                "structure": f"6x\n- 4m {int(self.athlete_ftp * 1.15)}-{int(self.athlete_ftp * 1.25)}w\n- 4m {int(self.athlete_ftp * 0.5)}w",
                "description": "VO2max power development"
            },
            "tempo_intervals": {
                "name": "Tempo Intervals",
                "structure": f"2x\n- 30m {int(self.athlete_ftp * 0.76)}-{int(self.athlete_ftp * 0.87)}w\n- 10m {int(self.athlete_ftp * 0.5)}w",
                "description": "Tempo endurance building"
            }
        }
        
        # Select workouts based on key workout types
        for workout_type in phase_params.key_workout_types:
            if workout_type in workout_templates:
                workouts.append(workout_templates[workout_type])
        
        return workouts
    
    def get_coaching_context_for_claude(self, current_phase: 'TrainingPhase', upcoming_events: List) -> str:
        """Generate coaching context for Claude AI integration."""
        
        philosophy = self.set_philosophy_for_phase(current_phase)
        phase_params = self.get_phase_parameters(current_phase)
        
        context = f"""CURRENT PERIODIZATION CONTEXT:
=================================

Current Training Phase: {current_phase.value}
Periodization Philosophy: {philosophy.value}
Coaching Approach: {self.coaching_approach.value}

PHASE-SPECIFIC PARAMETERS:
- Weekly TSS Target: {int(self.base_weekly_tss * phase_params.weekly_tss_multiplier)}
- Recovery Emphasis: {phase_params.recovery_emphasis} (1.0 = normal)
- Adaptation Focus: {phase_params.adaptation_focus}
- Progression Rate: {phase_params.progression_rate:+.1%} per week

INTENSITY DISTRIBUTION TARGETS:
- Zone 1 (Recovery): {phase_params.intensity_distribution.zone_1:.1%}
- Zone 2 (Aerobic): {phase_params.intensity_distribution.zone_2:.1%}
- Zone 3 (Tempo): {phase_params.intensity_distribution.zone_3:.1%}
- Zone 4 (Threshold): {phase_params.intensity_distribution.zone_4:.1%}
- Zone 5+ (VO2max+): {phase_params.intensity_distribution.zone_5_plus:.1%}

KEY WORKOUT TYPES FOR THIS PHASE:
{chr(10).join(f"- {workout_type}" for workout_type in phase_params.key_workout_types)}

COACHING ADJUSTMENTS SHOULD:
1. Respect the current periodization philosophy ({philosophy.value})
2. Align with the adaptation focus: {phase_params.adaptation_focus}
3. Consider recovery emphasis multiplier: {phase_params.recovery_emphasis}
4. Maintain appropriate intensity distribution for this phase
5. Support weekly progression rate of {phase_params.progression_rate:+.1%}
"""
        
        return context
    
    def set_planning_start_date(self, start_date: str) -> None:
        """Set custom start date for periodization planning.
        
        Args:
            start_date: Date string in format 'YYYY-MM-DD'
        """
        try:
            parsed_date = datetime.strptime(start_date, '%Y-%m-%d')
            self.planning_start_date = parsed_date
            self.custom_start_date = True
            print(f"✅ Set periodization start date to: {start_date}")
        except ValueError:
            print(f"⚠️  Invalid date format '{start_date}'. Use YYYY-MM-DD format.")
    
    def get_current_planning_date(self) -> datetime:
        """Get the current date for periodization planning calculations."""
        return self.planning_start_date
    
    def get_days_to_race_from_planning_date(self, race_date: str) -> int:
        """Calculate days to race from planning start date."""
        try:
            race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
            return (race_datetime - self.planning_start_date).days
        except ValueError:
            return 0
    
    def set_upcoming_races(self, races_data: List[Dict]):
        """Set race data for race-aware periodization."""
        self.upcoming_races = races_data or []
        self.race_aware_mode = len(self.upcoming_races) > 0
        
        # Find next A-race
        a_races = [race for race in self.upcoming_races if race.get('race_priority') == 'A']
        if a_races:
            self.next_a_race = a_races[0]
            race_date = self.next_a_race.get('start_date_local', '')[:10]
            try:
                race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                self.days_to_a_race = (race_datetime - self.planning_start_date).days
            except ValueError:
                self.days_to_a_race = None
    
    def get_race_appropriate_phase(self) -> Optional['TrainingPhase']:
        """Suggest training phase based on A-race timeline."""
        if not self.race_aware_mode or not self.days_to_a_race:
            return None
        
        # Phase recommendations based on days to A-race
        if self.days_to_a_race <= 7:
            return self.TrainingPhase.PEAK  # Taper phase
        elif self.days_to_a_race <= 21:
            return self.TrainingPhase.BUILD_2  # Final build
        elif self.days_to_a_race <= 42:
            return self.TrainingPhase.BUILD_1  # Build phase
        elif self.days_to_a_race <= 84:
            return self.TrainingPhase.BASE_3  # Specific base
        elif self.days_to_a_race <= 126:
            return self.TrainingPhase.BASE_2  # General base
        else:
            return self.TrainingPhase.BASE_1  # Early base
    
    def get_race_aware_coaching_context(self, current_phase: 'TrainingPhase') -> str:
        """Generate race-aware coaching context for Claude AI."""
        
        # Get base context
        base_context = self.get_coaching_context_for_claude(current_phase, [])
        
        if not self.race_aware_mode:
            return base_context + "\n\n📝 NO UPCOMING RACES - Focus on general fitness development."
        
        race_context = "\n\n🏁 RACE-AWARE PERIODIZATION CONTEXT:\n"
        
        # A-races get priority
        a_races = [race for race in self.upcoming_races if race.get('race_priority') == 'A']
        if a_races and self.days_to_a_race:
            race_name = self.next_a_race.get('name', 'A-Race')
            suggested_phase = self.get_race_appropriate_phase()
            
            race_context += f"🎯 PRIMARY A-RACE: {race_name} - {self.days_to_a_race} days away\n"
            race_context += f"📅 SUGGESTED PHASE: {suggested_phase.value if suggested_phase else 'Unknown'}\n"
            
            if self.days_to_a_race <= 7:
                race_context += "⚡ TAPER PHASE: Reduce volume 50-70%, maintain race sharpness\n"
            elif self.days_to_a_race <= 21:
                race_context += "🔥 FINAL BUILD: Race-specific intervals, avoid overreaching\n"
            elif self.days_to_a_race <= 42:
                race_context += "💪 BUILD PHASE: Progressive overload toward race fitness\n"
            else:
                race_context += "📈 BASE PHASE: Build aerobic foundation for race prep\n"
        
        # B/C races mentioned but not prioritized
        b_c_races = [race for race in self.upcoming_races if race.get('race_priority') in ['B', 'C']]
        if b_c_races:
            race_context += f"📅 {len(b_c_races)} B/C race(s) detected - treat as training opportunities\n"
        
        race_context += "\n⚠️ CRITICAL: All periodization must align with A-race preparation timeline!"
        race_context += "\n🎯 RACE PREPARATION PRIORITY: A-race performance takes precedence over general fitness."
        
        return base_context + race_context
    
    def adjust_phase_for_race_timeline(self, current_phase: 'TrainingPhase') -> PhaseParameters:
        """Adjust phase parameters based on race timeline."""
        if not self.race_aware_mode or not self.days_to_a_race:
            return self.get_phase_parameters(current_phase)
        
        # Get base parameters
        params = self.get_phase_parameters(current_phase)
        
        # Adjust for race timeline
        if self.days_to_a_race <= 7:
            # Taper adjustments
            params.weekly_tss_multiplier *= 0.6  # Significant volume reduction
            params.recovery_emphasis *= 1.5  # Increase recovery focus
            params.adaptation_focus = "Race preparation and taper"
        elif self.days_to_a_race <= 21:
            # Final build adjustments
            params.weekly_tss_multiplier *= 0.9  # Slight volume reduction
            params.recovery_emphasis *= 1.2  # Increase recovery
            params.adaptation_focus = "Race-specific power and race readiness"
        elif self.days_to_a_race <= 42:
            # Build phase - maintain current parameters but adjust focus
            params.adaptation_focus = "Race-specific fitness development"
        
        return params

def integrate_with_claude_coaching():
    """
    Integration instructions for the existing Claude coaching system:
    
    1. Add periodization context to all Claude prompts
    2. Use phase-specific workout modifications
    3. Respect intensity distribution targets
    4. Include philosophy-specific coaching cues
    """
    return """
    INTEGRATION STEPS:
    
    1. Initialize EnhancedPeriodization with athlete's current goals and FTP
    2. Determine current training phase based on upcoming events
    3. Include get_coaching_context_for_claude() output in all Claude prompts
    4. Use generate_workout_prescription() to validate proposed modifications
    5. Ensure all workout adjustments align with current periodization philosophy
    """

# Example usage
if __name__ == "__main__":
    # Initialize enhanced periodization
    periodization = EnhancedPeriodization(
        athlete_ftp=275,
        base_weekly_tss=350,
        philosophy=PeriodizationPhilosophy.HYBRID,
        coaching_approach=CoachingApproach.TRADITIONAL_PERIODIZATION
    )
    
    # Get recommendations for current phase
    from concept_periodization_module import TrainingPhase, EventType
    
    current_phase = TrainingPhase.BASE_3
    workout_prescription = periodization.generate_workout_prescription(current_phase)
    
    print("🎯 ENHANCED PERIODIZATION RECOMMENDATIONS")
    print("=" * 50)
    print(f"Philosophy: {workout_prescription['philosophy'].title()}")
    print(f"Weekly TSS: {workout_prescription['weekly_tss']}")
    print(f"Total Hours: {workout_prescription['total_hours']}")
    print(f"Adaptation Focus: {workout_prescription['adaptation_focus']}")
    
    print("\n📊 INTENSITY DISTRIBUTION:")
    for zone, percentage in workout_prescription['intensity_distribution'].items():
        time_hours = workout_prescription['zone_time_hours'][zone]
        print(f"  {zone.title()}: {percentage} ({time_hours}h)")
    
    print("\n🏋️ KEY WORKOUTS:")
    for i, workout in enumerate(workout_prescription['key_workouts'], 1):
        print(f"  {i}. {workout['name']}")
        print(f"     Structure: {workout['structure']}")
        print(f"     Focus: {workout['description']}")
    
    print("\n🤖 CLAUDE COACHING CONTEXT:")
    claude_context = periodization.get_coaching_context_for_claude(current_phase, [])
    print(claude_context)