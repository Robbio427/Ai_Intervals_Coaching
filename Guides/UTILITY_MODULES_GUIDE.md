# 🛠️ Utility Modules Usage Guide

Your AI Intervals Coach system includes essential utility modules that provide specialized analysis, data handling, and testing capabilities. Here's how to use each utility module effectively.

---

## 🎯 Module Overview

### **Utility Modules:**
12. **`periodization_date_utils.py`** - Date handling utilities (NEW)
13. **`workout_analyzer.py`** - Workout analysis tools
14. **`power_curve_analyzer.py`** - Power analysis
15. **`test_priority_race_handling.py`** - A/B/C race testing (NEW)

---

## 1️⃣2️⃣ **periodization_date_utils.py** - Date Handling Utilities (NEW)

### **Purpose:**
Specialized date handling utilities for periodization planning, race scheduling, and custom start date management.

### **Key Features:**
- **Flexible Date Parsing**: Multiple date format support
- **Race Date Calculations**: Days-to-race from custom start dates
- **Periodization Timing**: Phase duration and transition calculations
- **Training Block Scheduling**: Multi-week planning with custom starts
- **Date Validation**: Smart date validation and error handling

### **Usage:**
```bash
# Test date calculation utilities
python3 periodization_date_utils.py --test-calculations

# Validate race date and planning start
python3 periodization_date_utils.py \
  --race-date 2025-10-05 \
  --planning-start 2025-09-20 \
  --validate

# Calculate training block dates
python3 periodization_date_utils.py \
  --calculate-blocks \
  --start-date 2025-09-20 \
  --weeks 4

# Test date parsing capabilities
python3 periodization_date_utils.py \
  --test-parsing \
  --formats "2025-10-05,10/05/2025,Oct 5 2025"
```

### **Command Line Options:**
```bash
--test-calculations         # Test all date calculation functions
--race-date YYYY-MM-DD     # Target race date
--planning-start YYYY-MM-DD # Planning start date
--validate                 # Validate date relationships
--calculate-blocks         # Calculate training block dates
--start-date YYYY-MM-DD    # Block start date
--weeks N                  # Number of weeks to calculate
--test-parsing             # Test date parsing
--formats "LIST"           # Comma-separated date formats to test
```

### **Example Output:**
```
📅 PERIODIZATION DATE UTILITIES TEST
===================================

🔍 DATE CALCULATION TESTS:
✅ Race Date: October 5, 2025 (Sunday)
✅ Planning Start: September 20, 2025 (Saturday)
✅ Days to Race: 15 days
✅ Training Days: 13 days (excluding rest days)

📊 TRAINING BLOCK CALCULATIONS:
Week 1: Sept 20-26 (BUILD_2 phase)
Week 2: Sept 27-Oct 3 (PEAK/TAPER phase)
Race Week: Oct 4-5 (RACE preparation)

🧪 DATE PARSING TESTS:
✅ "2025-10-05" → October 5, 2025
✅ "10/05/2025" → October 5, 2025  
✅ "Oct 5 2025" → October 5, 2025
✅ "2025-09-20" → September 20, 2025

🎯 VALIDATION RESULTS:
✅ Valid race date (future date)
✅ Valid planning start (before race)
✅ Adequate preparation time (15+ days)
✅ Proper periodization timeline
```

### **Python Integration:**
```python
from periodization_date_utils import (
    calculate_days_to_race,
    validate_training_timeline,
    parse_flexible_date,
    calculate_training_blocks
)

# Calculate days from custom start date
race_date = "2025-10-05"
start_date = "2025-09-20" 
days_to_race = calculate_days_to_race(race_date, start_date)

# Validate training timeline
is_valid, message = validate_training_timeline(start_date, race_date)

# Parse flexible date formats
parsed_date = parse_flexible_date("Oct 5, 2025")

# Calculate training blocks
blocks = calculate_training_blocks(start_date, weeks=4)
```

### **Best Use Cases:**
- **Custom start date planning** with flexible date inputs
- **Race timeline validation** before generating plans
- **Training block scheduling** for multi-week programs
- **Date format standardization** across the coaching system

---

## 1️⃣3️⃣ **workout_analyzer.py** - Workout Analysis Tools

### **Purpose:**
Comprehensive workout analysis tool providing detailed power, performance, and coaching insights with intervals.icu integration.

