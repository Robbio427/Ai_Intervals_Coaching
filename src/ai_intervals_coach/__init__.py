"""
AI Intervals Coach - An AI-powered coaching system for endurance athletes.

This package integrates with Intervals.icu to provide intelligent training
guidance and insights based on your training data.
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .config import Config
from .intervals_client import IntervalsClient
from .athlete_analyzer import AthleteAnalyzer

__all__ = ["Config", "IntervalsClient", "AthleteAnalyzer"]
