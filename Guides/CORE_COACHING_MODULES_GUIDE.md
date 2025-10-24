# 🧠 Core Coaching Modules Usage Guide

Your AI Intervals Coach system includes sophisticated coaching modules that provide race-aware analysis, training plan adjustments, and workout modifications. Here's how to use each core coaching module effectively.

---

## 🎯 Module Overview

### **Core Coaching Modules:**
1. **`claude_coach_py36.py`** - Basic race-aware Claude AI coach
2. **`master_claude_coach.py`** - Comprehensive analysis with race context  
3. **`claude_training_planner.py`** - Training plan adjustments
4. **`comment_aware_coach.py`** - Next-day workout adjustments
5. **`advanced_workout_adjuster.py`** - Advanced workout modifications

---

## 1️⃣ **claude_coach_py36.py** - Basic Race-Aware Claude AI Coach

### **Purpose:**
Entry-level Claude AI coaching with race awareness and basic workout analysis.

### **Key Features:**
- Race-aware workout analysis
- Basic Claude AI coaching recommendations
- Power zone analysis
- Training load assessment
- Simple race preparation guidance

### **Usage:**
```bash
# Basic workout analysis with race awareness
python3 claude_coach_py36.py

# Analyze specific workout
python3 claude_coach_py36.py --activity-id i12345678

# Analyze with race context
python3 claude_coach_py36.py --race-date 2025-10-05 --race-priority A

# Custom date analysis
python3 claude_coach_py36.py --date 2025-09-19
```

### **Command Line Options:**
```bash
--activity-id ID        # Specific workout to analyze
--date YYYY-MM-DD      # Analyze workout from specific date
--race-date YYYY-MM-DD # Target race date for context
--race-priority A|B|C   # Race priority level
--api-key KEY          # Intervals.icu API key
```

### **Example Output:**
```
🎯 RACE-AWARE CLAUDE COACHING ANALYSIS
=====================================

📊 WORKOUT ANALYSIS:
• Activity: Threshold Intervals
• TSS: 95 | Duration: 75 minutes
• Feel: 2/5 (feeling good)

🏆 RACE CONTEXT:
• Days to A-race: 16 days
• Phase: Final preparation
• Recommendation: Maintain intensity, begin taper

🧠 CLAUDE AI COACHING:
"Excellent threshold work! With 16 days to your A-race, 
this workout hits the perfect intensity for race preparation..."
```

### **Best Use Cases:**
- Daily workout analysis with AI insights
- Basic race preparation guidance
- Entry-level coaching recommendations
- Quick workout assessments

---

## 2️⃣ **master_claude_coach.py** - Comprehensive Analysis with Race Context

### **Purpose:**
Advanced comprehensive analysis combining multiple coaching perspectives with detailed race context.

### **Key Features:**
- Multi-dimensional workout analysis
- Comprehensive race context integration
- Advanced power analysis
- Training load periodization
- Performance trend analysis
- Detailed recovery recommendations

### **Usage:**
```bash
# Comprehensive analysis of latest workout
python3 master_claude_coach.py

# Deep analysis with full race context
python3 master_claude_coach.py --race-date 2025-10-05 --race-type "mountainous gravel"

# Analysis with historical context
python3 master_claude_coach.py --days-back 30 --include-trends

# Specific workout deep dive
python3 master_claude_coach.py --activity-id i12345678 --comprehensive
```

### **Command Line Options:**
```bash
--activity-id ID           # Specific workout for deep analysis
--race-date YYYY-MM-DD     # Target race date
--race-type "TYPE"         # Type of race (road, gravel, TT, etc.)
--days-back N              # Days of historical context
--include-trends          # Include performance trending
--comprehensive          # Full multi-perspective analysis
--focus AREA              # Focus area (power, endurance, recovery)
```

### **Example Output:**
```
🧠 MASTER CLAUDE COACH - COMPREHENSIVE ANALYSIS
===============================================

📊 MULTI-DIMENSIONAL WORKOUT ANALYSIS:
┌─ Power Analysis ─────────────────────────┐
│ • Peak Power: 485W (6.3 W/kg)           │
│ • Threshold Work: 28 min @ 94% FTP      │
│ • Power Distribution: Optimal           │
└─────────────────────────────────────────┘

🏆 RACE CONTEXT INTEGRATION:
• Race: Mountainous Gravel (15 days out)
• Phase: Final Build → Taper transition
• Key Demands: Climbing power, endurance
• Readiness: 87% (excellent preparation)

📈 PERFORMANCE TRENDING (30 days):
• Power: +3.2% improvement trend
• Endurance: Stable, excellent base
• Recovery: Optimal (HRV trending up)

🎯 COMPREHENSIVE RECOMMENDATIONS:
[Detailed multi-paragraph analysis...]
```

### **Best Use Cases:**
- Pre-race comprehensive assessments
- Performance trend analysis
- Multi-perspective coaching insights
- Detailed race preparation evaluation

---

## 3️⃣ **claude_training_planner.py** - Training Plan Adjustments

### **Purpose:**
Intelligent training plan modifications based on current fitness, race goals, and periodization principles.

