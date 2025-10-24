#!/usr/bin/env python3
"""
Race-Targeted Training Planner
Analyzes past workouts/races from Intervals.icu and creates targeted training programs
to meet or exceed those performance levels using Claude AI and periodization planning.

Usage:
    python race_targeted_planner.py --target-date 2025-04-27 [--event-type ride] [--start-date 2025-10-01] [--race-date 2025-12-15]
    
Features:
    - Analyzes specific workout/race performance data from Intervals.icu
    - Uses Claude AI to identify key performance demands and training targets
    - Creates periodized training plan to meet or exceed target performance
    - Integrates power curve data based on user preferences (84-day curves)
    - Uses imperial units as preferred
    - Never uses default/fallback power values
"""

import requests
import json
import sys
import os
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Tuple, Any
import argparse

# Add paths for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Periodization Planner"))

try:
    from ai_intervals_coach import IntervalsClient
    from dotenv import load_dotenv
    load_dotenv()
    INTERVALS_CLIENT_AVAILABLE = True
except ImportError:
    INTERVALS_CLIENT_AVAILABLE = False
    print("[WARNING] IntervalsClient not available - using direct API calls")

# Simplified approach - no external periodization dependencies needed
PERIODIZATION_AVAILABLE = False

class RaceTargetedPlanner:
    """Analyzes past race/workout performance and creates targeted training plans."""
    
    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0"):
        self.intervals_api_key = intervals_api_key
        self.anthropic_api_key = anthropic_api_key
        
        # Validate Claude API key is present
        if not self.anthropic_api_key:
            print("[ERROR] ANTHROPIC_API_KEY is missing or empty. Please check your .env file.")
            sys.exit(1)
        elif len(self.anthropic_api_key) < 10:
            print(f"[ERROR] ANTHROPIC_API_KEY appears invalid (too short: {len(self.anthropic_api_key)} chars)")
            sys.exit(1)
        else:
            print(f"[SUCCESS] Claude API key loaded (ending in ...{self.anthropic_api_key[-4:]})")
            
        self.athlete_id = athlete_id
        self.base_url = "https://intervals.icu/api/v1"
        self.auth = ("API_KEY", intervals_api_key)
        self.claude_api_url = "https://api.anthropic.com/v1/messages"
        
        # Initialize intervals client if available
        self.intervals_client = None
        if INTERVALS_CLIENT_AVAILABLE:
            try:
                self.intervals_client = IntervalsClient()
            except Exception as e:
                print(f"[WARNING] Could not initialize IntervalsClient: {e}")
        
        # Get athlete profile for FTP and other data (never use defaults per user preference)
        self.athlete_profile = self.get_athlete_profile()
        self.athlete_ftp = self.athlete_profile.get('ftp')
        
        if not self.athlete_ftp:
            print("[WARNING] No FTP found in athlete profile - some features may be limited")
            print("Consider updating your FTP in Intervals.icu for better training recommendations")
        else:
            print(f"[SUCCESS] Using athlete FTP: {self.athlete_ftp}W (from Intervals.icu profile)")
    
    def get_athlete_profile(self) -> Dict:
        """Get athlete profile from Intervals.icu."""
        url = f"{self.base_url}/athlete/{self.athlete_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"[ERROR] Could not fetch athlete profile: {e}")
            return {}
    
    def find_activities_on_date(self, target_date: str, event_type: str = None) -> List[Dict]:
        """Find all activities on a specific date."""
        print(f"[SEARCH] Looking for activities on {target_date}...")
        
        # Parse target date
        try:
            target_datetime = datetime.strptime(target_date, '%Y-%m-%d')
        except ValueError:
            print(f"[ERROR] Invalid date format: {target_date}. Use YYYY-MM-DD")
            return []
        
        # Search activities in a range around the target date
        start_date = target_datetime - timedelta(days=1)
        end_date = target_datetime + timedelta(days=1)
        
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities"
        params = {
            'oldest': start_date.strftime('%Y-%m-%d'),
            'newest': end_date.strftime('%Y-%m-%d')
        }
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            activities = response.json()
            
            # Filter to exact date
            target_activities = []
            for activity in activities:
                activity_date = activity.get('start_date_local', '')[:10]
                if activity_date == target_date:
                    # Filter by event type if specified
                    if event_type:
                        activity_name = activity.get('name', '').lower()
                        activity_type = activity.get('type', '').lower()
                        if (event_type.lower() in activity_name or 
                            event_type.lower() in activity_type or
                            (event_type.lower() == 'race' and 
                             any(word in activity_name for word in ['race', 'crit', 'tt', 'time trial', 'gran fondo']))):
                            target_activities.append(activity)
                    else:
                        target_activities.append(activity)
            
            if target_activities:
                print(f"[SUCCESS] Found {len(target_activities)} activity(ies) on {target_date}")
                for activity in target_activities:
                    print(f"   • {activity['name']} ({activity.get('type', 'Unknown')})")
            else:
                print(f"[NOT FOUND] No activities found on {target_date}")
                if event_type:
                    print(f"   Searched for event type: {event_type}")
                
            return target_activities
            
        except requests.RequestException as e:
            print(f"[ERROR] Could not fetch activities: {e}")
            return []
    
    def _extract_stream(self, streams: List[Dict], stream_type: str) -> Optional[List[Any]]:
        """Helper to extract a specific stream's data by type (e.g., 'watts', 'altitude', 'distance')."""
        if not streams:
            return None
        for s in streams:
            t = s.get('type') or s.get('name')
            if t and t.lower() == stream_type.lower():
                return s.get('data') or s.get('values')
        return None

    def _summarize_elevation_profile(self, streams: List[Dict]) -> Dict:
        """Summarize elevation profile: total gain, number of climbs, largest climbs.
        Attempts to infer climbs from altitude stream if available.
        """
        altitude = self._extract_stream(streams, 'altitude') or self._extract_stream(streams, 'elevation')
        distance = self._extract_stream(streams, 'distance')  # meters
        summary = {
            'has_altitude_stream': bool(altitude),
            'total_gain_m': None,
            'total_gain_ft': None,
            'num_climbs_est': None,
            'largest_climbs_ft': [],
            'notes': ''
        }
        if not altitude:
            summary['notes'] = 'No altitude stream available; using activity totals only.'
            return summary
        # Estimate gain by summing positive deltas
        gain_m = 0.0
        climbs = []
        current_climb_gain = 0.0
        min_climb_gain_m = 30.0  # ~100 ft threshold to count a climb
        for i in range(1, len(altitude)):
            delta = (altitude[i] or 0) - (altitude[i-1] or 0)
            if delta > 0:
                gain_m += delta
                current_climb_gain += delta
            else:
                if current_climb_gain >= min_climb_gain_m:
                    climbs.append(current_climb_gain)
                current_climb_gain = 0.0
        if current_climb_gain >= min_climb_gain_m:
            climbs.append(current_climb_gain)
        summary['total_gain_m'] = round(gain_m, 1)
        summary['total_gain_ft'] = round(gain_m * 3.28084, 0)
        summary['num_climbs_est'] = len(climbs)
        largest_ft = sorted([c * 3.28084 for c in climbs], reverse=True)[:5]
        summary['largest_climbs_ft'] = [round(x, 0) for x in largest_ft]
        return summary

    def _summarize_power_efforts(self, streams: List[Dict], ftp: Optional[float]) -> Dict:
        """Summarize power intensity distributions and continuous efforts relative to FTP.
        Identifies longest continuous efforts at >=90% FTP and >=100% FTP.
        """
        watts = self._extract_stream(streams, 'watts') or self._extract_stream(streams, 'power')
        summary = {
            'has_power_stream': bool(watts),
            'ftp_used': ftp,
            'time_in_zones_seconds': {},
            'longest_effort_ge_90pct_ftp_sec': 0,
            'longest_effort_ge_100pct_ftp_sec': 0
        }
        if not watts or not ftp or ftp <= 0:
            return summary
        # Compute simple time-in-zone distribution per-sample (assume 1s sampling; acceptable approximation)
        z_defs = [
            (0.0, 0.60, 'Z1_Active_Recovery'),
            (0.60, 0.75, 'Z2_Endurance'),
            (0.75, 0.90, 'Z3_Tempo'),
            (0.90, 1.00, 'Z4_Threshold'),
            (1.00, 1.20, 'Z5_VO2'),
            (1.20, 9.99, 'Z6+_Anaerobic_Sprint')
        ]
        for _, _, name in z_defs:
            summary['time_in_zones_seconds'][name] = 0
        # Time-in-zones and longest continuous efforts
        cur_ge90 = 0
        cur_ge100 = 0
        for w in watts:
            if w is None:
                w = 0
            r = w / ftp
            for lo, hi, name in z_defs:
                if lo <= r < hi:
                    summary['time_in_zones_seconds'][name] += 1
                    break
            # Track continuous blocks
            if r >= 0.90:
                cur_ge90 += 1
            else:
                summary['longest_effort_ge_90pct_ftp_sec'] = max(summary['longest_effort_ge_90pct_ftp_sec'], cur_ge90)
                cur_ge90 = 0
            if r >= 1.00:
                cur_ge100 += 1
            else:
                summary['longest_effort_ge_100pct_ftp_sec'] = max(summary['longest_effort_ge_100pct_ftp_sec'], cur_ge100)
                cur_ge100 = 0
        # Close final segments
        summary['longest_effort_ge_90pct_ftp_sec'] = max(summary['longest_effort_ge_90pct_ftp_sec'], cur_ge90)
        summary['longest_effort_ge_100pct_ftp_sec'] = max(summary['longest_effort_ge_100pct_ftp_sec'], cur_ge100)
        return summary

    def get_activity_detailed_analysis(self, activity_id: str) -> Dict:
        """Get comprehensive activity data including streams and power curve."""
        print(f"[ANALYSIS] Fetching detailed data for activity {activity_id}...")
        
        activity_data = {}
        
        # 1. Get basic activity data
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities/{activity_id}"
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            activities = response.json()
            activity_data['basic'] = activities[0] if activities else {}
        except requests.RequestException as e:
            print(f"[ERROR] Could not fetch basic activity data: {e}")
            return {}
        
        # 2. Get activity streams (power, hr, time data)
        try:
            streams_url = f"{self.base_url}/activity/{activity_id}/streams"
            response = requests.get(streams_url, auth=self.auth)
            response.raise_for_status()
            activity_data['streams'] = response.json()
            print(f"   [SUCCESS] Fetched activity streams")
            # Elevation and power summaries for Claude mimic planning
            ftp_for_streams = activity_data.get('basic', {}).get('icu_ftp') or self.athlete_ftp
            activity_data['elevation_profile_summary'] = self._summarize_elevation_profile(activity_data['streams'])
            activity_data['power_effort_summary'] = self._summarize_power_efforts(activity_data['streams'], ftp_for_streams)
        except requests.RequestException as e:
            print(f"   [WARNING] Could not fetch streams: {e}")
            activity_data['streams'] = []
            activity_data['elevation_profile_summary'] = {}
            activity_data['power_effort_summary'] = {}
        
        # 3. Get power curve for activity (key for performance analysis)
        try:
            power_curve_url = f"{self.base_url}/activity/{activity_id}/power-curve"
            response = requests.get(power_curve_url, auth=self.auth)
            response.raise_for_status()
            activity_data['power_curve'] = response.json()
            print(f"   [SUCCESS] Fetched power curve data")
        except requests.RequestException as e:
            print(f"   [WARNING] Could not fetch power curve: {e}")
            activity_data['power_curve'] = {}
        
        # 4. Get activity intervals
        try:
            intervals_url = f"{self.base_url}/activity/{activity_id}/intervals"
            response = requests.get(intervals_url, auth=self.auth)
            response.raise_for_status()
            activity_data['intervals'] = response.json()
            print(f"   [SUCCESS] Fetched interval data")
        except requests.RequestException as e:
            print(f"   [WARNING] Could not fetch intervals: {e}")
            activity_data['intervals'] = []
        
        return activity_data
    
    def analyze_performance_demands(self, activity_data: Dict) -> Dict:
        """Analyze the key performance demands of the target workout/race."""
        basic = activity_data.get('basic', {})
        power_curve = activity_data.get('power_curve', {})
        
        if not basic:
            print("[ERROR] No basic activity data available")
            return {}
        
        print("[ANALYSIS] Analyzing performance demands...")
        
        # Extract key metrics
        analysis = {
            'event_name': basic.get('name', 'Unknown Event'),
            'event_date': basic.get('start_date_local', '')[:10],
            'duration_seconds': basic.get('moving_time', 0),
            'duration_formatted': self._format_duration(basic.get('moving_time', 0)),
            'distance_km': round(basic.get('distance', 0) / 1000, 1),
            'distance_miles': round(basic.get('distance', 0) / 1609.34, 1),  # Imperial units preferred
            'elevation_gain_m': basic.get('total_elevation_gain', 0),
            'elevation_gain_ft': round(basic.get('total_elevation_gain', 0) * 3.28084, 0),  # Imperial
            
            # Power metrics
            'average_power': basic.get('icu_average_watts', 0),
            'weighted_power': basic.get('icu_weighted_avg_watts', 0),
            'training_load': basic.get('icu_training_load', 0),
            'intensity_factor': basic.get('icu_intensity_factor', 0),
            'ftp_at_time': basic.get('icu_ftp', 0),
            
            # Physiological metrics
            'average_hr': basic.get('average_heartrate', 0),
            'max_hr': basic.get('max_heartrate', 0),
            'avg_cadence': basic.get('average_cadence', 0),
            
            # Performance characteristics
            'feel': basic.get('feel', 0),
            'rpe': basic.get('icu_rpe', 0),
            'power_to_weight': 0,
'power_curve_key_durations': {},
            'elevation_profile_summary': activity_data.get('elevation_profile_summary', {}),
            'power_effort_summary': activity_data.get('power_effort_summary', {})
        }
        
        # Calculate power-to-weight if weight available
        if basic.get('icu_weight') and analysis['average_power']:
            analysis['power_to_weight'] = round(analysis['average_power'] / basic.get('icu_weight'), 2)
        
        # Extract key power curve durations (following 84-day preference)
        if power_curve:
            key_durations = [5, 15, 60, 300, 1200, 3600]  # 5s, 15s, 1min, 5min, 20min, 1hr
            for duration in key_durations:
                if str(duration) in power_curve:
                    analysis['power_curve_key_durations'][f'{duration}s'] = power_curve[str(duration)]
        
        # Determine event characteristics
        analysis['event_type'] = self._classify_event_type(analysis)
        analysis['key_demands'] = self._identify_key_demands(analysis)
        
        print(f"   [SUCCESS] Event: {analysis['event_name']}")
        print(f"   [SUCCESS] Type: {analysis['event_type']}")
        print(f"   [SUCCESS] Duration: {analysis['duration_formatted']}")
        print(f"   [SUCCESS] Average Power: {analysis['average_power']}W")
        print(f"   [SUCCESS] Distance: {analysis['distance_miles']} miles")
        
        return analysis
    
    def _format_duration(self, seconds: int) -> str:
        """Format duration in hours:minutes:seconds."""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        if hours > 0:
            return f"{hours}h {minutes}m {secs}s"
        else:
            return f"{minutes}m {secs}s"
    
    def _classify_event_type(self, analysis: Dict) -> str:
        """Classify the event type based on characteristics."""
        name = analysis['event_name'].lower()
        duration = analysis['duration_seconds']
        avg_power = analysis['average_power']
        
        # Race types based on name patterns
        if any(word in name for word in ['crit', 'criterium']):
            return 'criterium'
        elif any(word in name for word in ['tt', 'time trial', 'timetrial']):
            return 'time_trial'
        elif any(word in name for word in ['gran fondo', 'granfondo', 'century']):
            return 'gran_fondo'
        elif any(word in name for word in ['gravel', 'gravel race']):
            return 'gravel_race'
        elif any(word in name for word in ['road race', 'race']):
            return 'road_race'
        elif any(word in name for word in ['mtb', 'mountain bike', 'xc']):
            return 'mtb_race'
        
        # Classification based on duration and power characteristics
        elif duration < 900:  # < 15 minutes
            return 'short_effort'
        elif duration < 3600:  # < 1 hour
            return 'threshold_effort' 
        elif duration < 10800:  # < 3 hours
            return 'endurance_event'
        else:
            return 'ultra_endurance'
    
    def _identify_key_demands(self, analysis: Dict) -> List[str]:
        """Identify key physiological and training demands."""
        demands = []
        
        duration = analysis['duration_seconds']
        intensity_factor = analysis['intensity_factor']
        
        # Duration-based demands
        if duration < 300:  # < 5 minutes
            demands.append('neuromuscular_power')
            demands.append('vo2_max')
        elif duration < 1200:  # < 20 minutes
            demands.append('vo2_max')
            demands.append('lactate_threshold')
        elif duration < 3600:  # < 1 hour
            demands.append('lactate_threshold')
            demands.append('sweet_spot')
        else:
            demands.append('aerobic_endurance')
            demands.append('fat_utilization')
        
        # Intensity-based demands
        if intensity_factor > 0.95:
            demands.append('high_intensity_tolerance')
        elif intensity_factor > 0.85:
            demands.append('threshold_power')
        else:
            demands.append('aerobic_base')
        
        # Event-specific demands
        event_type = analysis['event_type']
        if event_type in ['criterium', 'road_race']:
            demands.extend(['repeatability', 'tactical_positioning', 'sprint_power'])
        elif event_type == 'time_trial':
            demands.extend(['pacing', 'aerodynamics', 'sustained_power'])
        elif event_type in ['gravel_race', 'mtb_race']:
            demands.extend(['bike_handling', 'variable_power', 'durability'])
        elif event_type in ['gran_fondo', 'ultra_endurance']:
            demands.extend(['nutrition', 'pacing', 'endurance'])
        
        return list(set(demands))  # Remove duplicates
    
    def _create_periodization_plan(self, plan_weeks: int) -> Dict:
        """Create comprehensive periodization plan with multiple phases up to 6 months."""
        phases = []
        
        if plan_weeks <= 2:
            # Very short plan - taper only
            phases.append({
                'name': 'Peak/Taper',
                'duration': plan_weeks,
                'focus': 'Race preparation and recovery',
                'emphasis': 'Reduce volume, maintain intensity, optimize readiness'
            })
            return {
                'overall_phase': 'TAPER',
                'description': 'Final preparation and taper',
                'phases': phases
            }
        
        elif plan_weeks <= 4:
            # Short plan - build + taper
            phases.append({
                'name': 'Final Build',
                'duration': plan_weeks - 1,
                'focus': 'Race-specific fitness',
                'emphasis': 'High-intensity race simulations'
            })
            phases.append({
                'name': 'Taper',
                'duration': 1,
                'focus': 'Race readiness',
                'emphasis': 'Volume reduction, intensity maintenance'
            })
            return {
                'overall_phase': 'BUILD/TAPER',
                'description': 'Final build with taper',
                'phases': phases
            }
        
        elif plan_weeks <= 8:
            # Medium plan - base + build + taper
            base_weeks = max(2, plan_weeks - 4)
            build_weeks = plan_weeks - base_weeks - 1
            
            phases.append({
                'name': 'Base Development',
                'duration': base_weeks,
                'focus': 'Aerobic foundation',
                'emphasis': 'Volume building, zone 2 endurance'
            })
            phases.append({
                'name': 'Build Phase',
                'duration': build_weeks,
                'focus': 'Race-specific intensity',
                'emphasis': 'Threshold and VO2 development'
            })
            phases.append({
                'name': 'Taper',
                'duration': 1,
                'focus': 'Race preparation',
                'emphasis': 'Volume reduction, sharpness'
            })
            return {
                'overall_phase': 'BASE/BUILD/TAPER',
                'description': 'Traditional base-build-peak progression',
                'phases': phases
            }
        
        elif plan_weeks <= 16:
            # Long plan - multiple base + build cycles + taper
            base1_weeks = 4
            build1_weeks = 3
            base2_weeks = max(3, plan_weeks - 10)  # Remaining weeks for second base
            build2_weeks = 3
            taper_weeks = 2
            
            phases.extend([
                {
                    'name': 'Base Phase 1',
                    'duration': base1_weeks,
                    'focus': 'Initial aerobic development',
                    'emphasis': 'Volume building, endurance foundation'
                },
                {
                    'name': 'Build Phase 1',
                    'duration': build1_weeks,
                    'focus': 'Initial intensity development',
                    'emphasis': 'Threshold power and lactate buffering'
                },
                {
                    'name': 'Base Phase 2',
                    'duration': base2_weeks,
                    'focus': 'Aerobic capacity expansion',
                    'emphasis': 'Higher volume endurance, tempo work'
                },
                {
                    'name': 'Build Phase 2',
                    'duration': build2_weeks,
                    'focus': 'Race-specific intensity',
                    'emphasis': 'VO2 max, neuromuscular power, race simulation'
                },
                {
                    'name': 'Peak/Taper',
                    'duration': taper_weeks,
                    'focus': 'Race preparation',
                    'emphasis': 'Volume reduction, intensity maintenance, readiness'
                }
            ])
            return {
                'overall_phase': 'MULTI-PHASE PERIODIZATION',
                'description': 'Dual base-build cycles with taper',
                'phases': phases
            }
        
        else:
            # Extended plan (up to 6 months) - triple base + build cycles + taper
            # Calculate phase durations for 17+ weeks (up to ~26 weeks = 6 months)
            
            if plan_weeks >= 24:  # 6 month approach
                base1_weeks = 6
                build1_weeks = 3
                base2_weeks = 6  
                build2_weeks = 4
                base3_weeks = max(3, plan_weeks - 18)  # Remaining for third base
                build3_weeks = 4
                taper_weeks = 2
                
                phases.extend([
                    {
                        'name': 'Base Phase 1',
                        'duration': base1_weeks,
                        'focus': 'Initial aerobic foundation',
                        'emphasis': 'Volume building, mitochondrial adaptation'
                    },
                    {
                        'name': 'Build Phase 1', 
                        'duration': build1_weeks,
                        'focus': 'Initial intensity introduction',
                        'emphasis': 'Lactate threshold development'
                    },
                    {
                        'name': 'Base Phase 2',
                        'duration': base2_weeks,
                        'focus': 'Aerobic capacity expansion',
                        'emphasis': 'Higher volume endurance, fat oxidation'
                    },
                    {
                        'name': 'Build Phase 2',
                        'duration': build2_weeks,
                        'focus': 'Intensity progression',
                        'emphasis': 'VO2 max development, threshold refinement'
                    },
                    {
                        'name': 'Base Phase 3',
                        'duration': base3_weeks,
                        'focus': 'Peak aerobic development',
                        'emphasis': 'Maximum sustainable volume, efficiency'
                    },
                    {
                        'name': 'Build Phase 3',
                        'duration': build3_weeks,
                        'focus': 'Race-specific preparation',
                        'emphasis': 'Neuromuscular power, race simulations, tapering'
                    },
                    {
                        'name': 'Peak/Taper',
                        'duration': taper_weeks,
                        'focus': 'Race readiness optimization',
                        'emphasis': 'Volume reduction, intensity maintenance, mental preparation'
                    }
                ])
                return {
                    'overall_phase': 'COMPREHENSIVE PERIODIZATION',
                    'description': 'Triple base-build cycles with comprehensive taper',
                    'phases': phases
                }
            
            else:  # 17-23 weeks
                base1_weeks = 5
                build1_weeks = 3
                base2_weeks = 5
                build2_weeks = 4
                base3_weeks = max(2, plan_weeks - 14) # Remaining weeks
                build3_weeks = 3
                taper_weeks = 2
                
                phases.extend([
                    {
                        'name': 'Base Phase 1',
                        'duration': base1_weeks,
                        'focus': 'Aerobic foundation building',
                        'emphasis': 'Volume progression, endurance adaptation'
                    },
                    {
                        'name': 'Build Phase 1',
                        'duration': build1_weeks,
                        'focus': 'Initial intensity work',
                        'emphasis': 'Threshold power development'
                    },
                    {
                        'name': 'Base Phase 2',
                        'duration': base2_weeks,
                        'focus': 'Aerobic capacity building',
                        'emphasis': 'Increased endurance volume, tempo work'
                    },
                    {
                        'name': 'Build Phase 2',
                        'duration': build2_weeks,
                        'focus': 'Advanced intensity development',
                        'emphasis': 'VO2 max, lactate buffering'
                    },
                    {
                        'name': 'Base Phase 3',
                        'duration': base3_weeks,
                        'focus': 'Final aerobic development',
                        'emphasis': 'Peak volume, efficiency optimization'
                    },
                    {
                        'name': 'Build Phase 3',
                        'duration': build3_weeks,
                        'focus': 'Race-specific intensity',
                        'emphasis': 'Race simulations, neuromuscular development'
                    },
                    {
                        'name': 'Peak/Taper',
                        'duration': taper_weeks,
                        'focus': 'Race preparation',
                        'emphasis': 'Volume reduction, readiness optimization'
                    }
                ])
                return {
                    'overall_phase': 'EXTENDED PERIODIZATION',
                    'description': 'Extended triple base-build progression with taper',
                    'phases': phases
                }
    
    def get_claude_performance_analysis(self, performance_analysis: Dict) -> str:
        """Get Claude AI analysis of performance demands and training targets."""
        print("[CLAUDE] Analyzing performance demands with Claude AI...")
        
        # Prepare data for Claude
        claude_prompt = f"""
As an elite cycling coach with expertise in exercise physiology, power analysis, and periodization, analyze this race/workout performance data in sophisticated detail and provide specific training recommendations to reliably reproduce this exact performance level.

You have access to detailed elevation profile data and power effort analysis. Use this information to create highly specific, data-driven training recommendations.

EVENT ANALYSIS:
Event: {performance_analysis['event_name']}
Date: {performance_analysis['event_date']}
Type: {performance_analysis['event_type']}
Duration: {performance_analysis['duration_formatted']} ({performance_analysis['duration_seconds']}s)
Distance: {performance_analysis['distance_miles']} miles ({performance_analysis['distance_km']} km)
Elevation: {performance_analysis['elevation_gain_ft']} ft ({performance_analysis['elevation_gain_m']} m)

POWER METRICS:
Average Power: {performance_analysis['average_power']}W
Weighted Power: {performance_analysis['weighted_power']}W
Training Load: {performance_analysis['training_load']} TSS
Intensity Factor: {performance_analysis['intensity_factor']:.3f}
Power-to-Weight: {performance_analysis['power_to_weight']} W/kg
FTP at time: {performance_analysis['ftp_at_time']}W

PHYSIOLOGICAL DATA:
Average HR: {performance_analysis['average_hr']} bpm
Max HR: {performance_analysis['max_hr']} bpm
Average Cadence: {performance_analysis['avg_cadence']} rpm
Feel: {performance_analysis['feel']}/5 (1=best, 5=worst)
RPE: {performance_analysis['rpe']}/10

KEY POWER CURVE POINTS:
{json.dumps(performance_analysis['power_curve_key_durations'], indent=2)}

ELEVATION PROFILE SUMMARY:
{json.dumps(performance_analysis['elevation_profile_summary'], indent=2)}

POWER EFFORT SUMMARY (relative to FTP):
{json.dumps(performance_analysis['power_effort_summary'], indent=2)}

IDENTIFIED DEMANDS:
{', '.join(performance_analysis['key_demands'])}

COACHING REQUEST:
Based on this performance analysis, provide a comprehensive training plan including:

1. PERFORMANCE TARGETS:
   - Specific power targets to meet or exceed this performance
   - Key training zones and target watts for intervals
   - Weekly training load (TSS) recommendations

2. PERIODIZATION STRUCTURE:
   The training plan will use multiple phases:
   - Base phases: Focus on aerobic development, volume building, mitochondrial adaptation
   - Build phases: Progressive intensity development, threshold and VO2 work
   - Taper phase: Volume reduction while maintaining intensity
   Please provide specific guidance for each phase type

3. WEEKLY TRAINING STRUCTURE:
   CRITICAL TRAINING SCHEDULE CONSTRAINTS:
   - Training days are FIXED: Tuesday, Wednesday, Thursday, Saturday, Sunday (5 days/week)
   - Saturday is the LONG WORKOUT day (ideal for race simulations, endurance rides, hill repeats)
   - Monday and Friday are REST DAYS (no training)
   - Weekly progression pattern: 2 weeks progressive load + 1 week recovery (2:1 pattern)
   - Provide specific workout assignments for each training day
   - Weekly volume targets (hours and TSS)
   - Recovery week protocols (reduced volume/intensity)

4. SPECIFIC WORKOUTS:
   - Base phase workouts: Zone 2 endurance, tempo, aerobic capacity
   - Build phase workouts: Threshold intervals, VO2 max, race-specific
   - Taper workouts: Intensity maintenance with reduced volume
   - Testing protocols to track fitness development

5. PHYSIOLOGICAL ANALYSIS:
   - Analyze the metabolic demands based on intensity factor, duration, and power curve data
   - Evaluate aerobic vs anaerobic contributions to performance
   - Assess neuromuscular, cardiovascular, and metabolic stress patterns
   - Identify limiting physiological factors for this specific performance

6. MIMIC THE RACE DEMANDS:
   - Design progressive training that precisely mimics the elevation profile and power demands
   - Create specific hill repeat sessions targeting the exact climb sizes identified
   - Develop sustained efforts matching the longest continuous >=90%/100% FTP efforts
   - Build workouts that replicate the exact time-in-zones distribution
   - Progress these demands through Base/Build/Taper phases

7. ADVANCED TRAINING PRESCRIPTION:
   STRUCTURE WORKOUTS FOR THE SPECIFIC SCHEDULE:
   - Tuesday: Mid-week quality session (threshold, VO2, intervals)
   - Wednesday: Recovery or aerobic base workout
   - Thursday: Another quality session (different from Tuesday)
   - Saturday: LONG WORKOUT DAY (race simulations, endurance, hill repeats, longest sessions)
   - Sunday: Endurance or recovery depending on Saturday intensity
   - Include 2:1 progression: Week 1 & 2 build load, Week 3 recovery
   - Provide exact power targets, durations, and recovery for each day
   - Design Saturday workouts to match elevation and power profiles from the race

8. PERFORMANCE MAINTENANCE:
   - Monitor key fitness markers (lactate threshold, VO2max, neuromuscular power)
   - Establish performance benchmarks and testing protocols
   - Identify warning signs of overreaching or undertraining
   - Develop comprehensive race preparation strategies

Provide a structured training plan that will allow the athlete to:
- Reliably reproduce this exact performance
- Build the fitness foundation needed to sustain this power output
- Peak appropriately for the target event

IMPORTANT FORMATTING REQUEST:
Provide a detailed week-by-week breakdown showing:
- Week 1 (Progressive): Specific workouts for Tue/Wed/Thu/Sat/Sun
- Week 2 (Progressive): Increased load for Tue/Wed/Thu/Sat/Sun  
- Week 3 (Recovery): Reduced load for Tue/Wed/Thu/Sat/Sun
- Continue this 2:1 pattern throughout the plan
- Saturday workouts should be the longest and most race-specific
- Include exact power targets, durations, and TSS for each workout

Use imperial units (miles, feet) when discussing distances and elevations.
Never suggest using default or fallback power values - base all recommendations on the actual performance data provided.
Be specific with power zones, workout durations, and weekly structure.
"""

        try:
            headers = {
                'Content-Type': 'application/json',
                'x-api-key': self.anthropic_api_key,
                'anthropic-version': '2023-06-01'
            }
            
            # Debug: verify headers before API call
            print("[DEBUG] Claude API call preparation:")
            print(f"   URL: {self.claude_api_url}")
            print(f"   API Key ending: ...{self.anthropic_api_key[-4:]}")
            print(f"   Content-Type: {headers['Content-Type']}")
            print(f"   Anthropic-Version: {headers['anthropic-version']}")
            
            data = {
                'model': 'claude-sonnet-4-20250514',
                'max_tokens': 4096,
                'messages': [
                    {
                        'role': 'user',
                        'content': claude_prompt
                    }
                ]
            }
            
            print(f"[DEBUG] Making POST request with {len(str(data))} character payload...")
            response = requests.post(self.claude_api_url, headers=headers, json=data)
            
            print(f"[DEBUG] Response status: {response.status_code}")
            if response.status_code != 200:
                print(f"[DEBUG] Response headers: {dict(response.headers)}")
                print(f"[DEBUG] Response body: {response.text[:500]}...")
            
            response.raise_for_status()
            
            result = response.json()
            analysis = result['content'][0]['text']
            
            print("[SUCCESS] Claude AI analysis complete")
            return analysis
            
        except requests.RequestException as e:
            print(f"[ERROR] Claude API request failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"[ERROR] Response status: {e.response.status_code}")
                print(f"[ERROR] Response text: {e.response.text[:200]}...")
            return "Claude analysis unavailable - API request failed"
        except Exception as e:
            print(f"[ERROR] Unexpected error with Claude: {e}")
            return "Claude analysis unavailable - unexpected error"
    
    def create_targeted_training_plan(self, performance_analysis: Dict, claude_analysis: str, 
                                    plan_weeks: int = 12, start_date: str = None, race_date: str = None) -> Dict:
        """Create a targeted training plan based on Claude AI analysis."""
        print(f"[PLANNING] Creating {plan_weeks}-week training plan...")
        
        # Set start date for planning
        if not start_date:
            start_date = datetime.now().strftime('%Y-%m-%d')
            
        print(f"[PLANNING] Plan starts: {start_date}")
        
        # Calculate target race date (end of plan)
        plan_start = datetime.strptime(start_date, '%Y-%m-%d')
        
        if race_date:
            target_race_str = race_date
            target_race_date = datetime.strptime(race_date, '%Y-%m-%d')
            # Calculate actual plan weeks from start to race date
            plan_weeks = (target_race_date - plan_start).days // 7
            print(f"[PLANNING] Using specified race date: {race_date} ({plan_weeks} weeks from start)")
        else:
            target_race_date = plan_start + timedelta(weeks=plan_weeks)
            target_race_str = target_race_date.strftime('%Y-%m-%d')
        
        print(f"[PLANNING] Target performance date: {target_race_str}")
        
        # Comprehensive periodization plan based on duration
        periodization_plan = self._create_periodization_plan(plan_weeks)
        phase = periodization_plan['overall_phase']
        phase_description = periodization_plan['description']
        training_phases = periodization_plan['phases']
        
        # Target same power as original performance (no improvement assumption)
        target_power = performance_analysis['weighted_power']
        
        # Create the training plan structure
        training_plan = {
            'target_event': performance_analysis['event_name'],
            'original_date': performance_analysis['event_date'],
            'target_date': target_race_str,
            'plan_duration_weeks': plan_weeks,
            'start_date': start_date,
            'training_phase': phase,
            'phase_description': phase_description,
            
            'performance_targets': {
                'target_average_power': performance_analysis['average_power'],
                'target_weighted_power': target_power,
                'target_training_load': performance_analysis['training_load'],
                'target_duration': performance_analysis['duration_seconds'],
                'performance_goal': 'Maintain and reliably reproduce this performance',
                'current_ftp': self.athlete_ftp if self.athlete_ftp else 'Unknown'
            },
            
            'event_characteristics': {
                'event_type': performance_analysis['event_type'],
                'key_demands': performance_analysis['key_demands'],
                'duration_formatted': performance_analysis['duration_formatted'],
                'intensity_factor': performance_analysis['intensity_factor']
            },
            
            'claude_training_plan': claude_analysis,
            'periodization_plan': training_phases,
            
            'imperial_measurements': {
                'target_distance': performance_analysis['distance_miles'],
                'target_elevation': performance_analysis['elevation_gain_ft']
            },
            
            'power_curve_targets': performance_analysis.get('power_curve_key_durations', {})
        }
        
        print(f"[SUCCESS] Training plan structure created")
        print(f"   Target Power: {target_power}W (maintain current performance)")
        print(f"   Overall Approach: {phase} - {phase_description}")
        print(f"   Training Phases: {len(training_phases)} phases over {plan_weeks} weeks")
        print(f"   Key Demands: {', '.join(performance_analysis['key_demands'][:3])}...")
        
        return training_plan
    
    def save_complete_analysis(self, target_date: str, performance_analysis: Dict, 
                             claude_analysis: str, training_plan: Dict) -> str:
        """Save the complete analysis and training plan to file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"race_targeted_plan_{target_date.replace('-', '')}_{timestamp}.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("# Race-Targeted Training Plan\n")
            f.write("=" * 50 + "\n\n")
            
            # Event Analysis
            f.write("## Target Event Analysis\n")
            f.write(f"**Event:** {performance_analysis['event_name']}\n")
            f.write(f"**Date:** {performance_analysis['event_date']}\n")
            f.write(f"**Type:** {performance_analysis['event_type']}\n")
            f.write(f"**Duration:** {performance_analysis['duration_formatted']}\n")
            f.write(f"**Distance:** {performance_analysis['distance_miles']} miles\n")
            f.write(f"**Elevation:** {performance_analysis['elevation_gain_ft']} ft\n\n")
            
            # Performance Metrics
            f.write("## Performance Metrics\n")
            f.write(f"- **Average Power:** {performance_analysis['average_power']}W\n")
            f.write(f"- **Weighted Power:** {performance_analysis['weighted_power']}W\n")
            f.write(f"- **Training Load:** {performance_analysis['training_load']} TSS\n")
            f.write(f"- **Intensity Factor:** {performance_analysis['intensity_factor']:.3f}\n")
            f.write(f"- **Power-to-Weight:** {performance_analysis['power_to_weight']} W/kg\n")
            f.write(f"- **Average HR:** {performance_analysis['average_hr']} bpm\n\n")
            
            # Key Demands
            f.write("## Key Training Demands\n")
            for demand in performance_analysis['key_demands']:
                f.write(f"- {demand.replace('_', ' ').title()}\n")
            f.write("\n")
            
            # Claude Analysis
            f.write("## Claude AI Coaching Analysis\n")
            f.write(claude_analysis)
            f.write("\n\n")
            
            # Training Plan
            f.write("## Training Plan Overview\n")
            f.write(f"**Plan Duration:** {training_plan['plan_duration_weeks']} weeks\n")
            f.write(f"**Start Date:** {training_plan['start_date']}\n")
            f.write(f"**Target Date:** {training_plan['target_date']}\n")
            f.write(f"**Training Phase:** {training_plan['training_phase']}\n")
            f.write(f"**Performance Goal:** {training_plan['performance_targets']['performance_goal']}\n\n")
            
            f.write("### Performance Targets\n")
            targets = training_plan['performance_targets']
            f.write(f"- **Target Average Power:** {targets['target_average_power']}W\n")
            f.write(f"- **Target Weighted Power:** {targets['target_weighted_power']}W\n")
            f.write(f"- **Target Training Load:** {targets['target_training_load']} TSS\n")
            f.write(f"- **Target Duration:** {self._format_duration(targets['target_duration'])}\n")
            f.write(f"- **Current FTP:** {targets['current_ftp']}W\n\n")
            
            # Periodization Plan
            f.write("### Periodization Plan\n")
            if 'periodization_plan' in training_plan:
                for i, phase in enumerate(training_plan['periodization_plan'], 1):
                    f.write(f"**Phase {i}: {phase['name']}** ({phase['duration']} weeks)\n")
                    f.write(f"- Focus: {phase['focus']}\n")
                    f.write(f"- Training Emphasis: {phase['emphasis']}\n\n")
            else:
                f.write(f"Single phase approach: {training_plan['training_phase']}\n\n")
            
            # Claude Training Plan Details
            f.write("## Detailed Training Plan\n")
            f.write(training_plan['claude_training_plan'])
            f.write("\n\n")
            
            # Metadata
            f.write("---\n")
            f.write(f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
            f.write("*Race-Targeted Training Planner - AI Intervals Coach*\n")
        
        return filename
    
    def run_complete_analysis(self, target_date: str, event_type: str = None, 
                            plan_weeks: int = 12, start_date: str = None, race_date: str = None) -> bool:
        """Run the complete race-targeted analysis and planning workflow."""
        print("🎯 RACE-TARGETED TRAINING PLANNER")
        print("=" * 50)
        print(f"Target Date: {target_date}")
        if event_type:
            print(f"Event Type Filter: {event_type}")
        if race_date:
            print(f"Plan Start: {start_date or 'today'}")
            print(f"Target Race Date: {race_date}")
        else:
            print(f"Training Plan: {plan_weeks} weeks")
            if start_date:
                print(f"Plan Start: {start_date}")
        print()
        
        # Step 1: Find target activities
        activities = self.find_activities_on_date(target_date, event_type)
        if not activities:
            print("[ERROR] No matching activities found on target date")
            return False
        
        # Use first activity if multiple found
        target_activity = activities[0]
        if len(activities) > 1:
            print(f"[INFO] Multiple activities found, analyzing: {target_activity['name']}")
        
        # Step 2: Get detailed activity analysis
        activity_data = self.get_activity_detailed_analysis(target_activity['id'])
        if not activity_data:
            print("[ERROR] Could not fetch detailed activity data")
            return False
        
        # Step 3: Analyze performance demands
        performance_analysis = self.analyze_performance_demands(activity_data)
        if not performance_analysis:
            print("[ERROR] Could not analyze performance demands")
            return False
        
        # Step 4: Get Claude AI analysis
        claude_analysis = self.get_claude_performance_analysis(performance_analysis)
        
        # Step 5: Create targeted training plan
        training_plan = self.create_targeted_training_plan(
            performance_analysis, claude_analysis, plan_weeks, start_date, race_date
        )
        if not training_plan:
            print("[ERROR] Could not create training plan")
            return False
        
        # Step 6: Save complete analysis
        filename = self.save_complete_analysis(
            target_date, performance_analysis, claude_analysis, training_plan
        )
        
        # Display summary
        print("\n" + "=" * 50)
        print("🏁 ANALYSIS COMPLETE")
        print("=" * 50)
        print(f"Target Event: {performance_analysis['event_name']}")
        print(f"Target Power: {training_plan['performance_targets']['target_weighted_power']}W (maintain performance)")
        if race_date:
            print(f"Plan Duration: {training_plan['plan_duration_weeks']} weeks (Start: {training_plan['start_date']} → Race: {race_date})")
        else:
            print(f"Plan Duration: {plan_weeks} weeks")
        print(f"Key Demands: {', '.join(performance_analysis['key_demands'][:3])}")
        print(f"\n📋 Complete analysis saved to: {filename}")
        print(f"🚴 Ready to train for {performance_analysis['event_type'].replace('_', ' ').title()} performance!")
        
        return True

def get_user_input():
    """Get interactive input from user for race planning."""
    print("🎯 RACE-TARGETED TRAINING PLANNER")
    print("=" * 50)
    print("Let's set up your training plan with interactive prompts.\n")
    
    # 1. Get race date (target event) - FIRST
    while True:
        race_date_input = input("1️⃣ Enter your target race/event date (YYYY-MM-DD): ")
        try:
            race_date_obj = datetime.strptime(race_date_input, '%Y-%m-%d')
            race_date = race_date_input
            break
        except ValueError:
            print("❌ Invalid date format. Please use YYYY-MM-DD (e.g., 2026-04-26)\n")
    
    # 2. Get target workout date (past activity to analyze) - SECOND
    while True:
        target_date = input("2️⃣ Enter the date of a past workout/race to analyze (YYYY-MM-DD): ")
        try:
            target_date_obj = datetime.strptime(target_date, '%Y-%m-%d')
            # Validate it's in the past
            if target_date_obj >= datetime.now():
                print("⚠️  Warning: This should be a date with an existing workout/race in your Intervals.icu account.")
            break
        except ValueError:
            print("❌ Invalid date format. Please use YYYY-MM-DD (e.g., 2024-05-15)\n")
    
    # 3. Get start date for training plan - THIRD
    while True:
        start_date_input = input("3️⃣ Enter training plan start date (YYYY-MM-DD) [press Enter for today]: ")
        if not start_date_input:
            start_date = datetime.now().strftime('%Y-%m-%d')
            start_date_obj = datetime.now()
            break
        try:
            start_date_obj = datetime.strptime(start_date_input, '%Y-%m-%d')
            start_date = start_date_input
            break
        except ValueError:
            print("❌ Invalid date format. Please use YYYY-MM-DD or press Enter for today\n")
    
    # Validate that race date is after start date
    if race_date_obj <= start_date_obj:
        print(f"❌ ERROR: Race date ({race_date}) must be after start date ({start_date})")
        return None
    
    # Optional: Get event type filter
    event_type = input("Enter event type filter (race, workout, tt, etc.) [press Enter to skip]: ")
    if not event_type:
        event_type = None
    
    # Calculate plan weeks
    plan_weeks = (race_date_obj - start_date_obj).days // 7
    
    print(f"\n📋 PLAN SUMMARY:")
    print(f"   Target Workout: {target_date}")
    print(f"   Training Start: {start_date}")
    print(f"   Target Race: {race_date}")
    print(f"   Plan Duration: {plan_weeks} weeks")
    if event_type:
        print(f"   Event Filter: {event_type}")
    print()
    
    confirm = input("Proceed with this plan? (y/n): ")
    if confirm.lower() not in ['y', 'yes']:
        print("❌ Plan cancelled.")
        return None
        
    return {
        'target_date': target_date,
        'start_date': start_date,
        'race_date': race_date,
        'event_type': event_type,
        'plan_weeks': plan_weeks
    }

def main():
    parser = argparse.ArgumentParser(
        description='Race-Targeted Training Planner - Analyze past performance and create targeted training plans',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python race_targeted_planner.py --target-date 2025-04-27
  python race_targeted_planner.py --target-date 2025-04-27 --event-type ride --plan-weeks 16
  python race_targeted_planner.py --target-date 2025-04-27 --start-date 2025-10-01 --race-date 2025-12-15
  python race_targeted_planner.py --interactive  # Use interactive prompts

Features:
  • Analyzes specific workout/race performance from Intervals.icu
  • Uses Claude AI for intelligent coaching analysis
  • Creates periodized training plans to meet or exceed target performance
  • Uses 84-day power curves (never default values)
  • Imperial units preferred for distances/elevations
        """
    )
    
    parser.add_argument('--target-date', 
                       help='Date of target workout/race to analyze (YYYY-MM-DD)')
    parser.add_argument('--event-type', 
                       help='Filter activities by type (race, workout, tt, etc.)')
    parser.add_argument('--plan-weeks', type=int, default=12,
                       help='Duration of training plan in weeks (default: 12)')
    parser.add_argument('--start-date',
                       help='Start date for training plan (YYYY-MM-DD), default: today')
    parser.add_argument('--race-date',
                       help='Target race/event date (YYYY-MM-DD) - overrides plan-weeks')
    parser.add_argument('--interactive', action='store_true',
                       help='Use interactive prompts to get dates and settings')
    parser.add_argument('--intervals-key', 
                       help='Intervals.icu API key (overrides env var)')
    parser.add_argument('--claude-key',
                       help='Anthropic/Claude API key (overrides env var)')
    
    args = parser.parse_args()
    
    # Check if we should use interactive mode
    if args.interactive or not args.target_date:
        user_input = get_user_input()
        if not user_input:
            sys.exit(1)
            
        # Override args with user input
        args.target_date = user_input['target_date']
        args.start_date = user_input['start_date']
        args.race_date = user_input['race_date']
        args.event_type = user_input['event_type']
        args.plan_weeks = user_input['plan_weeks']
    elif not args.target_date:
        parser.print_help()
        print("\n❌ ERROR: --target-date is required (or use --interactive)")
        sys.exit(1)
    
    # Get API keys
    intervals_key = args.intervals_key or os.getenv('INTERVALS_API_KEY')
    claude_key = args.claude_key or os.getenv('ANTHROPIC_API_KEY')
    
    if not intervals_key:
        print("[ERROR] Intervals.icu API key required")
        print("Set INTERVALS_API_KEY env var or use --intervals-key")
        print("Get your key from: https://intervals.icu/settings")
        sys.exit(1)
    
    if not claude_key:
        print("[ERROR] Claude/Anthropic API key required") 
        print("Set ANTHROPIC_API_KEY env var or use --claude-key")
        print("Get your key from: https://console.anthropic.com/")
        sys.exit(1)
    
    # Validate dates (only if not using interactive mode - interactive mode validates internally)
    if not args.interactive:
        try:
            datetime.strptime(args.target_date, '%Y-%m-%d')
        except ValueError:
            print(f"[ERROR] Invalid target date format: {args.target_date}")
            print("Use YYYY-MM-DD format")
            sys.exit(1)
        
        if args.start_date:
            try:
                datetime.strptime(args.start_date, '%Y-%m-%d')
            except ValueError:
                print(f"[ERROR] Invalid start date format: {args.start_date}")
                print("Use YYYY-MM-DD format")
                sys.exit(1)
        
        if args.race_date:
            try:
                datetime.strptime(args.race_date, '%Y-%m-%d')
            except ValueError:
                print(f"[ERROR] Invalid race date format: {args.race_date}")
                print("Use YYYY-MM-DD format")
                sys.exit(1)
            
            # Validate that race date is after start date
            start_date_for_validation = args.start_date or datetime.now().strftime('%Y-%m-%d')
            if datetime.strptime(args.race_date, '%Y-%m-%d') <= datetime.strptime(start_date_for_validation, '%Y-%m-%d'):
                print(f"[ERROR] Race date must be after start date")
                print(f"Start: {start_date_for_validation}, Race: {args.race_date}")
                sys.exit(1)
    
    # Run analysis
    planner = RaceTargetedPlanner(intervals_key, claude_key)
    success = planner.run_complete_analysis(
        args.target_date, args.event_type, args.plan_weeks, args.start_date, args.race_date
    )
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()