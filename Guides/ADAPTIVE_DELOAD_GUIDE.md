# 🔄 Adaptive Deload System Guide

Your AI Intervals Coach now includes intelligent **adaptive deloading** with optional **2:1 fallback pattern**! This system automatically detects when you need recovery weeks and adjusts your training plan accordingly.

## 🚀 Quick Start

### Basic Command (Adaptive + 2:1 Fallback)
```bash
# Default: Adaptive triggers with 2:1 fallback safety net
python3 claude_adaptive_deload_planner.py --phase BASE_3
```

### Pure Adaptive Deloading (No 2:1 Pattern)
```bash
# Only adaptive triggers - no scheduled deloads
python3 claude_adaptive_deload_planner.py --phase BASE_3 --disable-adaptive
```

### Pure 2:1 Pattern (Traditional)
```bash
# Traditional 2:1 pattern without adaptive intelligence
python3 claude_adaptive_deload_planner.py --phase BASE_3 --enable-2-1
```

## 🧠 How Adaptive Deloading Works

### **Adaptive Triggers** (Intelligent)
The system monitors multiple fatigue indicators and triggers deloads when needed:

1. **TSS Overreach**: Recent training load above 90th-95th percentile
2. **Negative TSB**: Training Stress Balance below -30 to -50
3. **Subjective Fatigue**: Workout comments indicating high fatigue
4. **Safety Valve**: 3+ consecutive weeks without deload

### **2:1 Fallback Pattern** (Safety Net)
If adaptive triggers don't fire, ensures deload every 3rd week:
- Week 1: Build
- Week 2: Build
- Week 3: **Light Deload**

## 📊 Deload Types & Adjustments

### **Light Deload** (75% volume)
```
Triggers: 2:1 scheduled, moderate TSB negative, light fatigue comments
- Weekly TSS: 75% of normal
- Zone 4-5+: 90% of normal intensity
- Recovery emphasis: 1.2x normal
- Workouts: Easy endurance + some structure
```

### **Moderate Deload** (65% volume)
```
Triggers: High recent TSS, TSB < -50, moderate fatigue comments
- Weekly TSS: 65% of normal
- Zone 4-5+: 80% of normal intensity  
- Recovery emphasis: 1.4x normal
- Workouts: Aerobic maintenance focus
```

### **Heavy Deload** (55% volume)
```
Triggers: Exceptional TSS overreach, severe fatigue comments
- Weekly TSS: 55% of normal
- Zone 4-5+: 70% of normal intensity
- Recovery emphasis: 1.6x normal
- Workouts: Minimal structure, cross-training, rest
```

## 🎯 Fatigue Detection Examples

### **TSS Overreach Detection**
```
Your recent training loads: [195, 180, 175, 165, 190] TSS
Your 95th percentile: 185 TSS
Average recent load: 181 TSS

Result: MODERATE DELOAD triggered (consistently above 90th percentile)
```

### **Subjective Fatigue Analysis**
The system analyzes your workout comments for fatigue keywords:

```
Recent comments:
- "Felt really tired today, legs were heavy" → Fatigue Score: +2
- "Struggled to hit power targets" → Fatigue Score: +3  
- "Dead legs, could barely finish" → Fatigue Score: +3
- "Felt great, ready for more" → Fatigue Score: -3

Average: +1.25 → LIGHT DELOAD triggered
```

### **TSB-Based Triggers**
```
Current TSB: -45
Result: MODERATE DELOAD triggered (TSB below -30)

Current TSB: -25  
Result: No deload triggered (within normal range)
```

## 📈 Real-World Examples

### **Example 1: Adaptive Intelligence Prevents Unnecessary Deload**
```bash
python3 claude_adaptive_deload_planner.py --phase BUILD_1

# Output:
📊 Current TSB: -15
📝 Recent comments: "Felt strong", "Easy pace", "Ready for more"
📊 Recent TSS: Within normal range
⚡ PROGRESSIVE TRAINING: Continue building (week 2)

# Result: No deload triggered - you're recovering well!
```

### **Example 2: Early Deload Prevents Overreach**
```bash
python3 claude_adaptive_deload_planner.py --phase BASE_3

# Output:  
📊 Current TSB: -42
📝 Recent comments: "Exhausted", "Heavy legs", "Struggled"
📊 Recent TSS: Above 95th percentile
🔄 DELOAD TRIGGERED: subjective_fatigue -> moderate

# Result: Week 2 deload prevents overreach that 2:1 would miss!
```

### **Example 3: 2:1 Safety Net Activation**
```bash
python3 claude_adaptive_deload_planner.py --phase BUILD_2

# Output:
📊 No adaptive triggers detected
📊 Weeks since deload: 2  
🔄 DELOAD TRIGGERED: scheduled_2_1 -> light

# Result: Scheduled deload ensures regular recovery
```