### **Key Features:**
- **Multi-Dimensional Analysis**: Power, heart rate, cadence, and feel
- **Interval Detection**: Automatic interval classification and analysis
- **Performance Metrics**: Comprehensive workout metrics calculation
- **Coaching Integration**: Race-aware coaching recommendations
- **Export Capabilities**: Analysis reports and summaries

### **Usage:**
```bash
# Analyze latest workout with comprehensive analysis
python3 workout_analyzer.py

# Analyze specific workout by ID
python3 workout_analyzer.py --activity-id i12345678

# Analyze workout from specific date
python3 workout_analyzer.py --date 2025-09-19

# Interactive mode - select from recent workouts
python3 workout_analyzer.py --interactive

# Comprehensive analysis with race context
python3 workout_analyzer.py --comprehensive --race-date 2025-10-05
```

### **Command Line Options:**
```bash
--activity-id ID           # Analyze specific workout
--date YYYY-MM-DD         # Analyze workout from specific date
--interactive             # Interactive workout selection
--comprehensive           # Full multi-dimensional analysis
--race-date YYYY-MM-DD    # Add race context to analysis
--export-report           # Export detailed analysis report
--include-intervals       # Detailed interval analysis
--power-analysis          # Focus on power metrics
--api-key KEY            # Intervals.icu API key override
```

### **Example Output:**
```
🎯 WORKOUT ANALYSIS REPORT
=========================

📊 WORKOUT OVERVIEW:
• Activity: Late-Race Power + Neuromuscular
• Date: September 11, 2025
• Duration: 2h 3m | Moving Time: 2h 1m
• Distance: 43.2 km

📈 KEY METRICS:
• Average Power: 202W (73% FTP)
• Weighted Power: 240W (87% FTP)
• Training Load: 157 TSS
• Average HR: 144 bpm (78% HRmax)
• Feel: 2/5 (feeling good)

🔥 POWER ANALYSIS:
• Peak 5s: 522W (190% FTP)
• Peak 1min: 312W (113% FTP)
• Peak 5min: 267W (97% FTP)
• Peak 20min: 248W (90% FTP)

⚡ NEUROMUSCULAR POWER:
• Sprint Efforts: 4 intervals detected
• Average Sprint: 490W (178% FTP)
• Power-to-Weight: 6.7 W/kg
• Neuromuscular Quality: EXCELLENT

🎯 INTERVAL ANALYSIS:
Detected 12 intervals across 4 categories:
• Warmup: 2 intervals (15 min total)
• Main: 6 intervals (78 min total) 
• Neuromuscular: 4 intervals (4 min total)
• Cooldown: 2 intervals (12 min total)

🧠 COACHING INSIGHTS:
"Excellent neuromuscular session! Peak power of 522W 
shows race-winning capability. Felt good (2/5) suggests 
readiness for progression. Time above FTP (25.9 min) 
provides excellent threshold stimulus..."
```

### **Best Use Cases:**
- **Post-workout analysis** with detailed breakdowns
- **Performance tracking** across multiple workouts
- **Interval quality assessment** for structured training
- **Race preparation evaluation** with performance metrics

---

## 1️⃣4️⃣ **power_curve_analyzer.py** - Power Analysis

### **Purpose:**
Advanced power curve analysis providing detailed power profiling, performance tracking, and strength/weakness identification.

### **Key Features:**
- **Complete Power Curve**: 5s to 60min+ power analysis
- **Power Profile Classification**: Sprinter, All-rounder, Climber identification
- **Historical Tracking**: Power curve progression over time
- **Weakness Identification**: Targeted improvement recommendations
- **Benchmark Comparisons**: Performance level assessments

### **Usage:**
```bash
# Analyze power curve for latest workout
python3 power_curve_analyzer.py

# Historical power curve analysis
python3 power_curve_analyzer.py --historical --days-back 90

# Power profile classification
python3 power_curve_analyzer.py --classify-profile --comprehensive

# Compare power curves between periods
python3 power_curve_analyzer.py --compare-periods --period1 30 --period2 90

# Export power curve data
python3 power_curve_analyzer.py --export-data --format json
```

### **Command Line Options:**
```bash
--activity-id ID          # Analyze specific workout power curve
--historical              # Historical power curve analysis
--days-back N            # Days of historical data to analyze
--classify-profile       # Classify power profile type
--comprehensive          # Comprehensive power analysis
--compare-periods        # Compare different time periods
--period1 N              # First comparison period (days)
--period2 N              # Second comparison period (days)
--export-data            # Export power curve data
--format json|csv        # Export format
--benchmark              # Compare against benchmarks
```

