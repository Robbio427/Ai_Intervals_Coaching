"""
Comprehensive fitness analysis system for gravel race preparation.
"""
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

from .intervals_client import IntervalsClient, Activity, WellnessData
from .config import Config


class ReadinessLevel(Enum):
    """Training readiness levels based on CTL."""
    BASE_BUILDING_NEEDED = "Base Building Needed"
    BUILD_PHASE_READY = "Build Phase Ready"  
    PEAK_PHASE_READY = "Peak Phase Ready"
    RACE_READY = "Race Ready"


class PowerZone(Enum):
    """Power training zones."""
    ZONE1 = "Active Recovery"
    ZONE2 = "Endurance"
    ZONE3 = "Tempo"
    ZONE4 = "Lactate Threshold"
    ZONE5 = "VO2 Max"
    ZONE6 = "Anaerobic Capacity"
    ZONE7 = "Neuromuscular Power"


@dataclass
class PowerZoneDistribution:
    """Distribution of time in power zones."""
    zone1_seconds: int = 0
    zone2_seconds: int = 0
    zone3_seconds: int = 0
    zone4_seconds: int = 0
    zone5_seconds: int = 0
    zone6_seconds: int = 0
    zone7_seconds: int = 0
    
    def get_zone_percentage(self, zone: PowerZone) -> float:
        """Get percentage of total time in a specific zone."""
        total_time = sum([
            self.zone1_seconds, self.zone2_seconds, self.zone3_seconds,
            self.zone4_seconds, self.zone5_seconds, self.zone6_seconds,
            self.zone7_seconds
        ])
        
        if total_time == 0:
            return 0.0
            
        zone_map = {
            PowerZone.ZONE1: self.zone1_seconds,
            PowerZone.ZONE2: self.zone2_seconds,
            PowerZone.ZONE3: self.zone3_seconds,
            PowerZone.ZONE4: self.zone4_seconds,
            PowerZone.ZONE5: self.zone5_seconds,
            PowerZone.ZONE6: self.zone6_seconds,
            PowerZone.ZONE7: self.zone7_seconds,
        }
        
        return (zone_map[zone] / total_time) * 100


@dataclass
class ClimbingAnalysis:
    """Analysis of climbing power capabilities."""
    power_at_5min: Optional[float] = None
    power_at_10min: Optional[float] = None
    power_at_20min: Optional[float] = None
    power_at_30min: Optional[float] = None
    power_at_1hour: Optional[float] = None
    power_to_weight_5min: Optional[float] = None
    power_to_weight_20min: Optional[float] = None
    climbing_ftp_estimate: Optional[float] = None
    
    def get_climbing_grade(self) -> str:
        """Assess climbing ability based on power-to-weight ratios."""
        if not self.power_to_weight_20min:
            return "Insufficient Data"
        
        if self.power_to_weight_20min > 4.5:
            return "Elite Climber"
        elif self.power_to_weight_20min > 4.0:
            return "Strong Climber"
        elif self.power_to_weight_20min > 3.5:
            return "Good Climber"
        elif self.power_to_weight_20min > 3.0:
            return "Moderate Climber"
        else:
            return "Developing Climber"


@dataclass
class EnduranceAnalysis:
    """Analysis of endurance capabilities."""
    sub_threshold_power: Optional[float] = None
    endurance_ratio: Optional[float] = None  # 4hr power / 1hr power
    aerobic_decoupling: Optional[float] = None
    endurance_grade: str = "Unknown"
    
    def assess_endurance(self, ftp: Optional[float]) -> str:
        """Assess endurance capacity for gravel racing."""
        if not self.endurance_ratio or not ftp:
            return "Insufficient Data"
        
        if self.endurance_ratio > 0.85:
            return "Excellent Endurance"
        elif self.endurance_ratio > 0.80:
            return "Good Endurance"
        elif self.endurance_ratio > 0.75:
            return "Fair Endurance"
        else:
            return "Endurance Needs Development"


@dataclass
class FitnessAssessment:
    """Comprehensive fitness assessment."""
    current_ctl: Optional[float] = None
    current_atl: Optional[float] = None
    current_tsb: Optional[float] = None
    ctl_trend: str = "Unknown"
    atl_ctl_ratio: Optional[float] = None
    form_status: str = "Unknown"
    readiness_level: ReadinessLevel = ReadinessLevel.BASE_BUILDING_NEEDED
    power_zone_distribution: PowerZoneDistribution = field(default_factory=PowerZoneDistribution)
    climbing_analysis: ClimbingAnalysis = field(default_factory=ClimbingAnalysis)
    endurance_analysis: EnduranceAnalysis = field(default_factory=EnduranceAnalysis)
    training_recommendations: List[str] = field(default_factory=list)


