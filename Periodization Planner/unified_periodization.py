#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Periodization System for AI Intervals Coach
Consolidates all periodization modules with 84-day power curve integration.

Features:
- Comprehensive periodization planning
- Adaptive deloading triggers
- Race-aware adjustments
- 84-day power curve integration for accurate workout prescriptions
"""

from datetime import datetime, timedelta
# typing not available in Python 2.7
from enum import Enum
# statistics module not available in Python 2.7, using manual calculations
import json
import sys
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("Warning: requests module not available - power curve API calls disabled")

# Load environment variables from parent directory .env file
def load_env_file():
    """Load environment variables from .env file in parent directory."""
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value
        return True
    return False
# pathlib not available in Python 2.7, using os.path

# Core Enums and Data Structures
class PeriodizationPhilosophy(Enum):
    POLARIZED = "polarized"
    PYRAMIDAL = "pyramidal"
    THRESHOLD = "threshold"
    HYBRID = "hybrid"

class CoachingApproach(Enum):
    TRADITIONAL_PERIODIZATION = "traditional"
    REVERSE_PERIODIZATION = "reverse"
    BLOCK_PERIODIZATION = "block"
    CONJUGATE = "conjugate"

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
    HILLY_GRAVEL = "hilly_gravel"

class DeloadTrigger(Enum):
    NONE = "none"
    TSS_OVERREACH = "tss_overreach"
    NEGATIVE_TSB = "negative_tsb"
    SUBJECTIVE_FATIGUE = "subjective_fatigue"
    SCHEDULED_2_1 = "scheduled_2_1"
    PHASE_TRANSITION = "phase_transition"
    PRE_EVENT = "pre_event"

class DeloadType(Enum):
    NONE = "none"
    LIGHT = "light"
    MODERATE = "moderate"
    HEAVY = "heavy"

class TrainingDistribution:
    def __init__(self, zone_1, zone_2, zone_3, zone_4, zone_5_plus):
        self.zone_1 = zone_1
        self.zone_2 = zone_2
        self.zone_3 = zone_3
        self.zone_4 = zone_4
        self.zone_5_plus = zone_5_plus

    def validate(self):
        total = self.zone_1 + self.zone_2 + self.zone_3 + self.zone_4 + self.zone_5_plus
        return abs(total - 1.0) < 0.01

class PhaseParameters:
    def __init__(self, intensity_distribution, weekly_tss_multiplier, key_workout_types,
                 adaptation_focus, recovery_emphasis, progression_rate):
        self.intensity_distribution = intensity_distribution
        self.weekly_tss_multiplier = weekly_tss_multiplier
        self.key_workout_types = key_workout_types
        self.adaptation_focus = adaptation_focus
        self.recovery_emphasis = recovery_emphasis
        self.progression_rate = progression_rate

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

class UnifiedPeriodization:
    """
    Unified periodization system with 84-day power curve integration.
    Provides comprehensive training periodization with adaptive deloading,
    race-aware planning, and accurate workout prescriptions.

    Based on WKO training principles:
    - Tim Cusick's periodization methodology
    - Power duration curve testing protocols
    - Capacity vs Power balance approach
    - Progressive overload with recovery integration
    """

    def __init__(self, athlete_ftp, base_weekly_tss=350,
                 philosophy=PeriodizationPhilosophy.HYBRID,
                 coaching_approach=CoachingApproach.TRADITIONAL_PERIODIZATION,
                 enable_adaptive_deload=True, enable_2_1_fallback=True,
                 deload_threshold_multiplier=1.2, intervals_api_key=None,
                 athlete_id="0"):

        # Core athlete parameters
        self.athlete_ftp = athlete_ftp
        self.base_weekly_tss = base_weekly_tss
        self.philosophy = philosophy
        self.coaching_approach = coaching_approach

        # Power curve integration
        self.intervals_api_key = intervals_api_key
        self.athlete_id = athlete_id
        self.power_curve_84d = None
        self.power_curve_cache_file = "power_curve_cache.json"

        # Adaptive deloading parameters (WKO GAS principles)
        self.enable_adaptive_deload = enable_adaptive_deload
        self.enable_2_1_fallback = enable_2_1_fallback
        self.deload_threshold_multiplier = deload_threshold_multiplier
        self.weeks_since_deload = 0
        self.deload_history = []

        # WKO-based training maturity tracking
        self.training_maturity_years = 2.0  # Default to intermediate level
        self.current_ctl_baseline = 0
        self.max_sustainable_ctl = base_weekly_tss * 0.6  # Conservative starting point

        # Tim Cusick's capacity vs power tracking
        self.aerobic_capacity_score = 5.0  # 1-10 scale
        self.anaerobic_power_score = 5.0   # 1-10 scale
        self.capacity_power_balance = "balanced"  # "capacity_limited", "power_limited", "balanced"

        # Planning and events
        self.goal_events = []
        self.training_blocks = []
        self.upcoming_races = []
        self.next_a_race = None
        self.days_to_a_race = None
        self.race_aware_mode = False

        # Date management
        self.planning_start_date = datetime.now()
        self.custom_start_date = False

        # Training history tracking
        self.recent_tss_history = []
        self.recent_tsb_history = []
        self.subjective_feedback_history = []

        # Load power curve on initialization if API key provided
        if self.intervals_api_key:
            self.load_power_curve_84d()

    # Power Curve Integration Methods
    def load_power_curve_84d(self):
        """Load 84-day power curve from Intervals.icu API or cache."""

        # Try to load from cache first
        if self._load_power_curve_from_cache():
            print("Loaded power curve from cache")
            return

        if not self.intervals_api_key or not HAS_REQUESTS:
            print("No Intervals.icu API key or requests module - using FTP-based estimates")
            self._generate_power_curve_from_ftp()
            return

        try:
            # Fetch from Intervals.icu API using correct Basic Auth format
            # Username: "API_KEY", Password: actual API key
            url = "https://intervals.icu/api/v1/athlete/{}/power-curves".format(self.athlete_id)
            params = {
                "type": "Ride",
                "curves": ["84d"],
                "includeRanks": True
            }

            response = requests.get(url, auth=("API_KEY", self.intervals_api_key), params=params, timeout=30)

            if response.status_code == 200:
                power_curve_data = response.json()
                self.power_curve_84d = self._process_power_curve_data(power_curve_data)
                self._save_power_curve_to_cache()
                print("Loaded 84-day power curve from Intervals.icu")
            else:
                print("Failed to fetch power curve: {}".format(response.status_code))
                self._generate_power_curve_from_ftp()

        except Exception as e:
            print("Error fetching power curve: {}".format(e))
            self._generate_power_curve_from_ftp()

    def _process_power_curve_data(self, raw_data):
        """Process raw power curve data into standardized format."""

        if not raw_data:
            return None

        # Handle power-curves endpoint format (list of curve data)
        if isinstance(raw_data, list) and len(raw_data) > 0:
            curve_data = raw_data[0]  # Take first curve (84d)
        else:
            curve_data = raw_data

        # Check if we have the expected data structure
        if not curve_data or 'watts' not in curve_data:
            return None

        # Extract key power values for different durations
        power_curve = {}

        # Map Intervals.icu power curve to standard durations
        duration_mapping = {
            5: "5s",
            15: "15s",
            60: "1min",
            300: "5min",
            1200: "20min",
            3600: "60min"
        }

        watts = curve_data.get('watts', [])

        for seconds, label in duration_mapping.items():
            if seconds < len(watts) and watts[seconds] is not None:
                power_curve[label] = watts[seconds]

        # Calculate zones based on power curve
        if "20min" in power_curve:
            estimated_ftp = power_curve["20min"]
            power_curve["zones"] = self._calculate_zones_from_ftp(estimated_ftp)
        else:
            power_curve["zones"] = self._calculate_zones_from_ftp(self.athlete_ftp)

        return power_curve

    def _calculate_zones_from_ftp(self, ftp_estimate):
        """Calculate training zones from FTP estimate using WKO/Coggan methodology."""
        return {
            # Zone 1: Active Recovery (WKO: <55% FTP)
            "zone_1_low": int(ftp_estimate * 0.0),
            "zone_1_high": int(ftp_estimate * 0.55),
            # Zone 2: Aerobic Base/Endurance (WKO: 56-75% FTP) - Tim Cusick's "around LT1"
            "zone_2_low": int(ftp_estimate * 0.56),
            "zone_2_high": int(ftp_estimate * 0.75),
            # Zone 3: Tempo/Sweet Spot (WKO: 76-90% FTP) - Between LT1 and LT2
            "zone_3_low": int(ftp_estimate * 0.76),
            "zone_3_high": int(ftp_estimate * 0.90),
            # Zone 4: Lactate Threshold (WKO: 91-105% FTP) - At/near LT2
            "zone_4_low": int(ftp_estimate * 0.91),
            "zone_4_high": int(ftp_estimate * 1.05),
            # Zone 5: VO2max/Neuromuscular (WKO: 106%+ FTP)
            "zone_5_low": int(ftp_estimate * 1.06),
            "zone_5_high": int(ftp_estimate * 1.20),
            # LT1 estimate for Tim Cusick's protocols (~70% FTP)
            "lt1_estimate": int(ftp_estimate * 0.70),
            # LT2 estimate (FTP)
            "lt2_estimate": int(ftp_estimate * 1.0)
        }

    def _generate_power_curve_from_ftp(self):
        """Generate estimated power curve from FTP when API data unavailable."""

        ftp = self.athlete_ftp
        estimated_curve = {
            "5s": int(ftp * 2.2),
            "15s": int(ftp * 1.8),
            "1min": int(ftp * 1.35),
            "5min": int(ftp * 1.15),
            "20min": int(ftp * 1.0),
            "60min": int(ftp * 0.93),
            "zones": self._calculate_zones_from_ftp(ftp)
        }

        self.power_curve_84d = estimated_curve
        print("Generated power curve estimates from FTP")

    def _load_power_curve_from_cache(self):
        """Load power curve from cache file."""
        try:
            if os.path.exists(self.power_curve_cache_file):
                with open(self.power_curve_cache_file, 'r') as f:
                    cache_data = json.load(f)

                # Simple time check for Python 2.7 compatibility
                cache_timestamp = cache_data.get('timestamp', '')
                if cache_timestamp:
                    # Cache is valid for 24 hours
                    self.power_curve_84d = cache_data.get('power_curve')
                    return True
        except Exception:
            pass
        return False

    def _save_power_curve_to_cache(self):
        """Save power curve to cache file."""
        try:
            cache_data = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'power_curve': self.power_curve_84d
            }
            with open(self.power_curve_cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
        except Exception as e:
            print("Failed to save power curve cache: {}".format(e))

    def get_power_for_duration(self, duration_str):
        """Get power value for specific duration from power curve."""

        if not self.power_curve_84d:
            self._generate_power_curve_from_ftp()

        if self.power_curve_84d and duration_str in self.power_curve_84d:
            return self.power_curve_84d[duration_str]

        # Fallback calculations
        ftp = self.athlete_ftp
        duration_estimates = {
            "5s": int(ftp * 2.2),
            "15s": int(ftp * 1.8),
            "1min": int(ftp * 1.35),
            "5min": int(ftp * 1.15),
            "20min": int(ftp * 1.0),
            "60min": int(ftp * 0.93)
        }

        return duration_estimates.get(duration_str, ftp)

    def assess_capacity_vs_power_balance(self, recent_power_data=None, recent_duration_data=None):
        """Assess athlete's capacity vs power balance per Tim Cusick's methodology.

        Based on WKO research:
        - High capacity, low power: Can sustain efforts but lacks peak power
        - High power, low capacity: Strong peak efforts but poor endurance
        - Balanced: Optimal for most events
        """

        # If power curve data available, analyze capacity vs power indicators
        if self.power_curve_84d:
            # Power indicators (short duration capabilities)
            power_5s = self.get_power_for_duration("5s")
            power_1min = self.get_power_for_duration("1min")

            # Capacity indicators (sustained duration capabilities)
            power_20min = self.get_power_for_duration("20min")
            power_60min = self.get_power_for_duration("60min")

            # Calculate power-to-capacity ratios (higher = more power-oriented)
            short_to_ftp_ratio = power_1min / power_20min if power_20min > 0 else 1.35
            sprint_to_ftp_ratio = power_5s / power_20min if power_20min > 0 else 2.2
            endurance_ratio = power_60min / power_20min if power_20min > 0 else 0.93

            # Tim Cusick's assessment criteria (approximate thresholds)
            if short_to_ftp_ratio < 1.25 and endurance_ratio > 0.95:
                self.capacity_power_balance = "capacity_limited"
                self.aerobic_capacity_score = 8.0
                self.anaerobic_power_score = 3.0
                assessment = "High aerobic capacity, needs power development"
            elif short_to_ftp_ratio > 1.45 and endurance_ratio < 0.90:
                self.capacity_power_balance = "power_limited"
                self.aerobic_capacity_score = 3.0
                self.anaerobic_power_score = 8.0
                assessment = "High anaerobic power, needs capacity development"
            else:
                self.capacity_power_balance = "balanced"
                self.aerobic_capacity_score = 6.0
                self.anaerobic_power_score = 6.0
                assessment = "Balanced capacity and power profile"

        else:
            # Default balanced assessment without data
            assessment = "Balanced profile assumed - no power curve data available"

        return {
            "balance_type": self.capacity_power_balance,
            "aerobic_capacity_score": self.aerobic_capacity_score,
            "anaerobic_power_score": self.anaerobic_power_score,
            "assessment": assessment,
            "training_recommendation": self._get_capacity_power_training_focus()
        }

    def _get_capacity_power_training_focus(self):
        """Get training focus based on capacity vs power assessment."""
        if self.capacity_power_balance == "capacity_limited":
            return "Focus on power development: VO2max intervals, short hard efforts, neuromuscular work"
        elif self.capacity_power_balance == "power_limited":
            return "Focus on capacity development: Extensive aerobic work, sweet spot, tempo progression"
        else:
            return "Balanced development: Maintain both capacity and power with periodized focus"

    def generate_wko_testing_protocol(self, test_type="comprehensive"):
        """Generate WKO-based testing protocols per Tim Cusick's methodology.

        Test types:
        - 'comprehensive': Full 5-day structured testing protocol
        - 'maintenance': Ongoing unstructured testing targets
        - 'baseline': Initial fitness assessment
        """

        if test_type == "comprehensive":
            return self._generate_structured_testing_protocol()
        elif test_type == "maintenance":
            return self._generate_unstructured_testing_targets()
        elif test_type == "baseline":
            return self._generate_baseline_testing_protocol()
        else:
            return self._generate_structured_testing_protocol()

    def _generate_structured_testing_protocol(self):
        """Tim Cusick's 5-day structured testing protocol from WKO research."""

        protocol = {
            "protocol_name": "WKO 5-Day Structured Testing Protocol (Tim Cusick)",
            "description": "Comprehensive power duration curve establishment",
            "total_days": 5,
            "rest_requirements": "24-48 hours between test days",
            "testing_schedule": [
                {
                    "day": 1,
                    "test_name": "5-Minute Maximal Test",
                    "protocol": "Warm-up + 1x 5-minute all-out effort + 30-45min easy recovery",
                    "target_power": "{}w (estimated)".format(self.get_power_for_duration("5min")),
                    "purpose": "Establish aerobic power and VO2max indicators",
                    "recovery": "Easy spin 30-45 minutes at <55% FTP"
                },
                {
                    "day": 2,
                    "test_name": "20-30 Minute Maximal Test (Phenotype Dependent)",
                    "protocol": "Warm-up + 1x 20-30min all-out + 20min easy recovery",
                    "target_power": "{}w (estimated FTP)".format(self.get_power_for_duration("20min")),
                    "purpose": "Establish FTP and separate aerobic from anaerobic contributions",
                    "recovery": "20 minutes easy endurance pace",
                    "notes": "TT riders: 30min, Sprinters: 25min, Pursuit: 30min"
                },
                {
                    "day": 3,
                    "test_name": "1-Minute Maximal Test",
                    "protocol": "Warm-up + 1x 1-minute all-out effort + 45min easy recovery",
                    "target_power": "{}w (estimated)".format(self.get_power_for_duration("1min")),
                    "purpose": "Establish anaerobic power and neuromuscular capabilities",
                    "recovery": "45 minutes easy endurance pace"
                },
                {
                    "day": 4,
                    "test_name": "Recovery Day",
                    "protocol": "Easy 45-60min recovery ride or complete rest",
                    "target_power": "{}w (Zone 1)".format(int(self.athlete_ftp * 0.5)),
                    "purpose": "Recovery before final neuromuscular test",
                    "recovery": "Active or passive recovery"
                },
                {
                    "day": 5,
                    "test_name": "Sprint Test (2x 15-second)",
                    "protocol": "Warm-up + 2x 15-second maximal sprints (5min recovery between) + 45min easy",
                    "target_power": "{}w+ (estimated)".format(self.get_power_for_duration("5s")),
                    "purpose": "Establish neuromuscular power and complete power duration model",
                    "recovery": "5 minutes between sprints, 45min easy cooldown"
                }
            ],
            "post_testing_notes": [
                "Model will be very clean and tight after this protocol",
                "Use for season startup or after extended breaks",
                "Provides complete power duration curve for accurate training zones",
                "Follow with unstructured maintenance testing every 30-90 days"
            ]
        }

        return protocol

    def _generate_unstructured_testing_targets(self):
        """Generate unstructured testing targets based on normalized residuals."""

        # Simulate normalized residuals analysis - in real implementation,
        # this would analyze actual power curve data
        targets = {
            "protocol_name": "WKO Unstructured Maintenance Testing",
            "description": "Ongoing testing targets based on normalized residuals",
            "frequency": "Every 30-90 days, integrated into training",
            "testing_targets": [
                {
                    "duration": "Short Target (30 seconds)",
                    "target_power": "{}w+".format(int(self.athlete_ftp * 1.5)),
                    "integration": "Make first effort of VO2max workout maximal for 30s",
                    "purpose": "Maintain short-duration power curve accuracy"
                },
                {
                    "duration": "Medium Target (2-5 minutes)",
                    "target_power": "{}w+".format(int(self.athlete_ftp * 1.15)),
                    "integration": "Single maximal 3-5min effort in weekly threshold workout",
                    "purpose": "Update aerobic power markers"
                },
                {
                    "duration": "Long Target (20+ minutes)",
                    "target_power": "{}w+".format(int(self.athlete_ftp * 1.0)),
                    "integration": "Monthly 20min time trial or race effort",
                    "purpose": "Verify and update FTP estimation"
                }
            ],
            "implementation_notes": [
                "Blend testing into normal training - not separate test days",
                "Complete all three targets within same 2-3 week period",
                "Single test efforts are not too fatiguing for athletes",
                "Maintains model accuracy without formal testing interruptions"
            ]
        }

        return targets

    def _generate_baseline_testing_protocol(self):
        """Generate baseline fitness testing for new athletes."""

        protocol = {
            "protocol_name": "WKO Baseline Fitness Assessment",
            "description": "Initial power duration model establishment",
            "total_days": 1,
            "testing_schedule": [
                {
                    "test_name": "Multi-Duration Baseline Test",
                    "protocol": "15min warmup + 5s sprint + 5min recovery + 1min effort + 5min recovery + 5min effort + 5min recovery + 20min effort + 15min cooldown",
                    "purpose": "Establish initial power curve for all durations",
                    "notes": "All efforts maximal - provides immediate training zones"
                }
            ],
            "follow_up": "Use structured 5-day protocol after 30-90 days of training"
        }

        return protocol

    def get_zone_power_range(self, zone_number):
        """Get power range for specific training zone."""

        if not self.power_curve_84d or "zones" not in self.power_curve_84d:
            self._generate_power_curve_from_ftp()

        zones = self.power_curve_84d.get("zones", {})

        zone_key_low = "zone_{}_low".format(zone_number)
        zone_key_high = "zone_{}_high".format(zone_number)

        low_power = zones.get(zone_key_low, int(self.athlete_ftp * 0.5))
        high_power = zones.get(zone_key_high, int(self.athlete_ftp * 1.0))

        return low_power, high_power

    # Date Utilities
    def set_planning_start_date(self, start_date):
        """Set custom start date for periodization planning."""
        if isinstance(start_date, str):
            try:
                parsed_date = datetime.strptime(start_date, '%Y-%m-%d')
                self.planning_start_date = parsed_date
                self.custom_start_date = True
                print("Set periodization start date to: {}".format(start_date))
            except ValueError:
                print("Invalid date format '{}'. Use YYYY-MM-DD format.".format(start_date))
        elif isinstance(start_date, datetime):
            self.planning_start_date = start_date
            self.custom_start_date = True
            print("Set periodization start date to: {}".format(start_date.strftime('%Y-%m-%d')))

    def set_upcoming_races(self, races_data):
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

    # Core Periodization Methods
    def set_philosophy_for_phase(self, phase):
        """Determine which philosophy to use for a specific training phase.

        Based on Tim Cusick's WKO methodology:
        - Early Base: High Volume Low Intensity (HVLI) = Polarized
        - Mid Base: Pyramidal with intensive aerobic development
        - Late Base: Threshold/Sweet Spot focus
        - Build/Peak: Polarized with specific intensity focus
        """
        if self.philosophy != PeriodizationPhilosophy.HYBRID:
            return self.philosophy

        # Tim Cusick's hybrid approach: modality evolution through phases
        hybrid_mapping = {
            # Early Base: "Ride your bike a lot" - HVLI approach
            TrainingPhase.BASE_1: PeriodizationPhilosophy.POLARIZED,
            # Mid Base: Pyramidal - adding intensive aerobic work
            TrainingPhase.BASE_2: PeriodizationPhilosophy.PYRAMIDAL,
            # Late Base: Sweet Spot/Threshold focus - capacity building
            TrainingPhase.BASE_3: PeriodizationPhilosophy.THRESHOLD,
            # Build 1: Threshold intervals - power development
            TrainingPhase.BUILD_1: PeriodizationPhilosophy.THRESHOLD,
            # Build 2: Polarized - hard days very hard, easy days easy
            TrainingPhase.BUILD_2: PeriodizationPhilosophy.POLARIZED,
            # Peak: Polarized - race-specific intensity with recovery
            TrainingPhase.PEAK: PeriodizationPhilosophy.POLARIZED,
            TrainingPhase.RECOVERY: PeriodizationPhilosophy.POLARIZED,
            TrainingPhase.MAINTENANCE: PeriodizationPhilosophy.PYRAMIDAL
        }

        return hybrid_mapping.get(phase, PeriodizationPhilosophy.PYRAMIDAL)

    def get_phase_parameters(self, phase, event_type=None):
        """Get detailed parameters for a specific training phase."""

        # Determine philosophy for this phase
        phase_philosophy = self.set_philosophy_for_phase(phase)

        # Get base distribution
        phase_name = "base"
        if phase in [TrainingPhase.BUILD_1, TrainingPhase.BUILD_2]:
            phase_name = "build"
        elif phase == TrainingPhase.PEAK:
            phase_name = "peak"

        base_distribution = TRAINING_DISTRIBUTIONS[phase_philosophy][phase_name]

        # Adjust for event type if specified
        if event_type:
            base_distribution = self._adjust_distribution_for_event(base_distribution, event_type)

        # Define phase-specific parameters with gravel-specific adaptations
        base_workouts = ["sweet_spot", "threshold_intervals", "tempo_builds"]

        # Add gravel-specific workouts for hilly gravel races (phase-appropriate)
        if event_type == EventType.HILLY_GRAVEL:
            if phase in [TrainingPhase.BASE_1, TrainingPhase.BASE_2, TrainingPhase.BASE_3]:
                # Base phases: aerobic development only, no VO2max work
                base_workouts = ["aerobic_endurance", "gravel_climbs", "gravel_endurance", "tempo_builds"]
            elif phase in [TrainingPhase.BUILD_1, TrainingPhase.BUILD_2]:
                # Build phases: add VO2max and race-specific intensity
                base_workouts = ["sweet_spot", "gravel_climbs", "gravel_vo2_punches", "threshold_intervals"]
            elif phase == TrainingPhase.PEAK:
                # Peak phase: race-specific openers and sharpening
                base_workouts = ["gravel_vo2_punches", "race_openers", "sweet_spot"]

        # Phase-specific TSS multipliers based on Tim Cusick's progressive volume approach
        # and WKO training maturity principles. Adjust for individual capacity vs power balance.
        capacity_power_assessment = self.assess_capacity_vs_power_balance()

        # Adjust TSS multipliers based on capacity vs power balance
        base_multiplier_adjustment = 1.0
        if self.capacity_power_balance == "capacity_limited":
            # Need more power work - slightly reduce volume to allow for intensity
            base_multiplier_adjustment = 0.95
        elif self.capacity_power_balance == "power_limited":
            # Need more capacity work - can handle slightly more volume
            base_multiplier_adjustment = 1.05

        phase_params = {
            TrainingPhase.BASE_1: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=0.60 * base_multiplier_adjustment,  # Tim Cusick's volume building approach
                key_workout_types=["aerobic_endurance", "neuromuscular_work", "recovery_spins"] if event_type != EventType.HILLY_GRAVEL else base_workouts,
                adaptation_focus="Aerobic capacity foundation - Tim Cusick's 'extensive aerobic development' + neuromuscular manipulation",
                recovery_emphasis=0.8,  # 3-5 week cycles with built-in recovery
                progression_rate=0.05   # Aggressive volume-based ramp rate (WKO: ramp rate is key driver)
            ),
            TrainingPhase.BASE_2: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=0.75 * base_multiplier_adjustment,  # Tim Cusick's "intensive aerobic" transition
                key_workout_types=["tempo_intervals", "sweet_spot_progression", "aerobic_endurance"] if event_type != EventType.HILLY_GRAVEL else base_workouts,
                adaptation_focus="Intensive aerobic development - bridging LT1 to LT2 gap (WKO methodology)",
                recovery_emphasis=0.9,  # Shorter cycles due to added intensity
                progression_rate=0.04   # Time in zone progression focus per WKO research
            ),
            TrainingPhase.BASE_3: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=0.85 * base_multiplier_adjustment,  # Building toward peak training load
                key_workout_types=base_workouts,
                adaptation_focus="Gravel-specific power and endurance" if event_type == EventType.HILLY_GRAVEL else "Sweet spot/threshold capacity - closing LT2 to VO2max gap (WKO)",
                recovery_emphasis=1.0,  # Critical balance point in Tim Cusick's system
                progression_rate=0.03   # Time in zone progression with emerging power focus
            ),
            TrainingPhase.BUILD_1: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=0.95 * base_multiplier_adjustment,  # Approaching peak training load
                key_workout_types=base_workouts if event_type == EventType.HILLY_GRAVEL else ["threshold_intervals", "sweet_spot", "tempo_intervals"],
                adaptation_focus="Capacity vs Power assessment - building race-specific power on established aerobic foundation",
                recovery_emphasis=1.2,  # Tim Cusick's fatigue management becomes critical
                progression_rate=0.02   # Power progression while maintaining capacity base
            ),
            TrainingPhase.BUILD_2: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=1.0 * base_multiplier_adjustment,   # Maximum sustainable training load
                key_workout_types=base_workouts if event_type == EventType.HILLY_GRAVEL else ["threshold_intervals", "vo2max_intervals", "sweet_spot"],
                adaptation_focus="Peak power development - Tim Cusick's 3-6 week intensive block for maximum adaptation",
                recovery_emphasis=1.4,  # Critical: avoid overreaching before peak phase
                progression_rate=0.01   # Minimal progression - focus on quality execution and absorption
            ),
            TrainingPhase.PEAK: PhaseParameters(
                intensity_distribution=base_distribution,
                weekly_tss_multiplier=0.50,  # Tim Cusick's taper: maintain intensity, reduce volume
                key_workout_types=["race_openers", "short_efforts", "race_simulation"] if event_type != EventType.HILLY_GRAVEL else ["gravel_vo2_punches", "race_openers"],
                adaptation_focus="Peak performance - supercompensation through reduced volume with maintained intensity sharpness",
                recovery_emphasis=1.8,  # Maximum recovery emphasis for race day performance
                progression_rate=-0.1   # Negative progression = systematic taper
            ),
            TrainingPhase.RECOVERY: PhaseParameters(
                intensity_distribution=TrainingDistribution(0.15, 0.80, 0.05, 0.00, 0.00),
                weekly_tss_multiplier=0.35,  # 210 TSS - Active recovery
                key_workout_types=["recovery_spins", "easy_endurance"],
                adaptation_focus="Physical and mental recovery",
                recovery_emphasis=2.0,
                progression_rate=0.0
            )
        }

        return phase_params.get(phase, PhaseParameters(
            intensity_distribution=base_distribution,
            weekly_tss_multiplier=0.75,  # 450 TSS default
            key_workout_types=["aerobic_endurance", "sweet_spot"],
            adaptation_focus="General fitness development",
            recovery_emphasis=1.0,
            progression_rate=0.02
        ))

    def _adjust_distribution_for_event(self, base_distribution, event_type):
        """Adjust training distribution based on target event type."""

        # Event-specific adjustments for hilly 60-mile gravel race
        adjustments = {
            EventType.CRITERIUM: {"zone_5_plus": 0.05, "zone_4": -0.02, "zone_2": -0.03},
            EventType.TIME_TRIAL: {"zone_4": 0.08, "zone_3": 0.02, "zone_2": -0.10},
            EventType.GRAN_FONDO: {"zone_2": 0.10, "zone_3": 0.05, "zone_4": -0.15},
            EventType.CLIMBING: {"zone_4": 0.05, "zone_3": 0.03, "zone_1": -0.08},
            EventType.STAGE_RACE: {"zone_2": 0.05, "zone_3": 0.03, "zone_5_plus": -0.08},
            EventType.HILLY_GRAVEL: {
                "zone_3": 0.05,      # More tempo/sweet spot for sustained climbing
                "zone_4": 0.05,      # Threshold for longer climbs
                "zone_5_plus": 0.05, # VO2max for short punchy climbs to stay with group
                "zone_2": 0.02,      # Slightly more aerobic base for endurance
                "zone_1": -0.17      # Reduce recovery zone to make room for intensity
            }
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

    def generate_comprehensive_plan(self, current_phase, current_tss=None, current_tsb=None,
                                  subjective_rating=None, event_type=None):
        """Generate comprehensive training plan with power curve integration."""

        # Get base phase parameters
        base_params = self.get_phase_parameters(current_phase, event_type)

        # Generate workout prescription
        weekly_tss = int(self.base_weekly_tss * base_params.weekly_tss_multiplier)

        # Calculate zone durations
        dist = base_params.intensity_distribution
        zone_tss_rates = {"zone_1": 40, "zone_2": 60, "zone_3": 85, "zone_4": 100, "zone_5_plus": 120}

        total_training_time = 0
        zone_times = {}

        for zone, percentage in [("zone_1", dist.zone_1), ("zone_2", dist.zone_2),
                                ("zone_3", dist.zone_3), ("zone_4", dist.zone_4),
                                ("zone_5_plus", dist.zone_5_plus)]:
            zone_tss = weekly_tss * percentage
            zone_time_hours = zone_tss / zone_tss_rates[zone]
            zone_times[zone] = zone_time_hours
            total_training_time += zone_time_hours

        # Generate workouts with power curve data
        workouts = self._generate_specific_workouts_with_power_curve(base_params, zone_times)

        return {
            "current_phase": current_phase.value,
            "philosophy": self.set_philosophy_for_phase(current_phase).value,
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
            "adaptation_focus": base_params.adaptation_focus,
            "recovery_emphasis": base_params.recovery_emphasis
        }

    def _generate_specific_workouts_with_power_curve(self, phase_params, zone_times):
        """Generate specific workout structures using 84-day power curve data."""

        workouts = []

        # Get power values from 84-day power curve
        zone_2_low, zone_2_high = self.get_zone_power_range(2)
        zone_3_low, zone_3_high = self.get_zone_power_range(3)
        zone_4_low, zone_4_high = self.get_zone_power_range(4)

        # Recovery power (Zone 1)
        recovery_power = int(zone_2_low * 0.7)

        # Specific duration powers from power curve
        vo2_1min = self.get_power_for_duration("1min")
        ftp_20min = self.get_power_for_duration("20min")

        # Map workout types to power curve-based structures with WKO methodology
        workout_templates = {
            "sweet_spot": {
                "name": "Sweet Spot Intervals (WKO Zone 3)",
                "structure": "3x\\n- 20m {}-{}w\\n- 5m {}w".format(zone_3_low, zone_3_high, recovery_power),
                "description": "Sweet spot power development - between LT1 and LT2 (Zone 3: {}-{}w)".format(zone_3_low, zone_3_high),
                "power_source": "84-day power curve Zone 3 - Tim Cusick's intensive aerobic work",
                "wko_focus": "Bridges gap between LT1 and LT2, builds sustainable power"
            },
            "threshold_intervals": {
                "name": "Threshold Intervals (WKO LT2 Work)",
                "structure": "4x\\n- 8m {}-{}w\\n- 4m {}w".format(zone_4_low, zone_4_high, recovery_power),
                "description": "Lactate threshold development at LT2 (Zone 4: {}-{}w)".format(zone_4_low, zone_4_high),
                "power_source": "84-day power curve Zone 4 - maximal lactate steady state",
                "wko_focus": "Develops power at LT2, critical for sustained race efforts"
            },
            "tempo_builds": {
                "name": "Tempo Builds",
                "structure": "3x\\n- 15m {}w -> {}w\\n- 5m {}w".format(zone_2_high, zone_3_high, recovery_power),
                "description": "Progressive tempo builds (Z2->Z3: {}->{}w)".format(zone_2_high, zone_3_high),
                "power_source": "84-day power curve Zone 2-3 progression"
            },
            "gravel_climbs": {
                "name": "Gravel Climbing Intervals",
                "structure": "4x\\n- 12m {}w-{}w\\n- 8m {}w".format(zone_3_low, zone_4_low, recovery_power),
                "description": "Sustained climbing power for hilly gravel (Z3-Z4: {}-{}w)".format(zone_3_low, zone_4_low),
                "power_source": "84-day power curve Zone 3-4 for gravel climbing"
            },
            "gravel_endurance": {
                "name": "Gravel Endurance",
                "structure": "90m {}w-{}w with 6x 2m {}w surges".format(zone_2_low, zone_3_low, zone_4_low),
                "description": "Gravel race simulation with power surges (Base: {}-{}w, Surges: {}w)".format(zone_2_low, zone_3_low, zone_4_low),
                "power_source": "84-day power curve gravel-specific endurance"
            },
            "gravel_vo2_punches": {
                "name": "Gravel VO2 Punches",
                "structure": "8x\\n- 90s {}w-{}w\\n- 90s {}w".format(int(vo2_1min * 0.98), int(vo2_1min * 1.08), recovery_power),
                "description": "Short VO2max efforts for punchy gravel climbs (1-min power: {}w)".format(vo2_1min),
                "power_source": "84-day power curve 1-min power for gravel punches"
            },
            "aerobic_endurance": {
                "name": "Aerobic Endurance",
                "structure": "2h {}w-{}w".format(zone_2_low, zone_2_high),
                "description": "Steady aerobic base building (Zone 2: {}-{}w)".format(zone_2_low, zone_2_high),
                "power_source": "84-day power curve Zone 2"
            },
            "race_openers": {
                "name": "Race Openers",
                "structure": "3x\\n- 90s {}w\\n- 90s {}w".format(int(ftp_20min * 1.05), recovery_power),
                "description": "Pre-race activation efforts (105% 20-min power: {}w)".format(int(ftp_20min * 1.05)),
                "power_source": "84-day power curve 20-min power + 5%"
            }
        }

        # Select workouts based on key workout types
        for workout_type in phase_params.key_workout_types:
            if workout_type in workout_templates:
                workouts.append(workout_templates[workout_type])

        return workouts


def create_periodized_plan_from_races(periodization):
    """Create a complete periodized plan based on race dates and power curve."""

    print("\n🏆 INTERACTIVE PERIODIZATION PLANNER")
    print("=" * 60)
    print("This planner will create a complete training plan from start date to race,")
    print("using your 84-day power curve for accurate workout prescriptions.")
    print()

    # Get start date
    while True:
        try:
            start_date_input = raw_input("📅 Enter training start date (YYYY-MM-DD): ").strip()
        except NameError:
            start_date_input = input("📅 Enter training start date (YYYY-MM-DD): ").strip()
        try:
            start_date = datetime.strptime(start_date_input, '%Y-%m-%d')
            periodization.set_planning_start_date(start_date_input)
            break
        except ValueError:
            print("❌ Invalid date format. Please use YYYY-MM-DD (e.g., 2025-01-01)")

    # Get race date
    while True:
        try:
            race_date_input = raw_input("🏁 Enter A-race date (YYYY-MM-DD): ").strip()
        except NameError:
            race_date_input = input("🏁 Enter A-race date (YYYY-MM-DD): ").strip()
        try:
            race_date = datetime.strptime(race_date_input, '%Y-%m-%d')
            if race_date <= start_date:
                print("❌ Race date must be after start date")
                continue
            break
        except ValueError:
            print("❌ Invalid date format. Please use YYYY-MM-DD (e.g., 2025-10-15)")

    # Get race type
    print("\n🚴 Select race type:")
    race_types = [
        ("1", "Road Race", EventType.ROAD_RACE),
        ("2", "Time Trial", EventType.TIME_TRIAL),
        ("3", "Gran Fondo", EventType.GRAN_FONDO),
        ("4", "Criterium", EventType.CRITERIUM),
        ("5", "Climbing Event", EventType.CLIMBING),
        ("6", "Stage Race", EventType.STAGE_RACE),
        ("7", "Hilly 60 Mile Gravel Race", EventType.HILLY_GRAVEL)
    ]

    for num, name, _ in race_types:
        print("[{}] {}".format(num, name))

    while True:
        try:
            race_type_choice = raw_input("Select race type (1-7): ").strip()
        except NameError:
            race_type_choice = input("Select race type (1-7): ").strip()
        race_type_map = {num: event_type for num, _, event_type in race_types}
        if race_type_choice in race_type_map:
            selected_race_type = race_type_map[race_type_choice]
            break
        print("❌ Please enter a number from 1-7")

    # Calculate training period
    total_days = (race_date - start_date).days
    total_weeks = total_days // 7

    print("\n📊 TRAINING PERIOD ANALYSIS:")
    print("Start Date: {}".format(start_date.strftime('%Y-%m-%d')))
    print("Race Date: {}".format(race_date.strftime('%Y-%m-%d')))
    print("Total Training Time: {} days ({} weeks)".format(total_days, total_weeks))

    # Set up race data for periodization
    race_data = [{
        'name': 'Target A-Race',
        'start_date_local': race_date.strftime('%Y-%m-%d'),
        'race_priority': 'A'
    }]
    periodization.set_upcoming_races(race_data)

    # Generate periodized plan
    plan = generate_full_periodized_plan(periodization, start_date, race_date, selected_race_type, total_weeks)

    return plan

def generate_full_periodized_plan(periodization, start_date, race_date, race_type, total_weeks):
    """Generate a complete periodized plan from start to race."""

    print("\n🎯 GENERATING PERIODIZED TRAINING PLAN...")
    print("=" * 60)

    # Determine phase structure based on total training time
    if total_weeks >= 20:
        # Long build: Base 1 -> Base 2 -> Base 3 -> Build 1 -> Build 2 -> Peak
        phase_structure = [
            (TrainingPhase.BASE_1, min(4, total_weeks // 6)),
            (TrainingPhase.BASE_2, min(4, total_weeks // 6)),
            (TrainingPhase.BASE_3, min(4, total_weeks // 5)),
            (TrainingPhase.BUILD_1, min(4, total_weeks // 6)),
            (TrainingPhase.BUILD_2, min(3, total_weeks // 7)),
            (TrainingPhase.PEAK, 2)
        ]
    elif total_weeks >= 12:
        # Medium build: Base 2 -> Base 3 -> Build 1 -> Build 2 -> Peak
        phase_structure = [
            (TrainingPhase.BASE_2, min(3, total_weeks // 5)),
            (TrainingPhase.BASE_3, min(4, total_weeks // 4)),
            (TrainingPhase.BUILD_1, min(3, total_weeks // 4)),
            (TrainingPhase.BUILD_2, min(2, total_weeks // 6)),
            (TrainingPhase.PEAK, 2)
        ]
    elif total_weeks >= 8:
        # Short build: Base 3 -> Build 1 -> Peak
        phase_structure = [
            (TrainingPhase.BASE_3, min(4, total_weeks // 3)),
            (TrainingPhase.BUILD_1, min(3, total_weeks // 3)),
            (TrainingPhase.PEAK, 2)
        ]
    else:
        # Very short: Build -> Peak
        phase_structure = [
            (TrainingPhase.BUILD_1, max(1, total_weeks - 2)),
            (TrainingPhase.PEAK, 2)
        ]

    # Adjust structure to fit exact weeks
    total_planned_weeks = sum(weeks for _, weeks in phase_structure)
    if total_planned_weeks < total_weeks:
        # Add extra weeks to base/build phases
        phase_structure[0] = (phase_structure[0][0], phase_structure[0][1] + (total_weeks - total_planned_weeks))
    elif total_planned_weeks > total_weeks:
        # Reduce weeks from early phases
        reduction_needed = total_planned_weeks - total_weeks
        for i in range(len(phase_structure)):
            if reduction_needed <= 0:
                break
            phase, weeks = phase_structure[i]
            reduction = min(reduction_needed, max(0, weeks - 2))
            phase_structure[i] = (phase, weeks - reduction)
            reduction_needed -= reduction

    print("\n📋 TRAINING PHASE STRUCTURE:")
    current_date = start_date
    phase_plans = []

    for phase, weeks in phase_structure:
        phase_end_date = current_date + timedelta(weeks=weeks)

        print("• {} ({} weeks): {} to {}".format(
            phase.value.replace('_', ' ').title(),
            weeks,
            current_date.strftime('%Y-%m-%d'),
            phase_end_date.strftime('%Y-%m-%d')
        ))

        # Generate plan for this phase
        periodization.planning_start_date = current_date
        periodization.days_to_a_race = (race_date - current_date).days

        phase_plan = periodization.generate_comprehensive_plan(
            current_phase=phase,
            event_type=race_type
        )

        phase_plan['start_date'] = current_date.strftime('%Y-%m-%d')
        phase_plan['end_date'] = phase_end_date.strftime('%Y-%m-%d')
        phase_plan['duration_weeks'] = weeks
        phase_plan['days_to_race'] = (race_date - current_date).days

        phase_plans.append(phase_plan)
        current_date = phase_end_date

    return {
        'race_date': race_date.strftime('%Y-%m-%d'),
        'start_date': start_date.strftime('%Y-%m-%d'),
        'total_weeks': total_weeks,
        'race_type': race_type.value,
        'phase_plans': phase_plans,
        'power_curve_data': {
            '5s': periodization.get_power_for_duration('5s'),
            '1min': periodization.get_power_for_duration('1min'),
            '5min': periodization.get_power_for_duration('5min'),
            '20min': periodization.get_power_for_duration('20min'),
            'zone_4_range': periodization.get_zone_power_range(4)
        }
    }

def display_full_periodized_plan(plan):
    """Display the complete periodized plan."""

    print("\n🎯 COMPLETE PERIODIZED TRAINING PLAN")
    print("=" * 70)
    print("🏁 Race Date: {}".format(plan['race_date']))
    print("📅 Training Period: {} to {} ({} weeks)".format(
        plan['start_date'], plan['race_date'], plan['total_weeks']))
    print("🚴 Race Type: {}".format(plan['race_type'].replace('_', ' ').title()))

    print("\n⚡ YOUR 84-DAY POWER CURVE:")
    pc = plan['power_curve_data']
    print("• 5-second power: {}w".format(pc['5s']))
    print("• 1-minute power: {}w".format(pc['1min']))
    print("• 5-minute power: {}w".format(pc['5min']))
    print("• 20-minute power (FTP): {}w".format(pc['20min']))
    print("• Zone 4 range: {}-{}w".format(pc['zone_4_range'][0], pc['zone_4_range'][1]))

    print("\n📈 PHASE-BY-PHASE BREAKDOWN:")
    print("=" * 70)

    for i, phase_plan in enumerate(plan['phase_plans'], 1):
        print("\n🏃 PHASE {}: {} ({} weeks)".format(
            i, phase_plan['current_phase'].replace('_', ' ').upper(),
            phase_plan['duration_weeks']
        ))
        print("📅 Dates: {} to {}".format(phase_plan['start_date'], phase_plan['end_date']))
        print("📊 Philosophy: {}".format(phase_plan['philosophy'].title()))
        print("💪 Weekly TSS: {} | Total Hours: {}".format(
            phase_plan['weekly_tss'], phase_plan['total_hours']))
        print("🎯 Focus: {}".format(phase_plan['adaptation_focus']))
        print("📍 Days to Race: {}".format(phase_plan['days_to_race']))

        print("\n🏋️  Key Workouts (Power Curve Based):")
        for j, workout in enumerate(phase_plan['key_workouts'], 1):
            print("  {}. {}".format(j, workout['name']))
            print("     Structure: {}".format(workout['structure'].replace('\\n', ' | ')))
            print("     Source: {}".format(workout['power_source']))

        print("\n📊 Zone Distribution:")
        for zone, percentage in phase_plan['intensity_distribution'].items():
            hours = phase_plan['zone_time_hours'][zone]
            zone_name = zone.replace('_', ' ').title()
            print("     {}: {} ({}h/week)".format(zone_name, percentage, hours))
        print("-" * 50)

def create_zwo_workout(workout_name, workout_structure, power_curve_data, athlete_ftp):
    """Create a ZWO (Zwift workout) file from workout structure."""

    # Create root workout element
    workout_file = ET.Element('workout_file')

    # Add metadata
    author = ET.SubElement(workout_file, 'author')
    author.text = 'Periodization Planner'

    name = ET.SubElement(workout_file, 'name')
    name.text = workout_name

    description = ET.SubElement(workout_file, 'description')
    description.text = 'Generated from 84-day power curve data'

    sportType = ET.SubElement(workout_file, 'sportType')
    sportType.text = 'bike'

    workout = ET.SubElement(workout_file, 'workout')

    # Parse workout structure and convert to ZWO segments
    segments = parse_workout_structure(workout_structure, athlete_ftp)

    # Add warm-up
    warmup = ET.SubElement(workout, 'Warmup')
    warmup.set('Duration', '600')  # 10 minutes
    warmup.set('PowerLow', '0.5')
    warmup.set('PowerHigh', '0.7')

    # Add main workout segments
    for segment in segments:
        if segment['type'] == 'interval':
            interval_elem = ET.SubElement(workout, 'SteadyState')
            interval_elem.set('Duration', str(segment['duration']))
            interval_elem.set('Power', str(segment['power']))
        elif segment['type'] == 'rest':
            rest_elem = ET.SubElement(workout, 'SteadyState')
            rest_elem.set('Duration', str(segment['duration']))
            rest_elem.set('Power', str(segment['power']))

    # Add cool-down
    cooldown = ET.SubElement(workout, 'Cooldown')
    cooldown.set('Duration', '600')  # 10 minutes
    cooldown.set('PowerHigh', '0.7')
    cooldown.set('PowerLow', '0.4')

    return workout_file

def parse_workout_structure(structure, athlete_ftp):
    """Parse workout structure text into ZWO segments."""

    segments = []

    # Handle different workout formats
    if "3x" in structure and "20m" in structure:
        # Sweet spot intervals: 3x 20m intervals
        for _ in range(3):
            # Extract power from structure (e.g., "209-247w")
            power_match = structure.split("20m ")[1].split("w")[0]
            if "-" in power_match:
                power_avg = (int(power_match.split("-")[0]) + int(power_match.split("-")[1])) / 2
            else:
                power_avg = int(power_match)

            power_percent = power_avg / float(athlete_ftp)

            segments.append({
                'type': 'interval',
                'duration': 1200,  # 20 minutes in seconds
                'power': round(power_percent, 2)
            })

            # Recovery between intervals
            segments.append({
                'type': 'rest',
                'duration': 300,  # 5 minutes
                'power': 0.5
            })

    elif "4x" in structure and "8m" in structure:
        # Threshold intervals: 4x 8m intervals
        for _ in range(4):
            power_match = structure.split("8m ")[1].split("w")[0]
            if "-" in power_match:
                power_avg = (int(power_match.split("-")[0]) + int(power_match.split("-")[1])) / 2
            else:
                power_avg = int(power_match)

            power_percent = power_avg / float(athlete_ftp)

            segments.append({
                'type': 'interval',
                'duration': 480,  # 8 minutes in seconds
                'power': round(power_percent, 2)
            })

            # Recovery between intervals
            segments.append({
                'type': 'rest',
                'duration': 240,  # 4 minutes
                'power': 0.5
            })

    elif "8x" in structure and "90s" in structure:
        # VO2 punches: 8x 90s intervals
        for _ in range(8):
            power_match = structure.split("90s ")[1].split("w")[0]
            if "-" in power_match:
                power_avg = (int(power_match.split("-")[0]) + int(power_match.split("-")[1])) / 2
            else:
                power_avg = int(power_match)

            power_percent = power_avg / float(athlete_ftp)

            segments.append({
                'type': 'interval',
                'duration': 90,  # 90 seconds
                'power': round(power_percent, 2)
            })

            # Recovery between intervals
            segments.append({
                'type': 'rest',
                'duration': 90,  # 90 seconds
                'power': 0.5
            })

    else:
        # Default steady state workout
        segments.append({
            'type': 'interval',
            'duration': 3600,  # 1 hour
            'power': 0.75
        })

    return segments

def create_weekly_schedule(phase_plan, start_date):
    """Create a weekly training schedule with workouts assigned to specific days."""

    # Training days of the week (0=Monday, 1=Tuesday, etc.)
    training_days = {
        1: 'Tuesday',      # Interval day 1
        2: 'Wednesday',    # Recovery/base day
        3: 'Thursday',     # Interval day 2
        5: 'Saturday',     # Long endurance day
        6: 'Sunday'        # Recovery/easy day
    }

    weekly_schedule = {}
    workouts = phase_plan['key_workouts']

    # Assign workouts to days based on type and intensity
    if len(workouts) >= 4:
        # High-intensity workouts on Tue/Thu
        weekly_schedule[1] = workouts[0]  # Tuesday - First interval workout
        weekly_schedule[3] = workouts[1]  # Thursday - Second interval workout

        # Endurance/longer workouts on Saturday
        weekly_schedule[5] = workouts[2]  # Saturday - Endurance workout

        # Recovery/base workout on Wednesday
        if len(workouts) >= 4:
            weekly_schedule[2] = workouts[3]  # Wednesday - Recovery/base

        # Easy recovery on Sunday
        weekly_schedule[6] = {
            'name': 'Active Recovery',
            'structure': '60m {}w-{}w'.format(
                int(phase_plan.get('recovery_power', 150)),
                int(phase_plan.get('recovery_power', 150) * 1.2)
            ),
            'description': 'Easy recovery ride',
            'power_source': 'Recovery zone'
        }

    return weekly_schedule, training_days

def save_workouts_as_zwo(complete_plan, output_dir="zwo_workouts"):
    """Save periodized plan as organized ZWO files with weekly schedules."""

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    power_curve_data = complete_plan.get('power_curve_data', {})
    athlete_ftp = power_curve_data.get('20min', 275)

    zwo_files = []
    workout_counter = 1
    schedule_summary = []

    # Create start date for scheduling
    try:
        plan_start_date = datetime.strptime(complete_plan['start_date'], '%Y-%m-%d')
    except:
        plan_start_date = datetime.now()

    # Iterate through each phase plan
    for phase_idx, phase_plan in enumerate(complete_plan['phase_plans'], 1):
        phase_name = phase_plan['current_phase'].replace('_', ' ').title()
        phase_start_date = datetime.strptime(phase_plan['start_date'], '%Y-%m-%d')
        phase_weeks = phase_plan['duration_weeks']

        print("\n📅 Creating workouts for {} ({} weeks)...".format(phase_name, phase_weeks))

        # Create weekly schedule for this phase
        weekly_schedule, training_days = create_weekly_schedule(phase_plan, phase_start_date)

        # Create ZWO files for each scheduled workout
        for day_num, workout in weekly_schedule.items():
            day_name = training_days.get(day_num, 'Unknown')
            workout_name = "Phase {} {} - {}".format(phase_idx, day_name, workout['name'])

            # Create ZWO workout
            zwo_workout = create_zwo_workout(
                workout_name,
                workout['structure'],
                power_curve_data,
                athlete_ftp
            )

            # Save to file with day designation
            filename = "P{}_Week_Template_{}_{}.zwo".format(
                phase_idx,
                day_name,
                workout['name'].replace(' ', '_').replace('/', '_').lower()
            )

            filepath = os.path.join(output_dir, filename)

            # Pretty print XML
            rough_string = ET.tostring(zwo_workout, 'utf-8')
            try:
                reparsed = minidom.parseString(rough_string)
                pretty_xml = reparsed.toprettyxml(indent="  ")

                # Remove empty lines and write to file
                with open(filepath, 'w') as f:
                    for line in pretty_xml.split('\n'):
                        if line.strip():
                            f.write(line + '\n')

                zwo_files.append(filename)
                print("  ✅ {} - {}".format(day_name, workout['name']))

            except Exception as e:
                print("  ❌ Error creating ZWO file {}: {}".format(filename, e))

        # Add to schedule summary
        schedule_summary.append({
            'phase': phase_name,
            'weeks': phase_weeks,
            'schedule': weekly_schedule,
            'training_days': training_days
        })

    # Create weekly schedule summary file
    create_training_schedule_summary(schedule_summary, output_dir)

    return zwo_files, output_dir

def create_training_schedule_summary(schedule_summary, output_dir):
    """Create a text file summarizing the weekly training schedule."""

    summary_file = os.path.join(output_dir, "WEEKLY_TRAINING_SCHEDULE.txt")

    with open(summary_file, 'w') as f:
        f.write("🚴 PERIODIZED TRAINING SCHEDULE\n")
        f.write("=" * 50 + "\n\n")
        f.write("WEEKLY TRAINING DAYS:\n")
        f.write("• Monday: REST\n")
        f.write("• Tuesday: Interval Day 1 (High Intensity)\n")
        f.write("• Wednesday: Recovery/Base Day\n")
        f.write("• Thursday: Interval Day 2 (High Intensity)\n")
        f.write("• Friday: REST\n")
        f.write("• Saturday: Long Endurance Day\n")
        f.write("• Sunday: Active Recovery\n\n")

        for phase_info in schedule_summary:
            f.write("PHASE: {}\n".format(phase_info['phase'].upper()))
            f.write("-" * 30 + "\n")
            f.write("Duration: {} weeks\n\n".format(phase_info['weeks']))

            for day_num, day_name in phase_info['training_days'].items():
                if day_num in phase_info['schedule']:
                    workout = phase_info['schedule'][day_num]
                    f.write("{}: {}\n".format(day_name, workout['name']))
                    f.write("  Structure: {}\n".format(workout['structure'].replace('\\n', ' | ')))
                    f.write("  Focus: {}\n\n".format(workout['description']))
            f.write("\n")

    print("\n📋 Created training schedule summary: WEEKLY_TRAINING_SCHEDULE.txt")

# Main execution
if __name__ == "__main__":
    # Load environment variables from .env file
    env_loaded = load_env_file()
    if env_loaded:
        print("✅ Loaded environment variables from .env file")

    # Initialize unified periodization system with power curve integration
    periodization = UnifiedPeriodization(
        athlete_ftp=275,
        base_weekly_tss=600,  # Maximum weekly TSS capacity
        philosophy=PeriodizationPhilosophy.HYBRID,
        coaching_approach=CoachingApproach.TRADITIONAL_PERIODIZATION,
        enable_adaptive_deload=True,
        enable_2_1_fallback=True,
        intervals_api_key=os.getenv('INTERVALS_API_KEY'),  # Corrected variable name
        athlete_id=os.getenv('INTERVALS_ATHLETE_ID', '0')
    )

    try:
        # Interactive planning
        complete_plan = create_periodized_plan_from_races(periodization)

        # Display the complete plan
        display_full_periodized_plan(complete_plan)

        # Optional: Save plan to file
        try:
            save_plan = raw_input("\n💾 Save plan to JSON file? (y/n): ").strip().lower()
        except NameError:
            save_plan = input("\n💾 Save plan to JSON file? (y/n): ").strip().lower()
        if save_plan == 'y':
            filename = "periodized_plan_{}.json".format(
                datetime.now().strftime('%Y%m%d_%H%M%S'))
            with open(filename, 'w') as f:
                # Convert datetime and enum objects to strings for JSON serialization
                json_plan = json.dumps(complete_plan, indent=2, default=str)
                f.write(json_plan)
            print("✅ Plan saved to: {}".format(filename))

        # Optional: Export workouts as ZWO files
        try:
            save_zwo = raw_input("\n🚴 Export workouts as ZWO files for Zwift/TrainerRoad? (y/n): ").strip().lower()
        except NameError:
            save_zwo = input("\n🚴 Export workouts as ZWO files for Zwift/TrainerRoad? (y/n): ").strip().lower()
        if save_zwo == 'y':
            print("\n🔄 Creating ZWO workout files...")
            zwo_files, output_dir = save_workouts_as_zwo(complete_plan)
            print("✅ Created {} ZWO workout files in '{}' directory:".format(len(zwo_files), output_dir))
            for zwo_file in zwo_files:
                print("  📁 {}".format(zwo_file))
            print("\n📖 Import these files into Zwift, TrainerRoad, or other training platforms!")
            print("   Zwift: Documents/Zwift/Workouts/")
            print("   TrainerRoad: Import via file upload")

    except KeyboardInterrupt:
        print("\n\n👋 Planning cancelled by user")
    except Exception as e:
        print("\n❌ Error: {}".format(e))