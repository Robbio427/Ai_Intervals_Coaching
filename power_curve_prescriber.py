#!/usr/bin/env python3
"""
Power Curve Workout Prescriber
Unified interface for all modules to access 84-day power curve data for intelligent workout prescription.

This module provides a simple interface that all other modules can import and use
to get power curve-based workout prescriptions, training zones, and assessments.

Usage:
    from power_curve_prescriber import PowerCurvePrescriber
    
    # Initialize prescriber
    prescriber = PowerCurvePrescriber()
    
    # Get smart workout prescription
    workout = prescriber.get_workout_prescription('threshold', 60, race_date='2025-10-05')
    
    # Get training zones
    zones = prescriber.get_zones()
    
    # Assess completed workout
    assessment = prescriber.assess_workout(avg_power=250, duration_min=60)
"""

import sys
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# Try to import power curve integration
try:
    from power_curve_integration import PowerCurveIntegrator
    POWER_INTEGRATION_AVAILABLE = True
except ImportError:
    POWER_INTEGRATION_AVAILABLE = False


class PowerCurvePrescriber:
    """Simplified interface for power curve-based workout prescription."""
    
    _instance = None
    _integrator = None
    
    def __new__(cls):
        """Singleton pattern to avoid multiple API calls."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize the power curve integrator."""
        if POWER_INTEGRATION_AVAILABLE:
            try:
                self._integrator = PowerCurveIntegrator()
                self.available = True
            except Exception as e:
                print(f"⚠️  Power curve integration not available: {e}")
                self.available = False
        else:
            self.available = False
    
    def is_available(self) -> bool:
        """Check if power curve integration is available."""
        return self.available and self._integrator is not None
    
    def get_ftp(self) -> float:
        """Get current FTP from 84-day power curve."""
        if not self.is_available():
            return 275  # Default FTP
        return self._integrator.get_ftp()
    
    def get_zones(self) -> Dict[str, Tuple[float, float]]:
        """Get training zones based on current power curve."""
        if not self.is_available():
            # Default zones based on 275W FTP
            ftp = 275
            return {
                'Zone 1 (Recovery)': (0, 0.55 * ftp),
                'Zone 2 (Endurance)': (0.55 * ftp, 0.75 * ftp),
                'Zone 3 (Tempo)': (0.75 * ftp, 0.90 * ftp),
                'Zone 4 (Threshold)': (0.90 * ftp, 1.05 * ftp),
                'Zone 5 (VO2 Max)': (1.05 * ftp, 1.20 * ftp),
                'Zone 6 (Anaerobic)': (1.20 * ftp, 1.50 * ftp),
                'Zone 7 (Neuromuscular)': (1.50 * ftp, float('inf'))
            }
        return self._integrator.get_training_zones()
    
    def get_zone_for_power(self, power: float) -> str:
        """Get training zone for a given power value."""
        if not self.is_available():
            ftp = 275
            if power < 0.55 * ftp:
                return "Zone 1 (Recovery)"
            elif power < 0.75 * ftp:
                return "Zone 2 (Endurance)"
            elif power < 0.90 * ftp:
                return "Zone 3 (Tempo)"
            elif power < 1.05 * ftp:
                return "Zone 4 (Threshold)"
            elif power < 1.20 * ftp:
                return "Zone 5 (VO2 Max)"
            elif power < 1.50 * ftp:
                return "Zone 6 (Anaerobic)"
            else:
                return "Zone 7 (Neuromuscular)"
        
        return self._integrator.get_zone_for_power(power)
    
    def get_workout_prescription(self, workout_type: str, duration_min: int, 
                               race_date: Optional[str] = None) -> Dict:
        """
        Get smart workout prescription based on current power curve.
        
        Args:
            workout_type: 'recovery', 'endurance', 'tempo', 'threshold', 'vo2max', 'neuromuscular'
            duration_min: Duration in minutes
            race_date: Optional race date for race-aware adjustments
            
        Returns:
            Dict with power targets, zones, and coaching notes
        """
        if not self.is_available():
            # Basic prescription without power curve
            ftp = 275
            basic_prescriptions = {
                'recovery': {'pct': 0.50, 'zone': 'Zone 1 (Recovery)', 'notes': 'Easy recovery pace'},
                'endurance': {'pct': 0.65, 'zone': 'Zone 2 (Endurance)', 'notes': 'Aerobic base building'},
                'tempo': {'pct': 0.82, 'zone': 'Zone 3 (Tempo)', 'notes': 'Comfortably hard effort'},
                'threshold': {'pct': 0.95, 'zone': 'Zone 4 (Threshold)', 'notes': 'At or near FTP'},
                'vo2max': {'pct': 1.12, 'zone': 'Zone 5 (VO2 Max)', 'notes': 'High-intensity intervals'},
                'neuromuscular': {'pct': 1.8, 'zone': 'Zone 7 (Neuromuscular)', 'notes': 'Maximum sprint efforts'}
            }
            
            prescription = basic_prescriptions.get(workout_type, basic_prescriptions['endurance'])
            target_power = round(ftp * prescription['pct'])
            
            return {
                'workout_type': workout_type,
                'duration_minutes': duration_min,
                'target_power': target_power,
                'target_power_range': (round(target_power * 0.95), round(target_power * 1.05)),
                'zone': prescription['zone'],
                'coaching_notes': prescription['notes'],
                'ftp_percentage': round(prescription['pct'] * 100),
                'power_curve_based': False
            }
        
        return self._integrator.prescribe_workout_power(workout_type, duration_min, race_date)
    
    def get_race_targets(self, race_type: str = 'gravel', duration_min: int = 180) -> Dict:
        """Get race power targets based on current fitness."""
        if not self.is_available():
            # Basic race targets
            ftp = 275
            weight = 77.56
            
            basic_targets = {
                'conservative_start': {'power': round(ftp * 0.75), 'watts_per_kg': round(ftp * 0.75 / weight, 1)},
                'race_pace': {'power': round(ftp * 0.82), 'watts_per_kg': round(ftp * 0.82 / weight, 1)},
                'climbing_power': {'power': round(ftp * 0.95), 'watts_per_kg': round(ftp * 0.95 / weight, 1)},
                'attack_power': {'power': round(ftp * 1.10), 'watts_per_kg': round(ftp * 1.10 / weight, 1)}
            }
            
            return {
                'race_type': race_type,
                'race_duration_minutes': duration_min,
                'power_targets': basic_targets,
                'strategy': [f"Start conservatively at {basic_targets['conservative_start']['power']}W",
                           f"Maintain race pace at {basic_targets['race_pace']['power']}W"],
                'current_ftp': ftp,
                'based_on_84_day_curve': False
            }
        
        return self._integrator.get_race_power_targets(race_type, duration_min)
    
    def assess_workout(self, avg_power: float, duration_min: float) -> Dict:
        """Assess workout performance against power curve."""
        if not self.is_available():
            # Basic assessment
            ftp = 275
            ftp_pct = round((avg_power / ftp) * 100)
            
            if ftp_pct >= 95:
                assessment = "Hard workout - near or above FTP"
            elif ftp_pct >= 80:
                assessment = "Moderate-hard workout - good training stimulus"
            elif ftp_pct >= 65:
                assessment = "Moderate workout - aerobic development"
            else:
                assessment = "Easy workout - recovery or base training"
            
            return {
                'average_power': avg_power,
                'duration_minutes': duration_min,
                'zone': self.get_zone_for_power(avg_power),
                'ftp_percentage': ftp_pct,
                'assessment': assessment,
                'power_curve_based': False
            }
        
        return self._integrator.get_workout_assessment({
            'average_power': avg_power,
            'duration_seconds': duration_min * 60
        })
    
    def get_training_recommendations(self, race_date: Optional[str] = None) -> List[str]:
        """Get training recommendations based on current power profile."""
        if not self.is_available():
            basic_recs = [
                "Focus on consistent training across all zones",
                "Build aerobic base with Zone 2 endurance work",
                "Include weekly threshold sessions for FTP development"
            ]
            return basic_recs
        
        return self._integrator.get_training_recommendations(race_date)
    
    def get_power_for_duration(self, duration_name: str) -> Optional[float]:
        """Get power capability for specific duration (e.g., '5_sec', '20_min', '1_hour')."""
        if not self.is_available():
            # Default power curve based on 275W FTP
            ftp = 275
            defaults = {
                '5_sec': ftp * 1.8, '15_sec': ftp * 1.6, '30_sec': ftp * 1.4,
                '1_min': ftp * 1.25, '5_min': ftp * 1.1, '20_min': ftp * 1.0,
                '1_hour': ftp * 0.9, '2_hour': ftp * 0.8
            }
            return defaults.get(duration_name)
        
        return self._integrator.get_power_for_duration(duration_name)
    
    def get_summary(self) -> str:
        """Get a summary of current power curve status."""
        if not self.is_available():
            return "🔒 Power curve integration unavailable - using default values (275W FTP)"
        
        ftp = self.get_ftp()
        hour_power = self.get_power_for_duration('1_hour')
        twenty_min = self.get_power_for_duration('20_min')
        
        return f"📊 84-day power curve loaded: {ftp}W FTP, {twenty_min}W (20min), {hour_power}W (1hr)"


