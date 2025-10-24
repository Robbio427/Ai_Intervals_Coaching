#!/usr/bin/env python3
"""
Power Curve Integration Module
Provides 84-day power curve data integration for intelligent workout prescription and periodization planning.

This module serves as the central hub for power curve data that all other modules can reference
for more intelligent workout prescription, periodization planning, and performance assessment.

Usage:
    from power_curve_integration import PowerCurveIntegrator
    
    # Initialize integrator
    integrator = PowerCurveIntegrator()
    
    # Get power curve data
    power_data = integrator.get_power_curve_data()
    
    # Get training zones based on current fitness
    zones = integrator.get_training_zones()
    
    # Get workout prescriptions based on power curve
    workout = integrator.prescribe_workout('threshold', duration=60)
    
    # Get race-specific power targets
    targets = integrator.get_race_power_targets('gravel', race_duration=180)
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union
import argparse

# Import existing power curve analyzer
try:
    from power_curve_analyzer import PowerCurveAnalyzer
    POWER_ANALYZER_AVAILABLE = True
except ImportError:
    POWER_ANALYZER_AVAILABLE = False


class PowerCurveIntegrator:
    """Central power curve integration for intelligent workout prescription."""
    
    def __init__(self, cache_duration_hours: int = 12):
        """
        Initialize power curve integrator.
        
        Args:
            cache_duration_hours: Hours to cache power curve data before refresh
        """
        self.cache_duration_hours = cache_duration_hours
        self.cache_file = Path("output/power_curve_cache.json")
        self.power_data = None
        self.last_updated = None
        
        # Default power curve if analyzer not available
        self.default_ftp = 275
        self.default_weight = 77.56
        
        # Load cached data or fetch fresh
        self._load_power_curve_data()
    
    def _load_power_curve_data(self):
        """Load power curve data from cache or fetch fresh data."""
        
        # Try to load from cache first
        if self._load_from_cache():
            return
        
        # Fetch fresh data
        if POWER_ANALYZER_AVAILABLE:
            try:
                analyzer = PowerCurveAnalyzer()
                raw_curve = analyzer.get_power_curve_data(days_back=84)
                
                if raw_curve:
                    self.power_data = analyzer.analyze_power_curve(raw_curve)
                    self._save_to_cache()
                    print("✅ Fresh 84-day power curve data loaded")
                    return
                else:
                    print("⚠️  No power curve data available, using defaults")
            except Exception as e:
                print(f"⚠️  Error loading power curve: {e}")
        
        # Fallback to default power curve
        self._create_default_power_curve()
    
    def _load_from_cache(self) -> bool:
        """Load power curve data from cache if still valid."""
        
        if not self.cache_file.exists():
            return False
        
        try:
            with open(self.cache_file, 'r') as f:
                cached_data = json.load(f)
            
            cache_time = datetime.fromisoformat(cached_data['timestamp'])
            if datetime.now() - cache_time < timedelta(hours=self.cache_duration_hours):
                self.power_data = cached_data['data']
                self.last_updated = cache_time
                print(f"✅ Using cached power curve data from {cache_time.strftime('%Y-%m-%d %H:%M')}")
                return True
        except Exception as e:
            print(f"⚠️  Error loading cache: {e}")
        
        return False
    
    def _save_to_cache(self):
        """Save current power curve data to cache."""
        
        os.makedirs("output", exist_ok=True)
        
        cache_data = {
            'timestamp': datetime.now().isoformat(),
            'data': self.power_data
        }
        
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2, default=str)
        except Exception as e:
            print(f"⚠️  Error saving cache: {e}")
    
    def _create_default_power_curve(self):
        """Create default power curve based on FTP and typical power curve shape."""
        
        ftp = self.default_ftp
        weight = self.default_weight
        
        # Typical power curve ratios relative to FTP
        default_ratios = {
            '5_sec': 1.8,      # 180% of FTP for 5 seconds
            '15_sec': 1.6,     # 160% of FTP for 15 seconds  
            '30_sec': 1.4,     # 140% of FTP for 30 seconds
            '1_min': 1.25,     # 125% of FTP for 1 minute
            '5_min': 1.1,      # 110% of FTP for 5 minutes
            '10_min': 1.05,    # 105% of FTP for 10 minutes
            '20_min': 1.0,     # 100% of FTP for 20 minutes (by definition)
            '30_min': 0.95,    # 95% of FTP for 30 minutes
            '1_hour': 0.9,     # 90% of FTP for 1 hour
            '2_hour': 0.8,     # 80% of FTP for 2 hours
            '3_hour': 0.75,    # 75% of FTP for 3 hours
            '4_hour': 0.7,     # 70% of FTP for 4 hours
        }
        
        key_powers = {duration: ftp * ratio for duration, ratio in default_ratios.items()}
        
        self.power_data = {
            'key_powers': key_powers,
            'power_profile': {
                'actual_ftp': ftp,
                'actual_ftp_w_kg': ftp / weight,
                'strengths': ['Balanced profile'],
                'weaknesses': []
            },
            'training_zones': {
                'Zone 1 (Recovery)': (0, 0.55 * ftp),
                'Zone 2 (Endurance)': (0.55 * ftp, 0.75 * ftp),
                'Zone 3 (Tempo)': (0.75 * ftp, 0.90 * ftp),
                'Zone 4 (Threshold)': (0.90 * ftp, 1.05 * ftp),
                'Zone 5 (VO2 Max)': (1.05 * ftp, 1.20 * ftp),
                'Zone 6 (Anaerobic)': (1.20 * ftp, 1.50 * ftp),
                'Zone 7 (Neuromuscular)': (1.50 * ftp, float('inf'))
            },
            'race_insights': [
                f"Good climber ({ftp/weight:.1f} W/kg) - pace climbs sustainably",
                f"Solid endurance (0.90 ratio) - suitable for long gravel races",
                "Balanced power profile - focus on race-specific preparation"
            ]
        }
        
        self.last_updated = datetime.now()
        print("⚠️  Using default power curve - run power_curve_analyzer.py for real data")
    
    def get_power_curve_data(self) -> Dict:
        """Get complete power curve data."""
        return self.power_data
    
    def get_ftp(self) -> float:
        """Get current FTP."""
        return self.power_data['power_profile']['actual_ftp']
    
    def get_power_for_duration(self, duration_name: str) -> Optional[float]:
        """
        Get power for specific duration.
        
        Args:
            duration_name: Duration name like '5_sec', '1_min', '20_min', etc.
            
        Returns:
            Power in watts, or None if not available
        """
        return self.power_data['key_powers'].get(duration_name)
    
    def get_training_zones(self) -> Dict[str, Tuple[float, float]]:
        """Get training zones based on current FTP."""
        return self.power_data['training_zones']
    
    def get_zone_for_power(self, power: float) -> str:
        """Determine training zone for given power."""
        zones = self.get_training_zones()
        
        for zone_name, (min_power, max_power) in zones.items():
            if min_power <= power <= max_power:
                return zone_name
        
        return "Zone 7 (Neuromuscular)"  # Above all zones
    
    def prescribe_workout_power(self, workout_type: str, duration_minutes: int, 
                              race_date: Optional[str] = None) -> Dict:
        """
        Prescribe workout power targets based on current fitness and training goals.
        
        Args:
            workout_type: Type of workout ('endurance', 'tempo', 'threshold', 'vo2max', 'neuromuscular', 'recovery')
            duration_minutes: Workout duration in minutes
            race_date: Optional race date for race-specific adjustments
            
        Returns:
            Dictionary with power targets, zones, and coaching notes
        """
        ftp = self.get_ftp()
        zones = self.get_training_zones()
        
        # Base workout prescriptions
        workout_prescriptions = {
            'recovery': {
                'zone': 'Zone 1 (Recovery)',
                'target_power_pct': 0.50,
                'description': 'Active recovery ride',
                'coaching_notes': 'Keep it easy, focus on leg turnover and recovery'
            },
            'endurance': {
                'zone': 'Zone 2 (Endurance)',
                'target_power_pct': 0.65,
                'description': 'Aerobic base building',
                'coaching_notes': 'Conversational pace, build aerobic capacity'
            },
            'tempo': {
                'zone': 'Zone 3 (Tempo)',
                'target_power_pct': 0.82,
                'description': 'Tempo/sweet spot training',
                'coaching_notes': 'Comfortably hard, sustainable for extended periods'
            },
            'threshold': {
                'zone': 'Zone 4 (Threshold)',
                'target_power_pct': 0.95,
                'description': 'FTP/threshold intervals',
                'coaching_notes': 'At or just below FTP, focus on maintaining power'
            },
            'vo2max': {
                'zone': 'Zone 5 (VO2 Max)',
                'target_power_pct': 1.12,
                'description': 'VO2 max intervals',
                'coaching_notes': 'High intensity, improve oxygen uptake capacity'
            },
            'neuromuscular': {
                'zone': 'Zone 7 (Neuromuscular)',
                'target_power_pct': 1.8,
                'description': 'Sprint/neuromuscular power',
                'coaching_notes': 'Maximum effort, develop peak power and sprint'
            }
        }
        
        if workout_type not in workout_prescriptions:
            workout_type = 'endurance'  # Default fallback
        
        prescription = workout_prescriptions[workout_type].copy()
        target_power = ftp * prescription['target_power_pct']
        
        # Adjust based on duration
        if duration_minutes > 120:  # Long workouts
            if workout_type in ['threshold', 'vo2max']:
                target_power *= 0.95  # Slightly reduce for longer durations
                prescription['coaching_notes'] += ' (adjusted down for long duration)'
        elif duration_minutes < 30:  # Short workouts
            if workout_type == 'endurance':
                target_power *= 1.05  # Slightly higher for short endurance
                prescription['coaching_notes'] += ' (adjusted up for short duration)'
        
        # Race-specific adjustments
        race_adjustment = self._get_race_adjustment(race_date, workout_type)
        if race_adjustment:
            target_power *= race_adjustment['multiplier']
            prescription['coaching_notes'] += f" {race_adjustment['note']}"
        
        return {
            'workout_type': workout_type,
            'duration_minutes': duration_minutes,
            'target_power': round(target_power),
            'target_power_range': (round(target_power * 0.95), round(target_power * 1.05)),
            'zone': prescription['zone'],
            'description': prescription['description'],
            'coaching_notes': prescription['coaching_notes'],
            'ftp_percentage': round((target_power / ftp) * 100),
            'power_curve_based': True
        }
    
    def _get_race_adjustment(self, race_date: Optional[str], workout_type: str) -> Optional[Dict]:
        """Get race-specific workout adjustments."""
        if not race_date:
            return None
        
        try:
            from periodization_date_utils import calculate_days_to_race, get_race_phase
            
            days_to_race = calculate_days_to_race(race_date)
            phase = get_race_phase(days_to_race, "A")  # Assume A-race for now
            
            # Phase-based adjustments
            if phase == "TAPER" and workout_type in ['threshold', 'vo2max']:
                return {
                    'multiplier': 0.90,
                    'note': '(reduced for taper phase)'
                }
            elif phase == "PEAK" and workout_type == 'neuromuscular':
                return {
                    'multiplier': 1.05,
                    'note': '(increased for peak phase)'
                }
            elif phase == "BUILD_2" and workout_type == 'threshold':
                return {
                    'multiplier': 1.02,
                    'note': '(increased for build phase)'
                }
        except ImportError:
            pass
        
        return None
    
    def get_race_power_targets(self, race_type: str = 'gravel', 
                             race_duration_minutes: int = 180) -> Dict:
        """
        Get race-specific power targets based on current fitness.
        
        Args:
            race_type: Type of race ('gravel', 'road', 'crit', 'tt')
            race_duration_minutes: Expected race duration in minutes
            
        Returns:
            Dictionary with race power targets and strategy
        """
        ftp = self.get_ftp()
        weight = self.default_weight  # Could get from power data
        
        # Base race power targets as percentages of FTP
        race_targets = {
            'gravel': {
                'conservative_start': 0.75,
                'race_pace': 0.82,
                'climbing_power': 0.95,
                'attack_power': 1.10,
                'final_sprint': 1.8
            },
            'road': {
                'peloton_pace': 0.70,
                'breakaway_pace': 0.88,
                'climbing_power': 1.00,
                'attack_power': 1.15,
                'final_sprint': 2.0
            },
            'crit': {
                'base_pace': 0.75,
                'corner_exit': 1.20,
                'attack_power': 1.25,
                'final_sprint': 2.2
            },
            'tt': {
                'time_trial_pace': 0.95,
                'climbing_sections': 1.02,
                'final_push': 1.05
            }
        }
        
        if race_type not in race_targets:
            race_type = 'gravel'  # Default
        
        targets = race_targets[race_type]
        
        # Adjust targets based on race duration
        duration_adjustment = 1.0
        if race_duration_minutes > 240:  # 4+ hour races
            duration_adjustment = 0.95
        elif race_duration_minutes < 60:  # Short races
            duration_adjustment = 1.05
        
        power_targets = {}
        for target_name, ftp_percentage in targets.items():
            adjusted_power = ftp * ftp_percentage * duration_adjustment
            power_targets[target_name] = {
                'power': round(adjusted_power),
                'watts_per_kg': round(adjusted_power / weight, 1),
                'ftp_percentage': round(ftp_percentage * duration_adjustment * 100)
            }
        
        # Get current fitness insights
        strengths = self.power_data['power_profile'].get('strengths', [])
        race_strategy = self._generate_race_strategy(race_type, strengths, power_targets)
        
        return {
            'race_type': race_type,
            'race_duration_minutes': race_duration_minutes,
            'power_targets': power_targets,
            'strategy': race_strategy,
            'current_ftp': ftp,
            'based_on_84_day_curve': True
        }
    
    def _generate_race_strategy(self, race_type: str, strengths: List[str], 
                              power_targets: Dict) -> List[str]:
        """Generate race strategy based on current fitness profile."""
        
        strategy = []
        
        if race_type == 'gravel':
            if 'Endurance Power' in strengths:
                strategy.append("Use your endurance strength - maintain steady power on long sections")
            if 'Sprint Power' in strengths:
                strategy.append("Save energy for final sprint - you have the power to finish strong")
            if 'Sustained Climbing' in strengths:
                strategy.append("Attack on long climbs where you can use sustained power")
            
            # General gravel strategy
            strategy.extend([
                f"Start conservatively at {power_targets['conservative_start']['power']}W",
                f"Maintain race pace at {power_targets['race_pace']['power']}W",
                f"Climb at {power_targets['climbing_power']['power']}W when gradients increase"
            ])
        
        elif race_type == 'road':
            if 'Sprint Power' in strengths:
                strategy.append("Position well for final sprint - your power numbers support it")
            strategy.extend([
                f"Stay in peloton at {power_targets['peloton_pace']['power']}W",
                f"Bridge gaps at {power_targets['breakaway_pace']['power']}W if needed"
            ])
        
        return strategy
    
    def get_workout_assessment(self, completed_workout: Dict) -> Dict:
        """
        Assess completed workout against power curve capabilities.
        
        Args:
            completed_workout: Dictionary with workout data (power, duration, etc.)
            
        Returns:
            Assessment with insights and recommendations
        """
        if not completed_workout:
            return {}
        
        avg_power = completed_workout.get('average_power', 0)
        duration_seconds = completed_workout.get('duration_seconds', 0)
        duration_minutes = duration_seconds / 60
        
        # Find appropriate power curve reference
        curve_power = None
        curve_duration = None
        
        # Match to closest power curve duration
        duration_map = {
            5: '5_sec', 15: '15_sec', 30: '30_sec', 60: '1_min', 
            300: '5_min', 600: '10_min', 1200: '20_min', 1800: '30_min',
            3600: '1_hour', 7200: '2_hour', 10800: '3_hour'
        }
        
        closest_duration = min(duration_map.keys(), key=lambda x: abs(x - duration_seconds))
        curve_power = self.get_power_for_duration(duration_map[closest_duration])
        curve_duration = duration_map[closest_duration]
        
        assessment = {
            'average_power': avg_power,
            'duration_minutes': round(duration_minutes, 1),
            'curve_reference': curve_duration,
            'curve_power': curve_power,
            'power_comparison': None,
            'zone': self.get_zone_for_power(avg_power),
            'ftp_percentage': round((avg_power / self.get_ftp()) * 100),
            'assessment': 'No assessment available'
        }
        
        if curve_power:
            power_ratio = avg_power / curve_power
            assessment['power_comparison'] = round(power_ratio * 100, 1)  # As percentage
            
            if power_ratio >= 1.05:
                assessment['assessment'] = "Excellent performance - exceeded power curve expectations"
            elif power_ratio >= 0.95:
                assessment['assessment'] = "Good performance - met power curve expectations"
            elif power_ratio >= 0.85:
                assessment['assessment'] = "Solid performance - slightly below curve expectations"
            else:
                assessment['assessment'] = "Below expectations - consider recovery or pacing strategy"
        
        return assessment
    
    def refresh_power_curve(self, force: bool = False):
        """
        Refresh power curve data.
        
        Args:
            force: Force refresh even if cache is still valid
        """
        if force or not self._load_from_cache():
            print("🔄 Refreshing 84-day power curve data...")
            self.power_data = None
            self._load_power_curve_data()
    
    def get_training_recommendations(self, race_date: Optional[str] = None) -> List[str]:
        """Get training recommendations based on current power profile."""
        
        recommendations = []
        strengths = self.power_data['power_profile'].get('strengths', [])
        weaknesses = self.power_data['power_profile'].get('weaknesses', [])
        
        # Weakness-based recommendations
        if 'Long Climb Endurance' in weaknesses:
            recommendations.append("Focus on long steady climbs (20+ minutes) to improve endurance")
        
        if not strengths or 'Balanced profile' in strengths:
            recommendations.append("Well-rounded fitness - maintain current training balance")
        
        # Strength-based recommendations
        if 'Sprint Power' in strengths:
            recommendations.append("Maintain sprint power with regular neuromuscular sessions")
        
        if 'Endurance Power' in strengths:
            recommendations.append("Leverage endurance strength with long steady efforts")
        
        # Race-specific recommendations
        if race_date:
            try:
                from periodization_date_utils import calculate_days_to_race, get_race_phase
                days_to_race = calculate_days_to_race(race_date)
                phase = get_race_phase(days_to_race, "A")
                
                if phase == "BUILD_2":
                    recommendations.append("Focus on race-specific power development")
                elif phase == "PEAK":
                    recommendations.append("Maintain fitness while adding race sharpness")
                elif phase == "TAPER":
                    recommendations.append("Reduce volume while maintaining intensity")
            except ImportError:
                pass
        
        return recommendations


def test_power_curve_integration():
    """Test the power curve integration functionality."""
    
    print("🧪 TESTING POWER CURVE INTEGRATION")
    print("=" * 40)
    
    # Initialize integrator
    integrator = PowerCurveIntegrator()
    
    # Test basic functionality
    print(f"\n✅ FTP: {integrator.get_ftp()}W")
    print(f"✅ 20-min power: {integrator.get_power_for_duration('20_min')}W")
    print(f"✅ 1-hour power: {integrator.get_power_for_duration('1_hour')}W")
    
    # Test workout prescription
    print(f"\n🏋️ WORKOUT PRESCRIPTION TEST:")
    threshold_workout = integrator.prescribe_workout_power('threshold', 60)
    print(f"✅ Threshold workout: {threshold_workout['target_power']}W ({threshold_workout['ftp_percentage']}% FTP)")
    
    # Test race targets
    print(f"\n🏁 RACE TARGETS TEST:")
    race_targets = integrator.get_race_power_targets('gravel', 180)
    print(f"✅ Race pace: {race_targets['power_targets']['race_pace']['power']}W")
    print(f"✅ Climbing power: {race_targets['power_targets']['climbing_power']['power']}W")
    
    # Test training recommendations
    print(f"\n🎯 TRAINING RECOMMENDATIONS:")
    recommendations = integrator.get_training_recommendations()
    for rec in recommendations:
        print(f"✅ {rec}")
    
    print(f"\n🎉 Power curve integration test complete!")


def main():
    """Command-line interface for power curve integration."""
    parser = argparse.ArgumentParser(description='Power Curve Integration for Workout Prescription')
    parser.add_argument('--test', action='store_true',
                       help='Run integration tests')
    parser.add_argument('--refresh', action='store_true',
                       help='Force refresh of power curve data')
    parser.add_argument('--workout-type', 
                       choices=['recovery', 'endurance', 'tempo', 'threshold', 'vo2max', 'neuromuscular'],
                       help='Get workout prescription for specific type')
    parser.add_argument('--duration', type=int, default=60,
                       help='Workout duration in minutes')
    parser.add_argument('--race-type', choices=['gravel', 'road', 'crit', 'tt'],
                       help='Get race power targets')
    parser.add_argument('--race-duration', type=int, default=180,
                       help='Race duration in minutes')
    parser.add_argument('--race-date', help='Race date for context (YYYY-MM-DD)')
    
    args = parser.parse_args()
    
    if args.test:
        test_power_curve_integration()
        return
    
    # Initialize integrator
    integrator = PowerCurveIntegrator()
    
    if args.refresh:
        integrator.refresh_power_curve(force=True)
        print("✅ Power curve data refreshed")
    
    if args.workout_type:
        workout = integrator.prescribe_workout_power(
            args.workout_type, args.duration, args.race_date
        )
        print(f"\n🏋️ WORKOUT PRESCRIPTION:")
        print(f"Type: {workout['workout_type'].title()}")
        print(f"Duration: {workout['duration_minutes']} minutes")
        print(f"Target Power: {workout['target_power']}W ({workout['ftp_percentage']}% FTP)")
        print(f"Power Range: {workout['target_power_range'][0]}-{workout['target_power_range'][1]}W")
        print(f"Training Zone: {workout['zone']}")
        print(f"Description: {workout['description']}")
        print(f"Coaching Notes: {workout['coaching_notes']}")
    
    if args.race_type:
        targets = integrator.get_race_power_targets(args.race_type, args.race_duration)
        print(f"\n🏁 RACE POWER TARGETS ({args.race_type.upper()}):")
        print(f"Race Duration: {args.race_duration} minutes")
        print(f"Current FTP: {targets['current_ftp']}W")
        print()
        for target_name, target_data in targets['power_targets'].items():
            name = target_name.replace('_', ' ').title()
            print(f"{name}: {target_data['power']}W ({target_data['watts_per_kg']} W/kg)")
        
        print(f"\n🎯 RACE STRATEGY:")
        for strategy_point in targets['strategy']:
            print(f"• {strategy_point}")
    
    if not any([args.workout_type, args.race_type, args.refresh, args.test]):
        # Show current power curve summary
        print(f"\n📊 CURRENT POWER CURVE SUMMARY:")
        print(f"FTP: {integrator.get_ftp()}W")
        print(f"5-sec: {integrator.get_power_for_duration('5_sec')}W")
        print(f"1-min: {integrator.get_power_for_duration('1_min')}W")
        print(f"20-min: {integrator.get_power_for_duration('20_min')}W")
        print(f"1-hour: {integrator.get_power_for_duration('1_hour')}W")
        
        print(f"\n🎯 TRAINING RECOMMENDATIONS:")
        for rec in integrator.get_training_recommendations(args.race_date):
            print(f"• {rec}")


if __name__ == "__main__":
    main()