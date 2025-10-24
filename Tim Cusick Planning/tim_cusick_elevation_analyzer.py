#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tim Cusick Elevation Profile Analyzer
Analyzes race elevation profiles from images to determine specific event demands.
Calculates power requirements, TSS, and training focus areas.
"""

import json
import math
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional

@dataclass
class ClimbSegment:
    """Represents a climbing segment from elevation profile"""
    start_km: float
    end_km: float
    start_elevation: float
    end_elevation: float
    distance_km: float
    elevation_gain: float
    avg_gradient: float
    max_gradient: float
    category: str  # Cat 4, 3, 2, 1, HC
    power_requirement_w: float
    duration_minutes: float

@dataclass
class RaceProfile:
    """Complete race profile analysis"""
    total_distance_km: float
    total_elevation_gain: float
    total_time_minutes: float
    avg_speed_kmh: float
    climbs: List[ClimbSegment]
    flat_sections_km: float
    rolling_sections_km: float
    steep_sections_km: float
    power_demands: Dict[str, float]
    energy_requirements: Dict[str, float]
    tim_cusick_analysis: Dict[str, any]

class TimCusickElevationAnalyzer:
    """Analyze elevation profiles for Tim Cusick training prescription"""

    def __init__(self, athlete_ftp: int = 275, athlete_weight_kg: float = 70):
        self.ftp = athlete_ftp
        self.weight_kg = athlete_weight_kg
        self.power_to_weight = athlete_ftp / athlete_weight_kg

        # Tim Cusick power zones
        self.power_zones = {
            'active_recovery': int(athlete_ftp * 0.55),
            'aerobic_base': int(athlete_ftp * 0.75),
            'tempo': int(athlete_ftp * 0.90),
            'threshold': int(athlete_ftp * 1.05),
            'vo2max': int(athlete_ftp * 1.20),
            'neuromuscular': int(athlete_ftp * 1.50)
        }

    def analyze_elevation_profile_from_data(self, distance_points: List[float],
                                          elevation_points: List[float],
                                          total_time_minutes: float = None) -> RaceProfile:
        """
        Analyze elevation profile from distance/elevation data points

        Args:
            distance_points: List of distance values in km
            elevation_points: List of elevation values in meters
            total_time_minutes: Expected race duration (if known)
        """

        if len(distance_points) != len(elevation_points):
            raise ValueError("Distance and elevation lists must be same length")

        total_distance = max(distance_points)
        total_elevation_gain = self._calculate_total_elevation_gain(elevation_points)

        # Estimate race time if not provided
        if total_time_minutes is None:
            total_time_minutes = self._estimate_race_time(total_distance, total_elevation_gain)

        avg_speed_kmh = (total_distance / total_time_minutes) * 60

        # Identify climb segments
        climbs = self._identify_climb_segments(distance_points, elevation_points)

        # Calculate terrain distribution
        terrain_analysis = self._analyze_terrain_distribution(distance_points, elevation_points)

        # Calculate power demands
        power_demands = self._calculate_power_demands(climbs, terrain_analysis, total_time_minutes)

        # Calculate energy requirements
        energy_requirements = self._calculate_energy_requirements(power_demands, total_time_minutes)

        # Tim Cusick analysis
        tim_cusick_analysis = self._tim_cusick_race_analysis(climbs, power_demands, total_time_minutes)

        return RaceProfile(
            total_distance_km=total_distance,
            total_elevation_gain=total_elevation_gain,
            total_time_minutes=total_time_minutes,
            avg_speed_kmh=avg_speed_kmh,
            climbs=climbs,
            flat_sections_km=terrain_analysis['flat'],
            rolling_sections_km=terrain_analysis['rolling'],
            steep_sections_km=terrain_analysis['steep'],
            power_demands=power_demands,
            energy_requirements=energy_requirements,
            tim_cusick_analysis=tim_cusick_analysis
        )

    def analyze_from_race_description(self, total_distance_km: float,
                                    total_elevation_gain: float,
                                    major_climbs: List[Dict],
                                    expected_time_minutes: float = None) -> RaceProfile:
        """
        Analyze race from textual description

        Args:
            total_distance_km: Race distance
            total_elevation_gain: Total climbing
            major_climbs: List of climb info dicts with keys: distance_km, elevation_gain, gradient_pct, length_km
            expected_time_minutes: Expected race duration
        """

        # Create climb segments from description
        climbs = []
        for i, climb_info in enumerate(major_climbs):
            climb = ClimbSegment(
                start_km=climb_info.get('start_km', i * (total_distance_km / len(major_climbs))),
                end_km=climb_info.get('start_km', 0) + climb_info.get('length_km', 5),
                start_elevation=0,  # Simplified
                end_elevation=climb_info.get('elevation_gain', 200),
                distance_km=climb_info.get('length_km', 5),
                elevation_gain=climb_info.get('elevation_gain', 200),
                avg_gradient=climb_info.get('gradient_pct', 6),
                max_gradient=climb_info.get('max_gradient_pct', climb_info.get('gradient_pct', 6) * 1.5),
                category=self._categorize_climb(climb_info.get('elevation_gain', 200),
                                              climb_info.get('gradient_pct', 6)),
                power_requirement_w=self._calculate_climbing_power(
                    climb_info.get('gradient_pct', 6),
                    climb_info.get('length_km', 5)
                ),
                duration_minutes=self._estimate_climb_time(
                    climb_info.get('length_km', 5),
                    climb_info.get('gradient_pct', 6)
                )
            )
            climbs.append(climb)

        # Estimate race time if not provided
        if expected_time_minutes is None:
            expected_time_minutes = self._estimate_race_time(total_distance_km, total_elevation_gain)

        # Calculate terrain distribution (simplified)
        climb_distance = sum(climb.distance_km for climb in climbs)
        terrain_analysis = {
            'flat': max(0, total_distance_km * 0.4),
            'rolling': max(0, total_distance_km - climb_distance - total_distance_km * 0.4),
            'steep': climb_distance
        }

        # Calculate demands
        power_demands = self._calculate_power_demands(climbs, terrain_analysis, expected_time_minutes)
        energy_requirements = self._calculate_energy_requirements(power_demands, expected_time_minutes)
        tim_cusick_analysis = self._tim_cusick_race_analysis(climbs, power_demands, expected_time_minutes)

        return RaceProfile(
            total_distance_km=total_distance_km,
            total_elevation_gain=total_elevation_gain,
            total_time_minutes=expected_time_minutes,
            avg_speed_kmh=(total_distance_km / expected_time_minutes) * 60,
            climbs=climbs,
            flat_sections_km=terrain_analysis['flat'],
            rolling_sections_km=terrain_analysis['rolling'],
            steep_sections_km=terrain_analysis['steep'],
            power_demands=power_demands,
            energy_requirements=energy_requirements,
            tim_cusick_analysis=tim_cusick_analysis
        )

    def _calculate_total_elevation_gain(self, elevation_points: List[float]) -> float:
        """Calculate total elevation gain from elevation profile"""
        total_gain = 0
        for i in range(1, len(elevation_points)):
            elevation_diff = elevation_points[i] - elevation_points[i-1]
            if elevation_diff > 0:
                total_gain += elevation_diff
        return total_gain

    def _estimate_race_time(self, distance_km: float, elevation_gain_m: float) -> float:
        """Estimate race time based on distance and elevation"""
        # Base time for flat terrain
        base_speed_kmh = 35  # Conservative road race speed
        base_time = distance_km / base_speed_kmh * 60  # minutes

        # Add time for elevation gain (Fiets formula approximation)
        climbing_time_penalty = elevation_gain_m * 0.1  # 0.1 min per meter of climbing

        return base_time + climbing_time_penalty

    def _identify_climb_segments(self, distance_points: List[float],
                               elevation_points: List[float]) -> List[ClimbSegment]:
        """Identify significant climb segments from elevation profile"""
        climbs = []
        climb_start_idx = None
        climb_start_elevation = None
        min_climb_gain = 50  # Minimum 50m elevation gain to count as climb

        for i in range(1, len(elevation_points)):
            elevation_diff = elevation_points[i] - elevation_points[i-1]
            distance_diff = distance_points[i] - distance_points[i-1]

            if distance_diff <= 0:
                continue

            gradient = (elevation_diff / (distance_diff * 1000)) * 100  # Gradient in %

            # Start of climb (gradient > 3%)
            if gradient > 3 and climb_start_idx is None:
                climb_start_idx = i-1
                climb_start_elevation = elevation_points[i-1]

            # End of climb (gradient < 1% or significant descent)
            elif (gradient < 1 or gradient < -2) and climb_start_idx is not None:
                elevation_gain = elevation_points[i-1] - climb_start_elevation

                if elevation_gain >= min_climb_gain:
                    climb_distance = distance_points[i-1] - distance_points[climb_start_idx]
                    avg_gradient = (elevation_gain / (climb_distance * 1000)) * 100

                    climb = ClimbSegment(
                        start_km=distance_points[climb_start_idx],
                        end_km=distance_points[i-1],
                        start_elevation=climb_start_elevation,
                        end_elevation=elevation_points[i-1],
                        distance_km=climb_distance,
                        elevation_gain=elevation_gain,
                        avg_gradient=avg_gradient,
                        max_gradient=avg_gradient * 1.3,  # Estimate max gradient
                        category=self._categorize_climb(elevation_gain, avg_gradient),
                        power_requirement_w=self._calculate_climbing_power(avg_gradient, climb_distance),
                        duration_minutes=self._estimate_climb_time(climb_distance, avg_gradient)
                    )
                    climbs.append(climb)

                climb_start_idx = None
                climb_start_elevation = None

        return climbs

    def _categorize_climb(self, elevation_gain: float, avg_gradient: float) -> str:
        """Categorize climb difficulty"""
        # Simplified climb categorization
        difficulty_score = elevation_gain * avg_gradient / 100

        if difficulty_score < 8000:
            return "Cat 4"
        elif difficulty_score < 16000:
            return "Cat 3"
        elif difficulty_score < 32000:
            return "Cat 2"
        elif difficulty_score < 64000:
            return "Cat 1"
        else:
            return "HC"

    def _calculate_climbing_power(self, gradient_pct: float, length_km: float) -> float:
        """Calculate power requirement for climbing"""
        # Simplified climbing power calculation
        # Power = FTP * gradient_factor * length_factor

        # Gradient factor: steeper = more power needed
        if gradient_pct < 4:
            gradient_factor = 0.85
        elif gradient_pct < 7:
            gradient_factor = 0.95
        elif gradient_pct < 10:
            gradient_factor = 1.05
        else:
            gradient_factor = 1.15

        # Length factor: longer climbs = slightly less intensity sustainable
        if length_km < 2:
            length_factor = 1.1  # Short, punchy climbs
        elif length_km < 5:
            length_factor = 1.0
        elif length_km < 10:
            length_factor = 0.95
        else:
            length_factor = 0.90  # Long climbs

        return int(self.ftp * gradient_factor * length_factor)

    def _estimate_climb_time(self, length_km: float, gradient_pct: float) -> float:
        """Estimate time to complete climb"""
        # Climbing speed estimation based on gradient
        if gradient_pct < 4:
            climb_speed_kmh = 25
        elif gradient_pct < 7:
            climb_speed_kmh = 18
        elif gradient_pct < 10:
            climb_speed_kmh = 13
        else:
            climb_speed_kmh = 10

        return (length_km / climb_speed_kmh) * 60  # Convert to minutes

    def _analyze_terrain_distribution(self, distance_points: List[float],
                                    elevation_points: List[float]) -> Dict[str, float]:
        """Analyze terrain distribution"""
        flat_distance = 0
        rolling_distance = 0
        steep_distance = 0

        for i in range(1, len(elevation_points)):
            distance_segment = distance_points[i] - distance_points[i-1]
            elevation_diff = elevation_points[i] - elevation_points[i-1]

            if distance_segment <= 0:
                continue

            gradient = abs((elevation_diff / (distance_segment * 1000)) * 100)

            if gradient < 2:
                flat_distance += distance_segment
            elif gradient < 6:
                rolling_distance += distance_segment
            else:
                steep_distance += distance_segment

        return {
            'flat': flat_distance,
            'rolling': rolling_distance,
            'steep': steep_distance
        }

    def _calculate_power_demands(self, climbs: List[ClimbSegment],
                               terrain_analysis: Dict[str, float],
                               total_time_minutes: float) -> Dict[str, float]:
        """Calculate power demands for different race segments"""

        # Power zones for different terrain
        flat_power = int(self.ftp * 0.85)  # Tempo pace on flats
        rolling_power = int(self.ftp * 0.90)  # Sweet spot on rolling

        # Weighted average power calculation
        total_distance = sum(terrain_analysis.values())
        if total_distance == 0:
            return {'normalized_power': self.ftp, 'average_power': int(self.ftp * 0.85)}

        # Calculate time-weighted power demands
        flat_time = (terrain_analysis['flat'] / total_distance) * total_time_minutes
        rolling_time = (terrain_analysis['rolling'] / total_distance) * total_time_minutes
        climbing_time = sum(climb.duration_minutes for climb in climbs)

        total_power_time = 0
        total_normalized_power_time = 0

        # Flat sections
        if flat_time > 0:
            total_power_time += flat_power * flat_time
            total_normalized_power_time += (flat_power ** 4) * flat_time

        # Rolling sections
        if rolling_time > 0:
            total_power_time += rolling_power * rolling_time
            total_normalized_power_time += (rolling_power ** 4) * rolling_time

        # Climbing sections
        for climb in climbs:
            total_power_time += climb.power_requirement_w * climb.duration_minutes
            total_normalized_power_time += (climb.power_requirement_w ** 4) * climb.duration_minutes

        average_power = int(total_power_time / total_time_minutes)
        normalized_power = int((total_normalized_power_time / total_time_minutes) ** 0.25)

        return {
            'average_power': average_power,
            'normalized_power': normalized_power,
            'intensity_factor': round(normalized_power / self.ftp, 3),
            'flat_power': flat_power,
            'rolling_power': rolling_power,
            'peak_climbing_power': max([climb.power_requirement_w for climb in climbs]) if climbs else rolling_power
        }

    def _calculate_energy_requirements(self, power_demands: Dict[str, float],
                                     total_time_minutes: float) -> Dict[str, float]:
        """Calculate energy requirements (TSS, kJ)"""
        normalized_power = power_demands['normalized_power']
        intensity_factor = power_demands['intensity_factor']

        # TSS calculation
        tss = int((total_time_minutes * intensity_factor * intensity_factor * 100) / 60)

        # Kilojoules calculation
        avg_power = power_demands['average_power']
        kilojoules = int((avg_power * total_time_minutes * 60) / 1000)

        return {
            'tss': tss,
            'kilojoules': kilojoules,
            'calories_estimated': int(kilojoules * 4.18)  # Rough conversion
        }

    def _tim_cusick_race_analysis(self, climbs: List[ClimbSegment],
                                power_demands: Dict[str, float],
                                total_time_minutes: float) -> Dict[str, any]:
        """Tim Cusick specific race analysis"""

        # Analyze climb distribution for training focus
        short_climbs = [c for c in climbs if c.duration_minutes < 5]
        medium_climbs = [c for c in climbs if 5 <= c.duration_minutes < 15]
        long_climbs = [c for c in climbs if c.duration_minutes >= 15]

        # Determine primary training focuses
        training_focuses = []

        if len(long_climbs) > 0:
            training_focuses.append("Sustained climbing power (threshold/sweet spot)")

        if len(medium_climbs) > 2:
            training_focuses.append("Climbing repeatability (threshold intervals)")

        if len(short_climbs) > 3:
            training_focuses.append("Punchy climb power (VO2max)")

        # Power profile analysis
        peak_power_demand = max([c.power_requirement_w for c in climbs]) if climbs else power_demands['rolling_power']
        power_variability = "High" if len(climbs) > 3 else "Medium" if len(climbs) > 1 else "Low"

        # Tim Cusick capacity vs power assessment
        duration_hours = total_time_minutes / 60
        intensity_factor = power_demands['intensity_factor']

        if duration_hours > 3 and intensity_factor < 0.85:
            primary_limiter = "Endurance capacity"
            training_emphasis = "Volume and aerobic development"
        elif intensity_factor > 0.90:
            primary_limiter = "Power"
            training_emphasis = "Threshold and VO2max development"
        else:
            primary_limiter = "Balanced capacity and power"
            training_emphasis = "Sweet spot and threshold progression"

        return {
            'climb_count': len(climbs),
            'short_climbs': len(short_climbs),
            'medium_climbs': len(medium_climbs),
            'long_climbs': len(long_climbs),
            'training_focuses': training_focuses,
            'power_variability': power_variability,
            'peak_power_demand': peak_power_demand,
            'primary_limiter': primary_limiter,
            'training_emphasis': training_emphasis,
            'recommended_workout_types': self._get_recommended_workouts(climbs, power_demands)
        }

    def _get_recommended_workouts(self, climbs: List[ClimbSegment],
                                power_demands: Dict[str, float]) -> List[str]:
        """Get Tim Cusick recommended workout types"""
        workouts = []

        # Base on climb characteristics
        short_climbs = [c for c in climbs if c.duration_minutes < 5]
        medium_climbs = [c for c in climbs if 5 <= c.duration_minutes < 15]
        long_climbs = [c for c in climbs if c.duration_minutes >= 15]

        if long_climbs:
            workouts.extend(["Sweet spot intervals", "Threshold climbing repeats", "Long steady climbs"])

        if medium_climbs:
            workouts.extend(["Threshold intervals", "Over-under intervals", "Climbing repeats"])

        if short_climbs:
            workouts.extend(["VO2max intervals", "Short climb repeats", "Neuromuscular power"])

        # Always include base fitness
        workouts.extend(["Aerobic endurance", "Tempo progression"])

        return list(set(workouts))  # Remove duplicates

    def generate_race_analysis_report(self, race_profile: RaceProfile, race_name: str = "Race") -> str:
        """Generate comprehensive race analysis report"""

        report = f"""