### **Example Output:**
```
⚡ POWER CURVE ANALYSIS
=====================

📊 CURRENT POWER CURVE:
┌─ Duration ─┬─ Power ─┬─ W/kg ─┬─ % of FTP ─┬─ Percentile ─┐
│ 5s        │ 896W    │ 11.6   │ 326%      │ 85th        │
│ 15s       │ 654W    │ 8.4    │ 238%      │ 82nd        │
│ 1min      │ 447W    │ 5.8    │ 163%      │ 79th        │
│ 5min      │ 322W    │ 4.2    │ 117%      │ 74th        │
│ 20min     │ 287W    │ 3.7    │ 104%      │ 71st        │
│ 60min     │ 251W    │ 3.2    │ 91%       │ 68th        │
└───────────┴─────────┴────────┴───────────┴─────────────┘

🏆 POWER PROFILE CLASSIFICATION:
Primary: ALL-ROUNDER (balanced across durations)
Secondary: Slight CLIMBER tendency (strong 5-20min)

📈 STRENGTHS:
• 5-second power: 896W (85th percentile) - EXCELLENT
• 1-minute power: 447W (79th percentile) - VERY GOOD
• Neuromuscular: Strong sprint capability

📉 IMPROVEMENT AREAS:
• 60-minute power: 251W (68th percentile) - MODERATE
• Endurance: Focus on aerobic capacity
• FTP: Room for threshold improvement

🔍 HISTORICAL COMPARISON (90 days):
• 5s Power: +12W (+1.4%) - improving
• 1min Power: +8W (+1.8%) - good progress  
• 5min Power: +2W (+0.6%) - stable
• 20min Power: -3W (-1.0%) - slight decline
• FTP: +1W (+0.4%) - maintenance

🎯 TRAINING RECOMMENDATIONS:
Based on your power profile:
1. Maintain sprint power with neuromuscular work
2. Focus on threshold/FTP development (20-60min)
3. Add aerobic base work for endurance improvement
4. Current strength: Short punchy efforts (1-5min)
```

### **Best Use Cases:**
- **Power profile assessment** for training focus
- **Performance tracking** over time periods
- **Strength/weakness identification** for targeted training
- **Race-specific power analysis** for event preparation

---

## 1️⃣5️⃣ **test_priority_race_handling.py** - A/B/C Race Testing (NEW)

### **Purpose:**
Comprehensive testing system for A/B/C race prioritization, deload timing, and race-aware periodization logic.

### **Key Features:**
- **Race Priority Testing**: A/B/C race handling validation
- **Deload Logic Testing**: Race-aware deload timing verification
- **Periodization Testing**: Phase transitions around races
- **Edge Case Testing**: Complex race schedule scenarios
- **Integration Testing**: Multi-module race awareness validation

### **Usage:**
```bash
# Run all race priority tests
python3 test_priority_race_handling.py --run-all-tests

# Test specific race scenario
python3 test_priority_race_handling.py --test-scenario complex-schedule

# Test deload logic around A-races
python3 test_priority_race_handling.py --test-deload-logic --race-priority A

# Test periodization with multiple races
python3 test_priority_race_handling.py --test-periodization --multi-race

# Validate edge cases
python3 test_priority_race_handling.py --test-edge-cases --verbose
```

### **Command Line Options:**
```bash
--run-all-tests           # Execute complete test suite
--test-scenario SCENARIO  # Test specific scenario
--test-deload-logic      # Test deload timing logic
--test-periodization     # Test periodization race integration
--multi-race             # Test multiple race scenarios
--test-edge-cases        # Test edge cases and error conditions
--race-priority A|B|C    # Specific priority to test
--verbose                # Detailed test output
--benchmark              # Performance benchmarking
--export-results         # Export test results
```

### **Test Scenarios:**
```
🧪 AVAILABLE TEST SCENARIOS:

📋 BASIC SCENARIOS:
• single-a-race: One A-race with proper deload timing
• multiple-b-races: Several B-races with flexible deloads
• mixed-priorities: A/B/C race combinations

🔍 COMPLEX SCENARIOS:
• complex-schedule: A-race 15 days, B-race 30 days, C-race 45 days
• back-to-back-a: Two A-races within 3 weeks
• peak-coordination: Multiple peaks with recovery phases

⚠️ EDGE CASES:
• race-tomorrow: Race scheduled for next day
• invalid-dates: Malformed or impossible dates
• conflicting-priorities: Multiple A-races same weekend
```

