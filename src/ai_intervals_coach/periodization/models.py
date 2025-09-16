"""
Core data models for season periodization and training planning.
"""

from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import json

class TrainingPhase(Enum):
    """Training phase types following traditional periodization."""
    BASE_1 = "aerobic_base"
    BASE_2 = "tempo_base" 
    BASE_3 = "sweet_spot_base"
    BUILD_1 = "threshold_build"
    BUILD_2 = "vo2_build"
    PEAK = "race_specific"
    RECOVERY = "active_recovery"
    MAINTENANCE = "fitness_maintenance"
    TRANSITION = "off_season"

class EventType(Enum):
    """Types of cycling events/races."""
    ROAD_RACE = "road_race"
    CRITERIUM = "criterium" 
    TIME_TRIAL = "time_trial"
    GRAN_FONDO = "gran_fondo"
    CLIMBING = "climbing_event"
    STAGE_RACE = "stage_race"
    CYCLOCROSS = "cyclocross"
    MTB_XC = "mtb_xc"
    TRIATHLON = "triathlon"
    GENERAL_FITNESS = "general_fitness"

class EventPriority(Enum):
    """Event priority levels."""
    A_RACE = 1  # Peak form required
    B_RACE = 2  # Good form desired
    C_RACE = 3  # Training race/fun event

@dataclass
class PowerProfile:
    """Target power profile for different durations."""
    sprint_5s: Optional[int] = None      # 5-second power
    neuromuscular_15s: Optional[int] = None  # 15-second power
    anaerobic_1min: Optional[int] = None     # 1-minute power
    vo2max_5min: Optional[int] = None        # 5-minute power
    threshold_20min: Optional[int] = None    # 20-minute power (FTP)
    tempo_60min: Optional[int] = None        # 1-hour power
    endurance_4hr: Optional[int] = None      # 4-hour power
    
    def to_dict(self) -> Dict[str, int]:
        """Convert to dictionary for storage."""
        return {k: v for k, v in self.__dict__.items() if v is not None}
    
    @classmethod
    def from_dict(cls, data: Dict[str, int]) -> 'PowerProfile':
        """Create from dictionary."""
        return cls(**data)

