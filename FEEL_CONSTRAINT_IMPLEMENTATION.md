# Feel=1 Constraint Implementation

## Overview
Implemented a critical constraint across all workout adjustment modules: **workout intensity and duration increases are now ONLY allowed when the previous workout's Feel rating = 1 (strong)**.

## Feel Scale
- **1** = Strongest/best (ONLY this allows increases)
- **2** = Good
- **3** = OK
- **4** = Bad
- **5** = Worst

## Modified Modules

### 1. advanced_workout_adjuster.py
**File**: `advanced_workout_adjuster.py`
**Function**: `_get_adjustment_factors()`
**Lines**: 563-585

**Changes**:
- Added constraint check: `can_increase = metrics.feel is not None and metrics.feel == 1`
- Modified low fatigue branches to only increase if Feel=1
- Updated reason messages to indicate constraint

**Before**: Low fatigue always allowed intensity increases
**After**: Low fatigue + Feel=1 required for increases

### 2. master_claude_coach.py
**File**: `master_claude_coach.py`
**Function**: `generate_workout_adjustments()`
**Lines**: 432-468

**Changes**:
- Added constraint check: `can_increase = feel is not None and feel == 1`
- Modified fatigue_score <= 3 branch to check Feel=1
- Updated adjustment messages

**Before**: Low fatigue automatically recommended harder workouts
**After**: Low fatigue + Feel=1 required for harder recommendation

### 3. workout_adjuster.py
**File**: `workout_adjuster.py`
**Function**: `calculate_adjustment()`
**Lines**: 208-232

**Changes**:
- Added Feel=1 constraint to both very low fatigue (≤4) and low fatigue (≤6) branches
- Changed direction from HARDER to MAINTAIN when Feel≠1
- Updated reason messages

**Before**: Low fatigue scores allowed automatic intensity increases
**After**: Low fatigue + Feel=1 required for increases

### 4. claude_training_planner.py
**File**: `claude_training_planner.py`
**Function**: `get_claude_training_plan_analysis()`
**Lines**: 108-114

**Changes**:
- Added constraint to Claude AI prompt
- Claude now receives explicit instruction: "You MUST NOT increase workout intensity or duration unless the previous workout's Feel rating = 1"

**Before**: Claude could recommend increases based on other factors
**After**: Claude explicitly constrained to only increase with Feel=1

### 5. comment_aware_coach.py
**File**: `comment_aware_coach.py`
**Functions**: `analyze_workout_comments()`, `_generate_comment_recommendations()`
**Lines**: 180, 243, 255-315

**Changes**:
- Updated function signatures to accept metrics parameter
- Added constraint check: `can_increase = metrics is not None and hasattr(metrics, 'feel') and metrics.feel == 1`
- Modified sentiment-based and fatigue-based recommendations
- Updated calling code to pass metrics

**Before**: Positive comments/recovery signals could recommend increases
**After**: Positive signals + Feel=1 required for increase recommendations

## Test Results
Created `test_feel_constraint.py` to verify implementation:
- ✅ All 13 test cases passed
- ✅ Only Feel=1 allows increases
- ✅ Feel=2,3,4,5 or None prevents increases
- ✅ Constraint works across all fatigue levels

## Impact
- **Conservative Approach**: Prevents overreaching by requiring subjective confirmation of readiness
- **Athlete Safety**: Only increases load when athlete feels strongest
- **Consistent Logic**: Same constraint across all adjustment modules
- **Claude AI Integration**: Even AI recommendations follow the constraint

## Usage Notes
- Feel rating must be logged in intervals.icu for constraint to work
- If Feel is not recorded, no increases will be allowed (fail-safe)
- Decreases and maintenance are still allowed regardless of Feel rating
- Race-specific logic and recovery needs still take precedence

## Files Modified
1. `advanced_workout_adjuster.py` - Core workout adjustment logic
2. `master_claude_coach.py` - Master coaching system
3. `workout_adjuster.py` - Smart workout adjuster
4. `claude_training_planner.py` - Claude AI training planner
5. `comment_aware_coach.py` - Comment-based adjustments

## Test File
`test_feel_constraint.py` - Comprehensive test suite verifying constraint implementation

---
*Implementation completed: All modules now enforce Feel=1 requirement for workout intensity/duration increases*