### **Example Output:**
```
🧪 RACE PRIORITY TESTING SYSTEM
===============================

🏃 TEST SCENARIO: complex-schedule
==================================

📅 RACE SCHEDULE SETUP:
• A-Race: October 5, 2025 (15 days out)
• B-Race: October 20, 2025 (30 days out)  
• C-Race: November 5, 2025 (47 days out)

🔍 DELOAD LOGIC TESTS:
✅ A-race deload blocked within 14 days ← PASS
✅ B-race deload allowed within 7 days ← PASS
✅ C-race deload timing flexible ← PASS
✅ Emergency deload blocks A-race prep ← PASS

📊 PERIODIZATION TESTS:
✅ A-race triggers BUILD→PEAK transition ← PASS
✅ B-race maintains current phase ← PASS
✅ C-race allows flexible planning ← PASS
✅ Multi-race coordination logic ← PASS

🎯 INTEGRATION TESTS:
✅ Claude periodization planner integration ← PASS
✅ Adaptive deload planner integration ← PASS
✅ Date utilities integration ← PASS
✅ Race-aware workout adjustments ← PASS

📈 PERFORMANCE BENCHMARKS:
• Race priority detection: 0.003s
• Deload timing calculation: 0.001s
• Periodization adjustment: 0.008s
• Total test execution: 0.247s

🏆 TEST RESULTS SUMMARY:
✅ Passed: 24/24 tests (100%)
❌ Failed: 0/24 tests (0%)
⚠️ Warnings: 2 (edge case notifications)

🔧 RECOMMENDATIONS:
• All race priority logic working correctly
• Deload timing respects A-race importance
• Periodization adapts appropriately to race schedule
• System ready for production use
```

### **Best Use Cases:**
- **System validation** before race preparation
- **Race logic testing** for complex schedules
- **Integration verification** across modules
- **Quality assurance** for race-aware features

---

## 🔧 **Utility Integration Workflow**

### **Development Workflow:**
1. **Date Planning**: Use `periodization_date_utils.py` to validate dates
2. **Workout Analysis**: Use `workout_analyzer.py` for performance assessment
3. **Power Profiling**: Use `power_curve_analyzer.py` for strength/weakness ID
4. **System Testing**: Use `test_priority_race_handling.py` for validation

### **Race Preparation Workflow:**
1. **Date Validation**: Ensure proper race timeline with date utils
2. **Current Analysis**: Assess fitness with workout analyzer  
3. **Power Assessment**: Identify training focus with power curve analysis
4. **System Check**: Validate race logic with priority testing

### **Quality Assurance Workflow:**
1. **Pre-deployment**: Run full test suite with race testing
2. **Date Validation**: Test all date calculations and formats
3. **Analysis Verification**: Validate workout and power analysis
4. **Integration Testing**: Ensure modules work together correctly

## 🎯 **Module Selection Guide**

### **Use `periodization_date_utils.py` when:**
- Planning training with custom start dates
- Validating race timelines and preparation periods
- Working with flexible date input formats
- Calculating training blocks and phase durations

### **Use `workout_analyzer.py` when:**
- Analyzing individual workout performance
- Tracking training progress over time
- Understanding interval quality and execution
- Getting comprehensive post-workout insights

### **Use `power_curve_analyzer.py` when:**
- Assessing overall power profile and capabilities
- Identifying training strengths and weaknesses
- Tracking power development over time periods
- Planning race-specific power development

### **Use `test_priority_race_handling.py` when:**
- Validating race priority logic before important periods
- Testing complex race schedules with multiple priorities
- Ensuring system integration works correctly
- Quality assurance before deployment or major races

## ⚙️ **Common Configuration**

### **Environment Variables:**
```bash
export INTERVALS_API_KEY="your_intervals_icu_api_key"
export ANTHROPIC_API_KEY="your_claude_api_key"  # For AI analysis
```

### **Global Options (Most Modules):**
```bash
--api-key KEY              # Override environment API key
--athlete-id ID           # Specific athlete ID (default: 0)
--debug                   # Enable debug output
--verbose                 # Detailed logging and output
--export-data             # Export analysis results
--format json|csv|text    # Output format preference
```

### **Testing Configuration:**
```bash
--test-mode               # Enable testing mode
--mock-data              # Use mock data for testing
--benchmark              # Performance benchmarking
--export-results         # Export test results
```

Your utility modules provide the essential foundation for reliable, tested, and comprehensive training analysis! 🛠️🎯