@dataclass
class GoalEvent:
    """Represents a target race or training goal."""
    id: str
    name: str
    date: datetime
    event_type: EventType
    priority: EventPriority
    duration_hours: float
    terrain_difficulty: int  # 1-5 scale
    power_profile_targets: PowerProfile
    description: Optional[str] = None
    location: Optional[str] = None
    intervals_event_id: Optional[str] = None  # Link to intervals.icu event
    
    @property
    def days_until_event(self) -> int:
        """Days until the event."""
        return (self.date - datetime.now()).days
    
    @property
    def is_past(self) -> bool:
        """Whether the event is in the past."""
        return self.date < datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage."""
        return {
            'id': self.id,
            'name': self.name,
            'date': self.date.isoformat(),
            'event_type': self.event_type.value,
            'priority': self.priority.value,
            'duration_hours': self.duration_hours,
            'terrain_difficulty': self.terrain_difficulty,
            'power_profile_targets': self.power_profile_targets.to_dict(),
            'description': self.description,
            'location': self.location,
            'intervals_event_id': self.intervals_event_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'GoalEvent':
        """Create from dictionary."""
        return cls(
            id=data['id'],
            name=data['name'],
            date=datetime.fromisoformat(data['date']),
            event_type=EventType(data['event_type']),
            priority=EventPriority(data['priority']),
            duration_hours=data['duration_hours'],
            terrain_difficulty=data['terrain_difficulty'],
            power_profile_targets=PowerProfile.from_dict(data['power_profile_targets']),
            description=data.get('description'),
            location=data.get('location'),
            intervals_event_id=data.get('intervals_event_id')
        )

@dataclass 
class TrainingBlock:
    """Represents a mesocycle (typically 3-6 weeks)."""
    id: str
    phase: TrainingPhase
    start_date: datetime
    duration_weeks: int
    weekly_tss_target: int
    intensity_distribution: Dict[str, float]  # Z1, Z2, Z3, Z4, Z5+
    key_workout_types: List[str]
    adaptation_focus: str
    target_event_id: Optional[str] = None  # Related goal event
    
    @property
    def end_date(self) -> datetime:
        """End date of the training block."""
        return self.start_date + timedelta(weeks=self.duration_weeks)
    
    @property
    def is_current(self) -> bool:
        """Whether this block is currently active."""
        now = datetime.now()
        return self.start_date <= now <= self.end_date
    
    @property
    def is_future(self) -> bool:
        """Whether this block is in the future."""
        return self.start_date > datetime.now()
    
    @property
    def weeks_remaining(self) -> int:
        """Weeks remaining in this block."""
        if not self.is_current:
            return 0
        days_remaining = (self.end_date - datetime.now()).days
        return max(0, days_remaining // 7)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage."""
        return {
            'id': self.id,
            'phase': self.phase.value,
            'start_date': self.start_date.isoformat(),
            'duration_weeks': self.duration_weeks,
            'weekly_tss_target': self.weekly_tss_target,
            'intensity_distribution': self.intensity_distribution,
            'key_workout_types': self.key_workout_types,
            'adaptation_focus': self.adaptation_focus,
            'target_event_id': self.target_event_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'TrainingBlock':
        """Create from dictionary."""
        return cls(
            id=data['id'],
            phase=TrainingPhase(data['phase']),
            start_date=datetime.fromisoformat(data['start_date']),
            duration_weeks=data['duration_weeks'],
            weekly_tss_target=data['weekly_tss_target'],
            intensity_distribution=data['intensity_distribution'],
            key_workout_types=data['key_workout_types'],
            adaptation_focus=data['adaptation_focus'],
            target_event_id=data.get('target_event_id')
        )

@dataclass
class SeasonPlan:
    """Complete season training plan."""
    id: str
    name: str
    athlete_ftp: int
    start_date: datetime
    end_date: datetime
    goal_events: List[GoalEvent]
    training_blocks: List[TrainingBlock]
    created_date: datetime = field(default_factory=datetime.now)
    last_modified: datetime = field(default_factory=datetime.now)
    
    @property
    def current_block(self) -> Optional[TrainingBlock]:
        """Get the currently active training block."""
        for block in self.training_blocks:
            if block.is_current:
                return block
        return None
    
    @property
    def next_a_race(self) -> Optional[GoalEvent]:
        """Get the next A-priority race."""
        future_a_races = [
            event for event in self.goal_events 
            if event.priority == EventPriority.A_RACE and not event.is_past
        ]
        return min(future_a_races, key=lambda x: x.date) if future_a_races else None
    
    def get_block_by_date(self, date: datetime) -> Optional[TrainingBlock]:
        """Get training block for a specific date."""
        for block in self.training_blocks:
            if block.start_date <= date <= block.end_date:
                return block
        return None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage."""
        return {
            'id': self.id,
            'name': self.name,
            'athlete_ftp': self.athlete_ftp,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'goal_events': [event.to_dict() for event in self.goal_events],
            'training_blocks': [block.to_dict() for block in self.training_blocks],
            'created_date': self.created_date.isoformat(),
            'last_modified': self.last_modified.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'SeasonPlan':
        """Create from dictionary."""
        return cls(
            id=data['id'],
            name=data['name'],
            athlete_ftp=data['athlete_ftp'],
            start_date=datetime.fromisoformat(data['start_date']),
            end_date=datetime.fromisoformat(data['end_date']),
            goal_events=[GoalEvent.from_dict(event) for event in data['goal_events']],
            training_blocks=[TrainingBlock.from_dict(block) for block in data['training_blocks']],
            created_date=datetime.fromisoformat(data['created_date']),
            last_modified=datetime.fromisoformat(data['last_modified'])
        )

# Phase Configuration Templates
PHASE_TEMPLATES = {
    TrainingPhase.BASE_1: {
        "intensity_distribution": {"Z1": 0.70, "Z2": 0.25, "Z3": 0.05, "Z4": 0.00, "Z5+": 0.00},
        "key_workout_types": ["long_endurance", "easy_spinning", "base_miles"],
        "intensity_ceiling": 0.75,  # Max 75% FTP
        "volume_multiplier": 1.2,   # 20% higher volume
        "recovery_emphasis": 1.0,
        "typical_duration_weeks": 4
    },
    TrainingPhase.BASE_2: {
        "intensity_distribution": {"Z1": 0.60, "Z2": 0.30, "Z3": 0.10, "Z4": 0.00, "Z5+": 0.00},
        "key_workout_types": ["tempo", "aerobic_threshold", "moderate_endurance"],
        "intensity_ceiling": 0.85,
        "volume_multiplier": 1.1,
        "recovery_emphasis": 1.0,
        "typical_duration_weeks": 3
    },
    TrainingPhase.BASE_3: {
        "intensity_distribution": {"Z1": 0.50, "Z2": 0.25, "Z3": 0.25, "Z4": 0.00, "Z5+": 0.00},
        "key_workout_types": ["sweet_spot", "tempo_intervals", "threshold_prep"],
        "intensity_ceiling": 0.95,
        "volume_multiplier": 1.0,
        "recovery_emphasis": 1.1,
        "typical_duration_weeks": 3
    },
    TrainingPhase.BUILD_1: {
        "intensity_distribution": {"Z1": 0.45, "Z2": 0.25, "Z3": 0.15, "Z4": 0.15, "Z5+": 0.00},
        "key_workout_types": ["threshold_intervals", "lactate_threshold", "sustained_efforts"],
        "intensity_ceiling": 1.05,
        "volume_multiplier": 0.95,
        "recovery_emphasis": 1.2,
        "typical_duration_weeks": 4
    },
    TrainingPhase.BUILD_2: {
        "intensity_distribution": {"Z1": 0.40, "Z2": 0.25, "Z3": 0.15, "Z4": 0.12, "Z5+": 0.08},
        "key_workout_types": ["vo2_intervals", "neuromuscular_power", "race_simulations"],
        "intensity_ceiling": 1.20,
        "volume_multiplier": 0.9,
        "recovery_emphasis": 1.3,
        "typical_duration_weeks": 3
    },
    TrainingPhase.PEAK: {
        "intensity_distribution": {"Z1": 0.50, "Z2": 0.20, "Z3": 0.10, "Z4": 0.10, "Z5+": 0.10},
        "key_workout_types": ["race_simulation", "openers", "tactical_training"],
        "intensity_ceiling": 1.10,
        "volume_multiplier": 0.7,
        "recovery_emphasis": 1.5,
        "typical_duration_weeks": 2
    },
    TrainingPhase.RECOVERY: {
        "intensity_distribution": {"Z1": 0.85, "Z2": 0.15, "Z3": 0.00, "Z4": 0.00, "Z5+": 0.00},
        "key_workout_types": ["easy_spinning", "active_recovery", "cross_training"],
        "intensity_ceiling": 0.65,
        "volume_multiplier": 0.5,
        "recovery_emphasis": 2.0,
        "typical_duration_weeks": 1
    }
}

# Event-specific workout templates
EVENT_WORKOUT_TEMPLATES = {
    EventType.ROAD_RACE: {
        TrainingPhase.BUILD_1: ["threshold_intervals", "climbing_repeats", "group_ride_simulation"],
        TrainingPhase.BUILD_2: ["attack_intervals", "surge_training", "race_pace_efforts"],
        TrainingPhase.PEAK: ["race_simulation", "tactical_training", "opener_intervals"]
    },
    EventType.CRITERIUM: {
        TrainingPhase.BUILD_1: ["short_intervals", "lactate_buffering", "cornering_practice"],
        TrainingPhase.BUILD_2: ["sprint_intervals", "repeated_accelerations", "high_cadence"],
        TrainingPhase.PEAK: ["crit_simulation", "sprint_openers", "pack_riding"]
    },
    EventType.TIME_TRIAL: {
        TrainingPhase.BUILD_1: ["threshold_intervals", "aero_position_training", "steady_state"],
        TrainingPhase.BUILD_2: ["over_under_intervals", "race_pace_efforts", "pacing_practice"],
        TrainingPhase.PEAK: ["time_trial_simulation", "position_refinement", "race_pacing"]
    },
    EventType.GRAN_FONDO: {
        TrainingPhase.BUILD_1: ["long_endurance", "climbing_endurance", "nutrition_practice"],
        TrainingPhase.BUILD_2: ["tempo_climbs", "sustained_climbing", "endurance_intervals"],
        TrainingPhase.PEAK: ["event_simulation", "pacing_strategy", "fueling_practice"]
    }
}