## ⚙️ Configuration Options

### **Command Line Arguments**
```bash
--phase BASE_3              # Current training phase
--philosophy HYBRID         # Periodization philosophy
--ftp 275                  # Current FTP
--weekly-tss 350           # Base weekly TSS target
--enable-2-1               # Enable 2:1 fallback (default: true)
--disable-adaptive         # Disable adaptive triggers
--days-ahead 7             # Days of planned workouts to analyze
```

### **Environment Variables**
```bash
export INTERVALS_API_KEY="your_intervals_icu_api_key"
export ANTHROPIC_API_KEY="your_claude_api_key"
```

## 🎮 Advanced Usage Scenarios

### **Pure Adaptive (Recommended)**
```bash
# Most intelligent - only deloads when actually needed
python3 claude_adaptive_deload_planner.py --phase BUILD_1 --philosophy HYBRID
```

### **Conservative Approach**
```bash
# Ensures deload every 2-3 weeks regardless of fatigue
python3 claude_adaptive_deload_planner.py --phase BASE_3 --enable-2-1
```

### **Analyze Specific Workout Impact**
```bash
# See how a specific hard workout affects deload recommendations
python3 claude_adaptive_deload_planner.py --activity-id i97068801 --phase BUILD_2
```

## 📊 What You'll See

### **Normal Week Output**
```
🎯 ADAPTIVE DELOAD-ENHANCED CLAUDE AI TRAINING PLANNER
=====================================================

📊 CURRENT PERIODIZATION SETTINGS:
   Phase: sweet_spot_base
   Base Weekly TSS Target: 367
   2:1 Deload Fallback: True
   Weeks Since Last Deload: 1

🔍 STEP 0.5: Analyzing fatigue indicators...
   📝 Extracted 8 recent workout comments
   📊 Current TSB: -15.2
   ⚡ PROGRESSIVE TRAINING: Continue building (week 2)

🎯 ADAPTIVE DELOAD-ENHANCED TRAINING PLAN RECOMMENDATIONS
=========================================================
PROGRESSIVE TRAINING WEEK:
=========================
This is NOT a deload week - continue progressive overload.

Target Weekly TSS: 367 (aligned with phase target)
Continue building fitness with appropriate progressive overload.
```

### **Deload Week Output**
```
🔍 STEP 0.5: Analyzing fatigue indicators...
   📝 Extracted 6 recent workout comments  
   📊 Current TSB: -38.5
   🔄 DELOAD TRIGGERED: negative_tsb -> moderate

🎯 ADAPTIVE DELOAD-ENHANCED TRAINING PLAN RECOMMENDATIONS
=========================================================
DELOAD WEEK ALERT:
=================
This is a DELOAD WEEK - adjust training recommendations accordingly!

Target Weekly TSS: 239 (65% of normal 367)
Recovery Emphasis: 1.4x normal
Focus on recovery and adaptation over progression.
```

## 🔬 Behind the Scenes

### **Fatigue Score Calculation**
```python
Fatigue Keywords = {
    'exhausted': +3, 'dead legs': +3, 'struggled': +3,
    'tired': +2, 'heavy legs': +2, 'tough': +2,
    'bit tired': +1, 'average': +1
}

Recovery Keywords = {
    'felt great': -3, 'strong': -2, 'easy': -1
}

# Your recent comments analyzed for sentiment
# Average fatigue score determines deload type
```

### **TSS Overreach Detection**
```python
# Example with your data
Recent 7 workouts: [195, 180, 175, 185, 170, 160, 190] TSS
Your historical 90th percentile: 175 TSS
Recent average: 179 TSS

# Counts sessions above 90th percentile: 5 out of 7
# Triggers MODERATE deload (5+ above 90th percentile)
```

## 🎯 Why This System is Superior

### **Traditional Fixed Deloads**
- Week 3: Deload (whether you need it or not)
- Misses early overreach signals
- May deload when you're actually recovering well
- One-size-fits-all approach

### **Your Adaptive System**
- Deloads only when fatigue indicators show it's needed
- Prevents overreach before it happens
- Continues building when you're recovering well
- Individualizes to your specific response patterns
- 2:1 safety net ensures you don't go too long without recovery

## 🚀 Getting Started

1. **Start with default adaptive + 2:1**:
   ```bash
   python3 claude_adaptive_deload_planner.py --phase BASE_3
   ```

2. **Review the deload decision** and understand why it was triggered

3. **Follow Claude's recommendations** for that week's training

4. **Track your response** - the system learns your patterns over time

5. **Adjust philosophy** if needed based on your preferences

This system gives you **the intelligence of adaptive deloading** with **the safety of scheduled recovery**. It's like having a coach who knows exactly when you need to back off and when you can push forward! 🏆