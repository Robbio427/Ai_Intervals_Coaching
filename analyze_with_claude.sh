#!/bin/bash

# AI Intervals Coach - Claude AI Edition
# Usage: 
#   ./analyze_with_claude.sh                    # Interactive mode with Claude AI
#   ./analyze_with_claude.sh [activity-id]     # Specific activity with Claude
#   ./analyze_with_claude.sh --basic           # Use basic rule-based analysis

# Set your API keys here or use environment variables
INTERVALS_API_KEY="${INTERVALS_API_KEY:-fedzxtxm5pa4fnp07buu52t4}"
ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:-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}"

# Check if Python requirements are installed
check_requirements() {
    if ! python3 -c "import requests" 2>/dev/null; then
        echo "📦 Installing requests package..."
        pip3 install requests
    fi
}

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Set API keys as environment variables
export INTERVALS_API_KEY="$INTERVALS_API_KEY"
export ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY"

# Function to show recent activities
show_recent_activities() {
    echo "📋 Fetching your recent activities..."
    python3 -c "
import requests
import json
from datetime import datetime, timedelta

api_key = '$INTERVALS_API_KEY'
auth = ('API_KEY', api_key)
oldest = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')
url = 'https://intervals.icu/api/v1/athlete/0/activities'
params = {'limit': 10, 'oldest': oldest}

try:
    response = requests.get(url, auth=auth, params=params)
    response.raise_for_status()
    activities = response.json()
    
    print('\n🚴‍♂️ Recent Activities:')
    print('=' * 60)
    for i, act in enumerate(activities[:10], 1):
        date = act['start_date_local'][:10]
        name = act['name'][:35]
        duration = f\"{act['moving_time']//3600}h {(act['moving_time']%3600)//60}m\"
        load = act.get('icu_training_load', 0)
        activity_id = act['id']
        print(f'{i:2d}. {date} | {name:<35} | {duration:>8} | {load:>3.0f} TSS | ID: {activity_id}')
    print('=' * 60)
except Exception as e:
    print(f'Error fetching activities: {e}')
"
}

# Function to check Claude API key
check_claude_key() {
    if [ "$ANTHROPIC_API_KEY" = "your_claude_key_here" ] || [ -z "$ANTHROPIC_API_KEY" ]; then
        echo "❌ Claude API key not configured!"
        echo ""
        echo "To use Claude AI analysis:"
        echo "1. Get a Claude API key from: https://console.anthropic.com/"
        echo "2. Set it in this script or as environment variable:"
        echo "   export ANTHROPIC_API_KEY='your_key_here'"
        echo ""
        echo "🔄 Falling back to basic rule-based analysis..."
        return 1
    fi
    return 0
}

