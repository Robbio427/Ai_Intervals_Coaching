#!/usr/bin/env python3
"""
Master Claude AI Intervals Coach with Advanced Training Analysis
Unified system that combines ALL analysis components through Claude AI:
- Claude AI workout analysis
- Comment-aware analysis
- Advanced workout adjustments
- Rule-based coaching insights
- Fitness trend analysis
- Advanced Training Analysis via Intervals.icu
- Power Duration Curve Analysis
- Capacity vs Power Balance Assessment
- Scientific Training Zone Calculations

Based on advanced training analysis:
- Power duration curve testing protocols
- Capacity vs power balance assessment
- LT1/LT2 based training zones
- advanced periodization approach

Powered by Intervals.icu athlete data

Usage:
    python master_claude_coach.py [--activity-id ID] [--date YYYY-MM-DD] [--enable-tim-cusick]
"""

import requests
import json
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import argparse

# Use direct HTTP requests for Python 3.6 compatibility instead of anthropic library
HAS_ANTHROPIC = True  # We'll use requests directly

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Periodization Planner"))

try:
    from ai_intervals_coach import IntervalsClient
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("[WARNING]  Some imports not available - basic functionality will still work")

# Advanced periodization module (optional)
try:
    from unified_periodization import UnifiedPeriodization, TrainingPhase, EventType, PeriodizationPhilosophy
    ADVANCED_PERIODIZATION_AVAILABLE = True
    print("[INTERVALS] Advanced periodization module available")
except ImportError:
    ADVANCED_PERIODIZATION_AVAILABLE = False
    print("[INTERVALS] Using standard training analysis")
    # Define fallback classes for standard analysis
    class TrainingPhase:
        BASE_1 = 'base_1'
        BASE_2 = 'base_2'
        BASE_3 = 'base_3'
        BUILD_1 = 'build_1'
        BUILD_2 = 'build_2'
        PEAK = 'peak'
        RACE = 'race'
        TAPER = 'taper'
        RECOVERY = 'recovery'
    
    class EventType:
        RACE = 'race'
        EVENT = 'event'
    
    class PeriodizationPhilosophy:
        HYBRID = 'hybrid'
        POLARIZED = 'polarized'
        THRESHOLD = 'threshold'