### **Key Features:**
- Automated training plan adjustments
- Race-specific plan modifications
- Periodization-aware changes
- Load balancing and recovery optimization
- Progressive overload management

### **Usage:**
```bash
# Adjust upcoming training plan
python3 claude_training_planner.py

# Race-specific plan adjustments
python3 claude_training_planner.py --race-date 2025-10-05 --adjust-for-race

# Periodization-aware adjustments
python3 claude_training_planner.py --phase BUILD_2 --weeks-ahead 4

# Load-based adjustments
python3 claude_training_planner.py --current-load 350 --target-load 400
```

### **Command Line Options:**
```bash
--race-date YYYY-MM-DD     # Target race date for adjustments
--adjust-for-race         # Enable race-specific modifications
--phase PHASE             # Current training phase
--weeks-ahead N           # Number of weeks to plan ahead
--current-load TSS        # Current weekly TSS
--target-load TSS         # Target weekly TSS
--focus AREA              # Training focus (endurance, power, etc.)
--conservative           # Conservative adjustment approach
```

### **Example Output:**
```
🔧 CLAUDE TRAINING PLAN ADJUSTMENTS
===================================

📊 CURRENT PLAN ANALYSIS:
• Upcoming Week TSS: 385
• Phase: BUILD_2 (VO2 Build)  
• Days to Race: 15

🎯 RECOMMENDED ADJUSTMENTS:

WEEK 1 (Sept 20-26):
• Tuesday: MODIFY - Increase VO2 intervals to 6x4min
• Thursday: KEEP - Race simulation as planned
• Saturday: ADJUST - Add climbing-specific power

WEEK 2 (Sept 27-Oct 3):
• Begin taper: Reduce volume 25%
• Maintain intensity: Keep race-pace efforts
• Add openers: 3 sessions for race sharpening

📈 RATIONALE:
"With 15 days to your A-race, transitioning from 
BUILD_2 to PEAK phase. These adjustments optimize 
race-specific adaptations while managing fatigue..."
```

### **Best Use Cases:**
- Weekly training plan optimization
- Race preparation adjustments
- Periodization transitions
- Load management corrections

---

## 4️⃣ **comment_aware_coach.py** - Next-Day Workout Adjustments

### **Purpose:**
Analyzes workout comments and subjective feedback to adjust tomorrow's planned workout automatically.

### **Key Features:**
- Comment sentiment analysis
- Fatigue level assessment from comments
- Next-day workout modifications
- RPE and feel integration
- Automated load adjustments

### **Usage:**
```bash
# Analyze latest workout comments and adjust tomorrow
python3 comment_aware_coach.py

# Check specific workout's impact on next day
python3 comment_aware_coach.py --activity-id i12345678

# Adjust with custom fatigue weighting
python3 comment_aware_coach.py --fatigue-weight 0.8

# Preview adjustments without applying
python3 comment_aware_coach.py --preview-only
```

### **Command Line Options:**
```bash
--activity-id ID          # Analyze specific workout comments
--fatigue-weight FLOAT    # Weight for fatigue in adjustments (0.0-1.0)
--preview-only           # Show adjustments without applying
--sensitivity HIGH|MED|LOW # Adjustment sensitivity
--apply-changes          # Apply recommended changes automatically
--tomorrow-date YYYY-MM-DD # Specify tomorrow's date
```

### **Example Output:**
```
💬 COMMENT-AWARE COACHING ANALYSIS
==================================

📝 COMMENT ANALYSIS:
Original: "Tough session today, legs felt heavy 
on the climbs but pushed through. Pretty tired 
after - 7/10 RPE, 4/5 feel."

🧠 SENTIMENT ANALYSIS:
• Fatigue Level: High (4/5 feel = tired)
• Effort Perception: Elevated (7/10 RPE)
• Recovery Status: Needs attention
• Confidence: Good (pushed through)

🔧 TOMORROW'S WORKOUT ADJUSTMENT:
Planned: "5x8min @ 90% FTP threshold intervals"
Adjusted: "4x6min @ 85% FTP with extra recovery"

📊 MODIFICATIONS:
• Intensity: 90% → 85% FTP (-5%)
• Duration: 8min → 6min (-25%)
• Intervals: 5 → 4 (-20%)
• Recovery: 3min → 4min (+33%)

💡 RATIONALE:
"High fatigue signals from comments suggest 
reducing tomorrow's load by 20% while maintaining 
training stimulus. This prevents overreaching..."
```

### **Best Use Cases:**
- Daily workout adjustments based on feel
- Fatigue management between sessions
- Automated load modifications
- Subjective feedback integration

---

## 5️⃣ **advanced_workout_adjuster.py** - Advanced Workout Modifications

### **Purpose:**
Sophisticated workout modifications using multiple data streams including power, HR, comments, and external factors.

### **Key Features:**
- Multi-factor workout analysis
- Advanced modification algorithms
- HRV and recovery integration
- Weather and external factor consideration
- Sophisticated periodization adjustments
- Machine learning-based recommendations

