#!/usr/bin/env python3
"""
Comment-Aware AI Workout Coach
Analyzes your workout comments and descriptions to make intelligent next-day adjustments.
"""

import sys
import os
from datetime import datetime, timedelta
import json
import re
from typing import Dict, List, Optional, Tuple

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from ai_intervals_coach import IntervalsClient
from advanced_workout_adjuster import AdvancedWorkoutAdjuster, WorkoutMetrics
from dotenv import load_dotenv

# Load environment
load_dotenv()

class CommentAnalyzer:
    """Analyzes workout comments for sentiment and training insights."""
    
    # Comment sentiment keywords
    POSITIVE_KEYWORDS = {
        'excellent': 3, 'amazing': 3, 'fantastic': 3, 'perfect': 3, 'strong': 2,
        'good': 2, 'great': 2, 'solid': 2, 'felt good': 2, 'smooth': 2,
        'easy': 1, 'comfortable': 1, 'fine': 1, 'ok': 1, 'decent': 1
    }
    
    NEGATIVE_KEYWORDS = {
        'terrible': -3, 'awful': -3, 'horrible': -3, 'struggled': -2, 'hard': -2,
        'difficult': -2, 'tough': -2, 'heavy legs': -2, 'tired': -2, 'fatigued': -2,
        'sore': -1, 'tight': -1, 'sluggish': -1, 'slow': -1, 'off': -1
    }
    
    # Fatigue indicators
    FATIGUE_INDICATORS = {
        'legs felt heavy': 2, 'dead legs': 3, 'couldn\'t hit power': 2, 'heart rate high': 1,
        'breathing hard': 1, 'very tired': 2, 'exhausted': 3, 'bonked': 3,
        'cramped': 2, 'dehydrated': 1, 'overheated': 1, 'felt flat': 2
    }
    
    # Recovery indicators  
    RECOVERY_INDICATORS = {
        'felt fresh': -2, 'legs felt good': -2, 'easy power': -2, 'felt strong': -2,
        'heart rate low': -1, 'breathing easy': -1, 'recovered well': -2,
        'felt rested': -2, 'good sleep': -1, 'ready to go': -2
    }
    
    # Training load indicators
    INTENSITY_INDICATORS = {
        'easy effort': -1, 'recovery pace': -2, 'pushed hard': 2, 'max effort': 3,
        'all out': 3, 'tempo': 1, 'threshold': 2, 'vo2 max': 3, 'sprint': 3
    }

