# 🚀 Enhanced API Features

This document outlines the comprehensive Intervals.icu API integration added to AI Intervals Coach.

## 📋 New API Endpoints Integrated

### **1. Wellness & Recovery Tracking**

```python
# Get wellness records for date range
wellness_data = client.get_wellness_records(days_back=30, format='json')

# Update wellness record for specific date
client.update_wellness('2025-09-10', {
    'sleep_quality': 4,
    'motivation': 3,
    'resting_hr': 52
})
```

**Key Features:**
- Sleep quality and duration tracking
- Resting heart rate trends
- HRV (Heart Rate Variability) analysis
- Motivation and fatigue scoring
- Automated wellness score calculation (1-10)

### **2. Advanced Power Analysis**

```python
# Get comprehensive power curves
power_curves = client.get_power_curves(type='Ride', days_back=365, format='json')

# Activity-specific power curve
activity_curve = client.get_activity_power_curve('activity_id', format='json')

# Power curves for date range
range_curves = client.get_activity_power_curves_range(
    oldest='2025-08-01', 
    newest='2025-09-01', 
    activity_type='Ride'
)
```

**Key Features:**
- Multi-timeframe power curve analysis (1min, 5min, 20min, 1hr)
- FTP estimation and tracking
- Power progression trends
- Watts per kg calculations
- Performance ranking data

### **3. Training Plan Management**

```python
# Get current training plan
training_plan = client.get_training_plan()

# Access workout library
workout_folders = client.get_workout_folders()

# Get power model for workout planning
mmp_model = client.get_mmp_model(type='Ride')
```

**Key Features:**
- Active training plan detection
- Workout library access
- Plan adherence tracking
- MMP (Maximal Minute Power) model integration

### **4. Detailed Activity Analysis**

```python
# Get activity stream data (power, HR, cadence, etc.)
streams = client.get_activity_streams('activity_id', 
    stream_types=['watts', 'heartrate', 'cadence'])

# Get activity intervals
intervals = client.get_activity_intervals('activity_id')

# Search activities
results = client.search_activities('threshold', limit=10, full_data=True)
```

**Key Features:**
- Granular activity stream data
- Interval analysis and detection
- Advanced activity search capabilities
- Full activity data with intervals

### **5. Gear & Equipment Tracking**

```python
# Get gear information
gear_data = client.get_gear(format='json')
```

**Key Features:**
- Equipment usage tracking
- Maintenance reminder alerts
- Total distance per gear item
- Service scheduling

## 🧠 Enhanced AI Coaching Features

### **1. Comprehensive Fitness Analysis**

The new `EnhancedWorkoutCoach` provides:

```bash
./ai-coach enhanced
```

**Analysis Components:**
- **Wellness Trend Analysis** - Sleep, HRV, motivation trends
- **Power Curve Progression** - Fitness development tracking
- **Training Load Trends** - TSS patterns and periodization
- **Gear Status** - Equipment maintenance needs
- **Training Plan Adherence** - Plan compliance tracking

### **2. Intelligent Readiness Scoring**

**Readiness Score (1-10) Based On:**
- Wellness metrics (sleep, HRV, motivation)
- Training load progression
- Recovery indicators
- Equipment status

### **3. AI-Powered Recommendations**

**Smart Recommendations Include:**
- 🚀 High readiness - intensity recommendations
- ✅ Normal training progression advice
- ⚠️ Moderate concerns - adjustment suggestions
- 🛑 Recovery prioritization alerts
- 🔧 Equipment maintenance reminders

## 💻 Usage Examples

### **Quick Enhanced Analysis**
```bash
cd ai-intervals-coach
./ai-coach enhanced
```

### **Smart Workout Adjustment**
```bash
./ai-coach adjust
```

### **Comprehensive Reports**
The system generates detailed Markdown reports:
- `output/comprehensive_coaching_report_YYYYMMDD_HHMMSS.md`
- `output/advanced_workout_adjustment_YYYYMMDD_HHMMSS.md`

## ⚙️ Configuration

Enhanced features are configured in `config/config.yaml`:

```yaml
intervals:
  # Enhanced API features
  wellness:
    enabled: true
    default_days_back: 30
  
  power_analysis:
    enabled: true
    key_durations: [60, 300, 1200, 3600]  # 1min, 5min, 20min, 1hr
    include_rankings: true
  
  gear_tracking:
    enabled: true
    maintenance_alerts: true
  
  training_plan:
    enabled: true
    adherence_tracking: true
```

## 🔗 API Endpoint Reference

### **Core Methods Added to IntervalsClient:**

| Method | Purpose | Example |
|--------|---------|---------|
| `get_wellness_records()` | Wellness data for date range | Track sleep, HRV trends |
| `update_wellness()` | Update wellness for date | Log daily wellness metrics |
| `get_power_curves()` | Comprehensive power analysis | Track fitness progression |
| `get_activity_streams()` | Detailed activity data | Analyze workout execution |
| `get_training_plan()` | Current training plan | Check plan adherence |
| `get_gear()` | Equipment tracking | Monitor maintenance needs |
| `search_activities()` | Smart activity search | Find similar workouts |
| `get_mmp_model()` | Power modeling | Workout intensity planning |

## 🎯 Benefits of Enhanced Integration

### **For Athletes:**
- **Comprehensive fitness tracking** across all metrics
- **Intelligent recovery guidance** based on multiple data points
- **Equipment maintenance automation** to prevent issues
- **Personalized training adjustments** using AI analysis

### **For Coaches:**
- **Detailed athlete monitoring** with automated reports
- **Training plan adherence tracking** with alerts
- **Comprehensive fitness assessments** for periodization
- **Data-driven coaching recommendations** from AI analysis

## 🚀 Future Enhancements

The comprehensive API integration enables future features:
- **Weather-aware training recommendations**
- **Route-specific performance analysis**
- **Advanced periodization planning**
- **Automated training plan generation**
- **Predictive performance modeling**

## 📊 Data Sources Integrated

The enhanced system now analyzes:
- ✅ **Activity Data** - Power, HR, cadence, duration
- ✅ **Wellness Metrics** - Sleep, HRV, motivation, fatigue
- ✅ **Power Curves** - Historical performance trends
- ✅ **Training Load** - TSS, CTL, ATL, TSB progression
- ✅ **Equipment Status** - Gear usage and maintenance
- ✅ **Training Plans** - Scheduled workouts and adherence

This comprehensive integration provides the most complete picture of athletic performance and recovery available through the Intervals.icu platform.
