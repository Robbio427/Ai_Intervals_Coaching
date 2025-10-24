import json
import re

# Define the 12 complex Saturday workouts with proper interval structure
race_climb_workouts = [
    {
        "date": "2025-11-22",
        "name": "Bike - Extended Z2 + Race Climb Introduction",
        "description": "Week 2 Saturday - First race climb pattern introduction",
        "cycles": 6,
        "warm_up": {"duration": "30m", "power": 190},
        "intervals": [
            {"duration": "2m", "power": 190, "description": "Approach"},
            {"duration": "15s", "power": 400, "description": "Attack"},
            {"duration": "2.5m", "power": 265, "description": "Chase"},
            {"duration": "15m", "power": 165, "description": "Recovery"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "45m", "power": 185}
    },
    {
        "date": "2025-12-06",
        "name": "Bike - Long Mixed + Race Climbs",
        "description": "Week 4 Saturday - Increased power and duration",
        "cycles": 7,
        "warm_up": {"duration": "30m", "power": 190},
        "intervals": [
            {"duration": "2m", "power": 190, "description": "Approach"},
            {"duration": "15s", "power": 420, "description": "Attack"},
            {"duration": "3m", "power": 270, "description": "Chase"},
            {"duration": "13m", "power": 165, "description": "Recovery"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "45m", "power": 185}
    },
    {
        "date": "2025-12-27",
        "name": "Bike - Long Threshold Tempo + Race Climbs",
        "description": "Week 7 Saturday - Recovery wattage increased to 175W",
        "cycles": 8,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 195, "description": "Approach"},
            {"duration": "18s", "power": 430, "description": "Attack"},
            {"duration": "3m", "power": 275, "description": "Chase"},
            {"duration": "12m", "power": 175, "description": "Recovery"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "45m", "power": 190}
    },
    {
        "date": "2026-01-03",
        "name": "Bike - Race Prep Long",
        "description": "Week 8 Saturday - Full 4 hours similar to Week 7",
        "cycles": 8,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 195, "description": "Approach"},
            {"duration": "18s", "power": 430, "description": "Attack"},
            {"duration": "3m", "power": 275, "description": "Chase"},
            {"duration": "12m", "power": 175, "description": "Recovery"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "30m", "power": 190}
    },
    {
        "date": "2026-01-17",
        "name": "Bike - Long Mixed Efforts",
        "description": "Week 10 Saturday - Full 20sec attacks, 3.5min chase",
        "cycles": 8,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 195, "description": "Approach"},
            {"duration": "20s", "power": 440, "description": "Attack - FULL 20sec"},
            {"duration": "3.5m", "power": 278, "description": "Chase"},
            {"duration": "12m", "power": 180, "description": "Recovery"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "45m", "power": 195}
    },
    {
        "date": "2026-01-24",
        "name": "Bike - Big Tempo Day - FIRST 9 EFFORTS",
        "description": "Week 11 Saturday - MILESTONE: First 9 efforts, full race demand",
        "cycles": 9,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 198, "description": "Approach"},
            {"duration": "20s", "power": 445, "description": "Attack"},
            {"duration": "3.5m", "power": 280, "description": "Chase"},
            {"duration": "11m", "power": 180, "description": "Recovery"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "40m", "power": 195}
    },
    {
        "date": "2026-02-07",
        "name": "Bike - Climbing Simulation",
        "description": "Week 13 Saturday - Race-specific, 185W recovery, 10min between",
        "cycles": 9,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 200, "description": "Approach - race pace"},
            {"duration": "20s", "power": 450, "description": "Attack - FULL race effort"},
            {"duration": "3.5m", "power": 285, "description": "Chase"},
            {"duration": "10m", "power": 185, "description": "Recovery - harder, less time"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "45m", "power": 198}
    },
    {
        "date": "2026-02-14",
        "name": "Bike - Full Race Simulation",
        "description": "Week 14 Saturday - FULL 4min chase, 190W recovery",
        "cycles": 9,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 200, "description": "Approach"},
            {"duration": "20s", "power": 450, "description": "Attack"},
            {"duration": "4m", "power": 285, "description": "Chase - FULL race climb duration"},
            {"duration": "10m", "power": 190, "description": "Recovery - race-realistic"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "45m", "power": 200}
    },
    {
        "date": "2026-02-28",
        "name": "Bike - FATIGUED TTE SESSION",
        "description": "Week 16 Saturday - TTE work after race simulation",
        "cycles": 7,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 200, "description": "Approach"},
            {"duration": "20s", "power": 450, "description": "Attack"},
            {"duration": "4m", "power": 288, "description": "Chase - overload"},
            {"duration": "9m", "power": 195, "description": "Recovery"}
        ],
        "steady_between": {"duration": "30m", "power": 175, "description": "Mental reset before TTE"},
        "tte_intervals": [
            {"duration": "12m", "power": 272, "description": "Threshold when FATIGUED"},
            {"duration": "6m", "power": 165, "description": "Recovery"},
            {"duration": "12m", "power": 272, "description": "Threshold when FATIGUED"},
            {"duration": "6m", "power": 165, "description": "Recovery"},
            {"duration": "12m", "power": 272, "description": "Threshold when FATIGUED"}
        ],
        "cool_down": {"duration": "24m", "power": 170}
    },
    {
        "date": "2026-03-07",
        "name": "Bike - EXTENDED TTE SESSION",
        "description": "Week 17 Saturday - Peak TTE difficulty",
        "cycles": 6,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 200, "description": "Approach"},
            {"duration": "20s", "power": 450, "description": "Attack"},
            {"duration": "4m", "power": 290, "description": "Chase - overload"},
            {"duration": "8m", "power": 198, "description": "Recovery - short, high watts"}
        ],
        "steady_between": {"duration": "30m", "power": 180, "description": "Easy spin"},
        "tte_intervals": [
            {"duration": "20m", "power": 268, "description": "TTE Overload 1"},
            {"duration": "10m", "power": 165, "description": "Recovery"},
            {"duration": "20m", "power": 268, "description": "TTE Overload 2"},
            {"duration": "5m", "power": 165, "description": "Recovery"},
            {"duration": "5m", "power": 288, "description": "288W interval"},
            {"duration": "5m", "power": 165, "description": "Recovery"},
            {"duration": "5m", "power": 288, "description": "288W interval"},
            {"duration": "5m", "power": 165, "description": "Recovery"},
            {"duration": "5m", "power": 288, "description": "288W interval"},
            {"duration": "5m", "power": 165, "description": "Recovery"},
            {"duration": "5m", "power": 288, "description": "288W interval"}
        ],
        "cool_down": {"duration": "30m", "power": 170}
    },
    {
        "date": "2026-03-21",
        "name": "Bike - FULL RACE REHEARSAL",
        "description": "Week 19 Saturday - EXACT race simulation",
        "cycles": 9,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 200, "description": "Approach - group riding"},
            {"duration": "20s", "power": 450, "description": "Attack - responding"},
            {"duration": "4m", "power": 290, "description": "Chase - race climb power"},
            {"duration": "10m", "power": 200, "description": "Recovery - RACE-REALISTIC group pace"}
        ],
        "steady_between": None,
        "cool_down": {"duration": "45m", "power": 210, "description": "Race finish TT effort"}
    },
    {
        "date": "2026-03-28",
        "name": "Bike - RACE TTE REHEARSAL",
        "description": "Week 20 Saturday - Race TTE confirmation",
        "cycles": 9,
        "warm_up": {"duration": "30m", "power": 195},
        "intervals": [
            {"duration": "2m", "power": 200, "description": "Approach"},
            {"duration": "20s", "power": 450, "description": "Attack"},
            {"duration": "4m", "power": 295, "description": "Chase - 5W overload"},
            {"duration": "9m", "power": 200, "description": "Recovery - less time"}
        ],
        "steady_between": {"duration": "30m", "power": 180, "description": "Mental reset"},
        "tte_intervals": [
            {"duration": "30m", "power": 275, "description": "Hold 275W to RPE 9/10 - GOAL 20-25min"}
        ],
        "cool_down": {"duration": "30m", "power": 170}
    }
]