# Interactive mode function
interactive_mode() {
    echo "🚀 MASTER AI INTERVALS COACH - Comprehensive Analysis"
    echo ""
    
    # Check if Claude is available
    local use_claude=false
    if check_claude_key; then
        use_claude=true
        echo "🤖 Claude AI is available for expert analysis!"
    else
        echo "📊 Using rule-based analysis (still very good!)"
    fi
    
    show_recent_activities
    
    echo
    echo "🎯 Choose comprehensive analysis option:"
    if [ "$use_claude" = true ]; then
        echo "1. 🚀 MASTER ANALYSIS - All components through Claude AI (RECOMMENDED)"
        echo "2. 🎯 TRAINING PLAN ADJUSTER - Claude modifies your 7-day intervals.icu plan (NEW!)"
        echo "3. 🤖 Claude AI analysis only"
        echo "4. 💬 Next-day workout adjuster - Comment-focused single workout adjustment"
        echo "5. 🔧 Advanced workout adjuster + Claude AI"
        echo "6. 📊 Basic rule-based analysis only"
        echo "7. 🎯 Select specific activity by number (Claude Workout Coach)"
        echo "8. 🆔 Enter specific activity ID (Master Analysis)"
        echo "9. ❌ Exit"
        echo
        echo "💡 Option 1 = Full analysis | Option 2 = Strategic 7-day plan adjustments | Option 4 = Tomorrow's workout only"
        echo
        read -p "Your choice (1-9): " choice
    else
        echo "1. Latest workout (Basic analysis)"
        echo "2. Select from recent activities (by number)"
        echo "3. Enter specific activity ID"
        echo "4. Enter specific date"
        echo "5. Exit"
        echo
        read -p "Your choice (1-5): " choice
    fi
    
    case $choice in
        1)
            if [ "$use_claude" = true ]; then
                echo "🚀 Running MASTER ANALYSIS - All components through Claude AI..."
                echo "   🤖 Claude AI expert coaching"
                echo "   💬 Comment sentiment analysis"
                echo "   🧠 Rule-based insights"
                echo "   📊 Workout adjustments"
                echo "   📈 Fitness trends"
                echo "   📅 Training context"
                echo ""
                /Library/Frameworks/Python.framework/Versions/3.8/bin/python3 "$SCRIPT_DIR/master_claude_coach.py"
            else
                echo "📊 Analyzing latest workout..."
                python3 "$SCRIPT_DIR/workout_analyzer.py"
            fi
            ;;
        2)
            if [ "$use_claude" = true ]; then
                echo "🎯 Running TRAINING PLAN ADJUSTER..."
                echo "   🚀 Master analysis of your current state"
                echo "   📅 Fetch your planned workouts"
                echo "   🤖 Claude AI training plan recommendations"
                echo "   🤔 Interactive prompt to apply changes"
                echo ""
                python3 "$SCRIPT_DIR/claude_training_planner.py"
            else
                read -p "Enter activity number (1-10): " num
                if [[ $num =~ ^[1-9]|10$ ]]; then
                    activity_id=$(python3 -c "
import requests
import sys
from datetime import datetime, timedelta

api_key = '$INTERVALS_API_KEY'
auth = ('API_KEY', api_key)
oldest = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')
url = 'https://intervals.icu/api/v1/athlete/0/activities'
params = {'limit': 10, 'oldest': oldest}

response = requests.get(url, auth=auth, params=params)
activities = response.json()

if len(activities) >= $num:
    print(activities[$num-1]['id'])
else:
    print('ERROR: Invalid selection', file=sys.stderr)
")
                    if [ ! -z "$activity_id" ]; then
                        echo "📊 Analyzing activity: $activity_id"
                        python3 "$SCRIPT_DIR/workout_analyzer.py" --activity-id "$activity_id"
                    else
                        echo "❌ Invalid selection"
                        return 1
                    fi
                else
                    echo "❌ Please enter a number between 1 and 10"
                    return 1
                fi
            fi
            ;;
        3)
            if [ "$use_claude" = true ]; then
                echo "🤖 Analyzing latest workout with Claude AI only..."
                python3 "$SCRIPT_DIR/claude_coach_py36.py"
            else
                read -p "Enter activity ID (e.g., i97068801): " activity_id
                if [ ! -z "$activity_id" ]; then
                    echo "📊 Analyzing activity: $activity_id"
                    python3 "$SCRIPT_DIR/workout_analyzer.py" --activity-id "$activity_id"
                else
                    echo "❌ No activity ID entered"
                    return 1
                fi
            fi
            ;;
        4)
            if [ "$use_claude" = true ]; then
                echo "💬 Running comment-aware analysis with Claude AI..."
                python3 "$SCRIPT_DIR/comment_aware_coach.py"
            else
                read -p "Enter date (YYYY-MM-DD): " date
                if [[ $date =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
                    echo "📊 Analyzing workout from: $date"
                    python3 "$SCRIPT_DIR/workout_analyzer.py" --date "$date"
                else
                    echo "❌ Please use YYYY-MM-DD format"
                    return 1
                fi
            fi
            ;;
        5)
            if [ "$use_claude" = true ]; then
                echo "🔧 Running advanced workout adjuster with Claude AI..."
                python3 "$SCRIPT_DIR/advanced_workout_adjuster.py"
            else
                echo "👋 Goodbye!"
                exit 0
            fi
            ;;
        6)
            if [ "$use_claude" = true ]; then
                echo "📊 Running basic rule-based analysis only..."
                python3 "$SCRIPT_DIR/workout_analyzer.py"
            else
                echo "👋 Goodbye!"
                exit 0
            fi
            ;;
        7)
            if [ "$use_claude" = true ]; then
                read -p "Enter activity number (1-10): " num
                if [[ $num =~ ^[1-9]|10$ ]]; then
                    activity_id=$(python3 -c "
import requests
import sys
from datetime import datetime, timedelta

api_key = '$INTERVALS_API_KEY'
auth = ('API_KEY', api_key)
oldest = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')
url = 'https://intervals.icu/api/v1/athlete/0/activities'
params = {'limit': 10, 'oldest': oldest}

response = requests.get(url, auth=auth, params=params)
activities = response.json()

if len(activities) >= $num:
    print(activities[$num-1]['id'])
else:
    print('ERROR: Invalid selection', file=sys.stderr)
")
                    if [ ! -z "$activity_id" ]; then
                        echo "🚀 Running Claude Workout Coach for activity: $activity_id"
                        /Library/Frameworks/Python.framework/Versions/3.8/bin/python3 "$SCRIPT_DIR/claude_workout_coach.py" --activity-id "$activity_id"
                    else
                        echo "❌ Invalid selection"
                        return 1
                    fi
                else
                    echo "❌ Please enter a number between 1 and 10"
                    return 1
                fi
            else
                echo "👋 Goodbye!"
                exit 0
            fi
            ;;
        8)
            if [ "$use_claude" = true ]; then
                read -p "Enter activity ID (e.g., i97068801): " activity_id
                if [ ! -z "$activity_id" ]; then
                    echo "🚀 Running MASTER ANALYSIS for activity: $activity_id"
                    /Library/Frameworks/Python.framework/Versions/3.8/bin/python3 "$SCRIPT_DIR/master_claude_coach.py" --activity-id "$activity_id"
                else
                    echo "❌ No activity ID entered"
                    return 1
                fi
            fi
            ;;
        9)
            if [ "$use_claude" = true ]; then
                echo "👋 Goodbye!"
                return 0
            else
                echo "👋 Goodbye!"
                return 0
            fi
            ;;
        *)
            echo "❌ Invalid choice"
            return 1
            ;;
    esac
}

