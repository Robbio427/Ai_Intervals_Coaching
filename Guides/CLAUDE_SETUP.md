# 🤖 Claude AI Setup Guide

This guide will help you set up Claude AI for expert workout analysis.

## 🚀 Quick Start

### Step 1: Get Claude API Key
1. Go to [console.anthropic.com](https://console.anthropic.com/)
2. Sign up or log in to your Anthropic account
3. Navigate to "API Keys" section
4. Click "Create Key"
5. Copy your API key (starts with `sk-ant-...`)

### Step 2: Set Your API Key
Choose one of these methods:

**Method A: Environment Variable (Recommended)**
```bash
export ANTHROPIC_API_KEY="your_claude_api_key_here"
```

**Method B: Edit the Script**
Edit `analyze_with_claude.sh` and replace:
```bash
ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:-your_claude_key_here}"
```
with:
```bash
ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:-sk-ant-your-actual-key}"
```

### Step 3: Run Claude Analysis
```bash
./analyze_with_claude.sh
```

## 🧠 What Claude AI Provides

Claude will give you **expert-level coaching analysis** including:

### 🎯 **Comprehensive Assessment**
- Complete workout breakdown with context
- Physiological insights from latest training science
- Personalized recommendations based on your data

### 📊 **Advanced Analysis**
- Critical power/W' balance modeling
- Polarized training assessment
- Neuromuscular development tracking
- Recovery and adaptation insights

### 🏆 **Professional Coaching**
- Race preparation guidance
- Training periodization advice
- Technical and tactical improvements
- Performance trajectory analysis

## 💰 Claude API Costs

Claude API is very affordable for workout analysis:
- **Pay-per-use**: Only pay for analysis requests
- **Typical cost**: $0.02-0.05 per workout analysis
- **Monthly cost**: ~$1-3 for regular training analysis

## 🔧 Usage Options

### **Full Claude AI Analysis**
```bash
./analyze_with_claude.sh
```

### **Basic Rule-Based Analysis**
```bash
./analyze_with_claude.sh --basic
```

### **Direct Claude Analysis**
```bash
python3 claude_workout_coach.py --activity-id i97068801
```

## 📊 Sample Claude Analysis Output

```
🎯 WORKOUT ANALYSIS SUMMARY
==========================
This was an exceptionally well-executed race-specific session 
targeting late-race power and neuromuscular capacity. The athlete 
demonstrated excellent compliance and superior power outputs.

📊 KEY PERFORMANCE INSIGHTS
===========================
Your 522W peak sprint power represents elite-level neuromuscular 
capacity, placing you in the top percentile for gravel racing. 
The 47.8% W'bal remaining indicates excellent fatigue resistance...

⚡ POWER ANALYSIS
================
Neuromuscular intervals exceeded prescription by 20-30%, with 
447W and 522W efforts showing exceptional recruitment. This 
power profile suggests strong anaerobic alactic capacity...

🎯 COACHING RECOMMENDATIONS
===========================
- FTP reassessment needed (performing 10-15W above current 275W)
- Ready for increased training loads given positive adaptation
- Focus next block on sustained power at 280-290W for race prep
- Continue neuromuscular development with variable power efforts
```

## 🛠 Troubleshooting

### Common Issues

**"No Claude API key"**
- Set ANTHROPIC_API_KEY environment variable
- Or edit the script with your key

**"Import Error: anthropic"**
- Run: `pip3 install anthropic`

**"API Error"**
- Check your API key is valid
- Ensure you have credits in your Anthropic account

### Support
- Anthropic Console: [console.anthropic.com](https://console.anthropic.com/)
- API Documentation: [docs.anthropic.com](https://docs.anthropic.com/)

---

## 🧠 Why Claude AI?

Claude provides **human-level coaching expertise** with:
- ✅ **Latest training science** knowledge
- ✅ **Personalized analysis** based on your specific data
- ✅ **Contextual understanding** of your training history
- ✅ **Actionable recommendations** for immediate use
- ✅ **Professional-level insights** typically only available from high-end coaches

**Ready to get expert-level coaching analysis? Set up Claude and experience the difference! 🚀**
