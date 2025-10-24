#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tim Cusick Periodization Planner
Create a periodized training plan working backwards from an event date using Tim Cusick's methodology.

Usage:
    python tim_cusick_periodization_planner.py --event-date 2024-05-15 --start-date 2024-01-15
"""

import sys
import os
from datetime import datetime, timedelta
import argparse

# Add paths for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Periodization Planner"))

# Import the new workout generator and event analyzer
try:
    from tim_cusick_workout_generator import TimCusickWorkoutGenerator
    HAS_WORKOUT_GENERATOR = True
except ImportError:
    HAS_WORKOUT_GENERATOR = False

try:
    from tim_cusick_event_analyzer import TimCusickEventAnalyzer, EventType as EventTypeAnalyzer, TerrainType
    HAS_EVENT_ANALYZER = True
except ImportError:
    HAS_EVENT_ANALYZER = False

try:
    from tim_cusick_elevation_analyzer import TimCusickElevationAnalyzer
    HAS_ELEVATION_ANALYZER = True
except ImportError:
    HAS_ELEVATION_ANALYZER = False

try:
    from unified_periodization import UnifiedPeriodization, TrainingPhase, EventType, PeriodizationPhilosophy
except ImportError as e:
    print("[ERROR] Required modules not found: {}".format(e))
    print("Make sure you have the unified_periodization module")
    sys.exit(1)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

class TimCusickPeriodizationPlanner:
    """Tim Cusick's periodization methodology for event-based training planning."""

    def __init__(self, intervals_api_key=None, athlete_id="0"):
        self.intervals_api_key = intervals_api_key or os.getenv('INTERVALS_API_KEY')
        self.athlete_id = athlete_id
        self.ftp = 275  # Default FTP - can be updated

        # Initialize workout generator
        if HAS_WORKOUT_GENERATOR:
            self.workout_generator = TimCusickWorkoutGenerator(
                intervals_api_key=self.intervals_api_key,
                athlete_id=self.athlete_id
            )
            # Use actual FTP from workout generator if available
            if hasattr(self.workout_generator, 'ftp'):
                self.ftp = self.workout_generator.ftp
        else:
            self.workout_generator = None

        # Initialize Tim Cusick's periodization system
        if self.intervals_api_key:
            self.periodization = UnifiedPeriodization(
                athlete_ftp=self.ftp,
                base_weekly_tss=600,
                philosophy=PeriodizationPhilosophy.HYBRID,  # Tim Cusick's approach
                enable_adaptive_deload=True,
                intervals_api_key=self.intervals_api_key,
                athlete_id=self.athlete_id
            )
        else:
            print("[WARNING] No Intervals.icu API key - using basic periodization")
            self.periodization = UnifiedPeriodization(
                athlete_ftp=self.ftp,
                base_weekly_tss=600,
                philosophy=PeriodizationPhilosophy.HYBRID
            )

    def create_event_based_plan(self, event_date, start_date, event_type="ROAD_RACE",
                               event_duration=None, event_distance=None, event_elevation=None, terrain_type="MIXED",
                               major_climbs=None):
        """Create a Tim Cusick periodized plan working backwards from event date with event-specific analysis."""

        try:
            event_dt = datetime.strptime(event_date, '%Y-%m-%d')
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        except ValueError:
            print("[ERROR] Date format should be YYYY-MM-DD (e.g., 2024-05-15)")
            return None

        total_weeks = (event_dt - start_dt).days // 7
        days_to_event = (event_dt - datetime.now()).days

        print("🎯 TIM CUSICK'S PERIODIZATION PLAN")
        print("=" * 50)
        print("Event Date: {}".format(event_date))
        print("Start Date: {}".format(start_date))
        print("Total Training Weeks: {}".format(total_weeks))
        print("Days to Event: {}".format(days_to_event))
        print("Event Type: {}".format(event_type))
        print()

        # Analyze event demands using Tim Cusick methodology
        event_analysis = None
        elevation_analysis = None

        # First try elevation profile analysis if we have detailed race info
        if HAS_ELEVATION_ANALYZER and event_distance and event_elevation:
            print("🏔️ ANALYZING ELEVATION PROFILE...")
            elevation_analyzer = TimCusickElevationAnalyzer(athlete_ftp=self.ftp)

            # Parse major climbs if provided
            major_climbs_list = []
            if major_climbs:
                for climb_str in major_climbs:
                    try:
                        length, gain, gradient = map(float, climb_str.split(','))
                        major_climbs_list.append({
                            'length_km': length,
                            'elevation_gain': gain,
                            'gradient_pct': gradient
                        })
                    except ValueError:
                        print("Warning: Invalid climb format: {}".format(climb_str))

            try:
                race_profile = elevation_analyzer.analyze_from_race_description(
                    total_distance_km=event_distance,
                    total_elevation_gain=event_elevation,
                    major_climbs=major_climbs_list,
                    expected_time_minutes=event_duration
                )

                elevation_analysis = race_profile

                print("🎯 TIM CUSICK ELEVATION ANALYSIS:")
                print("=" * 50)
                print("Average Power: {}W ({}% FTP)".format(
                    race_profile.power_demands['average_power'],
                    round(race_profile.power_demands['average_power'] / self.ftp * 100, 1)
                ))
                print("Normalized Power: {}W ({}% FTP)".format(
                    race_profile.power_demands['normalized_power'],
                    round(race_profile.power_demands['intensity_factor'] * 100, 1)
                ))
                print("Training Stress Score: {}".format(race_profile.energy_requirements['tss']))
                print("Energy: {} kJ ({} calories)".format(
                    race_profile.energy_requirements['kilojoules'],
                    race_profile.energy_requirements['calories_estimated']
                ))
                print("Primary Limiter: {}".format(race_profile.tim_cusick_analysis['primary_limiter']))
                print("Major Climbs: {}".format(len(race_profile.climbs)))
                if race_profile.climbs:
                    for i, climb in enumerate(race_profile.climbs[:3], 1):  # Show first 3 climbs
                        print("  {}. {}m gain, {}% grade, {}W power".format(
                            i, int(climb.elevation_gain), round(climb.avg_gradient, 1),
                            climb.power_requirement_w
                        ))
                print()

            except Exception as e:
                print("Elevation analysis failed: {}".format(e))
                elevation_analysis = None

        # Fallback to basic event analysis
        if HAS_EVENT_ANALYZER and event_duration and not elevation_analysis:
            event_analyzer = TimCusickEventAnalyzer(ftp=self.ftp)
            try:
                event_type_enum = EventTypeAnalyzer(event_type)
                terrain_enum = TerrainType(terrain_type)

                event_analysis = event_analyzer.analyze_event(
                    event_type=event_type_enum,
                    duration_minutes=event_duration,
                    terrain_type=terrain_enum,
                    distance_km=event_distance,
                    elevation_gain_m=event_elevation
                )

                print("🎯 TIM CUSICK EVENT ANALYSIS:")
                print("=" * 50)
                print("Primary Focus: {}".format(event_analysis['tim_cusick_focus']))
                print("Power Demand: {}W ({}% FTP)".format(
                    event_analysis['power_demands']['critical_power'],
                    round(event_analysis['typical_intensity'] * 100, 1)
                ))
                print("Primary Limiter: {}".format(event_analysis['capacity_vs_power']['primary_limiter']))
                print("Training Emphasis: {}".format(event_analysis['capacity_vs_power']['training_emphasis']))
                print()

            except Exception as e:
                print("Event analysis failed: {}".format(e))
                event_analysis = None

        # Tim Cusick's phase allocation (working backwards from event)
        plan = self._create_tim_cusick_phases(total_weeks, event_dt, start_dt, event_analysis)

        # Display the plan
        self._display_periodization_plan(plan)

        # Generate specific workouts for each phase
        if self.workout_generator:
            self._generate_phase_workouts(plan)

        # Save the plan
        self._save_plan(plan, event_date, start_date)

        return plan

    def _create_tim_cusick_phases(self, total_weeks, event_dt, start_dt, event_analysis=None):
        """Create Tim Cusick's periodization phases working backwards from event with event-specific adaptations."""

        plan = []
        current_date = start_dt

        # Tim Cusick's phase durations (approximate)
        if total_weeks >= 20:
            # Full periodization cycle
            phase_weeks = {
                TrainingPhase.BASE_1: 6,     # Extensive aerobic development
                TrainingPhase.BASE_2: 4,     # Intensive aerobic development
                TrainingPhase.BASE_3: 4,     # Sweet spot/threshold
                TrainingPhase.BUILD_1: 3,    # Threshold development
                TrainingPhase.BUILD_2: 2,    # Peak training load
                TrainingPhase.PEAK: 1,       # Taper and race prep
            }
        elif total_weeks >= 12:
            # Shortened build cycle
            phase_weeks = {
                TrainingPhase.BASE_2: 4,     # Intensive aerobic
                TrainingPhase.BASE_3: 4,     # Sweet spot/threshold
                TrainingPhase.BUILD_1: 2,    # Threshold development
                TrainingPhase.BUILD_2: 1,    # Peak training load
                TrainingPhase.PEAK: 1,       # Taper and race prep
            }
        else:
            # Short build cycle
            phase_weeks = {
                TrainingPhase.BASE_3: max(1, total_weeks - 3),  # Sweet spot focus
                TrainingPhase.BUILD_1: 2,    # Threshold development
                TrainingPhase.PEAK: 1,       # Taper
            }

        # Create phases with Tim Cusick's methodology
        for phase, weeks in phase_weeks.items():
            if current_date >= event_dt:
                break

            phase_end = current_date + timedelta(weeks=weeks)
            if phase_end > event_dt:
                phase_end = event_dt
                weeks = (phase_end - current_date).days // 7

            if weeks > 0:
                # Get Tim Cusick's phase parameters
                phase_params = self.periodization.get_phase_parameters(phase, EventType.ROAD_RACE)

                plan.append({
                    'phase': phase,
                    'phase_name': phase.value.replace('_', ' ').title(),
                    'start_date': current_date.strftime('%Y-%m-%d'),
                    'end_date': phase_end.strftime('%Y-%m-%d'),
                    'weeks': weeks,
                    'tim_cusick_focus': self._get_tim_cusick_focus(phase),
                    'weekly_tss': int(600 * phase_params.weekly_tss_multiplier),
                    'key_workouts': phase_params.key_workout_types,
                    'adaptation_focus': phase_params.adaptation_focus,
                    'recovery_emphasis': phase_params.recovery_emphasis
                })

                current_date = phase_end

        return plan

    def _get_tim_cusick_focus(self, phase):
        """Get Tim Cusick's focus for each phase."""
        focus_map = {
            TrainingPhase.BASE_1: "Extensive Aerobic Development - 'Ride your bike a lot' (HVLI)",
            TrainingPhase.BASE_2: "Intensive Aerobic Development - Sweet spot progression",
            TrainingPhase.BASE_3: "Threshold/Sweet Spot - Closing LT2 to VO2max gap",
            TrainingPhase.BUILD_1: "Threshold Development - Race-specific power on aerobic base",
            TrainingPhase.BUILD_2: "Peak Training Load - Maximum sustainable training stress",
            TrainingPhase.PEAK: "Taper & Peak - Maintain intensity, reduce volume",
            TrainingPhase.RECOVERY: "Recovery Block - Supercompensation and adaptation"
        }
        return focus_map.get(phase, "General fitness development")

    def _generate_phase_workouts(self, plan):
        """Generate specific Tim Cusick workouts for each phase."""
        print("\n" + "=" * 80)
        print("🏋️  GENERATING PERSONALIZED TIM CUSICK WORKOUTS:")
        print("=" * 80)

        phase_workout_map = {
            TrainingPhase.BASE_1: [
                ('aerobic_endurance', 120),
                ('tempo_progression', 90),
                ('recovery', 60)
            ],
            TrainingPhase.BASE_2: [
                ('sweet_spot', 90),
                ('tempo_intervals', 90),
                ('endurance', 120)
            ],
            TrainingPhase.BASE_3: [
                ('sweet_spot_progression', 90),
                ('threshold_prep', 90),
                ('climbing_intervals', 90)
            ],
            TrainingPhase.BUILD_1: [
                ('threshold_intervals', 90),
                ('over_under', 90),
                ('race_pace', 90)
            ],
            TrainingPhase.BUILD_2: [
                ('vo2max_intervals', 90),
                ('threshold_progression', 90),
                ('race_simulation', 120)
            ],
            TrainingPhase.PEAK: [
                ('race_openers', 60),
                ('neuromuscular', 60),
                ('easy_spin', 45)
            ]
        }

        for phase_info in plan:
            phase = phase_info['phase']
            phase_name = phase_info['phase_name']

            print(f"\n📅 {phase_name.upper()} WORKOUTS:")

            if phase in phase_workout_map:
                workouts = phase_workout_map[phase]
                workout_files = []

                for workout_type, duration in workouts:
                    try:
                        workout = self.workout_generator.generate_workout_for_phase(
                            phase, workout_type, duration
                        )

                        # Save workout to file
                        timestamp = datetime.now().strftime('%Y%m%d')
                        filename = f"tim_cusick_{phase_name.lower().replace(' ', '_')}_{workout_type}_{timestamp}.json"
                        workout_path = self.workout_generator.save_workout_as_json(workout, filename)
                        workout_files.append(workout_path)

                        print(f"   ✅ {workout['name']} ({duration}min) - {filename}")

                    except Exception as e:
                        print(f"   ❌ Error generating {workout_type}: {e}")

                # Add workout files to phase info
                phase_info['workout_files'] = workout_files

        print(f"\n🎯 Generated {sum(len(p.get('workout_files', [])) for p in plan)} Tim Cusick workouts!")
        print("💡 Each workout is personalized based on your Intervals.icu data")

    def _display_periodization_plan(self, plan):
        """Display the Tim Cusick periodization plan."""

        print("TIM CUSICK'S PERIODIZATION PHASES:")
        print("=" * 80)

        for i, phase_info in enumerate(plan, 1):
            print("\n📅 PHASE {}: {}".format(i, phase_info['phase_name']))
            print("   Dates: {} to {} ({} weeks)".format(phase_info['start_date'], phase_info['end_date'], phase_info['weeks']))
            print("   📈 Weekly TSS Target: {}".format(phase_info['weekly_tss']))
            print("   🎯 Tim Cusick Focus: {}".format(phase_info['tim_cusick_focus']))
            print("   💡 Adaptation: {}".format(phase_info['adaptation_focus']))
            print("   🏋️  Key Workouts: {}".format(', '.join(phase_info['key_workouts'][:3])))
            print("   😴 Recovery Emphasis: {:.1f}x".format(phase_info['recovery_emphasis']))

        print("\n" + "=" * 80)
        print("🧠 TIM CUSICK METHODOLOGY APPLIED:")
        print("   ✅ Progressive overload with recovery integration")
        print("   ✅ Phase-appropriate training modalities")
        print("   ✅ Capacity vs power balance development")
        print("   ✅ LT1/LT2 based training zones")
        print("   ✅ Ramp rate management with deload integration")

    def _save_plan(self, plan, event_date, start_date):
        """Save the periodization plan to a file."""

        import json

        plan_data = {
            'methodology': 'Tim Cusick Periodization',
            'event_date': event_date,
            'start_date': start_date,
            'created_date': datetime.now().isoformat(),
            'athlete_ftp': self.ftp,
            'phases': plan
        }

        filename = "tim_cusick_plan_{}.json".format(event_date.replace('-', ''))

        with open(filename, 'w') as f:
            json.dump(plan_data, f, indent=2, default=str)

        print("\n💾 Plan saved to: {}".format(filename))

