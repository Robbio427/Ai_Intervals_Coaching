# AI Intervals Coach - Usage Guide
## Access from Any Terminal or Environment

Your AI Intervals Coach system is completely portable and can be used from any command line interface or Python environment.

## 🖥️ Terminal Access Options

### 1. macOS Terminal (Default)
```bash
# Open macOS Terminal (Applications > Utilities > Terminal)
cd /Users/robertannen/ai-intervals-coach
python3 examples/gravel_race_analysis.py
```

### 2. iTerm2 (Popular Alternative)
```bash
# Same commands work in iTerm2
cd /Users/robertannen/ai-intervals-coach  
python3 examples/gravel_race_analysis.py
```

### 3. VS Code Integrated Terminal
```bash
# Open VS Code, then Terminal menu > New Terminal
cd /Users/robertannen/ai-intervals-coach
python3 examples/gravel_race_analysis.py
```

### 4. Any SSH Session
```bash
# If connecting remotely to your Mac
ssh username@your-mac-ip
cd /Users/robertannen/ai-intervals-coach
python3 examples/gravel_race_analysis.py
```

## 📱 Quick Access Commands

### Basic Analysis
```bash
# Navigate to project
cd /Users/robertannen/ai-intervals-coach

# Run full analysis
python3 examples/gravel_race_analysis.py

# Quick power check (2 weeks of data)
python3 -c "
import sys
sys.path.insert(0, 'src')
from ai_intervals_coach import AthleteAnalyzer
from dotenv import load_dotenv
load_dotenv()

analyzer = AthleteAnalyzer()
analyzer.load_data(days_back=14)
assessment = analyzer.analyze_fitness_level()
print(f'Current CTL: {assessment.current_ctl}')
print(f'Current TSB: {assessment.current_tsb}')
print(f'Readiness: {assessment.readiness_level.value}')
"
```

### View Your Reports
```bash
# Open reports in default editor
open output/course_specific_training_plan.md
open output/corrected_race_strategy_275W_FTP.md

# View in terminal
cat output/course_specific_training_plan.md | head -50
less output/corrected_race_strategy_275W_FTP.md
```

## 🛠️ Environment Setup (First Time Only)

If accessing from a fresh terminal session:

```bash
# 1. Navigate to project
cd /Users/robertannen/ai-intervals-coach

# 2. Verify Python and dependencies
python3 --version
python3 -m pip list | grep -E "(requests|pandas|numpy|dotenv|pyyaml)"

# 3. If dependencies missing, install:
python3 -m pip install -r requirements-py36.txt

# 4. Verify environment variables
cat .env
```

## 🔧 Custom Integration Options

### 1. Jupyter Notebook Integration
```python
# Create a new notebook and use:
import sys
sys.path.append('/Users/robertannen/ai-intervals-coach/src')

from ai_intervals_coach import AthleteAnalyzer
import os
os.chdir('/Users/robertannen/ai-intervals-coach')

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Run analysis
analyzer = AthleteAnalyzer()
analyzer.load_data(days_back=30)
assessment = analyzer.analyze_fitness_level()

# Display results
print(f"CTL: {assessment.current_ctl}")
print(f"Readiness: {assessment.readiness_level.value}")
```

### 2. Python Script Integration
```python
#!/usr/bin/env python3
# Save as: ~/bin/fitness_check.py

import sys
sys.path.append('/Users/robertannen/ai-intervals-coach/src')
import os
os.chdir('/Users/robertannen/ai-intervals-coach')

from ai_intervals_coach import AthleteAnalyzer
from dotenv import load_dotenv

def quick_fitness_check():
    load_dotenv()
    analyzer = AthleteAnalyzer()
    analyzer.load_data(days_back=7)
    assessment = analyzer.analyze_fitness_level()
    
    print(f"🔥 FITNESS CHECK - {assessment.readiness_level.value}")
    print(f"CTL (Fitness): {assessment.current_ctl}")
    print(f"TSB (Form): {assessment.current_tsb}")
    
    return assessment

if __name__ == "__main__":
    quick_fitness_check()
```