class CommentAwareCoach(AdvancedWorkoutAdjuster):
    """Enhanced workout adjuster that analyzes workout comments."""
    
    def __init__(self):
        super().__init__()
        self.analyzer = CommentAnalyzer()
        
    def get_latest_workout_with_comments(self) -> Tuple[WorkoutMetrics, Dict]:
        """Get latest workout metrics including comment analysis."""
        
        print("📡 Fetching latest workout with comment analysis...")
        
        activities = self.client.get_activities(days_back=2)
        if not activities:
            print("❌ No recent activities found")
            return None, None
            
        latest_activity = activities[0]
        print(f"📊 Analyzing: {latest_activity.name}")
        
        # Get detailed activity data including comments
        try:
            activity_data = self.client._make_request(f'activity/{latest_activity.id}')
            
            # Extract standard metrics
            metrics = WorkoutMetrics(
                intensity=activity_data.get('icu_training_load'),
                load=activity_data.get('power_load') or activity_data.get('hr_load'),
                rpe=activity_data.get('icu_rpe') or activity_data.get('session_rpe'),
                feel=activity_data.get('feel'),
                duration=latest_activity.moving_time // 60 if latest_activity.moving_time else None,
                power=latest_activity.average_power,
                workout_type=self._classify_workout_type(activity_data, latest_activity)
            )
            
            # Analyze comments/description
            comment_text = activity_data.get('description', '') or ''
            comment_analysis = self.analyze_workout_comments(comment_text)
            
            print("✅ Extracted metrics with comment analysis:")
            print(f"   Intensity (TSS): {metrics.intensity}")
            print(f"   RPE: {metrics.rpe}")
            print(f"   Feel: {metrics.feel}")
            print(f"   Comment Sentiment: {comment_analysis.get('sentiment_score', 'N/A')}")
            print(f"   Fatigue Signals: {comment_analysis.get('fatigue_score', 'N/A')}")
            
            return metrics, comment_analysis
            
        except Exception as e:
            print(f"❌ Error fetching detailed metrics: {e}")
            return None, None
    
    def analyze_workout_comments(self, comment_text: str) -> Dict:
        """Analyze workout comments for training insights."""
        
        if not comment_text or comment_text.strip() == '':
            return {
                'has_comments': False,
                'sentiment_score': 0,
                'fatigue_score': 0,
                'recovery_signals': [],
                'fatigue_signals': [],
                'training_insights': [],
                'adjustment_recommendations': []
            }
        
        comment_lower = comment_text.lower()
        analysis = {
            'has_comments': True,
            'original_text': comment_text,
            'sentiment_score': 0,
            'fatigue_score': 0,
            'recovery_signals': [],
            'fatigue_signals': [],
            'training_insights': [],
            'adjustment_recommendations': []
        }
        
        # 1. Sentiment Analysis
        sentiment_score = 0
        for keyword, score in self.analyzer.POSITIVE_KEYWORDS.items():
            if keyword in comment_lower:
                sentiment_score += score
                analysis['recovery_signals'].append(keyword)
        
        for keyword, score in self.analyzer.NEGATIVE_KEYWORDS.items():
            if keyword in comment_lower:
                sentiment_score += score  # score is negative
                analysis['fatigue_signals'].append(keyword)
        
        analysis['sentiment_score'] = sentiment_score
        
        # 2. Fatigue Analysis
        fatigue_score = 0
        for phrase, score in self.analyzer.FATIGUE_INDICATORS.items():
            if phrase in comment_lower:
                fatigue_score += score
                analysis['fatigue_signals'].append(phrase)
        
        for phrase, score in self.analyzer.RECOVERY_INDICATORS.items():
            if phrase in comment_lower:
                fatigue_score += score  # score is negative (recovery)
                analysis['recovery_signals'].append(phrase)
        
        analysis['fatigue_score'] = fatigue_score
        
        # 3. Training Load Insights
        for phrase, impact in self.analyzer.INTENSITY_INDICATORS.items():
            if phrase in comment_lower:
                analysis['training_insights'].append({
                    'phrase': phrase,
                    'intensity_impact': impact
                })
        
        # 4. Generate Adjustment Recommendations
        analysis['adjustment_recommendations'] = self._generate_comment_recommendations(analysis)
        
        return analysis
    
    def _generate_comment_recommendations(self, comment_analysis: Dict) -> List[str]:
        """Generate adjustment recommendations based on comment analysis."""
        recommendations = []
        
        sentiment = comment_analysis.get('sentiment_score', 0)
        fatigue = comment_analysis.get('fatigue_score', 0)
        
        # Sentiment-based recommendations
        if sentiment >= 3:
            recommendations.append("🚀 Very positive feedback - consider slight intensity increase")
        elif sentiment <= -3:
            recommendations.append("🛑 Very negative feedback - significant recovery needed")
        elif sentiment <= -1:
            recommendations.append("⚠️ Negative feedback - reduce intensity tomorrow")
        
        # Fatigue-based recommendations
        if fatigue >= 3:
            recommendations.append("😴 High fatigue signals - prioritize recovery")
        elif fatigue >= 1:
            recommendations.append("⚖️ Some fatigue - consider easier workout")
        elif fatigue <= -2:
            recommendations.append("💪 Good recovery signals - can maintain or increase intensity")
        
        # Specific signal recommendations
        fatigue_signals = comment_analysis.get('fatigue_signals', [])
        if 'dead legs' in fatigue_signals or 'couldn\'t hit power' in fatigue_signals:
            recommendations.append("🔋 Power struggles noted - reduce target watts by 10-15W")
        
        if 'heart rate high' in fatigue_signals:
            recommendations.append("❤️ High HR noted - focus on lower zones tomorrow")
        
        recovery_signals = comment_analysis.get('recovery_signals', [])
        if 'felt strong' in recovery_signals or 'easy power' in recovery_signals:
            recommendations.append("⚡ Strong performance - ready for challenging workout")
        
        return recommendations
    
    def calculate_comment_adjusted_fatigue_score(self, metrics: WorkoutMetrics, comment_analysis: Dict) -> float:
        """Calculate fatigue score including comment analysis."""
        
        # Start with base fatigue score
        base_score = self.calculate_fatigue_score(metrics)
        
        if not comment_analysis.get('has_comments', False):
            return base_score
        
        # Adjust based on comment sentiment
        sentiment_adjustment = 0
        sentiment = comment_analysis.get('sentiment_score', 0)
        if sentiment >= 2:
            sentiment_adjustment = -0.5  # Positive comments reduce fatigue
        elif sentiment <= -2:
            sentiment_adjustment = 1.0   # Negative comments increase fatigue
        
        # Adjust based on specific fatigue signals
        fatigue_adjustment = 0
        fatigue_score = comment_analysis.get('fatigue_score', 0)
        if fatigue_score >= 2:
            fatigue_adjustment = 1.5     # Strong fatigue signals
        elif fatigue_score <= -2:
            fatigue_adjustment = -1.0    # Strong recovery signals
        
        adjusted_score = base_score + sentiment_adjustment + fatigue_adjustment
        return max(1, min(10, adjusted_score))
    
    def generate_comment_aware_report(self, metrics: WorkoutMetrics, comment_analysis: Dict,
                                    original_workout, adjusted_workout, interval_adjustments) -> str:
        """Generate report including comment analysis."""
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        report = f"""# 💬 Comment-Aware Workout Adjustment
Generated: {timestamp}

## 📝 COMMENT ANALYSIS
"""
        
        if comment_analysis.get('has_comments', False):
            report += f"**Original Comment**: \"{comment_analysis['original_text']}\"\n\n"
            report += f"**Sentiment Score**: {comment_analysis['sentiment_score']}/10\n"
            report += f"**Fatigue Score**: {comment_analysis['fatigue_score']}/10\n\n"
            
            if comment_analysis.get('recovery_signals'):
                report += "**🟢 Recovery Signals Detected**:\n"
                for signal in comment_analysis['recovery_signals']:
                    report += f"- {signal}\n"
                report += "\n"
            
            if comment_analysis.get('fatigue_signals'):
                report += "**🔴 Fatigue Signals Detected**:\n"
                for signal in comment_analysis['fatigue_signals']:
                    report += f"- {signal}\n"
                report += "\n"
            
            if comment_analysis.get('adjustment_recommendations'):
                report += "**💡 Comment-Based Recommendations**:\n"
                for rec in comment_analysis['adjustment_recommendations']:
                    report += f"- {rec}\n"
                report += "\n"
        else:
            report += "**No comments provided for this workout**\n\n"
        
        # Add standard workout adjustment info
        adjusted_fatigue = self.calculate_comment_adjusted_fatigue_score(metrics, comment_analysis)
        
        report += f"""## 📊 ADJUSTED ANALYSIS
- **Standard Fatigue Score**: {self.calculate_fatigue_score(metrics)}/10
- **Comment-Adjusted Score**: {adjusted_fatigue}/10
- **RPE**: {metrics.rpe}/10
- **Feel**: {metrics.feel}/5 (1=excellent, 5=terrible)

## 🏋️‍♂️ WORKOUT ADJUSTMENT
**Original**: {original_workout.name}
**Adjusted**: {adjusted_workout.name}
**Duration Change**: {adjusted_workout.total_duration - original_workout.total_duration} minutes
**TSS Change**: {adjusted_workout.estimated_tss - original_workout.estimated_tss}

## 🎯 FINAL RECOMMENDATIONS
Based on your comments and data:
"""
        
        # Combine standard and comment-based recommendations
        all_recommendations = comment_analysis.get('adjustment_recommendations', [])
        if adjusted_fatigue >= 8:
            all_recommendations.append("🛑 High overall fatigue - significant workout reduction applied")
        elif adjusted_fatigue <= 3:
            all_recommendations.append("🚀 Low fatigue + positive feedback - ready for intensity")
        
        for rec in all_recommendations:
            report += f"- {rec}\n"
        
        return report