class AthleteAnalyzer:
    """Comprehensive fitness analysis system for gravel race preparation."""
    
    def __init__(self, config: Config = None):
        """Initialize the analyzer."""
        self.config = config or Config()
        self.client = IntervalsClient(self.config)
        self.activities: List[Activity] = []
        self.wellness_data: List[WellnessData] = []
        self.athlete_info: Dict = {}
        
    def load_data(self, days_back: int = 90):
        """Load athlete data from Intervals.icu."""
        print("Loading athlete data...")
        self.activities = self.client.get_activities_detailed(days_back)
        self.wellness_data = self.client.get_wellness_data(days_back)
        self.athlete_info = self.client.get_athlete_info()
        
        # Get power profile data
        try:
            self.power_profile = self.client.get_power_profile()
        except:
            self.power_profile = {}
        
        print(f"Loaded {len(self.activities)} activities and {len(self.wellness_data)} wellness entries")
        
        # Print power data summary
        power_activities = [a for a in self.activities if a.average_power]
        if power_activities:
            print(f"Found power data in {len(power_activities)} activities")
            print(f"Recent power: {power_activities[0].average_power}W (avg), {power_activities[0].normalized_power}W (NP)")
        else:
            print("No power data found in recent activities")
    
    def analyze_fitness_level(self) -> FitnessAssessment:
        """Perform comprehensive fitness analysis."""
        assessment = FitnessAssessment()
        
        if not self.wellness_data:
            return assessment
        
        # Get current fitness metrics
        latest_wellness = self.wellness_data[-1] if self.wellness_data else None
        if latest_wellness:
            assessment.current_ctl = latest_wellness.ctl
            assessment.current_atl = latest_wellness.atl
            assessment.current_tsb = latest_wellness.tsb
            
            # Calculate ATL/CTL ratio
            if latest_wellness.ctl and latest_wellness.ctl > 0:
                assessment.atl_ctl_ratio = latest_wellness.atl / latest_wellness.ctl
            
            # Assess readiness level
            assessment.readiness_level = self._assess_readiness_level(latest_wellness.ctl)
            
            # Analyze CTL trend
            assessment.ctl_trend = self._analyze_ctl_trend()
            
            # Assess form/freshness
            assessment.form_status = self._assess_form_status(latest_wellness.tsb)
        
        # Analyze power zones
        assessment.power_zone_distribution = self._analyze_power_zones()
        
        # Analyze climbing ability
        assessment.climbing_analysis = self._analyze_climbing_power()
        
        # Analyze endurance capacity
        assessment.endurance_analysis = self._analyze_endurance_capacity()
        
        # Generate recommendations
        assessment.training_recommendations = self._generate_recommendations(assessment)
        
        return assessment
    
    def _assess_readiness_level(self, ctl: Optional[float]) -> ReadinessLevel:
        """Determine training readiness based on CTL."""
        if not ctl:
            return ReadinessLevel.BASE_BUILDING_NEEDED
        
        if ctl < 40:
            return ReadinessLevel.BASE_BUILDING_NEEDED
        elif ctl < 60:
            return ReadinessLevel.BUILD_PHASE_READY
        elif ctl < 80:
            return ReadinessLevel.PEAK_PHASE_READY
        else:
            return ReadinessLevel.RACE_READY
    
    def _analyze_ctl_trend(self) -> str:
        """Analyze CTL trend over last 4 weeks."""
        if len(self.wellness_data) < 28:
            return "Insufficient Data"
        
        recent_ctl = [w.ctl for w in self.wellness_data[-14:] if w.ctl]
        older_ctl = [w.ctl for w in self.wellness_data[-28:-14] if w.ctl]
        
        if not recent_ctl or not older_ctl:
            return "Insufficient Data"
        
        recent_avg = np.mean(recent_ctl)
        older_avg = np.mean(older_ctl)
        
        change_percent = ((recent_avg - older_avg) / older_avg) * 100
        
        if change_percent > 5:
            return "Increasing"
        elif change_percent < -5:
            return "Decreasing"
        else:
            return "Stable"
    
    def _assess_form_status(self, tsb: Optional[float]) -> str:
        """Assess current form/freshness status."""
        if tsb is None:
            return "Unknown"
        
        if tsb > 25:
            return "Very Fresh (possible detraining)"
        elif tsb > 10:
            return "Fresh (good for hard training)"
        elif tsb > -10:
            return "Neutral (balanced)"
        elif tsb > -30:
            return "Fatigued (recovery recommended)"
        else:
            return "Very Fatigued (rest needed)"
    
    def _analyze_power_zones(self) -> PowerZoneDistribution:
        """Analyze power zone distribution from recent activities."""
        distribution = PowerZoneDistribution()
        
        # Get estimated FTP
        ftp = self._estimate_ftp()
        if not ftp:
            return distribution
        
        # Define zone boundaries (based on Coggan zones)
        zones = {
            PowerZone.ZONE1: (0, 0.55 * ftp),
            PowerZone.ZONE2: (0.55 * ftp, 0.75 * ftp),
            PowerZone.ZONE3: (0.75 * ftp, 0.90 * ftp),
            PowerZone.ZONE4: (0.90 * ftp, 1.05 * ftp),
            PowerZone.ZONE5: (1.05 * ftp, 1.20 * ftp),
            PowerZone.ZONE6: (1.20 * ftp, 1.50 * ftp),
            PowerZone.ZONE7: (1.50 * ftp, float('inf')),
        }
        
        # Analyze recent activities (last 4 weeks)
        recent_activities = [a for a in self.activities 
                           if self._days_ago(a.start_date_local) <= 28 
                           and a.average_power]
        
        for activity in recent_activities:
            if not activity.average_power or not activity.moving_time:
                continue
            
            # Simplified zone analysis using average power
            # In real implementation, would use detailed power data
            avg_power = activity.average_power
            time_seconds = activity.moving_time
            
            for zone, (min_power, max_power) in zones.items():
                if min_power <= avg_power < max_power:
                    if zone == PowerZone.ZONE1:
                        distribution.zone1_seconds += time_seconds
                    elif zone == PowerZone.ZONE2:
                        distribution.zone2_seconds += time_seconds
                    elif zone == PowerZone.ZONE3:
                        distribution.zone3_seconds += time_seconds
                    elif zone == PowerZone.ZONE4:
                        distribution.zone4_seconds += time_seconds
                    elif zone == PowerZone.ZONE5:
                        distribution.zone5_seconds += time_seconds
                    elif zone == PowerZone.ZONE6:
                        distribution.zone6_seconds += time_seconds
                    elif zone == PowerZone.ZONE7:
                        distribution.zone7_seconds += time_seconds
                    break
        
        return distribution
    
    def _analyze_climbing_power(self) -> ClimbingAnalysis:
        """Analyze climbing power from power curve data."""
        analysis = ClimbingAnalysis()
        
        # Try to get power data from activities with power
        power_activities = [a for a in self.activities if a.average_power and a.moving_time > 1200]  # At least 20 min
        
        if not power_activities:
            return analysis
        
        # Get best power values from activities
        best_powers = {}
        durations_to_check = {
            300: 'power_at_5min',    # 5 minutes
            600: 'power_at_10min',   # 10 minutes  
            1200: 'power_at_20min',  # 20 minutes
            1800: 'power_at_30min',  # 30 minutes
            3600: 'power_at_1hour'   # 1 hour
        }
        
        # For each duration, find the best power from activities of that length or longer
        for duration_secs, attr_name in durations_to_check.items():
            suitable_activities = [a for a in power_activities if a.moving_time >= duration_secs]
            if suitable_activities:
                # Use normalized power as it's more representative for sustained efforts
                best_power = max(a.normalized_power or a.average_power for a in suitable_activities)
                setattr(analysis, attr_name, best_power)
                
        # If we have short activities, use their average power for shorter durations
        if not analysis.power_at_5min:
            short_activities = [a for a in power_activities if 300 <= a.moving_time < 1200]
            if short_activities:
                analysis.power_at_5min = max(a.normalized_power or a.average_power for a in short_activities)
        
        # Calculate power-to-weight ratios if weight is available
        weight = self.athlete_info.get('icu_weight') or self.athlete_info.get('weight_kg') or self.athlete_info.get('weight')
        if weight:
            if analysis.power_at_5min:
                analysis.power_to_weight_5min = analysis.power_at_5min / weight
            if analysis.power_at_20min:
                analysis.power_to_weight_20min = analysis.power_at_20min / weight
        
        # Get FTP from our FTP estimation method
        ftp = self._estimate_ftp()
        if ftp:
            analysis.climbing_ftp_estimate = ftp
        elif analysis.power_at_20min:
            analysis.climbing_ftp_estimate = analysis.power_at_20min * 0.95
        
        return analysis
    
    def _analyze_endurance_capacity(self) -> EnduranceAnalysis:
        """Analyze endurance capacity for long gravel races."""
        analysis = EnduranceAnalysis()
        
        # Look for long rides (>3 hours) in recent data
        long_rides = [a for a in self.activities 
                     if a.moving_time > 10800 and a.average_power]  # >3 hours
        
        if not long_rides:
            return analysis
        
        # Calculate endurance metrics from longest rides
        longest_ride = max(long_rides, key=lambda x: x.moving_time)
        
        if longest_ride.normalized_power:
            analysis.sub_threshold_power = longest_ride.normalized_power
        
        # Calculate endurance ratio if we have both long and short power data
        ftp = self._estimate_ftp()
        if analysis.sub_threshold_power and ftp:
            analysis.endurance_ratio = analysis.sub_threshold_power / ftp
            analysis.endurance_grade = analysis.assess_endurance(ftp)
        
        # Calculate aerobic decoupling if heart rate data available
        if longest_ride.average_heartrate:
            # This is simplified - would need detailed HR/power data for real calculation
            analysis.aerobic_decoupling = 5.0  # Placeholder
        
        return analysis
    
    def _estimate_ftp(self) -> Optional[float]:
        """Estimate FTP from Intervals.icu data and recent activities."""
        # First, try to get FTP from the most recent activity's power model
        if self.activities:
            for activity in self.activities[:3]:  # Check recent activities
                try:
                    activity_data = self.client._make_request(f'activity/{activity.id}')
                    # Prefer power model FTP (icu_pm_ftp_watts) as it's the modeled FTP
                    if 'icu_pm_ftp_watts' in activity_data and activity_data['icu_pm_ftp_watts']:
                        ftp = float(activity_data['icu_pm_ftp_watts'])
                        print(f"Using power model FTP: {ftp}W")
                        return ftp
                    # Fallback to rolling FTP estimate
                    if 'icu_rolling_ftp' in activity_data and activity_data['icu_rolling_ftp']:
                        ftp = float(activity_data['icu_rolling_ftp'])  
                        print(f"Using rolling FTP: {ftp}W")
                        return ftp
                    # Final fallback to activity FTP
                    if 'icu_ftp' in activity_data and activity_data['icu_ftp']:
                        ftp = float(activity_data['icu_ftp'])
                        print(f"Using activity FTP: {ftp}W")
                        return ftp
                except:
                    continue
        
        # Try to get FTP from athlete info
        if hasattr(self, 'athlete_info') and self.athlete_info:
            if 'icu_ftp' in self.athlete_info:
                return self.athlete_info['icu_ftp']
        
        # Fallback: Look for 20-minute best power from recent activities
        best_20min_powers = []
        for activity in self.activities:
            if activity.power_curve and 1200 in activity.power_curve:
                best_20min_powers.append(activity.power_curve[1200])
        
        if best_20min_powers:
            return max(best_20min_powers) * 0.95
        
        # Final fallback: highest normalized power from longer activities
        long_activities = [a for a in self.activities 
                          if a.moving_time > 3600 and a.normalized_power]
        
        if long_activities:
            return max(a.normalized_power for a in long_activities)
        
        return None
    
    def _days_ago(self, date_string: str) -> int:
        """Calculate days ago from date string."""
        try:
            # Python 3.6 compatible date parsing
            date_str = date_string[:10]  # Get just YYYY-MM-DD part
            activity_date = datetime.strptime(date_str, '%Y-%m-%d')
            return (datetime.now() - activity_date).days
        except:
            return 999  # Return large number if parsing fails
    
    def _generate_recommendations(self, assessment: FitnessAssessment) -> List[str]:
        """Generate training recommendations based on assessment."""
        recommendations = []
        
        # CTL-based recommendations
        if assessment.readiness_level == ReadinessLevel.BASE_BUILDING_NEEDED:
            recommendations.extend([
                "Focus on building aerobic base with Zone 2 endurance rides",
                "Gradually increase training volume by 10-15% per week",
                "Include 2-3 longer rides per week (2-4 hours)",
                "Target CTL of 40-50 before moving to build phase"
            ])
        elif assessment.readiness_level == ReadinessLevel.BUILD_PHASE_READY:
            recommendations.extend([
                "Begin incorporating threshold and tempo intervals",
                "Add climbing-specific workouts twice per week",
                "Continue building volume while adding intensity",
                "Target race-specific efforts (sustained power)"
            ])
        elif assessment.readiness_level == ReadinessLevel.PEAK_PHASE_READY:
            recommendations.extend([
                "Focus on race-specific intensities and durations",
                "Practice nutrition and pacing strategies",
                "Include brick workouts and back-to-back long days",
                "Begin planned taper 2-3 weeks before race"
            ])
        elif assessment.readiness_level == ReadinessLevel.RACE_READY:
            recommendations.extend([
                "Maintain fitness with short, high-quality workouts",
                "Focus on recovery and race preparation",
                "Practice race-day routines and equipment",
                "Trust your training and stay fresh"
            ])
        
        # Form-based recommendations
        if assessment.current_tsb and assessment.current_tsb < -20:
            recommendations.append("Consider taking 2-3 easy days to improve freshness")
        elif assessment.current_tsb and assessment.current_tsb > 15:
            recommendations.append("Good form for hard training - consider a breakthrough workout")
        
        # Power zone recommendations
        zone2_pct = assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE2)
        if zone2_pct < 60:
            recommendations.append("Increase Zone 2 (endurance) training - should be 60-70% of total training time")
        
        # Climbing-specific recommendations
        if assessment.climbing_analysis.power_to_weight_20min:
            if assessment.climbing_analysis.power_to_weight_20min < 3.5:
                recommendations.extend([
                    "Focus on climbing-specific intervals",
                    "Consider weight management if appropriate",
                    "Include hill repeats and sustained climbs in training"
                ])
        
        # Endurance recommendations
        if assessment.endurance_analysis.endurance_ratio and assessment.endurance_analysis.endurance_ratio < 0.75:
            recommendations.extend([
                "Prioritize long, steady endurance rides",
                "Practice race-pace efforts on longer rides",
                "Work on metabolic efficiency and fat utilization"
            ])
        
        return recommendations
    
    def generate_fitness_charts(self, save_path: str = None) -> Dict[str, Any]:
        """Generate fitness visualization charts."""
        charts = {}
        
        if not self.wellness_data:
            return charts
        
        # CTL/ATL/TSB Chart
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        dates = []
        for w in self.wellness_data:
            if w.date:
                try:
                    # Python 3.6 compatible date parsing
                    date_str = w.date.replace('Z', '+00:00')
                    dates.append(datetime.strptime(date_str[:10], '%Y-%m-%d'))
                except:
                    continue
        ctl_values = [w.ctl for w in self.wellness_data if w.ctl is not None]
        atl_values = [w.atl for w in self.wellness_data if w.atl is not None]
        tsb_values = [w.tsb for w in self.wellness_data if w.tsb is not None]
        
        if dates and len(dates) == len(ctl_values):
            ax1.plot(dates, ctl_values, label='CTL (Fitness)', color='blue', linewidth=2)
            ax1.plot(dates, atl_values, label='ATL (Fatigue)', color='red', linewidth=2)
            ax1.set_ylabel('Training Load')
            ax1.set_title('Fitness and Fatigue Trends (90 days)')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            ax2.plot(dates, tsb_values, label='TSB (Form)', color='green', linewidth=2)
            ax2.axhline(y=0, color='black', linestyle='--', alpha=0.5)
            ax2.fill_between(dates, tsb_values, 0, 
                           where=[tsb >= 0 for tsb in tsb_values], 
                           color='green', alpha=0.3, label='Fresh')
            ax2.fill_between(dates, tsb_values, 0,
                           where=[tsb < 0 for tsb in tsb_values],
                           color='red', alpha=0.3, label='Fatigued')
            ax2.set_ylabel('Training Stress Balance')
            ax2.set_xlabel('Date')
            ax2.set_title('Form/Freshness')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(f"{save_path}/ctl_atl_tsb_chart.png", dpi=300, bbox_inches='tight')
        charts['ctl_atl_tsb'] = plt
        
        # Power Zone Distribution Chart
        assessment = self.analyze_fitness_level()
        distribution = assessment.power_zone_distribution
        
        zone_labels = ['Z1', 'Z2', 'Z3', 'Z4', 'Z5', 'Z6', 'Z7']
        zone_percentages = [
            distribution.get_zone_percentage(PowerZone.ZONE1),
            distribution.get_zone_percentage(PowerZone.ZONE2),
            distribution.get_zone_percentage(PowerZone.ZONE3),
            distribution.get_zone_percentage(PowerZone.ZONE4),
            distribution.get_zone_percentage(PowerZone.ZONE5),
            distribution.get_zone_percentage(PowerZone.ZONE6),
            distribution.get_zone_percentage(PowerZone.ZONE7),
        ]
        
        fig, ax = plt.subplots(figsize=(10, 8))
        colors = ['lightblue', 'green', 'yellow', 'orange', 'red', 'purple', 'pink']
        wedges, texts, autotexts = ax.pie(zone_percentages, labels=zone_labels, 
                                         colors=colors, autopct='%1.1f%%', startangle=90)
        ax.set_title('Power Zone Distribution (Last 4 Weeks)', fontsize=16)
        
        if save_path:
            plt.savefig(f"{save_path}/power_zone_distribution.png", dpi=300, bbox_inches='tight')
        charts['power_zones'] = plt
        
        return charts
    
    def generate_comprehensive_report(self) -> str:
        """Generate a comprehensive fitness report for 60-mile mountainous gravel race."""
        assessment = self.analyze_fitness_level()
        
        report = f"""
# Gravel Race Fitness Analysis Report
## 60-Mile Mountainous Gravel Race Preparation

### Current Fitness Status
- **Chronic Training Load (CTL)**: {assessment.current_ctl or 'N/A'}
- **Acute Training Load (ATL)**: {assessment.current_atl or 'N/A'}
- **Training Stress Balance (TSB)**: {assessment.current_tsb or 'N/A'}
- **CTL Trend**: {assessment.ctl_trend}
- **Form Status**: {assessment.form_status}

### Readiness Assessment
**Current Level**: {assessment.readiness_level.value}

### Climbing Analysis
- **5-min Power**: {assessment.climbing_analysis.power_at_5min or 'N/A'} W
- **20-min Power**: {assessment.climbing_analysis.power_at_20min or 'N/A'} W
- **Power-to-Weight (20min)**: {assessment.climbing_analysis.power_to_weight_20min or 'N/A'} W/kg
- **Climbing Grade**: {assessment.climbing_analysis.get_climbing_grade()}
- **Estimated FTP**: {assessment.climbing_analysis.climbing_ftp_estimate or 'N/A'} W

### Endurance Analysis
- **Sub-Threshold Power**: {assessment.endurance_analysis.sub_threshold_power or 'N/A'} W
- **Endurance Ratio**: {assessment.endurance_analysis.endurance_ratio or 'N/A'}
- **Endurance Grade**: {assessment.endurance_analysis.endurance_grade}

### Power Zone Distribution (Last 4 Weeks)
- **Zone 1 (Active Recovery)**: {assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE1):.1f}%
- **Zone 2 (Endurance)**: {assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE2):.1f}%
- **Zone 3 (Tempo)**: {assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE3):.1f}%
- **Zone 4 (Threshold)**: {assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE4):.1f}%
- **Zone 5 (VO2 Max)**: {assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE5):.1f}%

### Training Recommendations for Gravel Race Success

"""
        
        for i, recommendation in enumerate(assessment.training_recommendations, 1):
            report += f"{i}. {recommendation}\n"
        
        report += f"""

### Race-Specific Preparation Guidelines

#### For 60-Mile Mountainous Gravel Race:
1. **Endurance Focus**: Target 4-6 hour training rides to build specific endurance
2. **Climbing Preparation**: Include 2-3 climbing sessions per week with sustained efforts
3. **Surface Practice**: Train on similar gravel surfaces and technical terrain
4. **Fueling Strategy**: Practice race nutrition during long training rides
5. **Bike Handling**: Develop skills for loose surfaces, descending, and technical sections

#### Pacing Strategy Recommendations:
- **First 20 miles**: Stay conservative, 5-10% below threshold power
- **Climbing sections**: Use power-to-weight targets, manage effort on steeper grades  
- **Technical sections**: Focus on bike handling, power is secondary
- **Final 15 miles**: Gradually increase effort based on remaining energy

#### Equipment Considerations:
- Tire pressure optimization for gravel surfaces
- Gear ratios appropriate for sustained climbing
- Comfort setup for 4-6 hour ride duration

### Analysis Summary
Based on your current fitness data, you are at the **{assessment.readiness_level.value}** stage. 
Focus on the specific recommendations above to optimize your preparation for the mountainous gravel race.

Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        return report