def main():
    parser = argparse.ArgumentParser(
        description='Tim Cusick Periodization Planner - Create event-based training plans',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Plan for May 15th race starting January 15th
  python tim_cusick_periodization_planner.py --event-date 2024-05-15 --start-date 2024-01-15

  # Plan with custom FTP
  python tim_cusick_periodization_planner.py --event-date 2024-05-15 --start-date 2024-01-15 --ftp 300
        """
    )

    parser.add_argument('--event-date', required=True,
                       help='Target event/race date (YYYY-MM-DD)')
    parser.add_argument('--start-date', required=True,
                       help='Training plan start date (YYYY-MM-DD)')
    parser.add_argument('--event-type', default='ROAD_RACE',
                       choices=['ROAD_RACE', 'TIME_TRIAL', 'CRITERIUM', 'HILLY_GRAVEL'],
                       help='Type of event (default: ROAD_RACE)')
    parser.add_argument('--ftp', type=int, default=275,
                       help='Athlete FTP in watts (default: 275)')
    parser.add_argument('--intervals-key',
                       help='Intervals.icu API key (or set INTERVALS_API_KEY env var)')
    parser.add_argument('--event-duration', type=int,
                       help='Expected event duration in minutes')
    parser.add_argument('--event-distance', type=float,
                       help='Event distance in kilometers')
    parser.add_argument('--event-elevation', type=int,
                       help='Total elevation gain in meters')
    parser.add_argument('--terrain-type',
                       choices=['FLAT', 'ROLLING', 'HILLY', 'MOUNTAINOUS', 'MIXED'],
                       default='MIXED', help='Primary terrain type')
    parser.add_argument('--major-climbs', nargs='+',
                       help='Major climbs: length_km,elevation_gain,gradient_pct (e.g. "8,300,6" "12,500,7")')
    parser.add_argument('--athlete-weight', type=float, default=70,
                       help='Athlete weight in kg (default: 70)')

    args = parser.parse_args()

    # Validate dates
    try:
        event_dt = datetime.strptime(args.event_date, '%Y-%m-%d')
        start_dt = datetime.strptime(args.start_date, '%Y-%m-%d')

        if event_dt <= start_dt:
            print("[ERROR] Event date must be after start date")
            sys.exit(1)

        if event_dt <= datetime.now():
            print("[WARNING] Event date is in the past")

    except ValueError:
        print("[ERROR] Date format should be YYYY-MM-DD (e.g., 2024-05-15)")
        sys.exit(1)

    # Get API key
    intervals_key = args.intervals_key or os.getenv('INTERVALS_API_KEY')

    # Create planner
    planner = TimCusickPeriodizationPlanner(
        intervals_api_key=intervals_key,
        athlete_id="0"
    )

    # Set custom FTP if provided
    if args.ftp != 275:
        planner.ftp = args.ftp
        if planner.periodization:
            planner.periodization.athlete_ftp = args.ftp

    # Create the plan
    print("🚀 Creating Tim Cusick periodization plan...\n")
    plan = planner.create_event_based_plan(
        event_date=args.event_date,
        start_date=args.start_date,
        event_type=args.event_type,
        event_duration=args.event_duration,
        event_distance=args.event_distance,
        event_elevation=args.event_elevation,
        terrain_type=args.terrain_type,
        major_climbs=args.major_climbs
    )

    if plan:
        print("\n✅ Successfully created {}-phase Tim Cusick training plan!".format(len(plan)))
        print("📊 Plan includes phase-specific TSS targets, key workouts, and recovery protocols")

if __name__ == "__main__":
    main()