🏁 TIM CUSICK RACE ANALYSIS: {race_name.upper()}
{'=' * 70}

RACE OVERVIEW:
• Distance: {race_profile.total_distance_km:.1f} km
• Elevation Gain: {race_profile.total_elevation_gain:.0f} m
• Expected Time: {race_profile.total_time_minutes:.0f} minutes ({race_profile.total_time_minutes/60:.1f} hours)
• Average Speed: {race_profile.avg_speed_kmh:.1f} km/h

TERRAIN ANALYSIS:
• Flat Sections: {race_profile.flat_sections_km:.1f} km ({race_profile.flat_sections_km/race_profile.total_distance_km*100:.0f}%)
• Rolling Sections: {race_profile.rolling_sections_km:.1f} km ({race_profile.rolling_sections_km/race_profile.total_distance_km*100:.0f}%)
• Steep Sections: {race_profile.steep_sections_km:.1f} km ({race_profile.steep_sections_km/race_profile.total_distance_km*100:.0f}%)

POWER DEMANDS:
• Average Power: {race_profile.power_demands['average_power']} W ({race_profile.power_demands['average_power']/self.ftp*100:.0f}% FTP)
• Normalized Power: {race_profile.power_demands['normalized_power']} W ({race_profile.power_demands['intensity_factor']*100:.0f}% FTP)
• Intensity Factor: {race_profile.power_demands['intensity_factor']:.3f}
• Peak Climbing Power: {race_profile.power_demands['peak_climbing_power']} W