# Check requirements
check_requirements

# Parse command line arguments
if [ $# -eq 0 ]; then
    # No arguments - run interactive mode
    interactive_mode
elif [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    echo "🎯 AI Intervals Coach - Claude AI Edition"
    echo
    echo "Usage:"
    echo "  ./analyze_with_claude.sh                    # Interactive mode with all options"
    echo "  ./analyze_with_claude.sh [activity-id]     # Master analysis for specific activity"
    echo "  ./analyze_with_claude.sh --master          # Master analysis for latest workout"
    echo "  ./analyze_with_claude.sh --plan-adjust     # Training plan adjuster (with interactive prompt)"
    echo "  ./analyze_with_claude.sh --plan-adjust --apply-changes  # Skip prompt, apply directly"
    echo "  ./analyze_with_claude.sh --basic           # Use basic rule-based analysis only"
    echo "  ./analyze_with_claude.sh --help            # Show this help"
    echo
    echo "Requirements:"
    echo "- INTERVALS_API_KEY: Your intervals.icu API key"
    echo "- ANTHROPIC_API_KEY: Your Claude/Anthropic API key (for AI analysis)"
    echo
    echo "Get Claude API key from: https://console.anthropic.com/"
    exit 0
elif [ "$1" = "--basic" ]; then
    echo "📊 Using basic rule-based analysis..."
    shift  # Remove --basic from arguments
    if [ $# -eq 0 ]; then
        python3 "$SCRIPT_DIR/workout_analyzer.py"
    else
        python3 "$SCRIPT_DIR/workout_analyzer.py" --activity-id "$1"
    fi
elif [ "$1" = "--master" ]; then
    # Master analysis mode
    if check_claude_key; then
        echo "🚀 Running MASTER ANALYSIS - All components through Claude AI..."
        /Library/Frameworks/Python.framework/Versions/3.8/bin/python3 "$SCRIPT_DIR/master_claude_coach.py"
    else
        echo "❌ Claude API key required for master analysis"
        exit 1
    fi
elif [ "$1" = "--plan-adjust" ] || [ "$1" = "--adjust-plan" ]; then
    # Training plan adjustment mode
    if check_claude_key; then
        echo "🎯 Running TRAINING PLAN ADJUSTER - Claude AI will modify your intervals.icu plan..."
        shift  # Remove --plan-adjust from arguments
        python3 "$SCRIPT_DIR/claude_training_planner.py" "$@"
    else
        echo "❌ Claude API key required for training plan adjustment"
        exit 1
    fi
elif [ $# -eq 1 ]; then
    # Single argument - use master analysis if Claude available
    if check_claude_key; then
        echo "🚀 Running MASTER ANALYSIS for activity: $1"
        /Library/Frameworks/Python.framework/Versions/3.8/bin/python3 "$SCRIPT_DIR/master_claude_coach.py" --activity-id "$1"
    else
        echo "📊 Analyzing activity with basic analysis: $1"
        python3 "$SCRIPT_DIR/workout_analyzer.py" --activity-id "$1"
    fi
else
    echo "Usage:"
    echo "  ./analyze_with_claude.sh                    # Interactive mode"
    echo "  ./analyze_with_claude.sh [activity-id]     # Master analysis for specific activity"
    echo "  ./analyze_with_claude.sh --master          # Master analysis for latest workout"
    echo "  ./analyze_with_claude.sh --plan-adjust     # Training plan adjuster"
    echo "  ./analyze_with_claude.sh --basic           # Basic analysis"
    echo "  ./analyze_with_claude.sh --help            # Show help"
    exit 1
fi

echo
echo "✅ Analysis complete! Check the generated .txt file for detailed report."
