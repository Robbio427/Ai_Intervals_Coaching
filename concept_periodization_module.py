#!/usr/bin/env python3
"""
CONCEPT: Season Periodization Module for AI Intervals Coach

This would add macro-cycle planning and goal-specific training phases
to complement the existing micro-cycle (weekly) adjustments.
"""

from datetime import datetime, timedelta
from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum

class TrainingPhase(Enum):
    BASE_1 = "aerobic_base"
    BASE_2 = "tempo_base" 
    BASE_3 = "sweet_spot_base"
    BUILD_1 = "threshold_build"
    BUILD_2 = "vo2_build"
    PEAK = "race_specific"
    RECOVERY = "active_recovery"
    MAINTENANCE = "fitness_maintenance"

class EventType(Enum):
    ROAD_RACE = "road_race"
    CRITERIUM = "criterium" 
    TIME_TRIAL = "time_trial"
    GRAN_FONDO = "gran_fondo"
    CLIMBING = "climbing_event"
    STAGE_RACE = "stage_race"

@dataclass
class GoalEvent:
    """Represents a target race or event."""
    name: str
    date: datetime
    event_type: EventType
    priority: int  # 1=A-race, 2=B-race, 3=C-race
    duration_hours: float
    terrain_difficulty: int  # 1-5 scale
    target_power_profile: Dict[str, float]  # e.g., {"5min": 350, "20min": 275, "60min": 250}

@dataclass 
class TrainingBlock:
    """Represents a mesocycle (typically 3-6 weeks)."""
    phase: TrainingPhase
    start_date: datetime
    duration_weeks: int
    weekly_tss_target: int
    intensity_distribution: Dict[str, float]  # Z1, Z2, Z3, Z4, Z5+
    key_workout_types: List[str]
    adaptation_focus: str

class SeasonPeriodization:
    """Manages long-term training periodization."""
    
    def __init__(self, athlete_ftp: int, goal_events: List[GoalEvent]):
        self.athlete_ftp = athlete_ftp
        self.goal_events = sorted(goal_events, key=lambda x: x.date)
        self.training_blocks: List[TrainingBlock] = []
    
    def create_season_plan(self, season_start: datetime, season_end: datetime) -> List[TrainingBlock]:
        """Generate a complete season periodization plan."""
        
        # Identify A-priority events
        a_races = [e for e in self.goal_events if e.priority == 1]
        
        # Plan backwards from each A-race
        blocks = []
        for race in a_races:
            blocks.extend(self._plan_for_event(race))
        
        # Fill gaps with base/maintenance phases
        blocks = self._fill_base_phases(blocks, season_start, season_end)
        
        return sorted(blocks, key=lambda x: x.start_date)
    
    def _plan_for_event(self, event: GoalEvent) -> List[TrainingBlock]:
        """Plan training blocks leading up to a specific event."""
        blocks = []
        current_date = event.date
        
        # Peak phase (1-2 weeks before event)
        peak_block = TrainingBlock(
            phase=TrainingPhase.PEAK,
            start_date=current_date - timedelta(weeks=2),
            duration_weeks=2,
            weekly_tss_target=self._calculate_peak_tss(event),
            intensity_distribution=self._get_peak_intensity_distribution(event.event_type),
            key_workout_types=self._get_race_specific_workouts(event.event_type),
            adaptation_focus=f"Race-specific preparation for {event.event_type.value}"
        )
        blocks.append(peak_block)
        current_date = peak_block.start_date
        
        # Build phases (6-8 weeks before event)
        build_2 = TrainingBlock(
            phase=TrainingPhase.BUILD_2,
            start_date=current_date - timedelta(weeks=4),
            duration_weeks=4,
            weekly_tss_target=int(self._calculate_peak_tss(event) * 1.15),
            intensity_distribution={"Z1": 0.4, "Z2": 0.25, "Z3": 0.15, "Z4": 0.12, "Z5+": 0.08},
            key_workout_types=["vo2_intervals", "threshold_intervals", "race_simulations"],
            adaptation_focus="VO2max and neuromuscular power development"
        )
        blocks.append(build_2)
        current_date = build_2.start_date
        
        build_1 = TrainingBlock(
            phase=TrainingPhase.BUILD_1,
            start_date=current_date - timedelta(weeks=4),
            duration_weeks=4,
            weekly_tss_target=int(self._calculate_peak_tss(event) * 1.1),
            intensity_distribution={"Z1": 0.45, "Z2": 0.25, "Z3": 0.15, "Z4": 0.15, "Z5+": 0.0},
            key_workout_types=["threshold_intervals", "sweet_spot", "tempo"],
            adaptation_focus="Lactate threshold and sustainable power development"
        )
        blocks.append(build_1)
        
        return blocks
    
    def _calculate_peak_tss(self, event: GoalEvent) -> int:
        """Calculate appropriate weekly TSS during peak phase."""
        base_tss = 300  # Conservative base
        
        # Adjust based on event type
        if event.event_type == EventType.GRAN_FONDO:
            base_tss += 50  # Need higher volume
        elif event.event_type == EventType.CRITERIUM:
            base_tss -= 25  # Lower volume, higher intensity
        
        # Adjust for event priority
        if event.priority == 1:  # A-race
            base_tss += 25
        
        return base_tss
    
    def _get_race_specific_workouts(self, event_type: EventType) -> List[str]:
        """Get workout types specific to the target event."""
        workout_mapping = {
            EventType.ROAD_RACE: ["race_simulations", "group_rides", "attack_intervals"],
            EventType.CRITERIUM: ["short_intervals", "sprint_intervals", "cornering_practice"],
            EventType.TIME_TRIAL: ["threshold_intervals", "aero_position", "pacing_practice"],
            EventType.GRAN_FONDO: ["long_endurance", "climbing_repeats", "nutrition_practice"],
            EventType.CLIMBING: ["climbing_intervals", "power_to_weight", "gradient_specific"],
            EventType.STAGE_RACE: ["multi_day_simulation", "recovery_rides", "varied_intensity"]
        }
        return workout_mapping.get(event_type, ["general_intervals"])
    
    def get_current_phase_recommendations(self, current_date: datetime) -> Dict:
        """Get training recommendations for current phase."""
        current_block = None
        for block in self.training_blocks:
            block_end = block.start_date + timedelta(weeks=block.duration_weeks)
            if block.start_date <= current_date <= block_end:
                current_block = block
                break
        
        if not current_block:
            return {"phase": "maintenance", "recommendations": ["Base endurance work"]}
        
        return {
            "current_phase": current_block.phase.value,
            "weeks_remaining": (current_date - current_block.start_date).days // 7,
            "weekly_tss_target": current_block.weekly_tss_target,
            "intensity_focus": current_block.intensity_distribution,
            "key_workouts": current_block.key_workout_types,
            "adaptation_focus": current_block.adaptation_focus,
            "phase_specific_adjustments": self._get_phase_adjustments(current_block)
        }
    
    def _get_phase_adjustments(self, block: TrainingBlock) -> Dict:
        """Get phase-specific training adjustments."""
        adjustments = {
            TrainingPhase.BASE_1: {
                "intensity_cap": 0.75,  # Max 75% of FTP
                "volume_emphasis": 1.2,  # 20% higher volume
                "recovery_emphasis": 1.0
            },
            TrainingPhase.BUILD_2: {
                "intensity_cap": 1.2,   # Up to 120% of FTP
                "volume_emphasis": 0.9,  # Slightly lower volume
                "recovery_emphasis": 1.3  # 30% more recovery needed
            },
            TrainingPhase.PEAK: {
                "intensity_cap": 1.0,   # Race-specific intensities
                "volume_emphasis": 0.7,  # Lower volume
                "recovery_emphasis": 1.5  # Much more recovery
            }
        }
        return adjustments.get(block.phase, {})

