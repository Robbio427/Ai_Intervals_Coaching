#!/bin/bash

# Workout Analyzer - Interactive Runner Script
# Usage: 
#   ./analyze_workout.sh                    # Interactive mode
#   ./analyze_workout.sh [activity-id]      # Specific activity
#   ./analyze_workout.sh --date YYYY-MM-DD  # Specific date

# Set your API key here or use environment variable
API_KEY="${INTERVALS_API_KEY:-fedzxtxm5pa4fnp07buu52t4}"

# Check if Python requirements are installed
if ! python3 -c "import requests" 2>/dev/null; then
    echo "📦 Installing required Python packages..."
    pip3 install requests tabulate
fi

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Set API key as environment variable
export INTERVALS_API_KEY="$API_KEY"

# Function to show recent activities
show_recent_activities() {
    echo "📋 Fetching your recent activities..."
    python3 -c "
import requests
import json
from datetime import datetime, timedelta

api_key = '$API_KEY'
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

# Interactive mode function
interactive_mode() {
    echo "🎯 AI Intervals Coach - Workout Analyzer"
    echo
    
    show_recent_activities
    
    echo
    echo "Choose analysis option:"
    echo "1. Latest workout"
    echo "2. Select from recent activities (by number)"
    echo "3. Enter specific activity ID"
    echo "4. Enter specific date (YYYY-MM-DD)"
    echo "5. Exit"
    echo
    read -p "Your choice (1-5): " choice
    
    case $choice in
        1)
            echo "🔍 Analyzing latest workout..."
            python3 "$SCRIPT_DIR/workout_analyzer.py"
            ;;
        2)
            read -p "Enter activity number (1-10): " num
            if [[ $num =~ ^[1-9]|10$ ]]; then
                activity_id=$(python3 -c "
import requests
from datetime import datetime, timedelta

api_key = '$API_KEY'
auth = ('API_KEY', api_key)
oldest = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')
url = 'https://intervals.icu/api/v1/athlete/0/activities'
params = {'limit': 10, 'oldest': oldest}

response = requests.get(url, auth=auth, params=params)
activities = response.json()
if len(activities) >= $num:
    print(activities[$num-1]['id'])
")
                if [ ! -z "$activity_id" ]; then
                    echo "🔍 Analyzing activity: $activity_id"
                    python3 "$SCRIPT_DIR/workout_analyzer.py" --activity-id "$activity_id"
                else
                    echo "❌ Invalid selection"
                    return 1
                fi
            else
                echo "❌ Please enter a number between 1 and 10"
                return 1
            fi
            ;;
        3)
            read -p "Enter activity ID (e.g., i97068801): " activity_id
            if [ ! -z "$activity_id" ]; then
                echo "🔍 Analyzing activity: $activity_id"
                python3 "$SCRIPT_DIR/workout_analyzer.py" --activity-id "$activity_id"
            else
                echo "❌ No activity ID entered"
                return 1
            fi
            ;;
        4)
            read -p "Enter date (YYYY-MM-DD): " date
            if [[ $date =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
                echo "🔍 Analyzing workout from: $date"
                python3 "$SCRIPT_DIR/workout_analyzer.py" --date "$date"
            else
                echo "❌ Please use YYYY-MM-DD format"
                return 1
            fi
            ;;
        5)
            echo "👋 Goodbye!"
            return 0
            ;;
        *)
            echo "❌ Invalid choice"
            return 1
            ;;
    esac
}

# Parse command line arguments
if [ $# -eq 0 ]; then
    # No arguments - run interactive mode
    interactive_mode
elif [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    # Show help
    echo "🎯 AI Intervals Coach - Workout Analyzer"
    echo
    echo "Usage:"
    echo "  ./analyze_workout.sh                    # Interactive mode (recommended)"
    echo "  ./analyze_workout.sh [activity-id]      # Analyze specific activity"
    echo "  ./analyze_workout.sh --date YYYY-MM-DD  # Analyze by date"
    echo "  ./analyze_workout.sh --help             # Show this help"
    echo
    echo "Interactive mode will show your recent workouts and let you choose."
    exit 0
elif [ "$1" = "--date" ] && [ $# -eq 2 ]; then
    # Date specified
    echo "🔍 Analyzing workout from: $2"
    python3 "$SCRIPT_DIR/workout_analyzer.py" --date "$2"
elif [ $# -eq 1 ]; then
    # Single argument - assume it's an activity ID
    echo "🔍 Analyzing activity: $1"
    python3 "$SCRIPT_DIR/workout_analyzer.py" --activity-id "$1"
else
    echo "Usage:"
    echo "  ./analyze_workout.sh                    # Interactive mode"
    echo "  ./analyze_workout.sh [activity-id]      # Specific activity"
    echo "  ./analyze_workout.sh --date YYYY-MM-DD  # Specific date"
    echo "  ./analyze_workout.sh --help             # Show help"
    exit 1
fi

echo
echo "✅ Analysis complete! Check the generated .txt file for detailed report."
