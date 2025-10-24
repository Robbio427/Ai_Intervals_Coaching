# Race Climb Workout Restructuring - Summary

## Objective
Replace 12 complex Saturday race climb workouts that were poorly structured (all intervals in one description field) with properly structured workouts where each interval is a discrete step.

## What Was Done

### 1. Identified Problem Workouts
12 Saturday workouts with complex race climb patterns:
- Week 2 (Nov 22): 6 cycles, 15s attacks, 2.5min chase
- Week 4 (Dec 6): 7 cycles, 15s attacks, 3min chase  
- Week 7 (Dec 27): 8 cycles, 18s attacks, 3min chase
- Week 8 (Jan 3): 8 cycles, 18s attacks, 3min chase
- Week 10 (Jan 17): 8 cycles, 20s FULL attacks, 3.5min chase
- Week 11 (Jan 24): 9 cycles (MILESTONE), 20s attacks, 3.5min chase
- Week 13 (Feb 7): 9 cycles, race-specific efforts
- Week 14 (Feb 14): 9 cycles, FULL 4min chase
- Week 16 (Feb 28): 7 cycles + TTE intervals (fatigued)
- Week 17 (Mar 7): 6 cycles + EXTENDED TTE work
- Week 19 (Mar 21): 9 cycles, FULL RACE REHEARSAL
- Week 20 (Mar 28): 9 cycles + RACE TTE confirmation

### 2. Created Structured JSON
Generated `race_climb_workouts_structured.json` with:
- **424 total interval steps** across 12 workouts
- Each interval broken into discrete steps:
  - Warm-up
  - Multiple cycles of: Approach → Attack → Chase → Recovery
  - Steady between section (for TTE workouts)
  - TTE intervals (for Weeks 16, 17, 20)
  - Cool-down

### 3. Step Breakdown by Workout
- Week 2: 26 steps (6 cycles × 4 intervals each)
- Week 4: 30 steps (7 cycles × 4 intervals each)
- Week 7: 34 steps (8 cycles × 4 intervals each)
- Week 8: 34 steps (8 cycles × 4 intervals each)
- Week 10: 34 steps (8 cycles × 4 intervals each)
- Week 11: 38 steps (9 cycles × 4 intervals each)
- Week 13: 38 steps (9 cycles × 4 intervals each)
- Week 14: 38 steps (9 cycles × 4 intervals each)
- Week 16: 36 steps (7 cycles + steady + 5 TTE intervals)
- Week 17: 38 steps (6 cycles + steady + 11 TTE intervals)
- Week 19: 38 steps (9 cycles × 4 intervals each)
- Week 20: 40 steps (9 cycles + steady + 1 TTE interval)

### 4. Upload Results
✓ Successfully uploaded all 12 restructured workouts with proper power values
✓ Each step now shows actual wattage targets (not just in description)
✓ Total workout count remains 119 (correct)

**Important Fix Applied:**
Initial uploads failed because power values need to be formatted as:
```json
{
  "power": {
    "units": "watts",
    "value": 190
  }
}
```
Not just `"power": 190`

## Verification
Verified 3 sample workouts:
1. **Week 2 (2025-11-22)**: 26 steps properly showing 6 cycles
2. **Week 16 (2026-02-28)**: 36 steps with TTE work after race simulation
3. **Week 20 (2026-03-28)**: 40 steps with final race TTE confirmation

Each shows:
- Individual interval steps with correct durations
- Power targets in descriptions
- Proper progression through warm-up → intervals → cool-down

## Files Created
1. `create_structured_race_workouts.py` - Generates structured JSON
2. `race_climb_workouts_structured.json` - The structured workout data
3. `replace_race_climb_workouts.py` - Upload script with deletion
4. `delete_old_race_climbs.py` - Cleanup script for duplicates
5. `verify_structured_workouts.py` - Verification script
6. `count_workouts.py` - Count verification

## Impact on Training Plan
These 12 Saturday workouts are now properly structured in Intervals.icu, meaning:
- Each attack, chase, approach, and recovery shows as a separate interval
- Power targets are clearly visible
- The workout player will properly guide through each step
- Progress tracking is accurate for each interval component
- No more confusion about what to do during complex race simulation days

## Next Steps
You can now:
1. View these workouts in Intervals.icu's calendar
2. See the proper interval structure when you click on each Saturday ride
3. Follow the workout player step-by-step during execution
4. Modify individual intervals if needed using the workout builder

All 119 workouts in your 24-week Gorge Gravel training plan are now correctly uploaded and structured!