def integrate_with_existing_system():
    """
    Integration points with existing AI Intervals Coach system:
    
    1. Historical Analysis Integration:
       - Use 180-day data to validate phase progression
       - Adjust targets based on actual vs planned progression
    
    2. Weekly Adjustment Integration:
       - Current micro-cycle adjustments respect macro-cycle phase
       - Fatigue management within phase constraints
    
    3. Claude Integration:
       - Include current phase context in all analysis
       - Phase-appropriate workout modifications
       - Long-term progression tracking
    
    4. Goal Event Integration:
       - Intervals.icu calendar integration for race dates
       - Automatic phase adjustments as events approach
       - Post-race recovery planning
    """
    pass

# Example usage:
if __name__ == "__main__":
    # Define season goals
    goals = [
        GoalEvent(
            name="Spring Classic", 
            date=datetime(2025, 4, 15),
            event_type=EventType.ROAD_RACE,
            priority=1,
            duration_hours=4.5,
            terrain_difficulty=4,
            target_power_profile={"5min": 350, "20min": 275, "60min": 250}
        ),
        GoalEvent(
            name="Gran Fondo",
            date=datetime(2025, 7, 20), 
            event_type=EventType.GRAN_FONDO,
            priority=2,
            duration_hours=6.0,
            terrain_difficulty=5,
            target_power_profile={"20min": 265, "60min": 240, "180min": 220}
        )
    ]
    
    # Create periodization plan
    periodizer = SeasonPeriodization(athlete_ftp=275, goal_events=goals)
    season_plan = periodizer.create_season_plan(
        datetime(2025, 1, 1), 
        datetime(2025, 12, 31)
    )
    
    # Get current recommendations
    current_recs = periodizer.get_current_phase_recommendations(datetime.now())
    print(f"Current phase: {current_recs.get('current_phase')}")
    print(f"Weekly TSS target: {current_recs.get('weekly_tss_target')}")
    print(f"Key workouts: {current_recs.get('key_workouts')}")