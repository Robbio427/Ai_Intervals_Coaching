#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tim Cusick Event Demand Analyzer
Analyzes specific event demands to create targeted training prescriptions.
Based on WKO methodology for capacity vs power assessment.
"""

import json
from datetime import datetime
from enum import Enum

class EventType(Enum):
    ROAD_RACE = "ROAD_RACE"
    TIME_TRIAL = "TIME_TRIAL"
    CRITERIUM = "CRITERIUM"
    HILLY_GRAVEL = "HILLY_GRAVEL"
    CLIMBING_RACE = "CLIMBING_RACE"
    CYCLOCROSS = "CYCLOCROSS"
    GRAN_FONDO = "GRAN_FONDO"

class TerrainType(Enum):
    FLAT = "FLAT"
    ROLLING = "ROLLING"
    HILLY = "HILLY"
    MOUNTAINOUS = "MOUNTAINOUS"
    MIXED = "MIXED"

class TimCusickEventAnalyzer:
    """Analyze event demands using Tim Cusick's WKO methodology"""

    def __init__(self, ftp=275):
        self.ftp = ftp
        self.power_zones = self._calculate_power_zones(ftp)

    def _calculate_power_zones(self, ftp):
        """Calculate power zones from FTP"""
        return {
            'zone1': int(ftp * 0.55),  # Active Recovery
            'zone2': int(ftp * 0.75),  # Aerobic Base
            'zone3': int(ftp * 0.90),  # Tempo
            'zone4': int(ftp * 1.05),  # Threshold
            'zone5': int(ftp * 1.20),  # VO2max
            'zone6': int(ftp * 1.50),  # Neuromuscular
            'ftp': ftp
        }

    def analyze_event(self, event_type, duration_minutes, terrain_type=TerrainType.MIXED,
                     distance_km=None, elevation_gain_m=None, description=None):
        """
        Analyze event demands using Tim Cusick methodology

        Args:
            event_type: Type of cycling event
            duration_minutes: Expected event duration
            terrain_type: Primary terrain characteristic
            distance_km: Distance in kilometers
            elevation_gain_m: Total elevation gain in meters
            description: Additional event details
        """

        # Get base event profile
        event_profile = self._get_event_profile(event_type, duration_minutes, terrain_type)

        # Add specific metrics if provided
        if distance_km:
            event_profile['distance_km'] = distance_km
            event_profile['avg_speed_kmh'] = round(distance_km / (duration_minutes / 60), 1)

        if elevation_gain_m:
            event_profile['elevation_gain_m'] = elevation_gain_m
            event_profile['elevation_rate'] = round(elevation_gain_m / distance_km, 1) if distance_km else None

        # Calculate Tim Cusick's key metrics
        event_profile.update(self._calculate_tim_cusick_demands(event_profile))

        # Determine training focus areas
        event_profile['training_priorities'] = self._determine_training_priorities(event_profile)

        # Capacity vs Power assessment
        event_profile['capacity_vs_power'] = self._assess_capacity_vs_power_demands(event_profile)

        return event_profile

    def _get_event_profile(self, event_type, duration_minutes, terrain_type):
        """Get base event profile characteristics"""

        profiles = {
            EventType.TIME_TRIAL: {
                'primary_energy_system': 'aerobic_threshold',
                'power_demand_profile': 'sustained_steady',
                'typical_intensity': 0.95,  # 95% FTP
                'power_variability': 'low',
                'tactical_demands': 'minimal',
                'key_limiters': ['threshold_power', 'aerobic_capacity', 'position'],
                'tim_cusick_focus': 'Maximum sustainable power - capacity dominant'
            },
            EventType.ROAD_RACE: {
                'primary_energy_system': 'mixed_aerobic_anaerobic',
                'power_demand_profile': 'variable_surging',
                'typical_intensity': 0.85,  # 85% FTP average
                'power_variability': 'high',
                'tactical_demands': 'high',
                'key_limiters': ['repeatability', 'recovery', 'surge_power'],
                'tim_cusick_focus': 'Power repeatability - neuromuscular + aerobic'
            },
            EventType.CRITERIUM: {
                'primary_energy_system': 'anaerobic_alactic',
                'power_demand_profile': 'repeated_maximal',
                'typical_intensity': 0.90,  # 90% FTP
                'power_variability': 'very_high',
                'tactical_demands': 'very_high',
                'key_limiters': ['anaerobic_capacity', 'neuromuscular_power', 'recovery'],
                'tim_cusick_focus': 'Neuromuscular power + rapid recovery'
            },
            EventType.HILLY_GRAVEL: {
                'primary_energy_system': 'aerobic_threshold',
                'power_demand_profile': 'sustained_climbing',
                'typical_intensity': 0.88,  # 88% FTP
                'power_variability': 'medium',
                'tactical_demands': 'medium',
                'key_limiters': ['climbing_power', 'endurance', 'bike_handling'],
                'tim_cusick_focus': 'Sustained climbing power - sweet spot dominant'
            },
            EventType.CLIMBING_RACE: {
                'primary_energy_system': 'aerobic_threshold',
                'power_demand_profile': 'sustained_climbing',
                'typical_intensity': 0.92,  # 92% FTP
                'power_variability': 'low',
                'tactical_demands': 'low',
                'key_limiters': ['climbing_power', 'power_to_weight', 'aerobic_capacity'],
                'tim_cusick_focus': 'Maximum climbing power - threshold + VO2max'
            },
            EventType.GRAN_FONDO: {
                'primary_energy_system': 'aerobic_base',
                'power_demand_profile': 'endurance_paced',
                'typical_intensity': 0.75,  # 75% FTP
                'power_variability': 'low',
                'tactical_demands': 'minimal',
                'key_limiters': ['endurance', 'fueling', 'comfort'],
                'tim_cusick_focus': 'Aerobic endurance - capacity building'
            },
            EventType.CYCLOCROSS: {
                'primary_energy_system': 'mixed_anaerobic',
                'power_demand_profile': 'repeated_maximal',
                'typical_intensity': 0.95,  # 95% FTP
                'power_variability': 'very_high',
                'tactical_demands': 'high',
                'key_limiters': ['anaerobic_power', 'recovery', 'bike_handling'],
                'tim_cusick_focus': 'Anaerobic repeatability - VO2max + neuromuscular'
            }
        }

        base_profile = profiles.get(event_type, profiles[EventType.ROAD_RACE]).copy()
        base_profile.update({
            'event_type': event_type.value,
            'duration_minutes': duration_minutes,
            'terrain_type': terrain_type.value,
            'duration_hours': round(duration_minutes / 60, 2)
        })

        # Adjust for terrain
        base_profile = self._adjust_for_terrain(base_profile, terrain_type)

        return base_profile

    def _adjust_for_terrain(self, profile, terrain_type):
        """Adjust event profile based on terrain demands"""

        terrain_adjustments = {
            TerrainType.FLAT: {
                'intensity_modifier': 0.0,
                'additional_limiters': [],
                'terrain_focus': 'aerodynamics and sustained power'
            },
            TerrainType.ROLLING: {
                'intensity_modifier': 0.02,  # +2%
                'additional_limiters': ['power_variability'],
                'terrain_focus': 'power modulation and recovery'
            },
            TerrainType.HILLY: {
                'intensity_modifier': 0.05,  # +5%
                'additional_limiters': ['climbing_power', 'power_to_weight'],
                'terrain_focus': 'sustained climbing and recovery'
            },
            TerrainType.MOUNTAINOUS: {
                'intensity_modifier': 0.08,  # +8%
                'additional_limiters': ['climbing_power', 'power_to_weight', 'altitude'],
                'terrain_focus': 'maximum climbing power and endurance'
            },
            TerrainType.MIXED: {
                'intensity_modifier': 0.03,  # +3%
                'additional_limiters': ['adaptability'],
                'terrain_focus': 'power versatility across demands'
            }
        }

        adjustments = terrain_adjustments.get(terrain_type, terrain_adjustments[TerrainType.MIXED])

        # Apply intensity adjustment
        profile['typical_intensity'] += adjustments['intensity_modifier']
        profile['typical_intensity'] = min(profile['typical_intensity'], 1.10)  # Cap at 110%

        # Add terrain-specific limiters
        profile['key_limiters'].extend(adjustments['additional_limiters'])
        profile['terrain_focus'] = adjustments['terrain_focus']

        return profile

    def _calculate_tim_cusick_demands(self, profile):
        """Calculate Tim Cusick's WKO-style demand analysis"""

        duration = profile['duration_minutes']
        intensity = profile['typical_intensity']

        # Power duration relationship (simplified WKO model)
        power_demands = {
            'critical_power': round(self.ftp * intensity),
            'target_normalized_power': round(self.ftp * intensity),
            'expected_avg_power': round(self.ftp * intensity * 0.92),  # Accounting for variability
        }

        # Tim Cusick's key power durations for training prescription
        key_durations = self._get_key_training_durations(duration, profile['event_type'])

        # Energy system contribution (Tim Cusick methodology)
        energy_systems = self._calculate_energy_system_contribution(duration, intensity, profile)

        # WKO-style metrics
        wko_metrics = {
            'predicted_tss': self._calculate_predicted_tss(duration, intensity),
            'intensity_factor': round(intensity, 3),
            'work_capacity_demand': self._assess_work_capacity_demand(duration, intensity),
            'power_demand_rating': self._assess_power_demand_rating(intensity, profile['power_variability'])
        }

        return {
            'power_demands': power_demands,
            'key_training_durations': key_durations,
            'energy_systems': energy_systems,
            'wko_metrics': wko_metrics
        }

    def _get_key_training_durations(self, event_duration, event_type):
        """Get Tim Cusick's key training durations for event preparation"""

        # Tim Cusick's power-duration emphasis based on event demands
        if event_duration <= 60:  # Sprint events
            return {
                'neuromuscular': [10, 15, 30],  # seconds
                'anaerobic': [60, 90, 120],     # seconds
                'vo2max': [3, 5, 8],            # minutes
                'threshold': [8, 12, 15]        # minutes
            }
        elif event_duration <= 120:  # 1-2 hour events
            return {
                'neuromuscular': [15, 30],      # seconds
                'anaerobic': [90, 120, 180],    # seconds
                'vo2max': [3, 5, 8, 12],        # minutes
                'threshold': [8, 15, 20, 30],   # minutes
                'sweet_spot': [20, 30, 45]      # minutes
            }
        else:  # Endurance events
            return {
                'vo2max': [5, 8, 12],           # minutes
                'threshold': [15, 20, 30, 45],  # minutes
                'sweet_spot': [30, 45, 60, 90], # minutes
                'tempo': [45, 60, 90, 120]      # minutes
            }

    def _calculate_energy_system_contribution(self, duration, intensity, profile):
        """Calculate energy system contributions using Tim Cusick methodology"""

        # Simplified energy system model based on duration and intensity
        if duration <= 30:  # < 30 minutes
            return {
                'phosphocreatine': 15,
                'anaerobic_glycolysis': 35,
                'aerobic': 50
            }
        elif duration <= 60:  # 30-60 minutes
            return {
                'phosphocreatine': 8,
                'anaerobic_glycolysis': 25,
                'aerobic': 67
            }
        elif duration <= 120:  # 1-2 hours
            return {
                'phosphocreatine': 5,
                'anaerobic_glycolysis': 15,
                'aerobic': 80
            }
        else:  # > 2 hours
            return {
                'phosphocreatine': 3,
                'anaerobic_glycolysis': 8,
                'aerobic': 89
            }

    def _calculate_predicted_tss(self, duration, intensity):
        """Calculate predicted Training Stress Score"""
        return round((duration * intensity * intensity) / 60)

    def _assess_work_capacity_demand(self, duration, intensity):
        """Assess work capacity demand (Tim Cusick concept)"""
        capacity_score = duration * intensity

        if capacity_score < 60:
            return "Low - Power limited"
        elif capacity_score < 120:
            return "Medium - Balanced"
        elif capacity_score < 200:
            return "High - Capacity limited"
        else:
            return "Very High - Endurance limited"

    def _assess_power_demand_rating(self, intensity, variability):
        """Assess power demand rating"""
        base_rating = intensity * 10

        variability_multiplier = {
            'low': 1.0,
            'medium': 1.1,
            'high': 1.2,
            'very_high': 1.4
        }

        return round(base_rating * variability_multiplier.get(variability, 1.0), 1)

    def _determine_training_priorities(self, profile):
        """Determine Tim Cusick training priorities based on event analysis"""

        priorities = []

        # Primary system focus
        energy_focus = profile['primary_energy_system']
        if 'aerobic' in energy_focus:
            priorities.append("Aerobic capacity development")
        if 'anaerobic' in energy_focus:
            priorities.append("Anaerobic power development")
        if 'threshold' in energy_focus:
            priorities.append("Threshold power development")

        # Duration-based priorities
        duration = profile['duration_minutes']
        if duration > 180:
            priorities.append("Endurance and fueling capacity")
        elif duration < 60:
            priorities.append("High-intensity repeatability")

        # Terrain-based priorities
        if 'climbing' in profile.get('terrain_focus', ''):
            priorities.append("Power-to-weight optimization")

        # Variability-based priorities
        if profile['power_variability'] in ['high', 'very_high']:
            priorities.append("Recovery between efforts")
            priorities.append("Neuromuscular power")

        return priorities[:4]  # Top 4 priorities

    def _assess_capacity_vs_power_demands(self, profile):
        """Tim Cusick's capacity vs power assessment"""

        duration = profile['duration_minutes']
        intensity = profile['typical_intensity']

        # Tim Cusick's capacity vs power matrix
        capacity_score = min(duration / 60, 5.0)  # Cap at 5 hours for scoring
        power_score = intensity * 5  # Scale intensity to 0-5

        if capacity_score > power_score:
            primary_limiter = "Capacity"
            training_emphasis = "Volume and endurance work"
            tim_cusick_phase_focus = "Extensive aerobic development"
        else:
            primary_limiter = "Power"
            training_emphasis = "Intensity and power development"
            tim_cusick_phase_focus = "Intensive power development"

        return {
            'capacity_score': round(capacity_score, 2),
            'power_score': round(power_score, 2),
            'primary_limiter': primary_limiter,
            'training_emphasis': training_emphasis,
            'tim_cusick_phase_focus': tim_cusick_phase_focus,
            'capacity_to_power_ratio': round(capacity_score / power_score if power_score > 0 else 1, 2)
        }

    def generate_event_report(self, event_analysis):
        """Generate comprehensive event analysis report"""

        report = f"""
🎯 TIM CUSICK EVENT ANALYSIS REPORT
{'=' * 60}

EVENT DETAILS:
• Type: {event_analysis['event_type']}
• Duration: {event_analysis['duration_hours']} hours ({event_analysis['duration_minutes']} min)
• Terrain: {event_analysis['terrain_type']}
• Expected Intensity: {event_analysis['typical_intensity']:.1%} FTP

POWER DEMANDS:
• Target Power: {event_analysis['power_demands']['critical_power']}W
• Normalized Power: {event_analysis['power_demands']['target_normalized_power']}W
• Average Power: {event_analysis['power_demands']['expected_avg_power']}W
• Predicted TSS: {event_analysis['wko_metrics']['predicted_tss']}

TIM CUSICK ANALYSIS:
• Primary Focus: {event_analysis['tim_cusick_focus']}
• Energy System: {event_analysis['primary_energy_system']}
• Power Profile: {event_analysis['power_demand_profile']}
• Terrain Focus: {event_analysis['terrain_focus']}

CAPACITY vs POWER ASSESSMENT:
• Primary Limiter: {event_analysis['capacity_vs_power']['primary_limiter']}
• Capacity Score: {event_analysis['capacity_vs_power']['capacity_score']}
• Power Score: {event_analysis['capacity_vs_power']['power_score']}
• Training Emphasis: {event_analysis['capacity_vs_power']['training_emphasis']}

TRAINING PRIORITIES:
"""

        for i, priority in enumerate(event_analysis['training_priorities'], 1):
            report += f"  {i}. {priority}\n"

        report += f"""
KEY TRAINING DURATIONS:
"""

        for system, durations in event_analysis['key_training_durations'].items():
            duration_str = ', '.join([f"{d}{'s' if d < 60 else 'min'}" for d in durations])
            report += f"  • {system.replace('_', ' ').title()}: {duration_str}\n"

        return report

    def save_analysis(self, event_analysis, filename=None):
        """Save event analysis to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            event_name = event_analysis['event_type'].lower()
            filename = f"tim_cusick_event_analysis_{event_name}_{timestamp}.json"

        with open(filename, 'w') as f:
            json.dump(event_analysis, f, indent=2, default=str)

        print(f"💾 Event analysis saved to: {filename}")
        return filename


def main():
    """Demo the event analyzer"""
    import argparse

    parser = argparse.ArgumentParser(description='Analyze cycling event demands using Tim Cusick methodology')
    parser.add_argument('--event-type', choices=[e.value for e in EventType],
                       default='ROAD_RACE', help='Type of cycling event')
    parser.add_argument('--duration', type=int, required=True,
                       help='Expected event duration in minutes')
    parser.add_argument('--terrain', choices=[t.value for t in TerrainType],
                       default='MIXED', help='Primary terrain type')
    parser.add_argument('--distance', type=float, help='Distance in kilometers')
    parser.add_argument('--elevation', type=int, help='Total elevation gain in meters')
    parser.add_argument('--ftp', type=int, default=275, help='Functional Threshold Power')

    args = parser.parse_args()

    # Create analyzer
    analyzer = TimCusickEventAnalyzer(ftp=args.ftp)

    # Analyze event
    event_analysis = analyzer.analyze_event(
        event_type=EventType(args.event_type),
        duration_minutes=args.duration,
        terrain_type=TerrainType(args.terrain),
        distance_km=args.distance,
        elevation_gain_m=args.elevation
    )

    # Generate and display report
    report = analyzer.generate_event_report(event_analysis)
    print(report)

    # Save analysis
    analyzer.save_analysis(event_analysis)


if __name__ == "__main__":
    main()