#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tim Cusick Personalized Workout Generator
Creates specific workouts based on Intervals.icu data and Tim Cusick methodology.
"""

import os
import sys
import json
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
from xml.dom import minidom

# Add paths for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Periodization Planner"))

try:
    from unified_periodization import TrainingPhase
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

class TimCusickWorkoutGenerator:
    """Generate personalized workouts using Tim Cusick methodology and user data."""

    def __init__(self, intervals_api_key=None, athlete_id="0"):
        self.intervals_api_key = intervals_api_key or os.getenv('INTERVALS_API_KEY')
        self.athlete_id = athlete_id or os.getenv('INTERVALS_ATHLETE_ID', '0')

        # Default values - will try to get from Intervals.icu
        self.ftp = 275
        self.power_zones = self._calculate_power_zones(self.ftp)
        self.athlete_data = None

        # Load athlete data if API available
        if self.intervals_api_key and HAS_REQUESTS:
            self._load_athlete_data()

    def _load_athlete_data(self):
        """Try to load athlete data from Intervals.icu"""
        try:
            # Try multiple endpoints to get athlete info
            endpoints = [
                f"https://intervals.icu/api/v1/athlete/{self.athlete_id}",
                "https://intervals.icu/api/v1/athlete/power-curve",
                "https://intervals.icu/api/v1/athlete/activities?limit=1"
            ]

            for endpoint in endpoints:
                try:
                    response = requests.get(endpoint, auth=("API_KEY", self.intervals_api_key), timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        print(f"✅ Successfully connected to Intervals.icu!")

                        # Extract FTP if available
                        if isinstance(data, dict):
                            if 'ftp' in data:
                                self.ftp = data['ftp']
                                print(f"Found FTP: {self.ftp}W")
                            elif 'activities' in data and data['activities']:
                                # Try to extract from recent activity
                                pass

                        self.athlete_data = data
                        self.power_zones = self._calculate_power_zones(self.ftp)
                        return

                except requests.RequestException:
                    continue

            print("Using default FTP (275W) - adjust with --ftp parameter if needed")

        except Exception as e:
            print(f"Unable to connect to Intervals.icu: {e}")
            print("Using default values")

    def _calculate_power_zones(self, ftp):
        """Calculate Tim Cusick's power zones from FTP"""
        return {
            'active_recovery': int(ftp * 0.55),  # Zone 1: < 55% FTP
            'aerobic_base': int(ftp * 0.75),     # Zone 2: 56-75% FTP
            'tempo': int(ftp * 0.90),            # Zone 3: 76-90% FTP
            'threshold': int(ftp * 1.05),        # Zone 4: 91-105% FTP
            'vo2max': int(ftp * 1.20),           # Zone 5: 106-120% FTP
            'neuromuscular': int(ftp * 1.50),    # Zone 6: 121%+ FTP
            'ftp': ftp
        }

    def generate_workout_for_phase(self, phase, workout_type, duration_minutes=90):
        """Generate a specific workout for a training phase"""

        # Tim Cusick's workout prescriptions by phase
        workout_templates = {
            TrainingPhase.BASE_1: {
                'aerobic_endurance': self._create_aerobic_endurance_workout,
                'tempo_progression': self._create_tempo_progression_workout,
                'recovery': self._create_recovery_workout
            },
            TrainingPhase.BASE_2: {
                'sweet_spot': self._create_sweet_spot_workout,
                'tempo_intervals': self._create_tempo_interval_workout,
                'endurance': self._create_endurance_workout
            },
            TrainingPhase.BASE_3: {
                'sweet_spot_progression': self._create_sweet_spot_progression_workout,
                'threshold_prep': self._create_threshold_prep_workout,
                'climbing_intervals': self._create_climbing_intervals_workout
            },
            TrainingPhase.BUILD_1: {
                'threshold_intervals': self._create_threshold_intervals_workout,
                'over_under': self._create_over_under_workout,
                'race_pace': self._create_race_pace_workout
            },
            TrainingPhase.BUILD_2: {
                'vo2max_intervals': self._create_vo2max_intervals_workout,
                'threshold_progression': self._create_threshold_progression_workout,
                'race_simulation': self._create_race_simulation_workout
            },
            TrainingPhase.PEAK: {
                'race_openers': self._create_race_openers_workout,
                'neuromuscular': self._create_neuromuscular_workout,
                'easy_spin': self._create_easy_spin_workout
            }
        }

        if phase in workout_templates and workout_type in workout_templates[phase]:
            workout_func = workout_templates[phase][workout_type]
            return workout_func(duration_minutes)
        else:
            return self._create_default_workout(phase, workout_type, duration_minutes)

    def _create_aerobic_endurance_workout(self, duration=90):
        """Tim Cusick Base 1: 'Ride your bike a lot' - HVLI approach"""
        zones = self.power_zones

        return {
            'name': 'Tim Cusick Aerobic Endurance',
            'description': 'High Volume Low Intensity - Building aerobic capacity',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 10, 'power': zones['active_recovery'], 'description': 'Warm-up'},
                {'duration': duration - 20, 'power': zones['aerobic_base'], 'description': f'Aerobic Base ({zones["aerobic_base"]}W)'},
                {'duration': 10, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Extensive aerobic development - maximizing mitochondrial adaptation',
            'phase': 'BASE_1'
        }

    def _create_sweet_spot_workout(self, duration=90):
        """Tim Cusick Base 2/3: Sweet Spot progression"""
        zones = self.power_zones
        sweet_spot = int(zones['ftp'] * 0.88)  # 88-94% FTP

        return {
            'name': 'Tim Cusick Sweet Spot Intervals',
            'description': 'Building threshold power capacity',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 20, 'power': sweet_spot, 'description': f'Sweet Spot Block 1 ({sweet_spot}W)'},
                {'duration': 5, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 20, 'power': sweet_spot, 'description': f'Sweet Spot Block 2 ({sweet_spot}W)'},
                {'duration': 5, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 15, 'power': sweet_spot, 'description': f'Sweet Spot Block 3 ({sweet_spot}W)'},
                {'duration': 10, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Sweet spot capacity - closing LT2 to VO2max gap',
            'phase': 'BASE_2'
        }

    def _create_threshold_intervals_workout(self, duration=90):
        """Tim Cusick Build 1: Threshold intervals"""
        zones = self.power_zones

        return {
            'name': 'Tim Cusick Threshold Intervals',
            'description': 'Race-specific power on aerobic base',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 5, 'power': zones['tempo'], 'description': 'Build to threshold'},
                {'duration': 8, 'power': zones['threshold'], 'description': f'Threshold Interval 1 ({zones["threshold"]}W)'},
                {'duration': 4, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 8, 'power': zones['threshold'], 'description': f'Threshold Interval 2 ({zones["threshold"]}W)'},
                {'duration': 4, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 8, 'power': zones['threshold'], 'description': f'Threshold Interval 3 ({zones["threshold"]}W)'},
                {'duration': 4, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 6, 'power': zones['threshold'], 'description': f'Threshold Interval 4 ({zones["threshold"]}W)'},
                {'duration': 10, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Threshold development - building race-specific power',
            'phase': 'BUILD_1'
        }

    def _create_vo2max_intervals_workout(self, duration=90):
        """Tim Cusick Build 2: VO2max development"""
        zones = self.power_zones

        return {
            'name': 'Tim Cusick VO2max Intervals',
            'description': 'Peak power development',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 5, 'power': zones['tempo'], 'description': 'Build'},
                {'duration': 3, 'power': zones['vo2max'], 'description': f'VO2max Interval 1 ({zones["vo2max"]}W)'},
                {'duration': 3, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 3, 'power': zones['vo2max'], 'description': f'VO2max Interval 2 ({zones["vo2max"]}W)'},
                {'duration': 3, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 3, 'power': zones['vo2max'], 'description': f'VO2max Interval 3 ({zones["vo2max"]}W)'},
                {'duration': 3, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 3, 'power': zones['vo2max'], 'description': f'VO2max Interval 4 ({zones["vo2max"]}W)'},
                {'duration': 3, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 3, 'power': zones['vo2max'], 'description': f'VO2max Interval 5 ({zones["vo2max"]}W)'},
                {'duration': 15, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Peak power development - 3-6 week intensive block',
            'phase': 'BUILD_2'
        }

    def _create_tempo_progression_workout(self, duration=90):
        """Progressive tempo workout"""
        zones = self.power_zones

        return {
            'name': 'Tim Cusick Tempo Progression',
            'description': 'Progressive tempo builds',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 10, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 15, 'power_range': [zones['aerobic_base'], zones['tempo']], 'description': 'Build 1'},
                {'duration': 5, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 15, 'power_range': [zones['aerobic_base'], zones['tempo']], 'description': 'Build 2'},
                {'duration': 5, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 15, 'power_range': [zones['aerobic_base'], zones['tempo']], 'description': 'Build 3'},
                {'duration': 10, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Intensive aerobic development - bridging LT1 to LT2 gap',
            'phase': 'BASE_2'
        }

    def _create_recovery_workout(self, duration=60):
        """Active recovery workout"""
        zones = self.power_zones

        return {
            'name': 'Tim Cusick Active Recovery',
            'description': 'Easy recovery ride',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': duration, 'power': zones['active_recovery'], 'description': f'Active Recovery ({zones["active_recovery"]}W)'}
            ],
            'tim_cusick_focus': 'Recovery and adaptation - supercompensation',
            'phase': 'RECOVERY'
        }

    def _create_race_openers_workout(self, duration=60):
        """Peak phase race openers"""
        zones = self.power_zones

        return {
            'name': 'Tim Cusick Race Openers',
            'description': 'Pre-race activation workout',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 1, 'power': zones['vo2max'], 'description': 'Opener 1'},
                {'duration': 2, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 1, 'power': zones['neuromuscular'], 'description': 'Opener 2'},
                {'duration': 2, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 30, 'power': zones['aerobic_base'], 'description': 'Easy spinning'},
                {'duration': 9, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Peak performance - neuromuscular activation with minimal stress',
            'phase': 'PEAK'
        }

    def _create_default_workout(self, phase, workout_type, duration):
        """Create default workout if specific type not found"""
        zones = self.power_zones

        return {
            'name': f'Tim Cusick {workout_type.replace("_", " ").title()}',
            'description': f'Custom {workout_type} workout for {phase}',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': duration - 25, 'power': zones['tempo'], 'description': f'{workout_type} main set'},
                {'duration': 10, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': f'{phase} phase development',
            'phase': str(phase)
        }

    # Additional workout creators for missing methods
    def _create_tempo_interval_workout(self, duration=90):
        return self._create_tempo_progression_workout(duration)

    def _create_endurance_workout(self, duration=90):
        return self._create_aerobic_endurance_workout(duration)

    def _create_sweet_spot_progression_workout(self, duration=90):
        return self._create_sweet_spot_workout(duration)

    def _create_threshold_prep_workout(self, duration=90):
        zones = self.power_zones
        threshold_prep = int(zones['ftp'] * 0.95)  # 95% FTP

        return {
            'name': 'Tim Cusick Threshold Prep',
            'description': 'Preparing for threshold work',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 12, 'power': threshold_prep, 'description': f'Threshold Prep 1 ({threshold_prep}W)'},
                {'duration': 5, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 12, 'power': threshold_prep, 'description': f'Threshold Prep 2 ({threshold_prep}W)'},
                {'duration': 5, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 10, 'power': threshold_prep, 'description': f'Threshold Prep 3 ({threshold_prep}W)'},
                {'duration': 11, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Threshold preparation - building sustainable power',
            'phase': 'BASE_3'
        }

    def _create_climbing_intervals_workout(self, duration=90):
        zones = self.power_zones
        climbing_power = int(zones['ftp'] * 0.92)  # 92% FTP for sustained climbing

        return {
            'name': 'Tim Cusick Climbing Intervals',
            'description': 'Sustained climbing power development',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 12, 'power': climbing_power, 'description': f'Climb 1 ({climbing_power}W)'},
                {'duration': 8, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 12, 'power': climbing_power, 'description': f'Climb 2 ({climbing_power}W)'},
                {'duration': 8, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 10, 'power': climbing_power, 'description': f'Climb 3 ({climbing_power}W)'},
                {'duration': 15, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Sustained climbing power for hilly terrain',
            'phase': 'BASE_3'
        }

    def _create_over_under_workout(self, duration=90):
        zones = self.power_zones
        under = int(zones['ftp'] * 0.95)  # 95% FTP
        over = int(zones['ftp'] * 1.05)   # 105% FTP

        return {
            'name': 'Tim Cusick Over-Under',
            'description': 'Threshold power fluctuation training',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 3, 'power': under, 'description': f'Under ({under}W)'},
                {'duration': 2, 'power': over, 'description': f'Over ({over}W)'},
                {'duration': 3, 'power': under, 'description': f'Under ({under}W)'},
                {'duration': 2, 'power': over, 'description': f'Over ({over}W)'},
                {'duration': 5, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 3, 'power': under, 'description': f'Under ({under}W)'},
                {'duration': 2, 'power': over, 'description': f'Over ({over}W)'},
                {'duration': 3, 'power': under, 'description': f'Under ({under}W)'},
                {'duration': 2, 'power': over, 'description': f'Over ({over}W)'},
                {'duration': 20, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Threshold power fluctuation - race simulation',
            'phase': 'BUILD_1'
        }

    def _create_race_pace_workout(self, duration=90):
        return self._create_threshold_intervals_workout(duration)

    def _create_threshold_progression_workout(self, duration=90):
        return self._create_threshold_intervals_workout(duration)

    def _create_race_simulation_workout(self, duration=120):
        zones = self.power_zones
        race_pace = int(zones['ftp'] * 0.88)  # Sustainable race pace

        return {
            'name': 'Tim Cusick Race Simulation',
            'description': 'Race-specific power and pacing',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 15, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 60, 'power': race_pace, 'description': f'Race Pace ({race_pace}W)'},
                {'duration': 2, 'power': zones['vo2max'], 'description': 'Attack 1'},
                {'duration': 8, 'power': race_pace, 'description': 'Settle'},
                {'duration': 1, 'power': zones['vo2max'], 'description': 'Attack 2'},
                {'duration': 19, 'power': race_pace, 'description': 'Race finish'},
                {'duration': 15, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Race-specific power with tactical elements',
            'phase': 'BUILD_2'
        }

    def _create_neuromuscular_workout(self, duration=60):
        zones = self.power_zones

        return {
            'name': 'Tim Cusick Neuromuscular Power',
            'description': 'Peak neuromuscular activation',
            'duration': duration,
            'ftp': self.ftp,
            'intervals': [
                {'duration': 20, 'power': zones['aerobic_base'], 'description': 'Warm-up'},
                {'duration': 10, 'power': zones['neuromuscular'], 'description': f'Sprint 1 ({zones["neuromuscular"]}W)'},
                {'duration': 5, 'power': zones['active_recovery'], 'description': 'Recovery'},
                {'duration': 10, 'power': zones['neuromuscular'], 'description': f'Sprint 2 ({zones["neuromuscular"]}W)'},
                {'duration': 15, 'power': zones['active_recovery'], 'description': 'Cool-down'}
            ],
            'tim_cusick_focus': 'Peak neuromuscular power development',
            'phase': 'PEAK'
        }

    def _create_easy_spin_workout(self, duration=60):
        return self._create_recovery_workout(duration)

    def save_workout_as_json(self, workout, filename=None):
        """Save workout as JSON file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"tim_cusick_workout_{timestamp}.json"

        with open(filename, 'w') as f:
            json.dump(workout, f, indent=2)

        print(f"💾 Workout saved to: {filename}")
        return filename


def main():
    """Demo the workout generator"""
    import argparse

    parser = argparse.ArgumentParser(description='Generate Tim Cusick workouts from your Intervals.icu data')
    parser.add_argument('--phase', choices=['BASE_1', 'BASE_2', 'BASE_3', 'BUILD_1', 'BUILD_2', 'PEAK'],
                       default='BASE_2', help='Training phase')
    parser.add_argument('--workout-type', default='sweet_spot',
                       help='Workout type (e.g., sweet_spot, threshold_intervals, vo2max_intervals)')
    parser.add_argument('--duration', type=int, default=90, help='Workout duration in minutes')
    parser.add_argument('--ftp', type=int, help='Override FTP value')

    args = parser.parse_args()

    # Create generator
    generator = TimCusickWorkoutGenerator()

    # Override FTP if specified
    if args.ftp:
        generator.ftp = args.ftp
        generator.power_zones = generator._calculate_power_zones(args.ftp)

    # Generate workout
    phase_enum = getattr(TrainingPhase, args.phase)
    workout = generator.generate_workout_for_phase(phase_enum, args.workout_type, args.duration)

    # Display workout
    print(f"\n🚴 {workout['name']}")
    print("=" * 60)
    print(f"📊 FTP: {workout['ftp']}W")
    print(f"⏱️  Duration: {workout['duration']} minutes")
    print(f"🎯 Focus: {workout['tim_cusick_focus']}")
    print(f"📝 Description: {workout['description']}")
    print("\n📋 WORKOUT STRUCTURE:")

    total_time = 0
    for i, interval in enumerate(workout['intervals'], 1):
        total_time += interval['duration']
        if 'power_range' in interval:
            power_str = f"{interval['power_range'][0]}-{interval['power_range'][1]}W"
        else:
            power_str = f"{interval['power']}W"
        print(f"  {i:2d}. {interval['duration']:2d}min @ {power_str:>8} - {interval['description']}")

    print(f"\n✅ Total workout time: {total_time} minutes")

    # Save workout
    filename = generator.save_workout_as_json(workout)
    print(f"\n🔧 To use this workout:")
    print(f"   • Import JSON into your training software")
    print(f"   • Adjust power targets based on current form")
    print(f"   • Follow Tim Cusick's recovery protocols")


if __name__ == "__main__":
    main()