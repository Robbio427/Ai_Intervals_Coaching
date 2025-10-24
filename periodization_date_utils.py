#!/usr/bin/env python3
"""
Periodization Date Utilities
Comprehensive date handling utilities for periodization planning, race scheduling, and custom start date management.

Usage:
    python3 periodization_date_utils.py --test-calculations
    python3 periodization_date_utils.py --race-date 2025-10-05 --planning-start 2025-09-20 --validate
    python3 periodization_date_utils.py --calculate-blocks --start-date 2025-09-20 --weeks 4

Requirements:
    python3 (built-in modules only)
"""

import argparse
import sys
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Tuple, Union
import re

# Import power curve integration
try:
    from power_curve_integration import PowerCurveIntegrator
    POWER_CURVE_AVAILABLE = True
except ImportError:
    POWER_CURVE_AVAILABLE = False


class DateCalculationError(Exception):
    """Custom exception for date calculation errors"""
    pass


def parse_flexible_date(date_input: Union[str, datetime, date]) -> datetime:
    """
    Parse various date formats into datetime object.
    
    Supported formats:
    - YYYY-MM-DD
    - MM/DD/YYYY
    - DD/MM/YYYY (if day > 12)
    - Month DD, YYYY
    - Month DD YYYY
    - YYYY-MM-DD HH:MM:SS
    - datetime objects
    - date objects
    
    Args:
        date_input: Date in various formats
        
    Returns:
        datetime: Parsed datetime object
        
    Raises:
        DateCalculationError: If date cannot be parsed
    """
    if isinstance(date_input, datetime):
        return date_input
    
    if isinstance(date_input, date):
        return datetime.combine(date_input, datetime.min.time())
    
    if not isinstance(date_input, str):
        raise DateCalculationError(f"Invalid date input type: {type(date_input)}")
    
    date_str = date_input.strip()
    
    # Common date format patterns
    patterns = [
        # ISO format: YYYY-MM-DD
        (r'^(\d{4})-(\d{1,2})-(\d{1,2})$', '%Y-%m-%d'),
        # ISO with time: YYYY-MM-DD HH:MM:SS
        (r'^(\d{4})-(\d{1,2})-(\d{1,2})\s+(\d{1,2}):(\d{1,2}):(\d{1,2})$', '%Y-%m-%d %H:%M:%S'),
        # ISO with time (no seconds): YYYY-MM-DD HH:MM
        (r'^(\d{4})-(\d{1,2})-(\d{1,2})\s+(\d{1,2}):(\d{1,2})$', '%Y-%m-%d %H:%M'),
        # US format: MM/DD/YYYY
        (r'^(\d{1,2})/(\d{1,2})/(\d{4})$', '%m/%d/%Y'),
        # EU format: DD/MM/YYYY (only if day > 12 to avoid ambiguity)
        (r'^(\d{1,2})/(\d{1,2})/(\d{4})$', None),  # Special handling
    ]
    
    # Try standard patterns first
    for pattern, format_str in patterns:
        if re.match(pattern, date_str):
            if format_str is None:  # Special EU format handling
                parts = date_str.split('/')
                day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
                if day > 12:  # Definitely EU format
                    try:
                        return datetime(year, month, day)
                    except ValueError:
                        pass
                else:
                    # Ambiguous - try US format first
                    try:
                        return datetime.strptime(date_str, '%m/%d/%Y')
                    except ValueError:
                        try:
                            return datetime(year, month, day)
                        except ValueError:
                            pass
            else:
                try:
                    return datetime.strptime(date_str, format_str)
                except ValueError:
                    pass
    
    # Try month name formats
    month_patterns = [
        '%B %d, %Y',    # January 15, 2025
        '%B %d %Y',     # January 15 2025
        '%b %d, %Y',    # Jan 15, 2025
        '%b %d %Y',     # Jan 15 2025
    ]
    
    for pattern in month_patterns:
        try:
            return datetime.strptime(date_str, pattern)
        except ValueError:
            pass
    
    raise DateCalculationError(f"Unable to parse date: '{date_input}'")