ENERGY REQUIREMENTS:
• Training Stress Score (TSS): {race_profile.energy_requirements['tss']}
• Energy Expenditure: {race_profile.energy_requirements['kilojoules']} kJ
• Estimated Calories: {race_profile.energy_requirements['calories_estimated']}

CLIMBING ANALYSIS:
• Total Climbs: {race_profile.tim_cusick_analysis['climb_count']}
  - Short Climbs (<5 min): {race_profile.tim_cusick_analysis['short_climbs']}
  - Medium Climbs (5-15 min): {race_profile.tim_cusick_analysis['medium_climbs']}
  - Long Climbs (>15 min): {race_profile.tim_cusick_analysis['long_climbs']}

"""

        if race_profile.climbs:
            report += "MAJOR CLIMBS:\n"
            for i, climb in enumerate(race_profile.climbs, 1):
                report += f"  {i}. km {climb.start_km:.1f}-{climb.end_km:.1f}: {climb.elevation_gain:.0f}m gain, "
                report += f"{climb.avg_gradient:.1f}% grade, {climb.category}, {climb.power_requirement_w}W ({climb.duration_minutes:.1f} min)\n"

        report += f"""
TIM CUSICK TRAINING ANALYSIS:
• Power Variability: {race_profile.tim_cusick_analysis['power_variability']}
• Primary Limiter: {race_profile.tim_cusick_analysis['primary_limiter']}
• Training Emphasis: {race_profile.tim_cusick_analysis['training_emphasis']}

