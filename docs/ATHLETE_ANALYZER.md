# AthleteAnalyzer - Comprehensive Fitness Analysis System

The `AthleteAnalyzer` class provides comprehensive fitness analysis for gravel race preparation, integrating with Intervals.icu to deliver intelligent training guidance and performance insights.

## Overview

This system analyzes your training data to provide:

1. **Fitness Level Analysis** - CTL/ATL/TSB trends and form assessment
2. **Gravel-Specific Assessments** - Climbing power and endurance capacity evaluation  
3. **Readiness Scoring** - 4-tier classification system for training phase recommendations
4. **Power Zone Analysis** - Training load distribution across power zones
5. **Comprehensive Reports** - Detailed recommendations for 60-mile mountainous gravel races

## Quick Start

### 1. Setup Environment Variables

```bash
# Copy the environment template
cp .env.template .env

# Edit .env with your credentials
INTERVALS_API_KEY=your_intervals_api_key_here
INTERVALS_ATHLETE_ID=your_athlete_id_here
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Analysis

```python
from ai_intervals_coach import AthleteAnalyzer

# Initialize analyzer
analyzer = AthleteAnalyzer()

# Load data from Intervals.icu
analyzer.load_data(days_back=90)

# Perform comprehensive analysis
assessment = analyzer.analyze_fitness_level()

# Generate detailed report
report = analyzer.generate_comprehensive_report()
print(report)
```

### 4. Generate Charts

```python
# Generate fitness visualization charts
charts = analyzer.generate_fitness_charts(save_path="./output")

# Charts saved:
# - ctl_atl_tsb_chart.png (fitness/fatigue trends)
# - power_zone_distribution.png (training load distribution)
```

## Core Features

### Fitness Level Analysis

Analyzes current fitness using Intervals.icu's CTL/ATL/TSB model:

- **CTL (Chronic Training Load)**: Long-term fitness indicator
- **ATL (Acute Training Load)**: Short-term fatigue indicator  
- **TSB (Training Stress Balance)**: Form/freshness indicator
- **Trend Analysis**: CTL progression over 4-week periods

```python
assessment = analyzer.analyze_fitness_level()

print(f"Current CTL: {assessment.current_ctl}")
print(f"Form Status: {assessment.form_status}")
print(f"CTL Trend: {assessment.ctl_trend}")
```

### Readiness Scoring System

4-tier classification based on CTL values:

| Level | CTL Range | Description | Focus |
|-------|-----------|-------------|-------|
| **Base Building Needed** | < 40 | Low fitness base | Zone 2 endurance work |
| **Build Phase Ready** | 40-60 | Ready for intensity | Threshold/tempo work |  
| **Peak Phase Ready** | 60-80 | Ready for specificity | Race-specific training |
| **Race Ready** | 80+ | Peak fitness | Maintenance/taper |

```python
readiness = assessment.readiness_level
print(f"Current readiness: {readiness.value}")
```

### Gravel-Specific Assessments

#### Climbing Power Analysis

Analyzes power at different durations to assess climbing ability:

- **5-minute power**: Short climb capability
- **20-minute power**: Sustained climb power (FTP estimate)
- **Power-to-weight ratios**: Critical for climbing performance
- **Climbing grade assessment**: Elite/Strong/Good/Moderate/Developing

```python
climbing = assessment.climbing_analysis
print(f"20-min Power: {climbing.power_at_20min} W")
print(f"Power-to-Weight: {climbing.power_to_weight_20min} W/kg")
print(f"Climbing Grade: {climbing.get_climbing_grade()}")
```

#### Endurance Capacity Evaluation

Analyzes long-duration performance for gravel racing:

- **Sub-threshold power**: Sustainable power from long rides
- **Endurance ratio**: Long power / short power ratio
- **Endurance grading**: Excellent/Good/Fair/Needs Development

```python
endurance = assessment.endurance_analysis
print(f"Endurance Ratio: {endurance.endurance_ratio}")
print(f"Endurance Grade: {endurance.endurance_grade}")
```

### Power Zone Distribution

Analyzes training load distribution across 7 power zones:

- **Zone 1**: Active Recovery (< 55% FTP)
- **Zone 2**: Endurance (55-75% FTP) - Should be 60-70% of training
- **Zone 3**: Tempo (75-90% FTP)
- **Zone 4**: Lactate Threshold (90-105% FTP)
- **Zone 5**: VO2 Max (105-120% FTP)
- **Zone 6**: Anaerobic Capacity (120-150% FTP)
- **Zone 7**: Neuromuscular Power (>150% FTP)

```python
zones = assessment.power_zone_distribution
zone2_pct = zones.get_zone_percentage(PowerZone.ZONE2)
print(f"Zone 2 Training: {zone2_pct:.1f}%")
```

## Training Recommendations

The system generates specific recommendations based on:

### CTL-Based Recommendations
- **Base Building**: Focus on Zone 2, gradual volume increases
- **Build Phase**: Add threshold work and climbing intervals
- **Peak Phase**: Race-specific training and brick workouts
- **Race Ready**: Maintenance and taper protocols

### Form-Based Recommendations
- **Fatigued (TSB < -20)**: Recovery recommendations
- **Fresh (TSB > 15)**: Breakthrough workout suggestions
- **Balanced (-10 to 10)**: Maintain current training

### Zone Distribution Recommendations
- **Low Zone 2 (<60%)**: Increase endurance base
- **High intensity**: Better polarization advice

### Gravel-Specific Recommendations
- **Climbing power**: Hill repeats and sustained climb work
- **Endurance deficits**: Long steady rides and metabolic work
- **Race preparation**: Surface practice and bike handling

## Race-Specific Features

### 60-Mile Mountainous Gravel Race Preparation

The system provides specific guidance for long gravel races:

#### Pacing Strategy
- **First 20 miles**: Conservative pacing (5-10% below threshold)
- **Climbing sections**: Power-to-weight target management
- **Technical sections**: Bike handling priority
- **Final 15 miles**: Progressive effort based on energy reserves

#### Training Focus Areas
- **4-6 hour endurance rides** for race-specific adaptation
- **Climbing-specific workouts** (sustained efforts)
- **Surface practice** on similar gravel terrain
- **Nutrition strategy** practice during long rides
- **Bike handling skills** for technical sections

#### Equipment Considerations
- Tire pressure optimization for gravel surfaces
- Gear ratios for sustained climbing
- Comfort setup for long duration

## API Reference

### AthleteAnalyzer Class

```python
class AthleteAnalyzer:
    def __init__(self, config: Config = None)
    def load_data(self, days_back: int = 90)
    def analyze_fitness_level(self) -> FitnessAssessment
    def generate_fitness_charts(self, save_path: str = None) -> Dict[str, Any]
    def generate_comprehensive_report(self) -> str
