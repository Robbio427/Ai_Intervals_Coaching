"""
Configuration management for AI Intervals Coach.
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class IntervalsConfig:
    """Configuration for Intervals.icu API."""
    api_key: str
    athlete_id: str
    base_url: str
    api_version: str
    requests_per_minute: int
    burst_limit: int


@dataclass  
class AnalysisConfig:
    """Configuration for data analysis."""
    lookback_days: int
    min_activities: int
    metrics: List[str]


@dataclass
class CoachingConfig:
    """Configuration for coaching recommendations."""
    feedback_frequency: str
    recommendation_types: List[str]


class Config:
    """Main configuration class for AI Intervals Coach."""
    
    def __init__(self, config_path: str = None):
        """Initialize configuration from files and environment variables."""
        # Load .env file first
        load_dotenv()
        
        self.config_path = config_path or self._get_default_config_path()
        self._load_config()
        self._load_env_variables()
    
    def _get_default_config_path(self) -> str:
        """Get default configuration file path."""
        return str(Path(__file__).parent.parent.parent / "config" / "config.yaml")
    
    def _load_config(self):
        """Load configuration from YAML file."""
        try:
            with open(self.config_path, 'r') as f:
                self._config_data = yaml.safe_load(f)
        except FileNotFoundError:
            # Use defaults if config file not found
            self._config_data = self._get_default_config()
    
    def _load_env_variables(self):
        """Load sensitive configuration from environment variables."""
        self.intervals = IntervalsConfig(
            api_key=os.getenv('INTERVALS_API_KEY', ''),
            athlete_id=os.getenv('INTERVALS_ATHLETE_ID', ''),
            base_url=os.getenv('INTERVALS_BASE_URL', self._config_data.get('intervals', {}).get('base_url', '')),
            api_version=self._config_data.get('intervals', {}).get('api_version', 'v1'),
            requests_per_minute=self._config_data.get('intervals', {}).get('rate_limit', {}).get('requests_per_minute', 60),
            burst_limit=self._config_data.get('intervals', {}).get('rate_limit', {}).get('burst_limit', 10)
        )
        
        self.analysis = AnalysisConfig(
            lookback_days=self._config_data.get('analysis', {}).get('lookback_days', 90),
            min_activities=self._config_data.get('analysis', {}).get('min_activities', 10),
            metrics=self._config_data.get('analysis', {}).get('metrics', ['power', 'heart_rate', 'training_stress'])
        )
        
        self.coaching = CoachingConfig(
            feedback_frequency=self._config_data.get('coaching', {}).get('feedback_frequency', 'weekly'),
            recommendation_types=self._config_data.get('coaching', {}).get('recommendation_types', ['training_load', 'recovery'])
        )
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration if file is missing."""
        return {
            'intervals': {
                'api_version': 'v1',
                'base_url': 'https://intervals.icu/api/v1',
                'rate_limit': {
                    'requests_per_minute': 60,
                    'burst_limit': 10
                }
            },
            'analysis': {
                'lookback_days': 90,
                'min_activities': 10,
                'metrics': ['power', 'heart_rate', 'training_stress']
            },
            'coaching': {
                'feedback_frequency': 'weekly',
                'recommendation_types': ['training_load', 'recovery']
            }
        }
    
    def validate(self) -> bool:
        """Validate that required configuration is present."""
        if not self.intervals.api_key:
            raise ValueError("INTERVALS_API_KEY environment variable is required")
        if not self.intervals.athlete_id:
            raise ValueError("INTERVALS_ATHLETE_ID environment variable is required")
        return True
