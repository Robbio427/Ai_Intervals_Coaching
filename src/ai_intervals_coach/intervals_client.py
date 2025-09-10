"""
Intervals.icu API client for fetching training data.
"""
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

from .config import Config


@dataclass
class Activity:
    """Represents a single training activity."""
    id: str
    name: str
    type: str
    start_date_local: str
    moving_time: int
    distance: float
    total_elevation_gain: float
    average_power: Optional[float]
    normalized_power: Optional[float]
    weighted_average_power: Optional[float]
    average_heartrate: Optional[float]
    max_heartrate: Optional[float]
    training_stress_score: Optional[float]
    intensity_factor: Optional[float]
    variability_index: Optional[float]
    power_curve: Optional[Dict[int, float]]
    
    @classmethod
    def from_intervals_data(cls, data: Dict) -> 'Activity':
        """Create Activity from Intervals.icu API response."""
        return cls(
            id=str(data.get('id', '')),
            name=data.get('name', ''),
            type=data.get('type', ''),
            start_date_local=data.get('start_date_local', ''),
            moving_time=data.get('moving_time', 0),
            distance=data.get('distance', 0.0),
            total_elevation_gain=data.get('total_elevation_gain', 0.0),
            # Intervals.icu uses different field names for power data
            average_power=data.get('icu_average_watts') or data.get('average_watts'),
            normalized_power=data.get('icu_weighted_avg_watts') or data.get('np'),
            weighted_average_power=data.get('icu_weighted_avg_watts') or data.get('weighted_average_watts'),
            average_heartrate=data.get('average_heartrate'),
            max_heartrate=data.get('max_heartrate'),
            training_stress_score=data.get('icu_training_load') or data.get('tss'),
            intensity_factor=data.get('icu_intensity') or data.get('if'),
            variability_index=data.get('icu_variability_index') or data.get('vi'),
            power_curve=data.get('power_curve', {})
        )


@dataclass
class WellnessData:
    """Represents wellness/fitness metrics."""
    date: str
    ctl: Optional[float]  # Chronic Training Load (Fitness)
    atl: Optional[float]  # Acute Training Load (Fatigue)
    tsb: Optional[float]  # Training Stress Balance (Form)
    ramp_rate: Optional[float]
    
    @classmethod
    def from_intervals_data(cls, data: Dict) -> 'WellnessData':
        """Create WellnessData from Intervals.icu API response."""
        return cls(
            date=data.get('id', ''),
            ctl=data.get('ctl'),
            atl=data.get('atl'),
            tsb=data.get('tsb'),
            ramp_rate=data.get('ramp_rate')
        )