TRAINING FOCUSES:
"""
        for focus in race_profile.tim_cusick_analysis['training_focuses']:
            report += f"  • {focus}\n"

        report += "\nRECOMMENDED WORKOUT TYPES:\n"
        for workout in race_profile.tim_cusick_analysis['recommended_workout_types'][:8]:  # Top 8
            report += f"  • {workout}\n"

        return report

    def save_analysis(self, race_profile: RaceProfile, filename: str = None) -> str:
        """Save race analysis to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"tim_cusick_race_analysis_{timestamp}.json"

        # Convert dataclasses to dict for JSON serialization
        analysis_data = {
            'race_profile': {
                'total_distance_km': race_profile.total_distance_km,
                'total_elevation_gain': race_profile.total_elevation_gain,
                'total_time_minutes': race_profile.total_time_minutes,
                'avg_speed_kmh': race_profile.avg_speed_kmh,
                'climbs': [climb.__dict__ for climb in race_profile.climbs],
                'flat_sections_km': race_profile.flat_sections_km,
                'rolling_sections_km': race_profile.rolling_sections_km,
                'steep_sections_km': race_profile.steep_sections_km,
                'power_demands': race_profile.power_demands,
                'energy_requirements': race_profile.energy_requirements,
                'tim_cusick_analysis': race_profile.tim_cusick_analysis
            },
            'athlete_data': {
                'ftp': self.ftp,
                'weight_kg': self.weight_kg,
                'power_to_weight': self.power_to_weight
            },
            'analysis_timestamp': datetime.now().isoformat()
        }

        with open(filename, 'w') as f:
            json.dump(analysis_data, f, indent=2, default=str)

        print(f"💾 Race analysis saved to: {filename}")
        return filename


