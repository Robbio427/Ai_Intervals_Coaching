#!/usr/bin/env python3
"""
Date Parsing and Validation Utilities for Periodization Modules

Provides common date handling functions for all periodization modules.
"""

from datetime import datetime, timedelta
from typing import Optional, Tuple


def parse_date_string(date_str: str) -> Optional[datetime]:
    """Parse a date string in YYYY-MM-DD format.
    
    Args:
        date_str: Date string to parse
        
    Returns:
        datetime object or None if parsing fails
    """
    if not date_str:
        return None
        
    try:
        return datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        return None


def validate_date_format(date_str: str) -> Tuple[bool, str]:
    """Validate date string format.
    
    Args:
        date_str: Date string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not date_str:
        return False, "Date string is empty"
    
    if not isinstance(date_str, str):
        return False, "Date must be a string"
    
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True, ""
    except ValueError:
        return False, f"Invalid date format '{date_str}'. Use YYYY-MM-DD format (e.g., 2025-01-15)"


def validate_date_range(start_date: str, end_date: str) -> Tuple[bool, str]:
    """Validate that start_date is before end_date.
    
    Args:
        start_date: Start date string
        end_date: End date string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    start_valid, start_msg = validate_date_format(start_date)
    if not start_valid:
        return False, f"Start date error: {start_msg}"
    
    end_valid, end_msg = validate_date_format(end_date)
    if not end_valid:
        return False, f"End date error: {end_msg}"
    
    start_dt = parse_date_string(start_date)
    end_dt = parse_date_string(end_date)
    
    if start_dt >= end_dt:
        return False, f"Start date ({start_date}) must be before end date ({end_date})"
    
    return True, ""


def calculate_days_between(start_date: str, end_date: str) -> int:
    """Calculate days between two dates.
    
    Args:
        start_date: Start date string (YYYY-MM-DD)
        end_date: End date string (YYYY-MM-DD)
        
    Returns:
        Number of days between dates, or 0 if parsing fails
    """
    start_dt = parse_date_string(start_date)
    end_dt = parse_date_string(end_date)
    
    if not start_dt or not end_dt:
        return 0
    
    return (end_dt - start_dt).days


def get_date_n_days_from(base_date: str, days: int) -> Optional[str]:
    """Get date that is n days from base date.
    
    Args:
        base_date: Base date string (YYYY-MM-DD)
        days: Number of days to add (can be negative)
        
    Returns:
        Date string n days from base date, or None if parsing fails
    """
    base_dt = parse_date_string(base_date)
    if not base_dt:
        return None
    
    target_dt = base_dt + timedelta(days=days)
    return target_dt.strftime('%Y-%m-%d')


def format_date_for_display(date_str: str, include_weekday: bool = True) -> str:
    """Format date for display purposes.
    
    Args:
        date_str: Date string (YYYY-MM-DD)
        include_weekday: Whether to include weekday name
        
    Returns:
        Formatted date string
    """
    dt = parse_date_string(date_str)
    if not dt:
        return date_str  # Return original if parsing fails
    
    if include_weekday:
        return dt.strftime('%Y-%m-%d (%A)')
    else:
        return dt.strftime('%Y-%m-%d')


def get_phase_duration_display(start_date: str, duration_weeks: int) -> str:
    """Get display string for phase duration.
    
    Args:
        start_date: Phase start date (YYYY-MM-DD)
        duration_weeks: Duration in weeks
        
    Returns:
        Display string with start and end dates
    """
    start_dt = parse_date_string(start_date)
    if not start_dt:
        return f"Invalid start date: {start_date}"
    
    end_dt = start_dt + timedelta(weeks=duration_weeks)
    
    return f"{start_date} to {end_dt.strftime('%Y-%m-%d')} ({duration_weeks} weeks)"


def validate_planning_start_date(start_date: str) -> Tuple[bool, str]:
    """Validate that start date is reasonable for periodization planning.
    
    Args:
        start_date: Planning start date (YYYY-MM-DD)
        
    Returns:
        Tuple of (is_valid, message)
    """
    is_valid, error_msg = validate_date_format(start_date)
    if not is_valid:
        return False, error_msg
    
    start_dt = parse_date_string(start_date)
    today = datetime.now()
    
    # Check if date is too far in the past (more than 1 year)
    if (today - start_dt).days > 365:
        return False, f"Start date {start_date} is more than 1 year in the past"
    
    # Check if date is too far in the future (more than 2 years)
    if (start_dt - today).days > 730:
        return False, f"Start date {start_date} is more than 2 years in the future"
    
    return True, f"Valid planning start date: {start_date}"


def get_race_timeline_phase_suggestion(race_date: str, planning_start_date: str) -> Tuple[str, str]:
    """Get suggested periodization phase based on race timeline.
    
    Args:
        race_date: Race date (YYYY-MM-DD)
        planning_start_date: Planning start date (YYYY-MM-DD)
        
    Returns:
        Tuple of (suggested_phase, reason)
    """
    days_to_race = calculate_days_between(planning_start_date, race_date)
    
    if days_to_race <= 7:
        return "PEAK", "TAPER WEEK - Final race preparation"
    elif days_to_race <= 21:
        return "BUILD_2", "FINAL BUILD - Race-specific preparation"
    elif days_to_race <= 42:
        return "BUILD_1", "BUILD PHASE - Developing race fitness"
    elif days_to_race <= 84:
        return "BASE_3", "SPECIFIC BASE - Building race-specific fitness"
    elif days_to_race <= 126:
        return "BASE_2", "GENERAL BASE - Building aerobic foundation"
    else:
        return "BASE_1", "EARLY BASE - Aerobic development"


# Example usage and testing
if __name__ == "__main__":
    print("🗓️ PERIODIZATION DATE UTILITIES TEST")
    print("=" * 50)
    
    # Test date validation
    test_dates = ["2025-01-15", "2025-13-01", "invalid", "2025-02-30"]
    
    for date_str in test_dates:
        is_valid, message = validate_date_format(date_str)
        status = "✅" if is_valid else "❌"
        print(f"{status} {date_str}: {message if not is_valid else 'Valid'}")
    
    # Test date range validation
    print(f"\n📅 Date Range Tests:")
    ranges = [
        ("2025-01-01", "2025-12-31"),
        ("2025-06-01", "2025-05-01"),
        ("invalid", "2025-12-31")
    ]
    
    for start, end in ranges:
        is_valid, message = validate_date_range(start, end)
        status = "✅" if is_valid else "❌"
        print(f"{status} {start} to {end}: {message if not is_valid else 'Valid range'}")
    
    # Test race phase suggestions
    print(f"\n🏁 Race Phase Suggestions (from 2025-09-19):")
    race_dates = ["2025-09-26", "2025-10-05", "2025-11-15", "2026-03-01"]
    
    for race_date in race_dates:
        phase, reason = get_race_timeline_phase_suggestion(race_date, "2025-09-19")
        days = calculate_days_between("2025-09-19", race_date)
        print(f"  Race on {race_date} ({days} days): {phase} - {reason}")