### 3. Shell Script Wrapper
```bash
#!/bin/bash
# Save as: ~/bin/ai-coach.sh

cd /Users/robertannen/ai-intervals-coach

case "$1" in
    "quick"|"q")
        python3 -c "
import sys
sys.path.insert(0, 'src')
from ai_intervals_coach import AthleteAnalyzer
from dotenv import load_dotenv
load_dotenv()
analyzer = AthleteAnalyzer()
analyzer.load_data(days_back=7)
assessment = analyzer.analyze_fitness_level()
print(f'CTL: {assessment.current_ctl} | TSB: {assessment.current_tsb} | {assessment.readiness_level.value}')
"
        ;;
    "full"|"f")
        python3 examples/gravel_race_analysis.py
        ;;
    "report"|"r")
        open output/course_specific_training_plan.md
        ;;
    *)
        echo "Usage: $0 {quick|full|report}"
        echo "  quick  - Quick fitness check"
        echo "  full   - Full analysis with report"  
        echo "  report - Open training plan"
        ;;
esac
```

Make executable: `chmod +x ~/bin/ai-coach.sh`

## 📅 Automated Analysis

### Weekly Cron Job
```bash
# Edit crontab
crontab -e

# Add line for weekly analysis (Sundays at 9 AM)
0 9 * * 0 cd /Users/robertannen/ai-intervals-coach && python3 examples/gravel_race_analysis.py > /tmp/fitness_report.log 2>&1
```

### Automated Report Generation
```bash
#!/bin/bash
# Save as: weekly_analysis.sh

DATE=$(date +%Y%m%d)
cd /Users/robertannen/ai-intervals-coach

echo "🔄 Running weekly fitness analysis..."
python3 examples/gravel_race_analysis.py

# Backup reports with date
cp output/gravel_race_fitness_report.md "output/weekly_reports/report_$DATE.md"

echo "✅ Analysis complete. Reports saved."
```

## 🔗 IDE Integration

### VS Code Setup
1. Open `/Users/robertannen/ai-intervals-coach` in VS Code
2. Install Python extension
3. Set Python interpreter to your system Python3
4. Use integrated terminal for commands

### PyCharm Setup
1. Open project folder in PyCharm
2. Configure Python interpreter
3. Mark `src` as Sources Root
4. Use built-in terminal for commands

## 📱 Mobile/Remote Access

### SSH from iPhone/iPad (using apps like Termius)
```bash
ssh your-username@your-mac-ip
cd /Users/robertannen/ai-intervals-coach
python3 examples/gravel_race_analysis.py
```

### Remote Desktop Access
- Use macOS Screen Sharing to access remotely
- Open Terminal and use normally

## 🔧 Troubleshooting

### Environment Issues
```bash
# Check Python path
which python3

# Check project location
ls -la /Users/robertannen/ai-intervals-coach

# Verify environment variables
echo $INTERVALS_API_KEY
```

### Permission Issues
```bash
# Fix permissions if needed
chmod +x examples/gravel_race_analysis.py
```

### Module Import Issues
```bash
# Verify path
export PYTHONPATH="/Users/robertannen/ai-intervals-coach/src:$PYTHONPATH"
```

## 🎯 Quick Reference Commands

| Task | Command |
|------|---------|
| **Full Analysis** | `python3 examples/gravel_race_analysis.py` |
| **Quick Check** | `python3 -c "from ai_intervals_coach import *; ..."` |
| **View Training Plan** | `open output/course_specific_training_plan.md` |
| **View Race Strategy** | `open output/corrected_race_strategy_275W_FTP.md` |
| **Check Reports** | `ls -la output/` |
| **Test API Connection** | `python3 test_connection.py` |

## 🌐 Web Interface (Future Enhancement)

Your system is structured to easily add a web interface later:

```python
# Potential Flask app structure
from flask import Flask, render_template
from ai_intervals_coach import AthleteAnalyzer

app = Flask(__name__)

@app.route('/analysis')
def analysis():
    analyzer = AthleteAnalyzer()
    analyzer.load_data()
    assessment = analyzer.analyze_fitness_level()
    return render_template('analysis.html', assessment=assessment)
```

---

**Bottom Line**: Your AI Intervals Coach system works from **any terminal, any Python environment, any IDE, and any remote connection**. It's completely independent of Warp and ready to use wherever you need it!

**All files saved to**: `/Users/robertannen/ai-intervals-coach/`  
**Main command**: `python3 examples/gravel_race_analysis.py`