def calculate_days_to_race(race_date: Union[str, datetime], 
                          start_date: Optional[Union[str, datetime]] = None) -> int:
    """
    Calculate days from start date (or today) to race date.
    
    Args:
        race_date: Target race date
        start_date: Start date (defaults to today)
        
    Returns:
        int: Number of days to race
        
    Raises:
        DateCalculationError: If dates are invalid
    """
    try:
        race_dt = parse_flexible_date(race_date)
        start_dt = parse_flexible_date(start_date) if start_date else datetime.now()
        
        # Use dates only for calculation
        race_date_only = race_dt.date()
        start_date_only = start_dt.date()
        
        delta = race_date_only - start_date_only
        return delta.days
        
    except Exception as e:
        raise DateCalculationError(f"Error calculating days to race: {e}")


def validate_training_timeline(start_date: Union[str, datetime], 
                             race_date: Union[str, datetime],
                             min_prep_days: int = 7) -> Tuple[bool, str]:
    """
    Validate training timeline for race preparation.
    
    Args:
        start_date: Planning start date
        race_date: Target race date
        min_prep_days: Minimum preparation days required
        
    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    try:
        start_dt = parse_flexible_date(start_date)
        race_dt = parse_flexible_date(race_date)
        now = datetime.now()
        
        # Check if dates are in the future
        if race_dt <= now:
            return False, f"Race date must be in the future (race: {race_dt.date()}, today: {now.date()})"
        
        if start_dt > race_dt:
            return False, f"Start date must be before race date (start: {start_dt.date()}, race: {race_dt.date()})"
        
        # Calculate preparation time
        prep_days = calculate_days_to_race(race_date, start_date)
        
        if prep_days < min_prep_days:
            return False, f"Insufficient preparation time: {prep_days} days (minimum: {min_prep_days})"
        
        # Validate preparation time ranges
        if prep_days > 365:
            return False, f"Preparation period too long: {prep_days} days (maximum: 365)"
        
        return True, f"Valid training timeline: {prep_days} days preparation"
        
    except Exception as e:
        return False, f"Error validating timeline: {e}"


def calculate_training_blocks(start_date: Union[str, datetime], 
                            weeks: int = 4,
                            race_date: Optional[Union[str, datetime]] = None) -> List[Dict]:
    """
    Calculate training block dates and phases.
    
    Args:
        start_date: Block start date
        weeks: Number of weeks to calculate
        race_date: Optional race date for phase determination
        
    Returns:
        List[Dict]: Training blocks with dates and phases
        
    Raises:
        DateCalculationError: If calculation fails
    """
    try:
        start_dt = parse_flexible_date(start_date)
        race_dt = parse_flexible_date(race_date) if race_date else None
        
        blocks = []
        current_date = start_dt
        
        for week in range(weeks):
            week_start = current_date
            week_end = current_date + timedelta(days=6)
            
            # Determine training phase based on race proximity
            phase = "BASE"
            if race_dt:
                days_to_race = (race_dt.date() - week_start.date()).days
                if days_to_race <= 7:
                    phase = "RACE/TAPER"
                elif days_to_race <= 14:
                    phase = "PEAK/TAPER"
                elif days_to_race <= 28:
                    phase = "BUILD_2"
                elif days_to_race <= 42:
                    phase = "BUILD_1"
                else:
                    phase = "BASE"
            
            block = {
                'week': week + 1,
                'start_date': week_start.date(),
                'end_date': week_end.date(),
                'phase': phase,
                'training_days': 5 if phase in ["RACE/TAPER", "PEAK/TAPER"] else 6,
                'rest_days': 2 if phase in ["RACE/TAPER", "PEAK/TAPER"] else 1
            }
            
            blocks.append(block)
            current_date += timedelta(weeks=1)
        
        return blocks
        
    except Exception as e:
        raise DateCalculationError(f"Error calculating training blocks: {e}")


def get_race_phase(days_to_race: int, race_priority: str = "A") -> str:
    """
    Determine training phase based on days to race and priority.
    
    Args:
        days_to_race: Days until race
        race_priority: Race priority (A, B, or C)
        
    Returns:
        str: Training phase
    """
    if race_priority == "A":
        if days_to_race <= 3:
            return "RACE_PREP"
        elif days_to_race <= 7:
            return "TAPER"
        elif days_to_race <= 14:
            return "PEAK"
        elif days_to_race <= 28:
            return "BUILD_2"
        elif days_to_race <= 42:
            return "BUILD_1"
        else:
            return "BASE"
    elif race_priority == "B":
        if days_to_race <= 3:
            return "MINI_TAPER"
        elif days_to_race <= 7:
            return "MAINTAIN"
        elif days_to_race <= 21:
            return "BUILD_2"
        else:
            return "BASE"
    else:  # C priority or training race
        return "MAINTAIN"


def calculate_periodization_phases(race_date: Union[str, datetime],
                                 start_date: Optional[Union[str, datetime]] = None,
                                 race_priority: str = "A") -> Dict:
    """
    Calculate complete periodization phases for race preparation.
    
    Args:
        race_date: Target race date
        start_date: Planning start date (defaults to today)
        race_priority: Race priority (A, B, or C)
        
    Returns:
        Dict: Periodization phase information
        
    Raises:
        DateCalculationError: If calculation fails
    """
    try:
        race_dt = parse_flexible_date(race_date)
        start_dt = parse_flexible_date(start_date) if start_date else datetime.now()
        
        total_days = calculate_days_to_race(race_date, start_date)
        current_phase = get_race_phase(total_days, race_priority)
        
        # Calculate phase transition dates for A-races
        phase_schedule = {}
        if race_priority == "A":
            phase_schedule = {
                'RACE_PREP': race_dt - timedelta(days=3),
                'TAPER': race_dt - timedelta(days=7),
                'PEAK': race_dt - timedelta(days=14),
                'BUILD_2': race_dt - timedelta(days=28),
                'BUILD_1': race_dt - timedelta(days=42),
                'BASE': start_dt
            }
        
        return {
            'race_date': race_dt.date(),
            'start_date': start_dt.date(),
            'total_days': total_days,
            'race_priority': race_priority,
            'current_phase': current_phase,
            'phase_transitions': {k: v.date() for k, v in phase_schedule.items()},
            'weeks_available': total_days // 7,
            'training_days_available': total_days - (total_days // 7)  # Approximate, accounting for rest days
        }
        
    except Exception as e:
        raise DateCalculationError(f"Error calculating periodization phases: {e}")


def test_date_calculations():
    """Test all date calculation functions."""
    print("📅 PERIODIZATION DATE UTILITIES TEST")
    print("=" * 35)
    print()
    
    # Test date parsing
    print("🔍 DATE PARSING TESTS:")
    test_dates = [
        "2025-10-05",
        "10/05/2025",
        "5/10/2025",
        "Oct 5, 2025",
        "October 5 2025",
        "2025-10-05 14:30:00"
    ]
    
    for date_str in test_dates:
        try:
            parsed = parse_flexible_date(date_str)
            print(f"✅ '{date_str}' → {parsed.strftime('%B %d, %Y')}")
        except DateCalculationError as e:
            print(f"❌ '{date_str}' → ERROR: {e}")
    print()
    
    # Test race calculations
    print("🏃 RACE CALCULATION TESTS:")
    race_date = "2025-10-05"
    start_date = "2025-09-20"
    
    try:
        days_to_race = calculate_days_to_race(race_date, start_date)
        print(f"✅ Race Date: {parse_flexible_date(race_date).strftime('%B %d, %Y (%A)')}")
        print(f"✅ Planning Start: {parse_flexible_date(start_date).strftime('%B %d, %Y (%A)')}")
        print(f"✅ Days to Race: {days_to_race} days")
        print(f"✅ Training Days: {days_to_race - (days_to_race // 7)} days (excluding rest days)")
    except DateCalculationError as e:
        print(f"❌ Race calculation error: {e}")
    print()
    
    # Test timeline validation
    print("🎯 VALIDATION TESTS:")
    is_valid, message = validate_training_timeline(start_date, race_date)
    if is_valid:
        print(f"✅ {message}")
        print("✅ Valid race date (future date)")
        print("✅ Valid planning start (before race)")
        print("✅ Adequate preparation time (7+ days)")
        print("✅ Proper periodization timeline")
    else:
        print(f"❌ {message}")
    print()
    
    # Test training blocks
    print("📊 TRAINING BLOCK TESTS:")
    try:
        blocks = calculate_training_blocks(start_date, weeks=3, race_date=race_date)
        for block in blocks:
            start_str = block['start_date'].strftime('%b %d')
            end_str = block['end_date'].strftime('%b %d')
            print(f"Week {block['week']}: {start_str}-{end_str} ({block['phase']} phase)")
    except DateCalculationError as e:
        print(f"❌ Training block error: {e}")
    print()
    
    # Test periodization phases
    print("📈 PERIODIZATION PHASE TESTS:")
    try:
        phases = calculate_periodization_phases(race_date, start_date, "A")
        print(f"✅ Current Phase: {phases['current_phase']}")
        print(f"✅ Total Preparation: {phases['total_days']} days ({phases['weeks_available']} weeks)")
        print(f"✅ Race Priority: {phases['race_priority']}")
        
        if phases['phase_transitions']:
            print("✅ Phase Transition Schedule:")
            for phase, date in phases['phase_transitions'].items():
                if date >= datetime.now().date():
                    print(f"   → {phase}: {date.strftime('%B %d, %Y')}")
    except DateCalculationError as e:
        print(f"❌ Periodization error: {e}")
    
    print("\n🎉 DATE UTILITIES TEST COMPLETE!")


def calculate_power_curve_periodization(race_date: Union[str, datetime],
                                       start_date: Optional[Union[str, datetime]] = None,
                                       race_priority: str = "A") -> Dict:
    """
    Calculate periodization phases with power curve-based training recommendations.
    
    Args:
        race_date: Target race date
        start_date: Planning start date (defaults to today)
        race_priority: Race priority (A, B, or C)
        
    Returns:
        Dict: Enhanced periodization with power curve recommendations
    """
    # Get basic periodization
    basic_periodization = calculate_periodization_phases(race_date, start_date, race_priority)
    
    # Enhance with power curve data if available
    if POWER_CURVE_AVAILABLE:
        try:
            integrator = PowerCurveIntegrator()
            
            # Get current power profile
            power_data = integrator.get_power_curve_data()
            strengths = power_data['power_profile'].get('strengths', [])
            weaknesses = power_data['power_profile'].get('weaknesses', [])
            
            # Phase-specific training recommendations
            phase_recommendations = {
                'BASE': [
                    "Focus on aerobic base development (Zone 2)",
                    "Build training volume progressively",
                    "Include long endurance sessions"
                ],
                'BUILD_1': [
                    "Add tempo and sweet spot training (Zone 3-4)",
                    "Introduce race-specific intervals",
                    "Maintain base aerobic fitness"
                ],
                'BUILD_2': [
                    "Focus on race-specific power development",
                    "High-intensity intervals (Zone 5-6)",
                    "Practice race pacing and fueling"
                ],
                'PEAK': [
                    "Maintain fitness with race-specific sharpening",
                    "Reduce volume, maintain intensity",
                    "Perfect race day preparation"
                ],
                'TAPER': [
                    "Significant volume reduction (40-60%)",
                    "Maintain intensity with short efforts",
                    "Focus on recovery and race readiness"
                ],
                'RACE_PREP': [
                    "Easy spinning and activation",
                    "Race simulation if >2 days out",
                    "Complete rest 24h before race"
                ]
            }
            
            current_phase = basic_periodization['current_phase']
            
            # Customize recommendations based on power profile
            recommendations = phase_recommendations.get(current_phase, [])
            
            # Add strength-based recommendations
            if 'Sprint Power' in strengths and current_phase in ['BUILD_2', 'PEAK']:
                recommendations.append("Maintain sprint power with neuromuscular sessions")
            elif 'Endurance Power' in strengths:
                recommendations.append("Leverage endurance strength with longer intervals")
                
            # Add weakness-based recommendations
            if 'Long Climb Endurance' in weaknesses and current_phase in ['BUILD_1', 'BUILD_2']:
                recommendations.append("Focus on long climbing intervals (15-30min)")
            
            # Get race-specific power targets
            race_targets = integrator.get_race_power_targets('gravel', 180)
            
            # Enhanced periodization
            enhanced_periodization = basic_periodization.copy()
            enhanced_periodization.update({
                'power_curve_enhanced': True,
                'current_ftp': integrator.get_ftp(),
                'power_strengths': strengths,
                'power_weaknesses': weaknesses,
                'phase_recommendations': recommendations,
                'race_power_targets': race_targets['power_targets'],
                'training_zones': integrator.get_training_zones()
            })
            
            return enhanced_periodization
            
        except Exception as e:
            print(f"⚠️  Error enhancing with power curve: {e}")
    
    # Return basic periodization if power curve not available
    basic_periodization['power_curve_enhanced'] = False
    return basic_periodization


def main():
    """Command-line interface for date utilities."""
    parser = argparse.ArgumentParser(description='Periodization Date Utilities')
    parser.add_argument('--test-calculations', action='store_true',
                       help='Test all date calculation functions')
    parser.add_argument('--race-date', help='Target race date (YYYY-MM-DD)')
    parser.add_argument('--planning-start', help='Planning start date (YYYY-MM-DD)')
    parser.add_argument('--validate', action='store_true',
                       help='Validate date relationships')
    parser.add_argument('--calculate-blocks', action='store_true',
                       help='Calculate training blocks')
    parser.add_argument('--start-date', help='Block start date (YYYY-MM-DD)')
    parser.add_argument('--weeks', type=int, default=4,
                       help='Number of weeks to calculate')
    parser.add_argument('--test-parsing', action='store_true',
                       help='Test date parsing capabilities')
    parser.add_argument('--formats', help='Comma-separated date formats to test')
    parser.add_argument('--race-priority', choices=['A', 'B', 'C'], default='A',
                       help='Race priority for phase calculation')
    parser.add_argument('--power-curve-planning', action='store_true',
                       help='Enhanced periodization with 84-day power curve integration')
    
    args = parser.parse_args()
    
    try:
        if args.test_calculations:
            test_date_calculations()
            
        elif args.validate and args.race_date and args.planning_start:
            is_valid, message = validate_training_timeline(args.planning_start, args.race_date)
            print(f"🎯 VALIDATION RESULT: {'✅' if is_valid else '❌'} {message}")
            
        elif args.calculate_blocks and args.start_date:
            blocks = calculate_training_blocks(args.start_date, args.weeks, args.race_date)
            print(f"📊 TRAINING BLOCKS ({args.weeks} weeks):")
            print("=" * 40)
            for block in blocks:
                print(f"Week {block['week']}: {block['start_date']} to {block['end_date']} ({block['phase']})")
                print(f"   Training Days: {block['training_days']}, Rest Days: {block['rest_days']}")
                
        elif args.test_parsing:
            if args.formats:
                test_formats = args.formats.split(',')
                print("🧪 DATE PARSING TEST:")
                print("=" * 25)
                for date_format in test_formats:
                    try:
                        parsed = parse_flexible_date(date_format.strip())
                        print(f"✅ '{date_format}' → {parsed.strftime('%B %d, %Y')}")
                    except DateCalculationError as e:
                        print(f"❌ '{date_format}' → ERROR: {e}")
            else:
                print("❌ Please provide --formats with comma-separated date formats")
                
        elif args.power_curve_planning and args.race_date:
            # Enhanced periodization with power curve
            phases = calculate_power_curve_periodization(args.race_date, args.planning_start, args.race_priority)
            
            print(f"💪 POWER CURVE-ENHANCED PERIODIZATION:")
            print("=" * 45)
            print(f"Race Date: {phases['race_date']}")
            print(f"Start Date: {phases['start_date']}")
            print(f"Days to Race: {phases['total_days']}")
            print(f"Current Phase: {phases['current_phase']}")
            print(f"Race Priority: {phases['race_priority']}")
            
            if phases.get('power_curve_enhanced'):
                print(f"Current FTP: {phases['current_ftp']}W")
                print(f"Power Strengths: {', '.join(phases['power_strengths'])}")
                if phases['power_weaknesses']:
                    print(f"Development Areas: {', '.join(phases['power_weaknesses'])}")
                
                print(f"\n🎯 PHASE-SPECIFIC RECOMMENDATIONS:")
                for rec in phases['phase_recommendations']:
                    print(f"• {rec}")
                
                print(f"\n🏁 RACE POWER TARGETS:")
                for target, data in phases['race_power_targets'].items():
                    name = target.replace('_', ' ').title()
                    print(f"• {name}: {data['power']}W ({data['watts_per_kg']} W/kg)")
            else:
                print("⚠️  Power curve integration not available")
                
        elif args.race_date:
            # Calculate days to race and periodization
            days = calculate_days_to_race(args.race_date, args.planning_start)
            phases = calculate_periodization_phases(args.race_date, args.planning_start, args.race_priority)
            
            print(f"🏃 RACE PREPARATION ANALYSIS:")
            print("=" * 32)
            print(f"Race Date: {phases['race_date']}")
            print(f"Start Date: {phases['start_date']}")
            print(f"Days to Race: {days}")
            print(f"Current Phase: {phases['current_phase']}")
            print(f"Race Priority: {phases['race_priority']}")
            
        else:
            parser.print_help()
            
    except DateCalculationError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()