```

### FitnessAssessment Dataclass

```python
@dataclass
class FitnessAssessment:
    current_ctl: Optional[float]
    current_atl: Optional[float] 
    current_tsb: Optional[float]
    ctl_trend: str
    form_status: str
    readiness_level: ReadinessLevel
    power_zone_distribution: PowerZoneDistribution
    climbing_analysis: ClimbingAnalysis
    endurance_analysis: EnduranceAnalysis
    training_recommendations: List[str]
```

### ClimbingAnalysis Dataclass

```python
@dataclass
class ClimbingAnalysis:
    power_at_5min: Optional[float]
    power_at_20min: Optional[float]
    power_to_weight_20min: Optional[float]
    climbing_ftp_estimate: Optional[float]
    
    def get_climbing_grade(self) -> str
```

### EnduranceAnalysis Dataclass

```python
@dataclass  
class EnduranceAnalysis:
    sub_threshold_power: Optional[float]
    endurance_ratio: Optional[float]
    endurance_grade: str
    
    def assess_endurance(self, ftp: Optional[float]) -> str
```

## Example Usage

See `examples/gravel_race_analysis.py` for a complete example that demonstrates:

- Loading athlete data
- Performing comprehensive analysis
- Generating reports and charts
- Displaying results with proper formatting

```bash
python examples/gravel_race_analysis.py
```

## Configuration

The system uses `config/config.yaml` for settings:

```yaml
analysis:
  lookback_days: 90      # Data analysis period
  min_activities: 10     # Minimum activities required
  
intervals:
  rate_limit:
    requests_per_minute: 60
    burst_limit: 10
```

Environment variables override config file settings:
- `INTERVALS_API_KEY`: Your Intervals.icu API key
- `INTERVALS_ATHLETE_ID`: Your athlete ID
- `INTERVALS_BASE_URL`: API base URL (optional)

## Troubleshooting

### Common Issues

1. **"No activities found"**
   - Check API credentials are correct
   - Verify athlete ID matches your Intervals.icu account
   - Ensure you have activities in the analysis period

2. **"Insufficient Data" messages**
   - Need at least 10 activities for meaningful analysis
   - Power curve data required for climbing analysis
   - Long rides (>3 hours) needed for endurance analysis

3. **Chart generation fails**
   - Install matplotlib: `pip install matplotlib`
   - Check write permissions for output directory

4. **Rate limiting errors**
   - Intervals.icu limits to 60 requests/minute
   - System automatically handles rate limiting
   - Large data requests may take time

### Data Requirements

For optimal analysis results:

- **Minimum**: 4 weeks of consistent training data
- **Recommended**: 12+ weeks of varied training
- **Power data**: Required for zone and climbing analysis
- **Long rides**: Needed for endurance assessment (3+ hours)
- **Heart rate**: Helpful for additional insights

## Advanced Usage

### Custom Analysis Periods

```python
# Analyze last 6 months
analyzer.load_data(days_back=180)

# Focus on recent training
analyzer.load_data(days_back=28)
```

### Accessing Raw Data

```python
# Direct access to activities and wellness data
for activity in analyzer.activities:
    print(f"{activity.name}: {activity.training_stress_score} TSS")

for wellness in analyzer.wellness_data:
    print(f"{wellness.date}: CTL={wellness.ctl}")
```

### Custom Recommendations

```python
assessment = analyzer.analyze_fitness_level()

# Add custom recommendations based on your analysis
if assessment.current_ctl and assessment.current_ctl > 70:
    assessment.training_recommendations.append("Consider race simulation workouts")
```

This comprehensive fitness analysis system provides the insights needed to optimize training for challenging gravel races. The combination of established training metrics with gravel-specific assessments delivers actionable recommendations for peak performance.