### **Usage:**
```bash
# Advanced analysis of today's planned workout
python3 advanced_workout_adjuster.py

# Comprehensive adjustment with all factors
python3 advanced_workout_adjuster.py --comprehensive --include-hrv

# Race-aware advanced adjustments
python3 advanced_workout_adjuster.py --race-date 2025-10-05 --race-aware

# Custom modification parameters
python3 advanced_workout_adjuster.py --fatigue-threshold 6.0 --power-adjustment 0.15
```

### **Command Line Options:**
```bash
--comprehensive          # Use all available data streams
--include-hrv            # Include HRV data in analysis
--race-date YYYY-MM-DD   # Race date for race-aware adjustments
--race-aware             # Enable race-specific logic
--fatigue-threshold N    # Fatigue threshold (0-10 scale)
--power-adjustment N     # Max power adjustment percentage
--weather-factor         # Include weather in modifications
--external-factors       # Consider external stress factors
--learning-mode          # Enable machine learning adjustments
```

### **Example Output:**
```
⚡ ADVANCED WORKOUT ADJUSTER ANALYSIS
====================================

📊 MULTI-FACTOR ASSESSMENT:
┌─ Data Streams ──────────────────────────────┐
│ • Yesterday's Workout: TSS 95, Feel 4/5    │
│ • HRV Status: 15% below baseline (fatigue)  │
│ • Sleep Quality: 6.5/10 (suboptimal)       │
│ • External Stress: Moderate work stress     │
│ • Weather: Hot, humid conditions expected   │
│ • Race Context: 15 days to A-race          │
└─────────────────────────────────────────────┘

🔬 ADVANCED ANALYSIS:
• Fatigue Score: 6.2/10 (elevated)
• Recovery Status: 72% (needs attention)
• Heat Stress Risk: High
• Training Load Recommendation: Reduce 25%

🎯 SOPHISTICATED MODIFICATIONS:
Original: "6x5min @ 95% FTP in heat"
Modified: "5x4min @ 90% FTP with cooling breaks"

📈 ADJUSTMENT RATIONALE:
• HRV indicates incomplete recovery (-15%)
• Heat index requires power reduction (90% vs 95%)
• Shortened intervals maintain quality over quantity
• Extra cooling breaks prevent heat-related performance loss
• Maintains race-specific adaptations while managing risk

🔮 MACHINE LEARNING INSIGHTS:
"Based on your historical response to similar conditions,
this adjustment pattern has 89% success rate for maintaining
fitness while optimizing recovery..."
```

### **Best Use Cases:**
- Complex workout modifications
- Multi-factor training decisions
- Advanced race preparation
- Sophisticated load management
- Data-driven coaching decisions

---

## 🔧 **Integration Workflow**

### **Daily Coaching Sequence:**
1. **Morning**: Run `comment_aware_coach.py` to adjust today's workout
2. **Post-Workout**: Use `claude_coach_py36.py` for immediate analysis
3. **Evening**: Run `advanced_workout_adjuster.py` for tomorrow's planning
4. **Weekly**: Use `master_claude_coach.py` for comprehensive review
5. **Plan Changes**: Use `claude_training_planner.py` for plan adjustments

### **Race Preparation Sequence:**
1. **8+ weeks out**: `claude_training_planner.py` for long-term planning
2. **4-8 weeks**: `master_claude_coach.py` for comprehensive assessment
3. **2-4 weeks**: `advanced_workout_adjuster.py` for fine-tuning
4. **1-2 weeks**: `comment_aware_coach.py` for daily feel-based adjustments
5. **Race week**: `claude_coach_py36.py` for simple, focused analysis

## 🎯 **Module Selection Guide**

### **Choose `claude_coach_py36.py` when:**
- You want simple, quick workout analysis
- Starting with AI coaching
- Need basic race awareness
- Want straightforward recommendations

### **Choose `master_claude_coach.py` when:**
- You need comprehensive analysis
- Preparing for important races
- Want multi-perspective insights
- Analyzing performance trends

### **Choose `claude_training_planner.py` when:**
- Modifying training plans
- Adjusting for races
- Managing periodization transitions
- Optimizing training loads

### **Choose `comment_aware_coach.py` when:**
- Your subjective feel matters most
- Managing daily fatigue fluctuations
- Wanting automated adjustments
- Integrating RPE and comments

### **Choose `advanced_workout_adjuster.py` when:**
- You have complex training scenarios
- Multiple data streams available
- Need sophisticated modifications
- Want machine learning insights

---

## ⚙️ **Common Configuration**

### **Environment Variables:**
```bash
export INTERVALS_API_KEY="your_intervals_icu_api_key"
export ANTHROPIC_API_KEY="your_claude_api_key"
export OPENAI_API_KEY="your_openai_key"  # Optional for some modules
```

### **Global Options (Most Modules):**
```bash
--api-key KEY              # Override environment API key
--athlete-id ID           # Specific athlete ID (default: 0)
--debug                   # Enable debug output
--verbose                 # Verbose logging
--output-format json|text # Output format preference
--save-analysis          # Save analysis to file
```

Your core coaching modules provide a complete ecosystem for AI-powered training guidance, from simple daily analysis to sophisticated race preparation! 🧠🏆