def create_structured_steps(workout):
    """Convert workout definition into proper steps array"""
    steps = []
    
    # Warm-up
    steps.append({
        "duration": workout["warm_up"]["duration"],
        "zone": "Z2",
        "description": f"{workout['warm_up']['power']}W warm-up"
    })
    
    # Race climb cycles
    for i in range(workout["cycles"]):
        for interval in workout["intervals"]:
            steps.append({
                "duration": interval["duration"],
                "zone": get_zone_for_power(interval["power"]),
                "description": f"{interval['power']}W {interval['description']}"
            })
    
    # Steady between (if exists, like for TTE workouts)
    if workout.get("steady_between"):
        sb = workout["steady_between"]
        steps.append({
            "duration": sb["duration"],
            "zone": "Z1",
            "description": f"{sb['power']}W {sb.get('description', '')}"
        })
    
    # TTE intervals (if exists)
    if workout.get("tte_intervals"):
        for interval in workout["tte_intervals"]:
            steps.append({
                "duration": interval["duration"],
                "zone": get_zone_for_power(interval["power"]),
                "description": f"{interval['power']}W {interval['description']}"
            })
    
    # Cool-down
    steps.append({
        "duration": workout["cool_down"]["duration"],
        "zone": get_zone_for_power(workout["cool_down"]["power"]),
        "description": f"{workout['cool_down']['power']}W {workout['cool_down'].get('description', 'cool-down')}"
    })
    
    return steps

def get_zone_for_power(power):
    """Map power to approximate zone"""
    if power < 170:
        return "Z1"
    elif power < 210:
        return "Z2"
    elif power < 240:
        return "Z3"
    elif power < 300:
        return "Z4"
    else:
        return "Z5"

# Create the structured workouts
structured_workouts = []
for workout_def in race_climb_workouts:
    structured_workouts.append({
        "date": workout_def["date"],
        "name": workout_def["name"],
        "steps": create_structured_steps(workout_def)
    })

# Save to JSON
output = {"trainings": structured_workouts}
with open("race_climb_workouts_structured.json", "w") as f:
    json.dump(output, f, indent=2)

print(f"✓ Created structured workouts for {len(structured_workouts)} Saturday race climb sessions")
print("\nSummary:")
for w in structured_workouts:
    print(f"  {w['date']}: {w['name']} ({len(w['steps'])} steps)")

print(f"\nTotal steps across all workouts: {sum(len(w['steps']) for w in structured_workouts)}")
print("\nSaved to: race_climb_workouts_structured.json")
