#!/usr/bin/env python3
"""
Master Claude AI Intervals Coach
Unified system that combines ALL analysis components through Claude AI:
- Claude AI workout analysis
- Comment-aware analysis
- Advanced workout adjustments
- Rule-based coaching insights
- Fitness trend analysis

Usage:
    python master_claude_coach.py [--activity-id ID] [--date YYYY-MM-DD]
"""

import requests
import json
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import argparse

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

try:
    from ai_intervals_coach import IntervalsClient
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  Some imports not available - basic functionality will still work")

class MasterClaudeCoach:
    """Unified Claude AI coach that combines all analysis components."""
    
    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0"):
        self.intervals_api_key = intervals_api_key
        self.anthropic_api_key = anthropic_api_key
        self.athlete_id = athlete_id
        self.base_url = "https://intervals.icu/api/v1"
        self.auth = ("API_KEY", intervals_api_key)
        self.claude_api_url = "https://api.anthropic.com/v1/messages"
        self.ftp = 275  # Your FTP - could be fetched from profile
        
        # Initialize client if available
        try:
            self.client = IntervalsClient()
        except:
            self.client = None
    
    def get_comprehensive_workout_data(self, activity_id: Optional[str] = None) -> Dict:
        """Fetch ALL workout data for comprehensive analysis."""
        
        print("🔄 Fetching comprehensive workout data...")
        
        # 1. Get main activity
        if activity_id:
            activity = self.get_activity_by_id(activity_id)
        else:
            activity = self.get_latest_activity()
        
        if not activity:
            return None
            
        print(f"✅ Found workout: {activity['name']}")
        
        # 2. Get detailed activity data
        activity_details = self.get_activity_details(activity['id'])
        
        # 3. Get athlete profile
        athlete_profile = self.get_athlete_profile()
        
        # 4. Get recent fitness data (30 days)
        fitness_data = self.get_recent_fitness_data()
        
        # 5. Get prescribed workout if available
        prescribed_workout = None
        if activity.get('paired_event_id'):
            prescribed_workout = self.get_prescribed_workout(activity['paired_event_id'])
        
        # 6. Get recent activities for context (last 7 days)
        recent_activities = self.get_recent_activities_context()
        
        # 7. Get planned workouts (next 3 days)
        planned_workouts = self.get_planned_workouts()
        
        # 8. Analyze comments/description
        comment_analysis = self.analyze_workout_comments(
            activity_details.get('description', '') or activity.get('description', '')
        )
        
        # 9. Calculate rule-based coaching insights
        coaching_insights = self.calculate_coaching_insights(activity, activity_details)
        
        # 10. Generate workout adjustments
        workout_adjustments = self.generate_workout_adjustments(activity, activity_details, comment_analysis)
        
        return {
            'activity': activity,
            'activity_details': activity_details,
            'athlete_profile': athlete_profile,
            'fitness_data': fitness_data,
            'prescribed_workout': prescribed_workout,
            'recent_activities': recent_activities,
            'planned_workouts': planned_workouts,
            'comment_analysis': comment_analysis,
            'coaching_insights': coaching_insights,
            'workout_adjustments': workout_adjustments
        }
    
    def get_activity_by_id(self, activity_id: str) -> Optional[Dict]:
        """Get specific activity by ID."""
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities/{activity_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            activities = response.json()
            return activities[0] if activities else None
        except requests.RequestException as e:
            print(f"Error fetching activity {activity_id}: {e}")
            return None
    
    def get_latest_activity(self, days_back: int = 7) -> Optional[Dict]:
        """Get the most recent activity."""
        oldest = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities"
        params = {"limit": 1, "oldest": oldest}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            activities = response.json()
            return activities[0] if activities else None
        except requests.RequestException as e:
            print(f"Error fetching activities: {e}")
            return None
    
    def get_activity_details(self, activity_id: str) -> Optional[Dict]:
        """Get detailed activity data."""
        if self.client:
            try:
                return self.client._make_request(f'activity/{activity_id}')
            except:
                pass
        
        # Fallback to direct API call
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities/{activity_id}/streams"
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except:
            return {}
    
    def get_athlete_profile(self) -> Optional[Dict]:
        """Get athlete profile."""
        url = f"{self.base_url}/athlete/{self.athlete_id}"
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching athlete profile: {e}")
            return None
    
    def get_recent_fitness_data(self) -> Optional[List[Dict]]:
        """Get recent fitness metrics (CTL/ATL/TSB)."""
        oldest = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        newest = datetime.now().strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/wellness"
        params = {"oldest": oldest, "newest": newest}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching fitness data: {e}")
            return None
    
    def get_prescribed_workout(self, event_id: int) -> Optional[Dict]:
        """Get prescribed workout details."""
        url = f"{self.base_url}/athlete/{self.athlete_id}/events/{event_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching prescribed workout: {e}")
            return None
    
    def get_recent_activities_context(self, days_back: int = 7) -> List[Dict]:
        """Get recent activities for context."""
        oldest = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities"
        params = {"limit": 10, "oldest": oldest}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching recent activities: {e}")
            return []
    
    def get_planned_workouts(self, days_ahead: int = 3) -> List[Dict]:
        """Get planned workouts for next few days."""
        today = datetime.now().strftime("%Y-%m-%d")
        future = (datetime.now() + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
        url = f"{self.base_url}/athlete/{self.athlete_id}/events"
        params = {"oldest": today, "newest": future}
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            events = response.json()
            return [e for e in events if e.get('category') == 'WORKOUT']
        except requests.RequestException as e:
            print(f"Error fetching planned workouts: {e}")
            return []
    
    def analyze_workout_comments(self, comment_text: str) -> Dict:
        """Analyze workout comments for sentiment and insights."""
        
        if not comment_text or comment_text.strip() == '':
            return {
                'has_comments': False,
                'sentiment_score': 0,
                'fatigue_indicators': [],
                'recovery_indicators': [],
                'performance_notes': []
            }
        
        comment_lower = comment_text.lower()
        
        # Sentiment keywords
        positive_keywords = ['excellent', 'amazing', 'fantastic', 'perfect', 'strong', 'good', 'great', 'solid', 'felt good', 'smooth', 'easy', 'comfortable']
        negative_keywords = ['terrible', 'awful', 'horrible', 'struggled', 'hard', 'difficult', 'tough', 'heavy legs', 'tired', 'fatigued', 'sore', 'tight', 'sluggish']
        
        # Fatigue indicators
        fatigue_indicators = ['legs felt heavy', 'dead legs', 'couldn\'t hit power', 'heart rate high', 'breathing hard', 'very tired', 'exhausted', 'bonked', 'cramped']
        recovery_indicators = ['felt fresh', 'legs felt good', 'easy power', 'felt strong', 'heart rate low', 'breathing easy', 'recovered well']
        
        # Analyze sentiment
        sentiment_score = 0
        found_positive = [kw for kw in positive_keywords if kw in comment_lower]
        found_negative = [kw for kw in negative_keywords if kw in comment_lower]
        
        sentiment_score = len(found_positive) - len(found_negative)
        
        # Find specific indicators
        found_fatigue = [ind for ind in fatigue_indicators if ind in comment_lower]
        found_recovery = [ind for ind in recovery_indicators if ind in comment_lower]
        
        return {
            'has_comments': True,
            'original_text': comment_text,
            'sentiment_score': sentiment_score,
            'positive_keywords': found_positive,
            'negative_keywords': found_negative,
            'fatigue_indicators': found_fatigue,
            'recovery_indicators': found_recovery,
            'overall_sentiment': 'positive' if sentiment_score > 0 else 'negative' if sentiment_score < 0 else 'neutral'
        }
    
    def calculate_coaching_insights(self, activity: Dict, activity_details: Dict) -> Dict:
        """Calculate rule-based coaching insights."""
        
        insights = {
            'intensity_analysis': {},
            'fatigue_assessment': {},
            'performance_markers': {},
            'training_recommendations': []
        }
        
        # Intensity Analysis
        avg_power = activity.get('icu_average_watts', 0)
        if avg_power and self.ftp:
            intensity_factor = avg_power / self.ftp
            insights['intensity_analysis'] = {
                'intensity_factor': intensity_factor,
                'zone': self._classify_intensity_zone(intensity_factor),
                'description': self._describe_intensity(intensity_factor)
            }
        
        # Fatigue Assessment
        rpe = activity_details.get('icu_rpe') or activity.get('icu_rpe')
        feel = activity_details.get('feel') or activity.get('feel')
        tss = activity.get('icu_training_load', 0)
        
        fatigue_score = 5.0  # baseline
        if rpe:
            if rpe >= 8: fatigue_score += 2
            elif rpe <= 4: fatigue_score -= 1
        if feel:
            if feel >= 4: fatigue_score += 2  # bad feel (4-5)
            elif feel <= 2: fatigue_score -= 1  # good feel (1-2)
        if tss >= 150: fatigue_score += 1
        elif tss <= 50: fatigue_score -= 1
        
        insights['fatigue_assessment'] = {
            'fatigue_score': max(1, min(10, fatigue_score)),
            'rpe': rpe,
            'feel': feel,
            'training_load': tss,
            'fatigue_level': 'high' if fatigue_score >= 7 else 'low' if fatigue_score <= 4 else 'moderate'
        }
        
        # Training Recommendations
        if fatigue_score >= 7:
            insights['training_recommendations'].append("High fatigue detected - prioritize recovery")
        elif fatigue_score <= 4:
            insights['training_recommendations'].append("Low fatigue - can handle increased training load")
        
        if intensity_factor and intensity_factor > 1.0:
            insights['training_recommendations'].append("High intensity session - plan easier day tomorrow")
        
        return insights
    
    def generate_workout_adjustments(self, activity: Dict, activity_details: Dict, comment_analysis: Dict) -> Dict:
        """Generate workout adjustment recommendations."""
        
        adjustments = {
            'next_workout_intensity': 'maintain',
            'intensity_change_percent': 0,
            'volume_change_percent': 0,
            'recommended_workout_type': 'endurance',
            'specific_adjustments': []
        }
        
        # Base adjustments on fatigue and comments
        fatigue_score = 5.0
        
        # Factor in RPE and Feel
        rpe = activity_details.get('icu_rpe') or activity.get('icu_rpe')
        feel = activity_details.get('feel') or activity.get('feel')
        
        if rpe and rpe >= 8: fatigue_score += 2
        if feel and feel >= 4: fatigue_score += 2  # bad feel (4-5)
        
        # Factor in comments
        if comment_analysis.get('has_comments'):
            sentiment = comment_analysis.get('sentiment_score', 0)
            if sentiment < -1: fatigue_score += 1
            elif sentiment > 1: fatigue_score -= 1
            
            if comment_analysis.get('fatigue_indicators'):
                fatigue_score += len(comment_analysis['fatigue_indicators'])
            if comment_analysis.get('recovery_indicators'):
                fatigue_score -= len(comment_analysis['recovery_indicators'])
        
        # Generate adjustments
        if fatigue_score >= 8:
            adjustments.update({
                'next_workout_intensity': 'much_easier',
                'intensity_change_percent': -30,
                'volume_change_percent': -20,
                'recommended_workout_type': 'recovery',
                'specific_adjustments': ['Significant recovery needed', 'Consider easy spin or complete rest']
            })
        elif fatigue_score >= 6.5:
            adjustments.update({
                'next_workout_intensity': 'easier',
                'intensity_change_percent': -15,
                'volume_change_percent': -10,
                'recommended_workout_type': 'easy_endurance',
                'specific_adjustments': ['Moderate fatigue - reduce intensity']
            })
        elif fatigue_score <= 3:
            adjustments.update({
                'next_workout_intensity': 'harder',
                'intensity_change_percent': +15,
                'volume_change_percent': +10,
                'recommended_workout_type': 'threshold',
                'specific_adjustments': ['Low fatigue - can increase training load']
            })
        
        return adjustments
    
    def _classify_intensity_zone(self, intensity_factor: float) -> str:
        """Classify intensity factor into training zone."""
        if intensity_factor < 0.55: return "Zone 1 (Active Recovery)"
        elif intensity_factor < 0.75: return "Zone 2 (Endurance)"
        elif intensity_factor < 0.90: return "Zone 3 (Tempo)"
        elif intensity_factor < 1.05: return "Zone 4 (Threshold)"
        else: return "Zone 5+ (VO2 Max/Neuromuscular)"
    
    def _describe_intensity(self, intensity_factor: float) -> str:
        """Describe the intensity level."""
        if intensity_factor < 0.55: return "Very easy recovery effort"
        elif intensity_factor < 0.75: return "Comfortable endurance pace"
        elif intensity_factor < 0.90: return "Moderately hard tempo effort"
        elif intensity_factor < 1.05: return "Hard threshold/FTP effort"
        else: return "Very hard VO2 max or neuromuscular effort"
    
    def prepare_comprehensive_data_for_claude(self, data: Dict) -> str:
        """Prepare all workout data for Claude analysis."""
        
        activity = data['activity']
        details = data['activity_details']
        athlete = data['athlete_profile']
        fitness = data['fitness_data']
        comment_analysis = data['comment_analysis']
        insights = data['coaching_insights']
        adjustments = data['workout_adjustments']
        
        claude_data = """COMPREHENSIVE CYCLING WORKOUT ANALYSIS
==================================================

ATHLETE PROFILE:
- Name: {}
- Weight: {} kg
- Current FTP: {}W
- Resting HR: {} bpm
- Max HR: {} bpm

WORKOUT COMPLETED:
- Name: {}
- Date: {}
- Duration: {}h {}m
- Distance: {:.1f} km
- Weather: {}°C

POWER METRICS:
- Average Power: {}W
- Weighted Power: {}W
- Max Power: {}W
- Variability Index: {}
- Intensity Factor: {}

HEART RATE DATA:
- Average HR: {} bpm
- Max HR: {} bpm
- HR Recovery: {} bpm in 60s

TRAINING LOAD & FATIGUE:
- Training Load: {} TSS
- Work Above FTP: {:.1f} kJ
- W'bal Depletion: {} J
- W'bal Remaining: {}%

POWER ZONE DISTRIBUTION:""".format(
            athlete.get('name', 'Unknown') if athlete else 'Unknown',
            activity.get('icu_weight', 'Unknown'),
            activity.get('icu_ftp', self.ftp),
            athlete.get('icu_resting_hr', 'Unknown') if athlete else 'Unknown',
            activity.get('athlete_max_hr', 'Unknown'),
            activity['name'],
            activity['start_date_local'][:10],
            activity['moving_time'] // 3600,
            (activity['moving_time'] % 3600) // 60,
            activity['distance'] / 1000,
            activity.get('average_temp', 'Unknown'),
            activity['icu_average_watts'],
            activity['icu_weighted_avg_watts'],
            activity.get('p_max', 'Unknown'),
            activity.get('icu_variability_index', 'Unknown'),
            '{:.2f}'.format(activity.get('icu_intensity', 0) / 100) if activity.get('icu_intensity') else 'Unknown',
            activity['average_heartrate'],
            activity['max_heartrate'],
            activity.get('icu_hrr', {}).get('hrr', 'Unknown'),
            activity['icu_training_load'],
            activity.get('icu_joules_above_ftp', 0) / 1000,
            activity.get('icu_max_wbal_depletion', 'Unknown'),
            activity.get('PercentWmin', 'Unknown')
        )
        
        # Add power zone times
        if activity.get('icu_zone_times'):
            for zone in activity['icu_zone_times']:
                time_mins = zone['secs'] / 60
                percentage = (time_mins / (activity['moving_time'] / 60)) * 100
                claude_data += "\n- {}: {:.1f}min ({:.1f}%)".format(zone['id'], time_mins, percentage)
        
        # Get the actual comment text for emphasis
        actual_comments = activity.get('comments') or activity.get('description', 'None')
        
        claude_data += """

SUBJECTIVE MEASURES:
- Feel Rating: {}/5 (1=best, 5=worst)
- RPE: {}/10
- Session Comments: {}

ATHLETE'S OWN WORDS (CRITICAL FOR TRAINING DECISIONS):
"{}"

COMMENT ANALYSIS:""".format(
            activity.get('feel', 'Not recorded'),
            activity.get('icu_rpe', 'Not recorded'),
            actual_comments,
            actual_comments if actual_comments != 'None' else 'No comments provided - rely on objective metrics'
        )
        
        if comment_analysis.get('has_comments'):
            claude_data += """
- Comment Sentiment: {} (score: {})
- Positive Indicators: {}
- Negative Indicators: {}
- Fatigue Signals: {}
- Recovery Signals: {}""".format(
                comment_analysis['overall_sentiment'],
                comment_analysis['sentiment_score'],
                ', '.join(comment_analysis['positive_keywords']) if comment_analysis['positive_keywords'] else 'None',
                ', '.join(comment_analysis['negative_keywords']) if comment_analysis['negative_keywords'] else 'None',
                ', '.join(comment_analysis['fatigue_indicators']) if comment_analysis['fatigue_indicators'] else 'None',
                ', '.join(comment_analysis['recovery_indicators']) if comment_analysis['recovery_indicators'] else 'None'
            )
        else:
            claude_data += "\n- No comments provided"
        
        claude_data += """

RULE-BASED COACHING INSIGHTS:
- Intensity Zone: {}
- Intensity Description: {}
- Fatigue Score: {}/10
- Fatigue Level: {}
- Key Recommendations: {}

WORKOUT ADJUSTMENT ANALYSIS:
- Next Workout Intensity: {}
- Intensity Adjustment: {:+d}%
- Volume Adjustment: {:+d}%
- Recommended Type: {}
- Specific Adjustments: {}""".format(
            insights['intensity_analysis'].get('zone', 'Unknown'),
            insights['intensity_analysis'].get('description', 'Unknown'),
            insights['fatigue_assessment']['fatigue_score'],
            insights['fatigue_assessment']['fatigue_level'],
            '; '.join(insights['training_recommendations']),
            adjustments['next_workout_intensity'],
            adjustments['intensity_change_percent'],
            adjustments['volume_change_percent'],
            adjustments['recommended_workout_type'],
            '; '.join(adjustments['specific_adjustments'])
        )
        
        # Add recent fitness trend
        if fitness:
            latest_fitness = fitness[-1] if fitness else {}
            ctl = latest_fitness.get('ctl', 0)
            atl = latest_fitness.get('atl', 0)
            claude_data += """

RECENT FITNESS METRICS:
- Current CTL (Fitness): {:.1f}
- Current ATL (Fatigue): {:.1f}
- Current TSB (Form): {:.1f}
- Ramp Rate: {:.2f} TSS/day""".format(
                ctl, atl, ctl - atl, latest_fitness.get('rampRate', 0)
            )
        
        # Add recent activities context
        if data.get('recent_activities'):
            claude_data += """

RECENT TRAINING CONTEXT (Last 7 days):"""
            for act in data['recent_activities'][:5]:
                claude_data += """
- {}: {} - {} TSS""".format(
                    act['start_date_local'][:10],
                    act['name'],
                    act.get('icu_training_load', 0)
                )
        
        # Add planned workouts
        if data.get('planned_workouts'):
            claude_data += """

UPCOMING PLANNED WORKOUTS:"""
            for workout in data['planned_workouts'][:3]:
                claude_data += """
- {}: {} - {} TSS""".format(
                    workout['start_date_local'][:10],
                    workout.get('name', 'Unnamed'),
                    workout.get('icu_training_load', 'Unknown')
                )
        
        return claude_data
    
    def get_claude_comprehensive_analysis(self, workout_data: str) -> str:
        """Get comprehensive coaching analysis from Claude."""
        
        coaching_prompt = """You are an expert cycling coach with deep knowledge of training science, exercise physiology, and performance optimization. You have extensive experience coaching cyclists at all levels.

I'm providing you with COMPREHENSIVE workout data that includes:
- Detailed power, heart rate, and physiological metrics
- Subjective feedback and comment analysis
- Rule-based coaching insights already calculated
- Workout adjustment recommendations
- Recent training context and planned workouts
- Current fitness trends (CTL/ATL/TSB)

Please provide a MASTER COACHING ANALYSIS that synthesizes ALL this information:

{}

Structure your analysis as follows:

🎯 EXECUTIVE SUMMARY
===================
[2-3 sentences summarizing the key takeaways from this workout and what it means for training]

📊 INTEGRATED PERFORMANCE ANALYSIS  
==================================
[Synthesize the power, HR, subjective data, and comment analysis into key insights]

🧠 AI + RULE-BASED COACHING SYNTHESIS
====================================
[Combine your expertise with the rule-based insights provided - agree/disagree/expand on them]

💬 COMMENT & SUBJECTIVE DATA INSIGHTS
====================================
[Deep analysis of the athlete's subjective feedback and what it reveals about their state]

🔄 WORKOUT ADJUSTMENT VALIDATION
===============================
[Review the recommended adjustments - validate, modify, or enhance them based on all data]

📈 FITNESS TRAJECTORY ASSESSMENT
===============================
[Analyze CTL/ATL/TSB trends and recent training context for medium-term insights]

🎯 COMPREHENSIVE COACHING RECOMMENDATIONS
========================================
[Provide specific, actionable recommendations covering:]
- Immediate recovery needs (next 24-48 hours)
- Next training session specifics (intensity, duration, type)
- Weekly training adjustments based on current state
- Technical or pacing insights from the data
- Medium-term training focus areas

🏁 PERFORMANCE & READINESS STATUS
================================
[Assess current form, fatigue state, and readiness for different types of training or events]

⚠️ RED FLAGS & MONITORING POINTS
===============================
[Identify any concerning patterns or metrics that need attention]

Use the latest training science including:
- Polarized training principles  
- Critical power and W' balance modeling
- Autonomic nervous system markers
- Fatigue monitoring via subjective + objective measures
- Periodization and supercompensation principles

Be direct, honest, and actionable. Synthesize ALL the provided data sources into your expert recommendations.""".format(workout_data)

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.anthropic_api_key,
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": "claude-3-7-sonnet-20250219",
            "max_tokens": 3000,
            "temperature": 0.3,
            "messages": [{
                "role": "user",
                "content": coaching_prompt
            }]
        }
        
        try:
            response = requests.post(self.claude_api_url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result["content"][0]["text"]
        except requests.RequestException as e:
            return f"❌ Error getting Claude analysis: {e}"
        except (KeyError, IndexError) as e:
            return f"❌ Error parsing Claude response: {e}"
    
    def run_comprehensive_analysis(self, activity_id: Optional[str] = None) -> None:
        """Run the complete unified analysis system."""
        
        print("🚀 MASTER CLAUDE AI INTERVALS COACH")
        print("=" * 60)
        print("Running comprehensive analysis with ALL components...")
        
        # Get all data
        comprehensive_data = self.get_comprehensive_workout_data(activity_id)
        
        if not comprehensive_data:
            print("❌ Could not fetch workout data")
            return
        
        print("🤖 Sending comprehensive data to Claude AI...")
        print("   📊 Workout metrics")
        print("   💬 Comment analysis") 
        print("   🧠 Rule-based insights")
        print("   📈 Fitness trends")
        print("   🎯 Workout adjustments")
        print("   📅 Training context")
        
        # Prepare data for Claude
        claude_data = self.prepare_comprehensive_data_for_claude(comprehensive_data)
        
        # Get Claude's comprehensive analysis
        analysis = self.get_claude_comprehensive_analysis(claude_data)
        
        # Display results
        print("\n" + "=" * 80)
        print("🧠 MASTER CLAUDE AI COMPREHENSIVE COACHING ANALYSIS")
        print("=" * 80)
        print(analysis)
        print("=" * 80)
        
        # Save comprehensive report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"master_analysis_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write("MASTER CLAUDE AI INTERVALS COACH - COMPREHENSIVE ANALYSIS\n")
            f.write("=" * 65 + "\n\n")
            f.write(f"Workout: {comprehensive_data['activity']['name']}\n")
            f.write(f"Date: {comprehensive_data['activity']['start_date_local'][:10]}\n")
            f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
            f.write("COMPREHENSIVE DATA ANALYZED:\n")
            f.write("✅ Workout power/HR metrics\n")
            f.write("✅ Subjective feedback (RPE, Feel, Comments)\n") 
            f.write("✅ Comment sentiment analysis\n")
            f.write("✅ Rule-based coaching insights\n")
            f.write("✅ Workout adjustment calculations\n")
            f.write("✅ Recent fitness trends (CTL/ATL/TSB)\n")
            f.write("✅ Training context (recent + planned workouts)\n\n")
            f.write("CLAUDE AI MASTER ANALYSIS:\n")
            f.write("-" * 40 + "\n")
            f.write(analysis)
            f.write("\n\nRAW DATA SUMMARY:\n")
            f.write("-" * 20 + "\n")
            f.write(claude_data)
        
        print(f"\n📄 Complete analysis saved to: {filename}")
        print("\n🎯 This analysis combines:")
        print("   🤖 Claude AI expert coaching")
        print("   💬 Comment-aware insights") 
        print("   🧮 Rule-based calculations")
        print("   📊 Advanced workout adjustments")
        print("   📈 Fitness trend analysis")
        print("   📅 Training context integration")

def main():
    parser = argparse.ArgumentParser(description='Master Claude AI Intervals Coach - Comprehensive unified analysis')
    parser.add_argument('--activity-id', help='Specific activity ID to analyze')
    parser.add_argument('--date', help='Date to find activity (YYYY-MM-DD) - not implemented yet')
    parser.add_argument('--intervals-key', help='Intervals.icu API key')
    parser.add_argument('--claude-key', help='Anthropic/Claude API key')
    
    args = parser.parse_args()
    
    # Get API keys
    intervals_key = args.intervals_key or os.getenv('INTERVALS_API_KEY')
    claude_key = args.claude_key or os.getenv('ANTHROPIC_API_KEY')
    
    if not intervals_key:
        print("❌ Intervals.icu API key required.")
        print("Set INTERVALS_API_KEY env var or use --intervals-key")
        print("Get your key from: https://intervals.icu/settings")
        sys.exit(1)
    
    if not claude_key:
        print("❌ Claude/Anthropic API key required.")
        print("Set ANTHROPIC_API_KEY env var or use --claude-key") 
        print("Get your key from: https://console.anthropic.com/")
        sys.exit(1)
    
    # Run comprehensive analysis
    coach = MasterClaudeCoach(intervals_key, claude_key)
    coach.run_comprehensive_analysis(args.activity_id)

if __name__ == "__main__":
    main()