class IntervalsClient:
    """Client for interacting with Intervals.icu API."""
    
    def __init__(self, config: Config = None):
        """Initialize client with configuration."""
        self.config = config or Config()
        self.config.validate()
        
        self.session = requests.Session()
        self.session.auth = ('API_KEY', self.config.intervals.api_key)
        self.session.headers.update({
            'User-Agent': 'AI-Intervals-Coach/0.1.0'
        })
        
        # Rate limiting
        self._last_request_time = 0
        self._request_count = 0
        self._request_window_start = time.time()
    
    def _rate_limit(self):
        """Implement rate limiting for API requests."""
        current_time = time.time()
        
        # Reset counter if we've moved to a new minute window
        if current_time - self._request_window_start > 60:
            self._request_count = 0
            self._request_window_start = current_time
        
        # Check if we've hit the rate limit
        if self._request_count >= self.config.intervals.requests_per_minute:
            sleep_time = 60 - (current_time - self._request_window_start)
            if sleep_time > 0:
                time.sleep(sleep_time)
                self._request_count = 0
                self._request_window_start = time.time()
        
        # Minimum time between requests
        time_since_last = current_time - self._last_request_time
        min_interval = 60 / self.config.intervals.requests_per_minute
        if time_since_last < min_interval:
            time.sleep(min_interval - time_since_last)
        
        self._request_count += 1
        self._last_request_time = time.time()
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Dict:
        """Make a rate-limited API request."""
        self._rate_limit()
        
        url = f"{self.config.intervals.base_url}/{endpoint}"
        response = self.session.get(url, params=params)
        response.raise_for_status()
        
        return response.json()
    
    def get_activities(self, days_back: int = 90) -> List[Activity]:
        """Fetch activities from the last N days."""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        params = {
            'oldest': start_date.strftime('%Y-%m-%d'),
            'newest': end_date.strftime('%Y-%m-%d')
        }
        
        data = self._make_request(f'athlete/{self.config.intervals.athlete_id}/activities', params)
        return [Activity.from_intervals_data(activity) for activity in data]
    
    def get_wellness_data(self, days_back: int = 90) -> List[WellnessData]:
        """Fetch wellness/fitness data from the last N days."""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        params = {
            'oldest': start_date.strftime('%Y-%m-%d'),
            'newest': end_date.strftime('%Y-%m-%d')
        }
        
        data = self._make_request(f'athlete/{self.config.intervals.athlete_id}/wellness', params)
        return [WellnessData.from_intervals_data(entry) for entry in data]
    
    def get_power_curve(self, activity_id: str) -> Dict[int, float]:
        """Fetch power curve data for a specific activity."""
        data = self._make_request(f'activity/{activity_id}/power-curve')
        return {int(k): v for k, v in data.items() if v is not None}
    
    def get_athlete_info(self) -> Dict:
        """Fetch basic athlete information."""
        return self._make_request(f'athlete/{self.config.intervals.athlete_id}')
    
    def get_activity_power_curve(self, activity_id: str) -> Dict[int, float]:
        """Fetch power curve data for a specific activity from Intervals.icu."""
        try:
            # Get the activity details which may include power curve
            activity_data = self._make_request(f'activity/{activity_id}')
            
            # Try to get power curve from streams or intervals
            if 'power_curve' in activity_data and activity_data['power_curve']:
                return {int(k): v for k, v in activity_data['power_curve'].items() if v is not None}
            
            # If no direct power curve, try to construct from intervals or streams
            if 'interval_summary' in activity_data:
                # Extract best efforts from intervals
                power_curve = {}
                intervals = activity_data['interval_summary']
                for interval in intervals:
                    if 'duration' in interval and 'avg_watts' in interval:
                        duration_secs = interval['duration']
                        avg_watts = interval['avg_watts']
                        if duration_secs and avg_watts:
                            power_curve[duration_secs] = avg_watts
                return power_curve
            
            return {}
            
        except Exception as e:
            print(f"Could not fetch power curve for activity {activity_id}: {e}")
            return {}
    
    def get_power_profile(self) -> Dict:
        """Get athlete's current power profile including FTP and power curve."""
        try:
            # Get power curve data from athlete's profile
            power_data = self._make_request(f'athlete/{self.config.intervals.athlete_id}/power')
            return power_data
        except Exception as e:
            print(f"Could not fetch power profile: {e}")
            return {}
    
    def get_activities_detailed(self, days_back: int = 90) -> List[Activity]:
        """Fetch activities with detailed power data."""
        activities = self.get_activities(days_back)
        
        # Enhance activities with detailed power data for recent ones
        enhanced_activities = []
        for i, activity in enumerate(activities):
            if i < 10:  # Only get detailed data for recent 10 activities to avoid rate limits
                try:
                    detailed_data = self._make_request(f'activity/{activity.id}')
                    # Re-create activity with detailed data
                    enhanced_activity = Activity.from_intervals_data(detailed_data)
                    enhanced_activities.append(enhanced_activity)
                except:
                    # If detailed fetch fails, use the basic activity
                    enhanced_activities.append(activity)
            else:
                enhanced_activities.append(activity)
        
        return enhanced_activities
    
    def get_wellness_records(self, days_back: int = 90, format: str = 'json') -> List[Dict]:
        """Fetch wellness records for date range."""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        ext = '.csv' if format.lower() == 'csv' else ''
        params = {
            'oldest': start_date.strftime('%Y-%m-%d'),
            'newest': end_date.strftime('%Y-%m-%d')
        }
        
        return self._make_request(f'athlete/0/wellness{ext}', params)
    
    def update_wellness(self, date: str, wellness_data: Dict) -> Dict:
        """Update wellness record for a specific date."""
        url = f"{self.config.intervals.base_url}/athlete/0/wellness/{date}"
        response = self.session.put(url, json=wellness_data)
        response.raise_for_status()
        return response.json()
    
    def get_power_curves(self, type: str = 'Ride', days_back: int = 365, format: str = 'json') -> Dict:
        """Get athlete power curves for specified time period."""
        ext = '.csv' if format.lower() == 'csv' else ''
        end_date = datetime.now()
        curves = [f'{days_back}d']  # e.g. '365d' for past year
        
        params = {
            'type': type,
            'curves': curves,
            'includeRanks': True
        }
        
        return self._make_request(f'athlete/0/power-curves{ext}', params)
    
    def get_activity_power_curve(self, activity_id: str, format: str = 'json') -> Dict:
        """Get power curve for specific activity."""
        ext = '.csv' if format.lower() == 'csv' else ''
        return self._make_request(f'activity/{activity_id}/power-curve{ext}')
    
    def get_activity_streams(self, activity_id: str, stream_types: List[str] = None, format: str = 'json') -> List[Dict]:
        """Get activity stream data (power, hr, cadence, etc.)."""
        ext = '.csv' if format.lower() == 'csv' else ''
        params = {}
        if stream_types:
            params['types'] = stream_types
        
        return self._make_request(f'activity/{activity_id}/streams{ext}', params)
    
    def get_activity_intervals(self, activity_id: str) -> Dict:
        """Get intervals for a specific activity."""
        return self._make_request(f'activity/{activity_id}/intervals')
    
    def get_training_plan(self) -> Dict:
        """Get athlete's current training plan."""
        return self._make_request('athlete/0/training-plan')
    
    def get_workout_folders(self) -> List[Dict]:
        """Get athlete's workout library folders and plans."""
        return self._make_request('athlete/0/folders')
    
    def get_mmp_model(self, type: str = 'Ride') -> Dict:
        """Get power model used for %MMP workout steps."""
        params = {'type': type}
        return self._make_request('athlete/0/mmp-model', params)
    
    def search_activities(self, query: str, limit: int = 20, full_data: bool = False) -> List[Dict]:
        """Search activities by name or tag."""
        endpoint = 'activities/search-full' if full_data else 'activities/search'
        params = {'q': query, 'limit': limit}
        return self._make_request(f'athlete/0/{endpoint}', params)
    
    def get_gear(self, format: str = 'json') -> List[Dict]:
        """Get athlete's gear information."""
        ext = '.csv' if format.lower() == 'csv' else ''
        return self._make_request(f'athlete/0/gear{ext}')
    
    def get_activity_power_curves_range(self, oldest: str, newest: str, 
                                      activity_type: str = 'Ride', 
                                      format: str = 'json') -> Dict:
        """Get power curves for activities in date range."""
        ext = '.csv' if format.lower() == 'csv' else ''
        params = {
            'oldest': oldest,
            'newest': newest,
            'type': activity_type
        }
        return self._make_request(f'athlete/0/activity-power-curves{ext}', params)