class MasterClaudeCoach:
    """Unified Claude AI coach with advanced training analysis via Intervals.icu.

    Combines traditional AI coaching with advanced evidence-based approach:
    - Power duration curve analysis
    - Capacity vs power balance assessment
    - LT1/LT2 based training zones
    - advanced periodization methodology

    Powered by Intervals.icu athlete data
    """

    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0", enable_advanced_periodization: bool = True):
        self.intervals_api_key = intervals_api_key
        self.anthropic_api_key = anthropic_api_key
        self.athlete_id = athlete_id
        self.base_url = "https://intervals.icu/api/v1"
        self.auth = ("API_KEY", intervals_api_key)
        # Use direct HTTP requests for Python 3.6 compatibility
        self.claude_api_url = "https://api.anthropic.com/v1/messages"
        self.ftp = 275  # Your FTP - will be updated from profile

        # Initialize client if available
        try:
            self.client = IntervalsClient()
        except:
            self.client = None

        # Initialize advanced training methodology system
        self.advanced_periodization_enabled = enable_advanced_periodization and ADVANCED_PERIODIZATION_AVAILABLE
        self.intervals_analytics = None
        self.power_curve_84d = None
        self.capacity_power_assessment = None
        self.current_training_phase = TrainingPhase.BASE_2  # Default

        if self.advanced_periodization_enabled:
            try:
                self._initialize_advanced_periodization_analysis()
            except Exception as e:
                print(f"[INTERVALS] advanced initialization failed: {e}")
                print("[INTERVALS] Falling back to standard training zone analysis")
                self.advanced_periodization_enabled = False
        else:
            print("[INTERVALS] Using standard training zone analysis")
    
    def get_comprehensive_workout_data(self, activity_id: Optional[str] = None) -> Dict:
        """Fetch ALL workout data for comprehensive analysis."""
        
        print("[UPDATE] Fetching comprehensive workout data...")
        
        # 1. Get main activity
        if activity_id:
            activity = self.get_activity_by_id(activity_id)
        else:
            activity = self.get_latest_activity()
        
        if not activity:
            return None
            
        print(f"[SUCCESS] Found workout: {activity['name']}")
        
        # 2. Get detailed activity data
        activity_details = self.get_activity_details(activity['id'])
        
        # 3. Get athlete profile
        athlete_profile = self.get_athlete_profile()
        
        # 4. Get recent fitness data (30 days)
        fitness_data = self.get_recent_fitness_data()
        
        # 5. Get prescribed workout if available
        prescribed_workout = None
        if activity.get('paired_event_id'):
            prescribed_workout = self.get_prescribed_workout(activity['paired_event_id'])
        
        # 6. Get recent activities for context (last 7 days)
        recent_activities = self.get_recent_activities_context()
        
        # 7. Get planned workouts (next 3 days)
        planned_workouts = self.get_planned_workouts()
        
        # 8. Analyze comments/description
        comment_analysis = self.analyze_workout_comments(
            activity_details.get('description', '') or activity.get('description', '')
        )
        
        # 9. Calculate rule-based coaching insights
        coaching_insights = self.calculate_coaching_insights(activity, activity_details)
        
        # 10. Generate workout adjustments
        workout_adjustments = self.generate_workout_adjustments(activity, activity_details, comment_analysis)
        
        # 11. Analyze work interval compliance
        interval_compliance = self.analyze_work_interval_compliance(activity, prescribed_workout)
        
        # 12. Get upcoming races - CRITICAL for race preparation!
        print("[RACE] Checking for upcoming races...")
        upcoming_races = self.get_upcoming_races(days_ahead=90)
        
        if upcoming_races:
            print(f"\n[TARGET] RACE-FOCUSED ANALYSIS ENABLED!")
            for race in upcoming_races[:2]:
                race_date = race.get('start_date_local', '')[:10]
                race_name = race.get('name', 'Unnamed Event')
                try:
                    race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                    days_until = (race_datetime - datetime.now()).days
                    print(f"   [RACE] {race_name} - {days_until} days away")
                except:
                    print(f"   [RACE] {race_name} - {race_date}")
        else:
            print("   No upcoming races detected - general training focus")
        
        return {
            'activity': activity,
            'activity_details': activity_details,
            'athlete_profile': athlete_profile,
            'fitness_data': fitness_data,
            'prescribed_workout': prescribed_workout,
            'recent_activities': recent_activities,
            'planned_workouts': planned_workouts,
            'comment_analysis': comment_analysis,
            'coaching_insights': coaching_insights,
            'workout_adjustments': workout_adjustments,
            'interval_compliance': interval_compliance,  # NEW: Work interval comparison
            'upcoming_races': upcoming_races  # NEW: Race context for periodization
        }
    
    def get_activity_by_id(self, activity_id: str) -> Optional[Dict]:
        """Get specific activity by ID."""
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities/{activity_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            activities = response.json()
            return activities[0] if activities else None
        except requests.RequestException as e:
            print(f"Error fetching activity {activity_id}: {e}")
            return None
    
    def get_latest_activity(self, days_back: int = 7) -> Optional[Dict]:
        """Get the most recent activity."""
        oldest = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities"
        params = {"limit": 1, "oldest": oldest}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            activities = response.json()
            return activities[0] if activities else None
        except requests.RequestException as e:
            print(f"Error fetching activities: {e}")
            return None
    
    def get_activity_details(self, activity_id: str) -> Optional[Dict]:
        """Get detailed activity data."""
        if self.client:
            try:
                return self.client._make_request(f'activity/{activity_id}')
            except:
                pass
        
        # Fallback to direct API call
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities/{activity_id}/streams"
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except:
            return {}
    
    def get_athlete_profile(self) -> Optional[Dict]:
        """Get athlete profile."""
        url = f"{self.base_url}/athlete/{self.athlete_id}"
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching athlete profile: {e}")
            return None
    
    def get_recent_fitness_data(self) -> Optional[List[Dict]]:
        """Get recent fitness metrics (CTL/ATL/TSB)."""
        oldest = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        newest = datetime.now().strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/wellness"
        params = {"oldest": oldest, "newest": newest}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching fitness data: {e}")
            return None
    
    def get_upcoming_races(self, days_ahead: int = 90) -> Optional[List[Dict]]:
        """Get upcoming races and events from intervals.icu"""
        today = datetime.now().strftime("%Y-%m-%d")
        future = (datetime.now() + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/events"
        params = {"oldest": today, "newest": future}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            events = response.json()
            
            # Filter for race events with A/B/C priority differentiation
            races = []
            a_races = []  # A priority races (deserve full taper)
            b_races = []  # B priority races (consider but don't taper)
            c_races = []  # C priority races (minimal consideration)
            other_events = []  # Race-like events
            
            for event in events:
                event_type = event.get('category', '').upper()
                event_name = event.get('name', '').lower()
                
                # Categorize races by priority level
                if event_type == 'RACE_A':
                    event['race_priority'] = 'A'
                    a_races.append(event)
                elif event_type == 'RACE_B':
                    event['race_priority'] = 'B'
                    b_races.append(event)
                elif event_type == 'RACE_C':
                    event['race_priority'] = 'C'
                    c_races.append(event)
                elif event_type == 'RACE':  # Generic race - assume A priority
                    event['race_priority'] = 'A'
                    a_races.append(event)
                # Race-like events (no priority, just awareness)
                elif (event_type in ['EVENT', 'NOTE'] and 
                      any(race_word in event_name for race_word in 
                          ['race', 'fondo', 'century', 'gran fondo', 'gravel race', 'criterium', 
                           'time trial', 'triathlon', 'cyclocross', 'mountain bike race'])):
                    event['race_priority'] = 'Event'
                    other_events.append(event)
                # Race preparation workouts
                elif (event_type == 'WORKOUT' and 
                      any(race_phrase in event_name for race_phrase in 
                          ['race simulation', 'race rehearsal', 'race prep', 'a-race', 
                           'race day preparation', 'event simulation'])):
                    event['race_priority'] = 'Prep'
                    other_events.append(event)
            
            # Combine with priority: A races first (get full taper), then B, then C, then events
            races = a_races + b_races + c_races + other_events
            
            return races if races else None
        except requests.RequestException as e:
            print(f"Error fetching upcoming events: {e}")
            return None
    
    def get_prescribed_workout(self, event_id: int) -> Optional[Dict]:
        """Get prescribed workout details."""
        url = f"{self.base_url}/athlete/{self.athlete_id}/events/{event_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching prescribed workout: {e}")
            return None
    
    def get_recent_activities_context(self, days_back: int = 7) -> List[Dict]:
        """Get recent activities for context."""
        oldest = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities"
        params = {"limit": 10, "oldest": oldest}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching recent activities: {e}")
            return []
    
    def get_planned_workouts(self, days_ahead: int = 3) -> List[Dict]:
        """Get planned workouts for next few days."""
        today = datetime.now().strftime("%Y-%m-%d")
        future = (datetime.now() + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/events"
        params = {"oldest": today, "newest": future}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            events = response.json()
            return [e for e in events if e.get('category') == 'WORKOUT']
        except requests.RequestException as e:
            print(f"Error fetching planned workouts: {e}")
            return []
    
    def analyze_workout_comments(self, comment_text: str) -> Dict:
        """Analyze workout comments for sentiment and insights."""
        
        if not comment_text or comment_text.strip() == '':
            return {
                'has_comments': False,
                'sentiment_score': 0,
                'fatigue_indicators': [],
                'recovery_indicators': [],
                'performance_notes': []
            }
        
        comment_lower = comment_text.lower()
        
        # Sentiment keywords
        positive_keywords = ['excellent', 'amazing', 'fantastic', 'perfect', 'strong', 'good', 'great', 'solid', 'felt good', 'smooth', 'easy', 'comfortable']
        negative_keywords = ['terrible', 'awful', 'horrible', 'struggled', 'hard', 'difficult', 'tough', 'heavy legs', 'tired', 'fatigued', 'sore', 'tight', 'sluggish']
        
        # Fatigue indicators
        fatigue_indicators = ['legs felt heavy', 'dead legs', 'couldn\'t hit power', 'heart rate high', 'breathing hard', 'very tired', 'exhausted', 'bonked', 'cramped']
        recovery_indicators = ['felt fresh', 'legs felt good', 'easy power', 'felt strong', 'heart rate low', 'breathing easy', 'recovered well']
        
        # Analyze sentiment
        sentiment_score = 0
        found_positive = [kw for kw in positive_keywords if kw in comment_lower]
        found_negative = [kw for kw in negative_keywords if kw in comment_lower]
        
        sentiment_score = len(found_positive) - len(found_negative)
        
        # Find specific indicators
        found_fatigue = [ind for ind in fatigue_indicators if ind in comment_lower]
        found_recovery = [ind for ind in recovery_indicators if ind in comment_lower]
        
        return {
            'has_comments': True,
            'original_text': comment_text,
            'sentiment_score': sentiment_score,
            'positive_keywords': found_positive,
            'negative_keywords': found_negative,
            'fatigue_indicators': found_fatigue,
            'recovery_indicators': found_recovery,
            'overall_sentiment': 'positive' if sentiment_score > 0 else 'negative' if sentiment_score < 0 else 'neutral'
        }
    
    def calculate_coaching_insights(self, activity: Dict, activity_details: Dict) -> Dict:
        """Calculate rule-based coaching insights enhanced with advanced methodology."""

        insights = {
            'intensity_analysis': {},
            'fatigue_assessment': {},
            'performance_markers': {},
            'training_recommendations': [],
            'advanced_periodization_insights': {}
        }

        # Intensity Analysis (enhanced with WKO zones)
        avg_power = activity.get('icu_average_watts', 0)
        if avg_power and self.ftp:
            intensity_factor = avg_power / self.ftp
            insights['intensity_analysis'] = {
                'intensity_factor': intensity_factor,
                'zone': self._classify_intensity_zone(intensity_factor),
                'description': self._describe_intensity(intensity_factor)
            }

            # Add advanced-specific intensity analysis
            if self.advanced_periodization_enabled:
                power_zones = self.get_intervals_training_zones()
                workout_zone = self._determine_workout_zone(avg_power, power_zones)
                insights['advanced_periodization_insights']['workout_zone_analysis'] = workout_zone

        # Enhanced Fatigue Assessment with advanced principles
        rpe = activity_details.get('icu_rpe') or activity.get('icu_rpe')
        feel = activity_details.get('feel') or activity.get('feel')
        tss = activity.get('icu_training_load', 0)

        # advanced methodology-enhanced fatigue scoring
        fatigue_score = 5.0  # baseline

        # Standard factors
        if rpe:
            if rpe >= 8: fatigue_score += 2
            elif rpe <= 4: fatigue_score -= 1
        if feel:
            if feel >= 4: fatigue_score += 2  # bad feel (4-5)
            elif feel <= 2: fatigue_score -= 1  # good feel (1-2)

        # advanced methodology-enhanced TSS assessment based on training phase
        if self.advanced_periodization_enabled and hasattr(self, 'current_training_phase'):
            phase_adjusted_tss = self._assess_tss_for_phase(tss, self.current_training_phase)
            fatigue_score += phase_adjusted_tss
        else:
            # Standard TSS assessment
            if tss >= 150: fatigue_score += 1
            elif tss <= 50: fatigue_score -= 1

        insights['fatigue_assessment'] = {
            'fatigue_score': max(1, min(10, fatigue_score)),
            'rpe': rpe,
            'feel': feel,
            'training_load': tss,
            'fatigue_level': 'high' if fatigue_score >= 7 else 'low' if fatigue_score <= 4 else 'moderate'
        }

        # advanced Methodology-Enhanced Training Recommendations
        recommendations = []

        # advanced Capacity vs Power specific recommendations
        if self.advanced_periodization_enabled and self.capacity_power_assessment:
            balance_type = self.capacity_power_assessment.get('balance_type', 'unknown')
            if balance_type == 'capacity_limited':
                if intensity_factor and intensity_factor > 0.90:
                    recommendations.append("advanced: High intensity work good for capacity-limited profile")
            elif balance_type == 'power_limited':
                if intensity_factor and intensity_factor < 0.75:
                    recommendations.append("advanced: Extensive aerobic work supports power-limited profile")

        # advanced fatigue-based recommendations
        if fatigue_score >= 7:
            recommendations.append("High fatigue detected - prioritize recovery per advanced methodology")
            if self.advanced_periodization_enabled:
                recommendations.append("advanced: Zone 1 active recovery or complete rest recommended")
        elif fatigue_score <= 4:
            if self.advanced_periodization_enabled:
                phase = getattr(self, 'current_training_phase', TrainingPhase.BASE_2)
                if phase in [TrainingPhase.BUILD_1, TrainingPhase.BUILD_2]:
                    recommendations.append("advanced: Low fatigue + build phase - ready for threshold/VO2 work")
                else:
                    recommendations.append("advanced: Low fatigue - can progress aerobic base or sweet spot")
            else:
                recommendations.append("Low fatigue - can handle increased training load")

        # advanced phase-specific recommendations
        if self.advanced_periodization_enabled and hasattr(self, 'current_training_phase'):
            phase_rec = self._get_advanced_periodization_phase_recommendations(self.current_training_phase, intensity_factor)
            recommendations.extend(phase_rec)

        # Intensity-based recommendations with advanced context
        if intensity_factor and intensity_factor > 1.0:
            if self.advanced_periodization_enabled:
                recommendations.append("advanced: Above threshold work - plan Zone 1-2 recovery next session")
            else:
                recommendations.append("High intensity session - plan easier day tomorrow")

        insights['training_recommendations'] = recommendations

        return insights

    def _assess_tss_for_phase(self, tss: float, phase: TrainingPhase) -> float:
        """Assess TSS impact based on current training phase per advanced methodology."""
        # Phase-specific TSS impact factors based on advanced periodization methodology
        phase_factors = {
            TrainingPhase.BASE_1: {'high': 120, 'low': 60},      # Volume building phase
            TrainingPhase.BASE_2: {'high': 140, 'low': 70},      # Intensive aerobic
            TrainingPhase.BASE_3: {'high': 160, 'low': 80},      # Sweet spot focus
            TrainingPhase.BUILD_1: {'high': 150, 'low': 75},     # Threshold development
            TrainingPhase.BUILD_2: {'high': 140, 'low': 70},     # Peak training load
            TrainingPhase.PEAK: {'high': 80, 'low': 40},         # Taper phase
            TrainingPhase.RECOVERY: {'high': 60, 'low': 30}      # Recovery phase
        }

        factors = phase_factors.get(phase, {'high': 150, 'low': 50})

        if tss >= factors['high']:
            return 1.5  # Higher impact in phase context
        elif tss <= factors['low']:
            return -1.0  # Lower impact in phase context
        else:
            return 0.0  # Appropriate for phase

    def _determine_workout_zone(self, avg_power: float, power_zones: Dict) -> Dict:
        """Determine which power zone the workout primarily occurred in."""

        for zone_num in range(1, 6):
            zone_key = f'zone_{zone_num}'
            if zone_key in power_zones:
                zone_info = power_zones[zone_key]
                if zone_info['low_power'] <= avg_power <= zone_info['high_power']:
                    return {
                        'primary_zone': zone_num,
                        'zone_name': f"Zone {zone_num}",
                        'zone_description': zone_info['description'],
                        'power_range': f"{zone_info['low_power']}-{zone_info['high_power']}w"
                    }

        # Default if not in typical zones
        return {
            'primary_zone': 5,
            'zone_name': "Zone 5+",
            'zone_description': "Above threshold intensity",
            'power_range': f"{avg_power}w"
        }

    def _get_advanced_periodization_phase_recommendations(self, phase: TrainingPhase, intensity_factor: float) -> List[str]:
        """Get training recommendations specific to current periodization phase per advanced methodology."""

        recommendations = []

        if phase == TrainingPhase.BASE_1:
            if intensity_factor > 0.80:
                recommendations.append("advanced Base 1: Excessive intensity - focus on 'ride your bike a lot' aerobic base building")
            else:
                recommendations.append("advanced Base 1: Good aerobic focus - continue extensive aerobic development")

        elif phase == TrainingPhase.BASE_2:
            if intensity_factor < 0.70:
                recommendations.append("advanced Base 2: Add intensive aerobic work (sweet spot) per methodology")
            elif intensity_factor > 0.95:
                recommendations.append("advanced Base 2: Intensity high for phase - balance with aerobic work")

        elif phase == TrainingPhase.BASE_3:
            if 0.80 <= intensity_factor <= 0.95:
                recommendations.append("advanced Base 3: Perfect sweet spot/threshold focus - capacity building phase")
            else:
                recommendations.append("advanced Base 3: Optimize sweet spot and threshold work for capacity building")

        elif phase == TrainingPhase.BUILD_1:
            if intensity_factor >= 0.90:
                recommendations.append("advanced Build 1: Good threshold focus - key adaptation window per methodology")
            else:
                recommendations.append("advanced Build 1: Consider adding threshold/VO2 intervals for power development")

        elif phase == TrainingPhase.BUILD_2:
            recommendations.append("advanced Build 2: Peak training load - balance intensity with recovery per approach")

        elif phase == TrainingPhase.PEAK:
            if intensity_factor > 0.85:
                recommendations.append("advanced Peak: Maintain intensity but reduce volume for freshness - taper approach")
            else:
                recommendations.append("advanced Peak: Include race-specific efforts to maintain sharpness")

        return recommendations
    
    def analyze_work_interval_compliance(self, activity: Dict, prescribed_workout: Optional[Dict]) -> Dict:
        """Compare prescribed workout intervals with completed intervals."""
        
        compliance_analysis = {
            'has_prescribed_workout': prescribed_workout is not None,
            'has_interval_data': False,
            'work_intervals_prescribed': [],
            'work_intervals_completed': [],
            'interval_comparison': [],
            'overall_compliance_score': 0,
            'summary': 'No prescribed workout data available for comparison'
        }
        
        if not prescribed_workout:
            return compliance_analysis
        
        try:
            # Get detailed intervals from activity if available
            if self.client:
                try:
                    detailed_intervals = self.client.get_activity_intervals(activity['id'])
                    compliance_analysis['has_interval_data'] = bool(detailed_intervals)
                except:
                    detailed_intervals = None
            else:
                detailed_intervals = None
            
            # Parse prescribed workout structure
            prescribed_steps = prescribed_workout.get('workout', {}).get('steps', [])
            work_intervals = []
            
            for i, step in enumerate(prescribed_steps):
                # Identify work intervals (non-recovery steps)
                if step.get('power_low') and step.get('power_low') > 0.65:  # Above 65% of FTP
                    work_intervals.append({
                        'index': i,
                        'name': step.get('name', f'Interval {i+1}'),
                        'duration_seconds': step.get('duration', 0),
                        'power_target': step.get('power_low', 0),
                        'power_high': step.get('power_high', step.get('power_low', 0)),
                        'description': step.get('text', '')
                    })
            
            compliance_analysis['work_intervals_prescribed'] = work_intervals
            
            # If we have detailed interval data, compare it
            if detailed_intervals and work_intervals:
                # Extract completed work intervals from activity data
                completed_intervals = []
                
                # Use power zone distribution as a proxy for interval completion
                zone_times = activity.get('icu_zone_times', [])
                total_time_above_z2 = sum(zone['secs'] for zone in zone_times if zone.get('id', '').replace('Z', '') in ['3', '4', '5', '6', '7'])
                
                # Simple comparison based on time in zones
                prescribed_work_time = sum(interval['duration_seconds'] for interval in work_intervals)
                completed_work_time = total_time_above_z2
                
                compliance_score = min(100, (completed_work_time / prescribed_work_time * 100)) if prescribed_work_time > 0 else 0
                
                compliance_analysis.update({
                    'prescribed_work_time': prescribed_work_time,
                    'completed_work_time': completed_work_time,
                    'overall_compliance_score': round(compliance_score, 1),
                    'summary': f'Completed {compliance_analysis["overall_compliance_score"]}% of prescribed work intervals'
                })
                
                # Individual interval comparison
                for i, prescribed in enumerate(work_intervals[:3]):  # Limit to first 3 for clarity
                    comparison = {
                        'prescribed_name': prescribed['name'],
                        'prescribed_duration': prescribed['duration_seconds'],
                        'prescribed_power': prescribed['power_target'],
                        'estimated_completion': 'Partial' if compliance_score < 100 else 'Complete',
                        'compliance_percentage': compliance_score  # Simplified for now
                    }
                    compliance_analysis['interval_comparison'].append(comparison)
            
            else:
                # Fallback: use overall training load comparison
                prescribed_tss = prescribed_workout.get('load', 0)
                actual_tss = activity.get('icu_training_load', 0)
                
                if prescribed_tss > 0:
                    compliance_score = min(100, (actual_tss / prescribed_tss * 100))
                    compliance_analysis.update({
                        'overall_compliance_score': round(compliance_score, 1),
                        'summary': f'Overall workout completion: {compliance_analysis["overall_compliance_score"]}% (based on TSS)'
                    })
        
        except Exception as e:
            compliance_analysis['summary'] = f'Error analyzing interval compliance: {str(e)}'
        
        return compliance_analysis
    
    def generate_workout_adjustments(self, activity: Dict, activity_details: Dict, comment_analysis: Dict) -> Dict:
        """Generate workout adjustments based on activity analysis."""
        
        adjustments = {
            'next_workout_intensity': 'maintain',
            'intensity_adjustment': 0,  # percentage change
            'volume_adjustment': 0,     # percentage change
            'recommended_type': 'endurance',
            'specific_adjustments': []
        }
        
        # Base adjustments on fatigue and comments
        fatigue_score = 5.0
        
        # Factor in RPE and Feel
        rpe = activity_details.get('icu_rpe') or activity.get('icu_rpe')
        feel = activity_details.get('feel') or activity.get('feel')
        
        if rpe and rpe >= 8: fatigue_score += 2
        if feel and feel >= 4: fatigue_score += 2  # bad feel (4-5)
        
        # Factor in comments
        if comment_analysis.get('has_comments'):
            sentiment = comment_analysis.get('sentiment_score', 0)
            if sentiment < -1: fatigue_score += 1
            elif sentiment > 1: fatigue_score -= 1
            
            if comment_analysis.get('fatigue_indicators'):
                fatigue_score += len(comment_analysis['fatigue_indicators'])
            if comment_analysis.get('recovery_indicators'):
                fatigue_score -= len(comment_analysis['recovery_indicators'])
        
        # CRITICAL CONSTRAINT: Only allow increases if Feel = 1 (strong)
        can_increase = feel is not None and feel == 1

        # Generate adjustments
        if fatigue_score >= 8:
            adjustments.update({
                'next_workout_intensity': 'much_easier',
                'intensity_adjustment': -30,
                'volume_adjustment': -20,
                'recommended_type': 'recovery',
                'specific_adjustments': ['Significant recovery needed', 'Consider easy spin or complete rest']
            })
        elif fatigue_score >= 6.5:
            adjustments.update({
                'next_workout_intensity': 'easier',
                'intensity_adjustment': -15,
                'volume_adjustment': -10,
                'recommended_type': 'easy_endurance',
                'specific_adjustments': ['Moderate fatigue - reduce intensity']
            })
        elif fatigue_score <= 3:
            if can_increase:
                adjustments.update({
                    'next_workout_intensity': 'harder',
                    'intensity_adjustment': +15,
                    'volume_adjustment': +10,
                    'recommended_type': 'threshold',
                    'specific_adjustments': ['Low fatigue + Feel=1 (strong) - can increase training load']
                })
            else:
                adjustments.update({
                    'next_workout_intensity': 'maintain',
                    'intensity_adjustment': 0,
                    'volume_adjustment': 0,
                    'recommended_type': 'endurance',
                    'specific_adjustments': ['Low fatigue but Feel≠1 - maintain load (no increase without Feel=1)']
                })
        
        return adjustments

    # advanced Training Methodology Methods
    def _initialize_advanced_periodization_analysis(self):
        """Initialize advanced training analysis using Intervals.icu data."""
        try:
            # Get athlete FTP from profile first
            profile = self.get_athlete_profile()
            if profile and profile.get('icu_ftp'):
                self.ftp = profile['icu_ftp']

            self.intervals_analytics = UnifiedPeriodization(
                athlete_ftp=self.ftp,
                base_weekly_tss=600,  # Adjust based on athlete level
                philosophy=PeriodizationPhilosophy.HYBRID,
                enable_adaptive_deload=True,
                intervals_api_key=self.intervals_api_key,
                athlete_id=self.athlete_id
            )

            # Load 84-day power curve from Intervals.icu
            if hasattr(self.intervals_analytics, 'power_curve_84d'):
                self.power_curve_84d = self.intervals_analytics.power_curve_84d

            print(f"[INTERVALS] OK advanced methodology initialized for athlete FTP: {self.ftp}w")
            print(f"[INTERVALS] OK Power curve from Intervals.icu: {'Available' if self.power_curve_84d else 'Using FTP estimates'}")

        except Exception as e:
            print(f"[INTERVALS] X advanced initialization failed: {e}")
            self.advanced_periodization_enabled = False

    def analyze_power_curve_performance(self, activity: Dict, activity_details: Dict) -> Dict:
        """Analyze workout performance against 84-day power curve per advanced methodology."""

        if not self.advanced_periodization_enabled or not self.intervals_analytics:
            return {'advanced_periodization_available': False}

        analysis = {
            'advanced_periodization_available': True,
            'power_curve_available': bool(self.power_curve_84d),
            'key_duration_performance': {},
            'curve_adherence': 'unknown',
            'testing_opportunities': [],
            'curve_performance_score': 0.0
        }

        workout_power = activity.get('icu_weighted_avg_watts', 0)
        workout_duration_seconds = activity.get('moving_time', 0)
        workout_duration_minutes = workout_duration_seconds // 60

        if workout_power > 0 and workout_duration_minutes > 0:
            # Determine appropriate power curve duration
            if workout_duration_minutes >= 60:
                expected_power = self.intervals_analytics.get_power_for_duration("60min")
                duration_label = "60min"
            elif workout_duration_minutes >= 20:
                expected_power = self.intervals_analytics.get_power_for_duration("20min")
                duration_label = "20min"
            elif workout_duration_minutes >= 5:
                expected_power = self.intervals_analytics.get_power_for_duration("5min")
                duration_label = "5min"
            else:
                expected_power = self.intervals_analytics.get_power_for_duration("1min")
                duration_label = "1min"

            performance_ratio = workout_power / expected_power if expected_power > 0 else 0

            analysis['key_duration_performance'] = {
                'workout_duration_min': workout_duration_minutes,
                'workout_power': workout_power,
                'expected_power': expected_power,
                'performance_ratio': performance_ratio,
                'duration_label': duration_label
            }

            analysis['curve_performance_score'] = performance_ratio

            # Assess curve adherence per advanced power curve methodology
            if performance_ratio >= 1.02:
                analysis['curve_adherence'] = 'above_curve'
                analysis['testing_opportunities'].append(
                    f"Performance above curve - advanced recommends updating {duration_label} power curve"
                )
            elif performance_ratio >= 0.95:
                analysis['curve_adherence'] = 'on_curve'
            else:
                analysis['curve_adherence'] = 'below_curve'
                if performance_ratio < 0.85:
                    analysis['testing_opportunities'].append(
                        "Performance significantly below curve - check fatigue or training phase per advanced approach"
                    )

        return analysis

    def assess_capacity_vs_power_balance(self, recent_activities: List[Dict] = None) -> Dict:
        """Assess athlete's capacity vs power balance using advanced methodology."""

        if not self.advanced_periodization_enabled or not self.intervals_analytics:
            return {'advanced_periodization_available': False, 'balance_type': 'unknown'}

        # Use advanced capacity vs power methodology with Intervals.icu data
        assessment = self.intervals_analytics.assess_capacity_vs_power_balance(
            recent_activities, recent_activities
        )

        self.capacity_power_assessment = assessment
        return assessment

    def get_intervals_training_zones(self) -> Dict:
        """Get advanced training zones using LT1/LT2 methodology from Intervals.icu data."""

        if not self.advanced_periodization_enabled or not self.intervals_analytics:
            # Fallback to standard zones
            return self._get_standard_training_zones()

        zones = {}
        for zone_num in range(1, 6):
            low_power, high_power = self.intervals_analytics.get_zone_power_range(zone_num)
            zones[f'zone_{zone_num}'] = {
                'low_power': low_power,
                'high_power': high_power,
                'description': self._get_advanced_periodization_zone_description(zone_num)
            }

        # Add LT1/LT2 estimates
        if hasattr(self.intervals_analytics, 'power_curve_84d') and self.intervals_analytics.power_curve_84d:
            curve_zones = self.intervals_analytics.power_curve_84d.get('zones', {})
            zones['lt1_estimate'] = curve_zones.get('lt1_estimate', int(self.ftp * 0.70))
            zones['lt2_estimate'] = curve_zones.get('lt2_estimate', self.ftp)

        return zones

    def _get_advanced_periodization_zone_description(self, zone_num: int) -> str:
        """Get advanced zone descriptions with physiological context."""
        descriptions = {
            1: "Active Recovery - Below 55% FTP, parasympathetic recovery (advanced)",
            2: "Aerobic Base/Endurance - 56-75% FTP, advanced 'around LT1' (~70% FTP)",
            3: "Tempo/Sweet Spot - 76-90% FTP, advanced intensive aerobic between LT1 and LT2",
            4: "Lactate Threshold - 91-105% FTP, advanced LT2 work (maximal lactate steady state)",
            5: "VO2max/Neuromuscular - 106%+ FTP, above LT2 per advanced methodology"
        }
        return descriptions.get(zone_num, "Unknown zone")

    def _get_standard_training_zones(self) -> Dict:
        """Fallback standard training zones when advanced methodology not available."""
        zones = {}
        percentages = {
            1: (0.0, 0.55),
            2: (0.56, 0.75),
            3: (0.76, 0.90),
            4: (0.91, 1.05),
            5: (1.06, 1.20)
        }

        for zone_num, (low_pct, high_pct) in percentages.items():
            zones[f'zone_{zone_num}'] = {
                'low_power': int(self.ftp * low_pct),
                'high_power': int(self.ftp * high_pct),
                'description': self._get_advanced_periodization_zone_description(zone_num)
            }

        return zones

    def recommend_testing_protocol(self, last_test_date: str = None, current_phase: str = None) -> Dict:
        """Recommend appropriate testing protocol using advanced methodology."""

        if not self.advanced_periodization_enabled or not self.intervals_analytics:
            return {'advanced_periodization_available': False, 'recommendation': 'Standard FTP test recommended'}

        # Determine if structured or maintenance testing needed
        try:
            if last_test_date:
                last_test = datetime.strptime(last_test_date, '%Y-%m-%d')
                days_since_test = (datetime.now() - last_test).days

                if days_since_test > 90:
                    test_type = "comprehensive"
                else:
                    test_type = "maintenance"
            else:
                test_type = "comprehensive"

        except:
            test_type = "comprehensive"

        protocol = self.intervals_analytics.generate_wko_testing_protocol(test_type)

        return {
            'advanced_periodization_available': True,
            'recommended_protocol': protocol,
            'test_type': test_type,
            'priority': 'high' if test_type == 'comprehensive' else 'moderate'
        }

    def determine_training_phase(self, upcoming_races: List[Dict] = None) -> Dict:
        """Determine current training phase using advanced periodization approach."""

        if not self.advanced_periodization_enabled:
            return {'phase': 'base', 'advanced_periodization_available': False}

        phase_analysis = {
            'advanced_periodization_available': True,
            'current_phase': self.current_training_phase,
            'phase_name': self.current_training_phase.value.replace('_', ' ').title(),
            'days_to_race': None,
            'race_context': False,
            'recommended_focus': 'general_fitness'
        }

        # Analyze race timeline
        if upcoming_races:
            closest_race = upcoming_races[0]
            race_date = closest_race.get('start_date_local', '')[:10]

            try:
                race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                days_to_race = (race_datetime - datetime.now()).days
                phase_analysis['days_to_race'] = days_to_race
                phase_analysis['race_context'] = True

                # Determine phase based on advanced periodization methodology
                if days_to_race <= 14:
                    self.current_training_phase = TrainingPhase.PEAK
                    phase_analysis['recommended_focus'] = 'advanced_periodization_taper_and_sharpen'
                elif days_to_race <= 42:
                    self.current_training_phase = TrainingPhase.BUILD_2
                    phase_analysis['recommended_focus'] = 'advanced_periodization_race_specific_power'
                elif days_to_race <= 84:
                    self.current_training_phase = TrainingPhase.BUILD_1
                    phase_analysis['recommended_focus'] = 'advanced_periodization_threshold_development'
                else:
                    self.current_training_phase = TrainingPhase.BASE_3
                    phase_analysis['recommended_focus'] = 'advanced_periodization_capacity_building'

            except ValueError:
                pass

        # Update phase analysis
        phase_analysis['current_phase'] = self.current_training_phase
        phase_analysis['phase_name'] = self.current_training_phase.value.replace('_', ' ').title()

        return phase_analysis
    
    def _classify_intensity_zone(self, intensity_factor: float) -> str:
        """Classify intensity factor into advanced training zones."""
        if not self.advanced_periodization_enabled:
            # Standard classification
            if intensity_factor < 0.55: return "Zone 1 (Active Recovery)"
            elif intensity_factor < 0.75: return "Zone 2 (Endurance)"
            elif intensity_factor < 0.90: return "Zone 3 (Tempo)"
            elif intensity_factor < 1.05: return "Zone 4 (Threshold)"
            else: return "Zone 5+ (VO2 Max/Neuromuscular)"
        else:
            # advanced zone classification with physiological context
            if intensity_factor < 0.55: return "advanced Zone 1 (Active Recovery - Parasympathetic restoration)"
            elif intensity_factor < 0.75: return "advanced Zone 2 (Aerobic Base - Around LT1, fat oxidation)"
            elif intensity_factor < 0.90: return "advanced Zone 3 (Sweet Spot - Between LT1 and LT2)"
            elif intensity_factor < 1.05: return "advanced Zone 4 (Lactate Threshold - At LT2/FTP)"
            else: return "advanced Zone 5+ (VO2max/Neuromuscular - Above LT2)"
    
    def _describe_intensity(self, intensity_factor: float) -> str:
        """Describe the intensity level with advanced methodology context."""
        if not self.advanced_periodization_enabled:
            # Standard descriptions
            if intensity_factor < 0.55: return "Very easy recovery effort"
            elif intensity_factor < 0.75: return "Comfortable endurance pace"
            elif intensity_factor < 0.90: return "Moderately hard tempo effort"
            elif intensity_factor < 1.05: return "Hard threshold/FTP effort"
            else: return "Very hard VO2 max or neuromuscular effort"
        else:
            # advanced methodology-enhanced descriptions
            if intensity_factor < 0.55: return "advanced: Active recovery - promotes parasympathetic recovery and adaptation"
            elif intensity_factor < 0.75: return "advanced: Aerobic endurance - extensive aerobic development around LT1"
            elif intensity_factor < 0.90: return "advanced: Sweet spot/tempo - intensive aerobic between LT1 and LT2"
            elif intensity_factor < 1.05: return "advanced: Lactate threshold - maximal lactate steady state at LT2"
            else: return "advanced: VO2max/neuromuscular - above lactate threshold, anaerobic contribution"
    
    def prepare_comprehensive_data_for_claude(self, data: Dict) -> str:
        """Prepare all workout data for Claude analysis."""
        
        activity = data['activity']
        details = data['activity_details']
        athlete = data['athlete_profile']
        fitness = data['fitness_data']
        comment_analysis = data['comment_analysis']
        insights = data['coaching_insights']
        adjustments = data['workout_adjustments']
        
        claude_data = """COMPREHENSIVE CYCLING WORKOUT ANALYSIS
==================================================

ATHLETE PROFILE:
- Name: {}
- Weight: {} kg
- Current FTP: {}W
- Resting HR: {} bpm
- Max HR: {} bpm

WORKOUT COMPLETED:
- Name: {}
- Date: {}
- Duration: {}h {}m
- Distance: {:.1f} km
- Weather: {}°C

POWER METRICS:
- Average Power: {}W
- Weighted Power: {}W
- Max Power: {}W
- Variability Index: {}
- Intensity Factor: {}

HEART RATE DATA:
- Average HR: {} bpm
- Max HR: {} bpm
- HR Recovery: {} bpm in 60s

TRAINING LOAD & FATIGUE:
- Training Load: {} TSS
- Work Above FTP: {:.1f} kJ
- W'bal Depletion: {} J
- W'bal Remaining: {}%

POWER ZONE DISTRIBUTION:""".format(
            athlete.get('name', 'Unknown') if athlete else 'Unknown',
            activity.get('icu_weight', 'Unknown'),
            activity.get('icu_ftp', self.ftp),
            athlete.get('icu_resting_hr', 'Unknown') if athlete else 'Unknown',
            activity.get('athlete_max_hr', 'Unknown'),
            activity['name'],
            activity['start_date_local'][:10],
            activity['moving_time'] // 3600,
            (activity['moving_time'] % 3600) // 60,
            activity['distance'] / 1000,
            activity.get('average_temp', 'Unknown'),
            activity['icu_average_watts'],
            activity['icu_weighted_avg_watts'],
            activity.get('p_max', 'Unknown'),
            activity.get('icu_variability_index', 'Unknown'),
            '{:.2f}'.format(activity.get('icu_intensity', 0) / 100) if activity.get('icu_intensity') else 'Unknown',
            activity['average_heartrate'],
            activity['max_heartrate'],
            (activity.get('icu_hrr') or {}).get('hrr', 'Unknown'),
            activity['icu_training_load'],
            activity.get('icu_joules_above_ftp', 0) / 1000,
            activity.get('icu_max_wbal_depletion', 'Unknown'),
            activity.get('PercentWmin', 'Unknown')
        )
        
        # Add power zone times
        if activity.get('icu_zone_times'):
            for zone in activity['icu_zone_times']:
                time_mins = zone['secs'] / 60
                percentage = (time_mins / (activity['moving_time'] / 60)) * 100
                claude_data += "\n- {}: {:.1f}min ({:.1f}%)".format(zone['id'], time_mins, percentage)
        
        # Get the actual comment text for emphasis
        actual_comments = activity.get('comments') or activity.get('description', 'None')
        
        claude_data += """

SUBJECTIVE MEASURES:
- Feel Rating: {}/5 (1=best, 5=worst)
- RPE: {}/10
- Session Comments: {}

ATHLETE'S OWN WORDS (CRITICAL FOR TRAINING DECISIONS):
"{}"

COMMENT ANALYSIS:""".format(
            activity.get('feel', 'Not recorded'),
            activity.get('icu_rpe', 'Not recorded'),
            actual_comments,
            actual_comments if actual_comments != 'None' else 'No comments provided - rely on objective metrics'
        )
        
        if comment_analysis.get('has_comments'):
            claude_data += """
- Comment Sentiment: {} (score: {})
- Positive Indicators: {}
- Negative Indicators: {}
- Fatigue Signals: {}
- Recovery Signals: {}""".format(
                comment_analysis['overall_sentiment'],
                comment_analysis['sentiment_score'],
                ', '.join(comment_analysis['positive_keywords']) if comment_analysis['positive_keywords'] else 'None',
                ', '.join(comment_analysis['negative_keywords']) if comment_analysis['negative_keywords'] else 'None',
                ', '.join(comment_analysis['fatigue_indicators']) if comment_analysis['fatigue_indicators'] else 'None',
                ', '.join(comment_analysis['recovery_indicators']) if comment_analysis['recovery_indicators'] else 'None'
            )
        else:
            claude_data += "\n- No comments provided"
        
        claude_data += """

RULE-BASED COACHING INSIGHTS:
- Intensity Zone: {}
- Intensity Description: {}
- Fatigue Score: {}/10
- Fatigue Level: {}
- Key Recommendations: {}

WORKOUT ADJUSTMENT ANALYSIS:
- Next Workout Intensity: {}
- Intensity Adjustment: {:+d}%
- Volume Adjustment: {:+d}%
- Recommended Type: {}
- Specific Adjustments: {}""".format(
            insights['intensity_analysis'].get('zone', 'Unknown'),
            insights['intensity_analysis'].get('description', 'Unknown'),
            insights['fatigue_assessment']['fatigue_score'],
            insights['fatigue_assessment']['fatigue_level'],
            '; '.join(insights['training_recommendations']),
            adjustments['next_workout_intensity'],
            adjustments['intensity_adjustment'],
            adjustments['volume_adjustment'],
            adjustments['recommended_type'],
            '; '.join(adjustments['specific_adjustments'])
        )
        
        # Add work interval compliance analysis
        if data.get('interval_compliance'):
            interval_compliance = data['interval_compliance']
            claude_data += """

WORK INTERVAL COMPLIANCE ANALYSIS:
- Has Prescribed Workout: {}
- Compliance Score: {}%
- Summary: {}""".format(
                'Yes' if interval_compliance['has_prescribed_workout'] else 'No',
                interval_compliance['overall_compliance_score'],
                interval_compliance['summary']
            )
            
            if interval_compliance.get('interval_comparison'):
                claude_data += "\n- Individual Intervals:"
                for i, comparison in enumerate(interval_compliance['interval_comparison'][:3], 1):
                    claude_data += "\n  {}. {} - {}s prescribed at {}W, Completion: {}".format(
                        i,
                        comparison['prescribed_name'],
                        comparison['prescribed_duration'],
                        comparison['prescribed_power'],
                        comparison['estimated_completion']
                    )
        
        # Add recent fitness trend
        if fitness:
            latest_fitness = fitness[-1] if fitness else {}
            ctl = latest_fitness.get('ctl', 0)
            atl = latest_fitness.get('atl', 0)
            claude_data += """

RECENT FITNESS METRICS:
- Current CTL (Fitness): {:.1f}
- Current ATL (Fatigue): {:.1f}
- Current TSB (Form): {:.1f}
- Ramp Rate: {:.2f} TSS/day""".format(
                ctl, atl, ctl - atl, latest_fitness.get('rampRate', 0)
            )
        
        # Add recent activities context
        if data.get('recent_activities'):
            claude_data += """

RECENT TRAINING CONTEXT (Last 7 days):"""
            for act in data['recent_activities'][:5]:
                claude_data += """
- {}: {} - {} TSS""".format(
                    act['start_date_local'][:10],
                    act['name'],
                    act.get('icu_training_load', 0)
                )
        
        # Add planned workouts
        if data.get('planned_workouts'):
            claude_data += """

UPCOMING PLANNED WORKOUTS:"""
            for workout in data['planned_workouts'][:3]:
                claude_data += """
- {}: {} - {} TSS""".format(
                    workout['start_date_local'][:10],
                    workout.get('name', 'Unnamed'),
                    workout.get('icu_training_load', 'Unknown')
                )
        
        # Add upcoming races context - CRITICAL for race preparation
        if data.get('upcoming_races'):
            claude_data += "\n\n[RACE] UPCOMING RACES & EVENTS:"
            for race in data['upcoming_races'][:3]:  # Show up to 3 upcoming races
                race_date = race.get('start_date_local', '')[:10]
                race_name = race.get('name', 'Unnamed Event')
                race_type = race.get('category', 'Event')

                # Calculate days until race
                try:
                    race_datetime = datetime.strptime(race_date, '%Y-%m-%d')
                    today = datetime.now()
                    days_until = (race_datetime - today).days

                    claude_data += "\n- {} ({}) - {} - {} DAYS TO GO".format(
                        race_name, race_type, race_date, days_until
                    )

                    # Add urgency context for races within different time windows
                    if days_until <= 7:
                        claude_data += " [APPLY] RACE WEEK - TAPER MODE"
                    elif days_until <= 14:
                        claude_data += " [TARGET] FINAL PREPARATION PHASE"
                    elif days_until <= 21:
                        claude_data += "  PEAK TRAINING WINDOW"
                    elif days_until <= 42:
                        claude_data += " [PROGRESS] BUILD PHASE"
                except ValueError:
                    claude_data += "\n- {} ({}) - {}".format(race_name, race_type, race_date)

            claude_data += "\n\n[WARNING] CRITICAL: All training recommendations must prioritize race preparation and periodization!"

        # Add advanced methodology analysis if available
        if self.advanced_periodization_enabled and data.get('advanced_periodization_power_analysis'):
            claude_data += "\n\nADVANCED TRAINING ANALYSIS (via Intervals.icu):"
            claude_data += "\n============================================================="

            advanced_periodization_analysis = data['advanced_periodization_power_analysis']
            claude_data += f"\n84-Day Power Curve: {'OK Available' if advanced_periodization_analysis.get('power_curve_available') else 'X Using FTP estimates'}"

            if advanced_periodization_analysis.get('key_duration_performance'):
                perf = advanced_periodization_analysis['key_duration_performance']
                claude_data += f"\nWorkout vs Curve: {perf['workout_power']}w vs {perf['expected_power']}w ({perf['performance_ratio']:.2f}x)"
                claude_data += f"\nCurve Adherence: {advanced_periodization_analysis.get('curve_adherence', 'unknown')}"

            # Add advanced capacity vs power assessment
            if data.get('advanced_periodization_capacity_assessment'):
                cap_assess = data['advanced_periodization_capacity_assessment']
                if cap_assess.get('advanced_periodization_available'):
                    claude_data += f"\n\nADVANCED CAPACITY vs POWER PROFILE:"
                    claude_data += f"\n- Balance Type: {cap_assess.get('balance_type', 'unknown')}"
                    claude_data += f"\n- Aerobic Capacity Score: {cap_assess.get('aerobic_capacity_score', 0)}/10"
                    claude_data += f"\n- Anaerobic Power Score: {cap_assess.get('anaerobic_power_score', 0)}/10"
                    claude_data += f"\n- advanced Training Focus: {cap_assess.get('training_recommendation', 'balanced development')}"

            # Add advanced training phase analysis
            if data.get('advanced_periodization_phase_analysis'):
                phase_analysis = data['advanced_periodization_phase_analysis']
                if phase_analysis.get('advanced_periodization_available'):
                    claude_data += f"\n\nADVANCED PERIODIZATION ANALYSIS:"
                    claude_data += f"\n- Current Phase: {phase_analysis.get('phase_name', 'Unknown')}"
                    claude_data += f"\n- advanced Training Focus: {phase_analysis.get('recommended_focus', 'general_fitness')}"
                    if phase_analysis.get('days_to_race'):
                        claude_data += f"\n- Days to A-Race: {phase_analysis['days_to_race']} (advanced race-aware periodization active)"

            # Add advanced testing recommendations
            if data.get('advanced_periodization_testing_recommendations'):
                test_rec = data['advanced_periodization_testing_recommendations']
                if test_rec.get('advanced_periodization_available'):
                    protocol = test_rec.get('recommended_protocol', {})
                    protocol_name = protocol.get('protocol_name', 'Standard testing')
                    claude_data += f"\n\nADVANCED TESTING RECOMMENDATIONS:"
                    claude_data += f"\n- Protocol: {protocol_name}"
                    claude_data += f"\n- Priority: {test_rec.get('priority', 'moderate')}"

        return claude_data
    
    def get_claude_comprehensive_analysis(self, workout_data: str) -> str:
        """Get comprehensive coaching analysis from Claude with WKO methodology integration."""

        # Enhanced coaching prompt leveraging Claude's expert knowledge
        advanced_context = ""
        if self.advanced_periodization_enabled:
            advanced_context = """

ADVANCED TRAINING ANALYSIS AVAILABLE:
- Power Duration Curve data from 84-day training history
- Capacity vs Power balance assessment results  
- LT1/LT2 based physiological zone analysis
- Current periodization phase context
- Phase-appropriate training recommendations

Use your expertise in modern training methodologies to interpret this data.
"""
        else:
            advanced_context = """

APPLY YOUR ADVANCED CYCLING COACHING EXPERTISE:
Since detailed periodization data is not available, please use your comprehensive knowledge of:
- Modern cycling training methodologies and periodization principles
- Power-based training zones and physiological markers (LT1, LT2, FTP, VO2max)
- Progressive overload and training stress management
- Polarized training vs threshold-focused approaches
- Race preparation and peaking strategies
- Capacity vs power development principles
- Evidence-based training science

Provide expert guidance as an experienced cycling coach would, using the workout data provided to inform your recommendations.
"""

        coaching_prompt = f"""You are a world-class cycling coach with deep expertise in training science, exercise physiology, and performance optimization. You have decades of experience coaching cyclists at all levels, from amateur enthusiasts to professional racers. You stay current with the latest research and methodologies in endurance training.{advanced_context}

I'm providing you with COMPREHENSIVE workout data that includes:
- Detailed power, heart rate, and physiological metrics
- Subjective feedback and comment analysis
- Rule-based coaching insights already calculated
- Workout adjustment recommendations
- Recent training context and planned workouts
- Current fitness trends (CTL/ATL/TSB)
- advanced power duration curve analysis (if available)
- advanced capacity vs power balance assessment
- Current training phase and advanced periodization context
- advanced testing protocol recommendations

Please provide a MASTER COACHING ANALYSIS that synthesizes ALL this information:

{workout_data}

Structure your analysis as follows:

[TARGET] EXECUTIVE SUMMARY
===================
[2-3 sentences summarizing the key takeaways from this workout and what it means for training]

[ADVANCED] POWER DURATION CURVE ANALYSIS (if advanced data available)
===========================================
[Analyze workout performance against 84-day power curve expectations per advanced methodology]
[Assess curve adherence and testing opportunities using advanced approach]
[Power curve accuracy and model updates needed per advanced protocols]

[ADVANCED] CAPACITY vs POWER BALANCE ASSESSMENT (if advanced data available)
==============================================
[Evaluate athlete's capacity vs power profile using advanced methodology]
[Training implications based on advanced capacity vs power analysis]
[Specific workout recommendations for identified limiters per advanced approach]

[ANALYSIS] INTEGRATED PERFORMANCE ANALYSIS
==================================
[Synthesize the power, HR, subjective data, and comment analysis into key insights]
[Include advanced zone analysis and physiological context if available]

[SMART] AI + RULE-BASED COACHING SYNTHESIS
====================================
[Combine your expertise with the rule-based insights provided - agree/disagree/expand on them]
[Include advanced methodology-enhanced insights and phase-specific recommendations]

[ADVANCED] PERIODIZATION & PHASE ANALYSIS (if advanced data available)
===========================================
[Analyze current training phase and appropriateness using advanced approach]
[advanced phase-specific recommendations based on his periodization methodology]
[Training modality alignment with current phase per advanced principles]

[COMMENT] COMMENT & SUBJECTIVE DATA INSIGHTS
====================================
[Deep analysis of the athlete's subjective feedback and what it reveals about their state]

[UPDATE] WORKOUT ADJUSTMENT VALIDATION
===============================
[Review the recommended adjustments - validate, modify, or enhance them based on all data]
[Include advanced methodology-based adjustments if applicable]

[PROGRESS] FITNESS TRAJECTORY ASSESSMENT
===============================
[Analyze CTL/ATL/TSB trends and recent training context for medium-term insights]

[ADVANCED] TESTING PROTOCOL RECOMMENDATIONS (if advanced data available)
===========================================
[Evaluate testing needs based on power curve accuracy per advanced methodology]
[Recommend advanced structured or unstructured testing protocols]
[Priority and timing for testing implementation per advanced approach]

[TARGET] COMPREHENSIVE COACHING RECOMMENDATIONS
========================================
[Provide specific, actionable recommendations covering:]
- Immediate recovery needs (next 24-48 hours)
- Next training session specifics (intensity, duration, type with advanced zones if available)
- Weekly training adjustments based on current state
- Technical or pacing insights from the data
- Medium-term training focus areas
- advanced-specific power targets and zone work if applicable

[RACE] PERFORMANCE & READINESS STATUS
================================
[Assess current form, fatigue state, and readiness for different types of training or events]

[WARNING] RED FLAGS & MONITORING POINTS
===============================
[Identify any concerning patterns or metrics that need attention]

[TARGET] RACE PREPARATION FOCUS (CRITICAL PRIORITY)
===========================================
[If upcoming races are listed above, this becomes your PRIMARY coaching focus:
- Analyze training phase relative to race timeline (days to go)
- Provide race-specific periodization recommendations using advanced methodology
- Adjust all training recommendations for optimal race performance
- Consider taper timing and peak performance windows per advanced approach
- For races <7 days: Focus on taper, race prep, maintaining sharpness
- For races 7-21 days: Final race-specific work, avoid overreaching
- For races 21-42 days: Peak race preparation, build race fitness
- For races >42 days: General preparation phase]

Use the latest training science including:
- Advanced Training Analysis via Intervals.icu
- advanced power duration curve analysis and testing protocols
- advanced capacity vs power balance assessment
- advanced LT1/LT2 based training zones and physiological markers
- Polarized training principles with advanced phase-appropriate modalities
- Critical power and W' balance modeling
- Autonomic nervous system markers
- Fatigue monitoring via subjective + objective measures
- advanced periodization and supercompensation principles
- Race preparation and peaking strategies per advanced methodology

[WARNING] CRITICAL: If upcoming races are present, ALL recommendations must align with race periodization timeline!

IMPORTANT: If advanced data is provided, prioritize evidence-based recommendations using:
- Actual power curve performance vs expectations per advanced methodology
- advanced capacity vs power balance assessment results
- Current training phase appropriateness per advanced approach
- advanced LT1/LT2 physiological context for training zones
- advanced periodization methodology

Be direct, honest, and actionable. Synthesize ALL the provided data sources into your expert recommendations."""

        try:
            response = self.claude.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=3000,
                temperature=0.3,
                messages=[
                    {
                        "role": "user",
                        "content": coaching_prompt
                    }
                ]
            )
            return response.content[0].text
        except Exception as e:
            return f"[ERROR] Error getting Claude analysis: {e}"
    
    def run_comprehensive_analysis(self, activity_id: Optional[str] = None) -> None:
        """Run the complete unified analysis system."""
        
        print(" MASTER CLAUDE AI INTERVALS COACH")
        print("=" * 60)
        print("Running comprehensive analysis with ALL components...")
        
        # Get all data
        comprehensive_data = self.get_comprehensive_workout_data(activity_id)

        if not comprehensive_data:
            print("[ERROR] Could not fetch workout data")
            return

        # Add advanced methodology analysis if enabled
        if self.advanced_periodization_enabled:
            print("   [ADVANCED] Power curve analysis")
            comprehensive_data['advanced_periodization_power_analysis'] = self.analyze_power_curve_performance(
                comprehensive_data['activity'], comprehensive_data['activity_details']
            )

            print("   [ADVANCED] Capacity vs power assessment")
            comprehensive_data['advanced_periodization_capacity_assessment'] = self.assess_capacity_vs_power_balance(
                comprehensive_data.get('recent_activities', [])
            )

            print("   [ADVANCED] Training phase analysis")
            comprehensive_data['advanced_periodization_phase_analysis'] = self.determine_training_phase(
                comprehensive_data.get('upcoming_races', [])
            )

            print("   [ADVANCED] Testing recommendations")
            comprehensive_data['advanced_periodization_testing_recommendations'] = self.recommend_testing_protocol()
        
        print("[AI] Sending comprehensive data to Claude AI...")
        print("   [ANALYSIS] Workout metrics")
        print("   [COMMENT] Comment analysis") 
        print("   [SMART] Rule-based insights")
        print("   [PROGRESS] Fitness trends")
        print("   [TARGET] Workout adjustments")
        print("   [SCHEDULE] Training context")
        
        # Prepare data for Claude
        claude_data = self.prepare_comprehensive_data_for_claude(comprehensive_data)
        
        # Get Claude's comprehensive analysis
        analysis = self.get_claude_comprehensive_analysis(claude_data)
        
        # Display results
        print("\n" + "=" * 80)
        print("[SMART] MASTER CLAUDE AI COMPREHENSIVE COACHING ANALYSIS")
        print("=" * 80)
        print(analysis)
        print("=" * 80)
        
        # Save comprehensive report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"master_analysis_{timestamp}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("MASTER CLAUDE AI INTERVALS COACH - COMPREHENSIVE ANALYSIS\n")
                f.write("=" * 65 + "\n\n")
                f.write(f"Workout: {comprehensive_data['activity']['name']}\n")
                f.write(f"Date: {comprehensive_data['activity']['start_date_local'][:10]}\n")
                f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
                f.write("COMPREHENSIVE DATA ANALYZED:\n")
                f.write("[SUCCESS] Workout power/HR metrics\n")
                f.write("[SUCCESS] Subjective feedback (RPE, Feel, Comments)\n") 
                f.write("[SUCCESS] Comment sentiment analysis\n")
                f.write("[SUCCESS] Rule-based coaching insights\n")
                f.write("[SUCCESS] Workout adjustment calculations\n")
                f.write("[SUCCESS] Recent fitness trends (CTL/ATL/TSB)\n")
                f.write("[SUCCESS] Training context (recent + planned workouts)\n\n")
                f.write("CLAUDE AI MASTER ANALYSIS:\n")
                f.write("-" * 40 + "\n")
                f.write(analysis)
                f.write("\n\nRAW DATA SUMMARY:\n")
                f.write("-" * 20 + "\n")
                # Ensure claude_data is properly encoded
                if isinstance(claude_data, bytes):
                    f.write(claude_data.decode('utf-8', errors='replace'))
                else:
                    f.write(str(claude_data))
        except UnicodeEncodeError as e:
            print(f"[WARNING] Unicode encoding issue when saving file: {e}")
            # Try again with error replacement
            with open(filename, 'w', encoding='utf-8', errors='replace') as f:
                f.write("MASTER CLAUDE AI INTERVALS COACH - COMPREHENSIVE ANALYSIS\n")
                f.write("=" * 65 + "\n\n")
                f.write(f"Workout: {comprehensive_data['activity']['name']}\n")
                f.write(f"Date: {comprehensive_data['activity']['start_date_local'][:10]}\n")
                f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
                f.write("[NOTE] Some special characters were replaced due to encoding issues\n\n")
                f.write("COMPREHENSIVE DATA ANALYZED:\n")
                f.write("[SUCCESS] Workout power/HR metrics\n")
                f.write("[SUCCESS] Subjective feedback (RPE, Feel, Comments)\n") 
                f.write("[SUCCESS] Comment sentiment analysis\n")
                f.write("[SUCCESS] Rule-based coaching insights\n")
                f.write("[SUCCESS] Workout adjustment calculations\n")
                f.write("[SUCCESS] Recent fitness trends (CTL/ATL/TSB)\n")
                f.write("[SUCCESS] Training context (recent + planned workouts)\n\n")
                f.write("CLAUDE AI MASTER ANALYSIS:\n")
                f.write("-" * 40 + "\n")
                f.write(analysis)
                f.write("\n\nRAW DATA SUMMARY:\n")
                f.write("-" * 20 + "\n")
                f.write(str(claude_data))
        
        print(f"\n[REPORT] Complete analysis saved to: {filename}")
        print("\n[TARGET] This analysis combines:")
        print("   [AI] Claude AI expert coaching")
        if self.advanced_periodization_enabled:
            print("   [ADVANCED] OK advanced training analysis via Intervals.icu")
            print("   [ADVANCED] OK Power duration curve analysis")
            print("   [ADVANCED] OK Capacity vs power balance assessment")
            print("   [ADVANCED] OK LT1/LT2 based training zones")
        print("   [COMMENT] Comment-aware insights")
        print("    Rule-based calculations")
        print("   [ANALYSIS] Advanced workout adjustments")
        print("   [PROGRESS] Fitness trend analysis")
        print("   [SCHEDULE] Training context integration")

def main():
    parser = argparse.ArgumentParser(
        description='Master Claude AI Intervals Coach with advanced\'s Training Methodology - Comprehensive unified analysis',
        epilog='''
advanced Training Methodology Integration (via Intervals.icu):
  --enable-tim-cusick     Enable advanced training analysis (default: enabled if available)
  --disable-tim-cusick    Disable advanced integration, use standard analysis only

advanced Features when enabled:
  OK advanced 84-day power duration curve analysis
  OK advanced capacity vs power balance assessment
  OK advanced LT1/LT2 based training zones
  OK advanced periodization methodology
  OK advanced testing protocol recommendations
  OK advanced phase-appropriate training modalities

Powered by your Intervals.icu athlete data
        ''',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('--activity-id', help='Specific activity ID to analyze')
    parser.add_argument('--date', help='Date to find activity (YYYY-MM-DD) - not implemented yet')
    parser.add_argument('--intervals-key', help='Intervals.icu API key')
    parser.add_argument('--claude-key', help='Anthropic/Claude API key')
    parser.add_argument('--enable-tim-cusick', action='store_true', default=True,
                       help='Enable advanced\'s training methodology (default)')
    parser.add_argument('--disable-tim-cusick', action='store_true',
                       help='Disable advanced integration')

    args = parser.parse_args()

    # Determine advanced enablement
    enable_advanced_periodization = args.enable_tim_cusick and not args.disable_tim_cusick

    # Get API keys
    intervals_key = args.intervals_key or os.getenv('INTERVALS_API_KEY')
    claude_key = args.claude_key or os.getenv('ANTHROPIC_API_KEY')

    if not intervals_key:
        print("[ERROR] Intervals.icu API key required.")
        print("Set INTERVALS_API_KEY env var or use --intervals-key")
        print("Get your key from: https://intervals.icu/settings")
        sys.exit(1)

    if not claude_key:
        print("[ERROR] Claude/Anthropic API key required.")
        print("Set ANTHROPIC_API_KEY env var or use --claude-key")
        print("Get your key from: https://console.anthropic.com/")
        sys.exit(1)

    # Display advanced status
    if enable_advanced_periodization and ADVANCED_PERIODIZATION_AVAILABLE:
        print("[ADVANCED] OK Advanced Training Analysis ENABLED (via Intervals.icu)")
        print("[ADVANCED] OK Power curve analysis, capacity assessment, LT1/LT2 zones active")
    elif enable_advanced_periodization and not ADVANCED_PERIODIZATION_AVAILABLE:
        print("[ADVANCED] WARNING advanced methodology requested but not available - using standard analysis")
        enable_advanced_periodization = False
    elif not enable_advanced_periodization:
        print("[ADVANCED] X Advanced Training Analysis DISABLED - using standard analysis")

    # Run comprehensive analysis
    coach = MasterClaudeCoach(intervals_key, claude_key, enable_advanced_periodization=enable_advanced_periodization)
    coach.run_comprehensive_analysis(args.activity_id)

if __name__ == "__main__":
    main()