def main():
    """Main function for comment-aware workout adjustment."""
    
    print("💬 COMMENT-AWARE AI WORKOUT COACH")
    print("=" * 70)
    print("Analyzing workout comments for intelligent next-day adjustments...")
    
    coach = CommentAwareCoach()
    
    try:
        # Get workout metrics with comment analysis
        print("\nSTEP 1: Analyze Previous Workout + Comments")
        metrics, comment_analysis = coach.get_latest_workout_with_comments()
        
        if not metrics:
            print("❌ Could not retrieve workout data")
            return
        
        # Get planned workout
        print("\nSTEP 2: Fetch Tomorrow's Planned Workout")
        planned_workout = coach.get_planned_workout()
        
        # Apply comment-aware adjustments
        print("\nSTEP 3: Apply Comment-Aware Adjustments")
        
        # Use comment-adjusted fatigue score for workout modification
        adjusted_fatigue = coach.calculate_comment_adjusted_fatigue_score(metrics, comment_analysis)
        print(f"📊 Comment-Adjusted Fatigue Score: {adjusted_fatigue}/10")
        
        # Override the original fatigue calculation
        original_calc = coach.calculate_fatigue_score
        coach.calculate_fatigue_score = lambda m: adjusted_fatigue
        
        adjusted_workout, interval_adjustments = coach.adjust_planned_workout(metrics, planned_workout)
        
        # Restore original method
        coach.calculate_fatigue_score = original_calc
        
        # Generate enhanced report
        print("\nSTEP 4: Generate Comment-Aware Report")
        report = coach.generate_comment_aware_report(
            metrics, comment_analysis, planned_workout, adjusted_workout, interval_adjustments
        )
        
        # Save report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/comment_aware_adjustment_{timestamp}.md"
        with open(filename, "w") as f:
            f.write(report)
        
        print(f"💾 Comment-aware report saved: {filename}")
        
        # Display key insights
        print(f"\n🎯 COMMENT INSIGHTS:")
        if comment_analysis.get('has_comments'):
            print(f"📝 Comment Sentiment: {comment_analysis['sentiment_score']}")
            print(f"😴 Fatigue Signals: {len(comment_analysis.get('fatigue_signals', []))}")
            print(f"💪 Recovery Signals: {len(comment_analysis.get('recovery_signals', []))}")
        else:
            print("📝 No comments found - using standard metrics only")
            print("💡 Add comments to your workouts in Intervals.icu for AI analysis!")
        
        print(f"📊 Final Fatigue Score: {adjusted_fatigue}/10")
        
    except Exception as e:
        print(f"❌ Error in comment-aware analysis: {e}")
        print("💡 Make sure you have recent workouts with comments in Intervals.icu")

if __name__ == "__main__":
    main()