# Global instance for easy import
power_prescriber = PowerCurvePrescriber()


def prescribe_workout(workout_type: str, duration_min: int, race_date: Optional[str] = None) -> Dict:
    """Convenience function for workout prescription."""
    return power_prescriber.get_workout_prescription(workout_type, duration_min, race_date)


def get_zones() -> Dict[str, Tuple[float, float]]:
    """Convenience function for training zones."""
    return power_prescriber.get_zones()


def assess_workout(avg_power: float, duration_min: float) -> Dict:
    """Convenience function for workout assessment."""
    return power_prescriber.assess_workout(avg_power, duration_min)


def get_race_targets(race_type: str = 'gravel', duration_min: int = 180) -> Dict:
    """Convenience function for race power targets."""
    return power_prescriber.get_race_targets(race_type, duration_min)


def get_ftp() -> float:
    """Convenience function to get current FTP."""
    return power_prescriber.get_ftp()


def is_power_curve_available() -> bool:
    """Check if 84-day power curve data is available."""
    return power_prescriber.is_available()


def main():
    """Command-line interface for power curve prescriber."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Power Curve Workout Prescriber')
    parser.add_argument('--status', action='store_true', help='Show power curve status')
    parser.add_argument('--workout', choices=['recovery', 'endurance', 'tempo', 'threshold', 'vo2max', 'neuromuscular'],
                       help='Get workout prescription')
    parser.add_argument('--duration', type=int, default=60, help='Workout duration in minutes')
    parser.add_argument('--race-date', help='Race date for context (YYYY-MM-DD)')
    parser.add_argument('--race-targets', choices=['gravel', 'road', 'crit', 'tt'], help='Show race power targets')
    parser.add_argument('--assess-power', type=float, help='Assess workout with given average power')
    parser.add_argument('--assess-duration', type=float, default=60, help='Duration for workout assessment')
    
    args = parser.parse_args()
    
    if args.status:
        print("🔧 POWER CURVE PRESCRIBER STATUS")
        print("=" * 35)
        print(power_prescriber.get_summary())
        print(f"Integration Available: {'✅' if power_prescriber.is_available() else '❌'}")
        
    if args.workout:
        prescription = prescribe_workout(args.workout, args.duration, args.race_date)
        print(f"\n🏋️ WORKOUT PRESCRIPTION ({args.workout.upper()}):")
        print(f"Duration: {prescription['duration_minutes']} minutes")
        print(f"Target Power: {prescription['target_power']}W ({prescription['ftp_percentage']}% FTP)")
        print(f"Power Range: {prescription['target_power_range'][0]}-{prescription['target_power_range'][1]}W")
        print(f"Training Zone: {prescription['zone']}")
        print(f"Notes: {prescription['coaching_notes']}")
        print(f"Based on 84-day curve: {'✅' if prescription['power_curve_based'] else '❌'}")
        
    if args.race_targets:
        targets = get_race_targets(args.race_targets, args.duration)
        print(f"\n🏁 RACE POWER TARGETS ({args.race_targets.upper()}):")
        for target_name, data in targets['power_targets'].items():
            name = target_name.replace('_', ' ').title()
            print(f"• {name}: {data['power']}W ({data['watts_per_kg']} W/kg)")
        print(f"\nBased on 84-day curve: {'✅' if targets['based_on_84_day_curve'] else '❌'}")
        
    if args.assess_power:
        assessment = assess_workout(args.assess_power, args.assess_duration)
        print(f"\n📊 WORKOUT ASSESSMENT:")
        print(f"Power: {assessment['average_power']}W for {assessment['duration_minutes']} minutes")
        print(f"Zone: {assessment['zone']}")
        print(f"FTP %: {assessment['ftp_percentage']}%")
        print(f"Assessment: {assessment['assessment']}")
        print(f"Based on 84-day curve: {'✅' if assessment.get('power_curve_based', False) else '❌'}")
        
    if not any([args.status, args.workout, args.race_targets, args.assess_power]):
        print("🎯 POWER CURVE PRESCRIBER")
        print("=" * 26)
        print(power_prescriber.get_summary())
        
        print(f"\n📊 CURRENT ZONES:")
        zones = get_zones()
        for zone, (min_w, max_w) in list(zones.items())[:4]:  # Show first 4 zones
            if max_w == float('inf'):
                print(f"• {zone}: {min_w:.0f}W+")
            else:
                print(f"• {zone}: {min_w:.0f}-{max_w:.0f}W")
                
        print(f"\n🎯 TRAINING RECOMMENDATIONS:")
        recs = power_prescriber.get_training_recommendations()
        for rec in recs[:3]:  # Show top 3
            print(f"• {rec}")


if __name__ == "__main__":
    main()