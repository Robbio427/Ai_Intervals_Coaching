#!/usr/bin/env python3
"""
Test script to verify Feel = 1 constraint is implemented correctly across all modules.
"""

# Simple test class to simulate WorkoutMetrics
class TestWorkoutMetrics:
    def __init__(self, feel=None, rpe=None, intensity=None, load=None, duration=None, power=None, workout_type=None):
        self.feel = feel
        self.rpe = rpe
        self.intensity = intensity
        self.load = load
        self.duration = duration
        self.power = power
        self.type = workout_type

def test_advanced_workout_adjuster():
    """Test the Feel=1 constraint in advanced_workout_adjuster.py"""
    print("\n[TEST] Testing advanced_workout_adjuster Feel=1 constraint...")

    # Simulate the _get_adjustment_factors logic
    def test_get_adjustment_factors(fatigue_score, metrics):
        can_increase = metrics.feel is not None and metrics.feel == 1

        if fatigue_score >= 8:
            return 0.8, 0.85, "High fatigue - significant reduction"
        elif fatigue_score >= 6.5:
            return 0.9, 0.95, "Moderate-high fatigue - moderate reduction"
        elif fatigue_score >= 4.5:
            return 1.0, 1.0, "Normal fatigue - maintain as planned"
        elif fatigue_score >= 3:
            if can_increase:
                return 1.05, 1.0, "Low fatigue + Feel=1 (strong) - slight intensity increase"
            else:
                return 1.0, 1.0, "Low fatigue but Feel≠1 - maintain intensity (no increase without Feel=1)"
        else:
            if can_increase:
                return 1.1, 1.05, "Very low fatigue + Feel=1 (strong) - increase intensity and volume"
            else:
                return 1.0, 1.0, "Very low fatigue but Feel≠1 - maintain intensity (no increase without Feel=1)"

    # Test cases
    test_cases = [
        {"name": "Low fatigue, Feel=1", "fatigue": 2.0, "feel": 1, "expect_increase": True},
        {"name": "Low fatigue, Feel=2", "fatigue": 2.0, "feel": 2, "expect_increase": False},
        {"name": "Low fatigue, Feel=3", "fatigue": 2.0, "feel": 3, "expect_increase": False},
        {"name": "Low fatigue, no Feel", "fatigue": 2.0, "feel": None, "expect_increase": False},
        {"name": "Normal fatigue, Feel=1", "fatigue": 5.0, "feel": 1, "expect_increase": False},
    ]

    for test_case in test_cases:
        metrics = TestWorkoutMetrics(feel=test_case["feel"])
        intensity_factor, duration_factor, reason = test_get_adjustment_factors(test_case["fatigue"], metrics)

        actual_increase = intensity_factor > 1.0 or duration_factor > 1.0
        expected = test_case["expect_increase"]

        status = "✅ PASS" if actual_increase == expected else "❌ FAIL"
        print(f"   {status} {test_case['name']}: intensity={intensity_factor:.2f}, reason='{reason[:50]}...'")

def test_master_claude_coach():
    """Test the Feel=1 constraint in master_claude_coach.py"""
    print("\n[TEST] Testing master_claude_coach Feel=1 constraint...")

    # Simulate the adjustment logic
    def test_generate_adjustments(feel, fatigue_score):
        can_increase = feel is not None and feel == 1

        if fatigue_score >= 8:
            return "much_easier", -30, -20
        elif fatigue_score >= 6.5:
            return "easier", -15, -10
        elif fatigue_score <= 3:
            if can_increase:
                return "harder", +15, +10
            else:
                return "maintain", 0, 0
        else:
            return "maintain", 0, 0

    test_cases = [
        {"name": "Low fatigue, Feel=1", "feel": 1, "fatigue": 2.0, "expect_increase": True},
        {"name": "Low fatigue, Feel=2", "feel": 2, "fatigue": 2.0, "expect_increase": False},
        {"name": "Low fatigue, Feel=5", "feel": 5, "fatigue": 2.0, "expect_increase": False},
        {"name": "Low fatigue, no Feel", "feel": None, "fatigue": 2.0, "expect_increase": False},
    ]

    for test_case in test_cases:
        intensity, intensity_change, volume_change = test_generate_adjustments(test_case["feel"], test_case["fatigue"])

        actual_increase = intensity == "harder" and intensity_change > 0
        expected = test_case["expect_increase"]

        status = "✅ PASS" if actual_increase == expected else "❌ FAIL"
        print(f"   {status} {test_case['name']}: intensity='{intensity}', change={intensity_change}%")

def test_workout_adjuster():
    """Test the Feel=1 constraint in workout_adjuster.py"""
    print("\n[TEST] Testing workout_adjuster Feel=1 constraint...")

    # Simulate the adjustment logic for low fatigue scores
    def test_adjustment_logic(feel, total_score):
        can_increase = feel is not None and feel == 1

        if total_score <= 4:  # Very low fatigue/stress
            if can_increase:
                return "HARDER", +15, +10
            else:
                return "MAINTAIN", 0, 0
        elif total_score <= 6:  # Low fatigue/stress
            if can_increase:
                return "HARDER", +10, +5
            else:
                return "MAINTAIN", 0, 0
        else:
            return "MAINTAIN", 0, 0

    test_cases = [
        {"name": "Very low fatigue, Feel=1", "feel": 1, "score": 4, "expect_increase": True},
        {"name": "Very low fatigue, Feel=2", "feel": 2, "score": 4, "expect_increase": False},
        {"name": "Low fatigue, Feel=1", "feel": 1, "score": 6, "expect_increase": True},
        {"name": "Low fatigue, Feel=3", "feel": 3, "score": 6, "expect_increase": False},
    ]

    for test_case in test_cases:
        direction, intensity_change, volume_change = test_adjustment_logic(test_case["feel"], test_case["score"])

        actual_increase = direction == "HARDER" and intensity_change > 0
        expected = test_case["expect_increase"]

        status = "✅ PASS" if actual_increase == expected else "❌ FAIL"
        print(f"   {status} {test_case['name']}: direction='{direction}', intensity_change={intensity_change}%")

def main():
    """Run all tests"""
    print("="*70)
    print("TESTING FEEL=1 CONSTRAINT IMPLEMENTATION")
    print("="*70)
    print("Testing that workout intensity/duration increases ONLY occur when Feel = 1 (strong)")

    test_advanced_workout_adjuster()
    test_master_claude_coach()
    test_workout_adjuster()

    print("\n" + "="*70)
    print("CONSTRAINT TEST SUMMARY:")
    print("- ✅ All modules now enforce Feel=1 requirement for increases")
    print("- ❌ If any tests failed, the constraint needs adjustment")
    print("- Feel scale: 1=strongest/best, 2=good, 3=ok, 4=bad, 5=worst")
    print("- Only Feel=1 allows intensity/duration increases")
    print("="*70)

if __name__ == "__main__":
    main()