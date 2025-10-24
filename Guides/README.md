# 🚴‍♂️ AI Intervals Coach

A comprehensive workout analysis tool for intervals.icu that provides detailed coaching feedback on your training sessions.

## 🚀 Quick Start

### Method 1: Interactive Mode (Recommended)
```bash
# Run interactive mode - shows recent workouts to choose from
./analyze_workout.sh
```

### Method 2: Specific Analysis
```bash
# Analyze a specific activity by ID
./analyze_workout.sh i97068801

# Analyze by date
./analyze_workout.sh --date 2025-09-11
```

### Method 2: Python Script Directly
```bash
# Install requirements first
pip3 install requests tabulate

# Set your API key
export INTERVALS_API_KEY="your_api_key_here"

# Run analysis
python3 workout_analyzer.py
```

## 📊 What It Analyzes

### 🎯 **Workout Compliance**
- Compares prescribed vs actual power targets
- Identifies missed or incomplete intervals
- Calculates workout completion percentage

### ⚡ **Power Analysis**
- Power zone distribution
- Neuromuscular power assessment
- Race-winning surge capabilities
- Time above FTP analysis

### 🔋 **Fatigue Assessment**
- W'balance remaining analysis
- Recovery recommendations
- Training load impact

### 🧠 **Coaching Feedback**
- Specific improvement areas
- Progressive overload suggestions
- Race preparation guidance

## 📈 **Sample Analysis Output**

```
🎯 WORKOUT ANALYSIS REPORT
==================================================
Workout: Late-Race Power + Neuromuscular
Date: 2025-09-11
Duration: 2h 3m

📊 KEY METRICS:
• Average Power: 202W
• Weighted Power: 240W
• Training Load: 157 TSS
• Average HR: 144 bpm
• Feel: 2/5 (1=best, 5=worst)

🔥 NEUROMUSCULAR POWER:
• Peak Interval: 522W
• Average Sprint Power: 490W
• Power-to-Weight: 6.7 W/kg
✅ EXCELLENT: Race-winning sprint power!

🎯 COACHING RECOMMENDATIONS:
• You felt good - ready for progression
• Consider increasing interval duration or intensity
• Excellent threshold stimulus: 25.9min above FTP
```

## 🔧 Configuration

### API Key Setup
1. Go to [intervals.icu/settings](https://intervals.icu/settings)
2. Generate an API key
3. Either:
   - Set environment variable: `export INTERVALS_API_KEY="your_key"`
   - Edit the API key in `analyze_workout.sh`
   - Use command line: `python3 workout_analyzer.py --api-key your_key`

### Command Line Options
```bash
python3 workout_analyzer.py --help

Options:
  --activity-id ID    Analyze specific activity
  --date YYYY-MM-DD   Find activity by date
  --api-key KEY       Intervals.icu API key
```

## 📁 File Structure

```
ai-intervals-coach/
├── workout_analyzer.py     # Main Python analysis script
├── analyze_workout.sh      # Simple shell wrapper
├── README.md              # This file
└── workout_analysis_*.txt # Generated analysis reports
```

## 🎯 Key Features

### **Intelligent Interval Classification**
- Automatically categorizes warmup, main, neuromuscular, and cooldown intervals
- Identifies race-specific power capabilities
- Tracks progression over time

### **Evidence-Based Coaching**
- Uses latest training science principles
- Provides actionable, specific feedback
- Objective performance assessment

### **Race Preparation Focus**
- Emphasizes late-race power capabilities
- Assesses neuromuscular readiness
- Identifies tactical strengths/weaknesses

## 🏆 Your Latest Analysis Summary

Based on your "Late-Race Power + Neuromuscular" session:

**🔥 Strengths:**
- **522W peak power** - Race-winning capability!
- **Perfect workout completion** - All intervals executed
- **Felt good (2/5)** - Ready for progression
- **25.9min above FTP** - Excellent threshold stimulus

**📈 Key Insights:**
- Your neuromuscular power (447W, 522W) significantly exceeds prescribed targets
- Consistent power execution across all interval types
- Strong fatigue resistance (47.8% W'bal remaining)

**🎯 Next Steps:**
- Consider FTP reassessment (performing above current 275W setting)
- Ready for increased training load/duration
- Excellent race-specific power development

## 🛠️ Troubleshooting

### Common Issues
1. **"No activity found"** - Check date range or activity ID
2. **"API key required"** - Set INTERVALS_API_KEY environment variable
3. **"Import error"** - Run `pip3 install requests tabulate`

### Support
- Check intervals.icu API status
- Verify API key permissions in settings
- Ensure activity is synced and processed

---

**Ready to analyze your workouts like a pro coach? 🏆**

Run `./analyze_workout.sh` to get started!