def main():
    """Demo the elevation analyzer with race examples"""
    import argparse

    parser = argparse.ArgumentParser(description='Analyze race elevation profile for Tim Cusick training')
    parser.add_argument('--distance', type=float, required=True, help='Race distance in km')
    parser.add_argument('--elevation-gain', type=float, required=True, help='Total elevation gain in meters')
    parser.add_argument('--race-name', default='Race', help='Name of the race')
    parser.add_argument('--ftp', type=int, default=275, help='Athlete FTP')
    parser.add_argument('--weight', type=float, default=70, help='Athlete weight in kg')
    parser.add_argument('--expected-time', type=float, help='Expected race time in minutes')

    # Climb specification
    parser.add_argument('--major-climbs', nargs='+', help='Major climbs: length_km,elevation_gain,gradient_pct')

    args = parser.parse_args()

    # Create analyzer
    analyzer = TimCusickElevationAnalyzer(athlete_ftp=args.ftp, athlete_weight_kg=args.weight)

    # Parse major climbs if provided
    major_climbs = []
    if args.major_climbs:
        for climb_str in args.major_climbs:
            try:
                length, gain, gradient = map(float, climb_str.split(','))
                major_climbs.append({
                    'length_km': length,
                    'elevation_gain': gain,
                    'gradient_pct': gradient
                })
            except ValueError:
                print(f"Invalid climb format: {climb_str}. Use: length_km,elevation_gain,gradient_pct")
                continue

    # Analyze race
    race_profile = analyzer.analyze_from_race_description(
        total_distance_km=args.distance,
        total_elevation_gain=args.elevation_gain,
        major_climbs=major_climbs,
        expected_time_minutes=args.expected_time
    )

    # Generate and display report
    report = analyzer.generate_race_analysis_report(race_profile, args.race_name)
    print(report)

    # Save analysis
    analyzer.save_analysis(race_profile)


if __name__ == "__main__":
    main()