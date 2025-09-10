#!/usr/bin/env python3
"""
Enhanced AI Workout Coach
Uses comprehensive Intervals.icu API integration for intelligent training guidance.
"""

import sys
import os
from datetime import datetime, timedelta
import json
from typing import Dict, List, Optional

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from ai_intervals_coach import IntervalsClient
from dotenv import load_dotenv

# Load environment
load_dotenv()

class EnhancedWorkoutCoach:
    """Advanced AI coaching system with comprehensive data analysis."""
    
    def __init__(self):
        self.client = IntervalsClient()
        self.ftp = 275  # Your FTP - could be auto-detected from API

    def analyze_comprehensive_fitness(self, days_back: int = 30) -> Dict:
        """Comprehensive fitness analysis using multiple data sources."""
        
        print("🔍 COMPREHENSIVE FITNESS ANALYSIS")
        print("=" * 70)
        
        analysis = {
            "wellness_trend": None,
            "power_curve_analysis": None,
            "training_load_trend": None,
            "gear_status": None,
            "training_plan_adherence": None,
            "readiness_score": 0,
            "recommendations": []
        }
        
        try:
            # 1. Wellness Data Analysis
            print("\n📊 Analyzing wellness trends...")
            try:
                wellness_data = self.client.get_wellness_records(days_back)
                analysis["wellness_trend"] = self._analyze_wellness_trend(wellness_data)
            except Exception as e:
                print(f"⚠️  Wellness data unavailable: {e}")
                analysis["wellness_trend"] = {"status": "Wellness data unavailable"}
            
            # 2. Power Curve Analysis
            print("⚡ Analyzing power curve progression...")
            try:
                power_curves = self.client.get_power_curves(days_back=days_back)
                analysis["power_curve_analysis"] = self._analyze_power_progression(power_curves)
            except Exception as e:
                print(f"⚠️  Power curve data unavailable: {e}")
                analysis["power_curve_analysis"] = {"status": "Power curve data unavailable"}
            
            # 3. Training Load Trend
            print("📈 Analyzing training load trends...")
            try:
                activities = self.client.get_activities(days_back)
                analysis["training_load_trend"] = self._analyze_training_load(activities)
            except Exception as e:
                print(f"⚠️  Training load data unavailable: {e}")
                analysis["training_load_trend"] = {"status": "Training load data unavailable"}
            
            # 4. Gear Status
            print("🔧 Checking gear status...")
            try:
                gear_data = self.client.get_gear()
                analysis["gear_status"] = self._analyze_gear_status(gear_data)
            except Exception as e:
                print(f"⚠️  Gear data unavailable: {e}")
                analysis["gear_status"] = {"status": "Gear data unavailable"}
            
            # 5. Training Plan Adherence
            print("📅 Checking training plan adherence...")
            try:
                training_plan = self.client.get_training_plan()
                analysis["training_plan_adherence"] = self._analyze_plan_adherence(training_plan)
            except:
                analysis["training_plan_adherence"] = {"status": "No active training plan"}
            
            # 6. Calculate overall readiness score
            analysis["readiness_score"] = self._calculate_readiness_score(analysis)
            
            # 7. Generate AI recommendations
            analysis["recommendations"] = self._generate_ai_recommendations(analysis)
            
            return analysis
            
        except Exception as e:
            print(f"❌ Error in comprehensive analysis: {e}")
            return analysis

    def _analyze_wellness_trend(self, wellness_data: List[Dict]) -> Dict:
        """Analyze wellness data trends."""
        if not wellness_data:
            return {"status": "No wellness data available"}
        
        recent_records = wellness_data[-7:]  # Last 7 days
        
        # Calculate averages with safe division
        sleep_values = [r.get('sleep_time', 0) for r in recent_records if r.get('sleep_time')]
        avg_sleep = sum(sleep_values) / len(sleep_values) if sleep_values else 0
        
        rhr_values = [r.get('resting_hr', 0) for r in recent_records if r.get('resting_hr')]
        avg_rhr = sum(rhr_values) / len(rhr_values) if rhr_values else 0
        
        hrv_values = [r.get('hrv', 0) for r in recent_records if r.get('hrv')]
        avg_hrv = sum(hrv_values) / len(hrv_values) if hrv_values else 0
        
        return {
            "avg_sleep_hours": round(avg_sleep / 3600, 1) if avg_sleep > 0 else None,
            "avg_resting_hr": round(avg_rhr) if avg_rhr > 0 else None,
            "avg_hrv": round(avg_hrv) if avg_hrv > 0 else None,
            "data_points": len(recent_records),
            "wellness_score": self._calculate_wellness_score(recent_records)
        }

    def _analyze_power_progression(self, power_curves: Dict) -> Dict:
        """Analyze power curve progression and fitness trends."""
        if not power_curves or 'curves' not in power_curves:
            return {"status": "No power curve data available"}
        
        curves = power_curves.get('curves', [])
        if not curves:
            return {"status": "No power curves found"}
        
        # Get recent power curve
        latest_curve = curves[0] if curves else {}
        
        # Key power durations to analyze
        key_durations = [60, 300, 1200, 3600]  # 1min, 5min, 20min, 1hr
        power_analysis = {}
        
        for duration in key_durations:
            if str(duration) in latest_curve.get('data', {}):
                power_val = latest_curve['data'][str(duration)]
                power_analysis[f"power_{duration}s"] = {
                    "watts": power_val,
                    "watts_per_kg": round(power_val / 75, 1) if power_val else None  # Assume 75kg
                }
        
        return {
            "curve_date": latest_curve.get('date'),
            "key_powers": power_analysis,
            "estimated_ftp": latest_curve.get('data', {}).get('1200', 0) * 0.95 if latest_curve.get('data', {}).get('1200') else None
        }

    def _analyze_training_load(self, activities: List) -> Dict:
        """Analyze training load trends."""
        if not activities:
            return {"status": "No activity data available"}
        
        recent_activities = activities[:14]  # Last 14 days
        
        total_tss = sum(a.training_stress_score or 0 for a in recent_activities)
        avg_daily_tss = total_tss / 14
        
        # Calculate weekly TSS
        week1_tss = sum(a.training_stress_score or 0 for a in activities[:7])
        week2_tss = sum(a.training_stress_score or 0 for a in activities[7:14])
        
        trend = "stable"
        if week1_tss > week2_tss * 1.1:
            trend = "increasing"
        elif week1_tss < week2_tss * 0.9:
            trend = "decreasing"
        
        return {
            "avg_daily_tss": round(avg_daily_tss, 1),
            "week1_tss": week1_tss,
            "week2_tss": week2_tss,
            "trend": trend,
            "total_activities": len(recent_activities)
        }

    def _analyze_gear_status(self, gear_data: List[Dict]) -> Dict:
        """Analyze gear status and maintenance needs."""
        if not gear_data:
            return {"status": "No gear data available"}
        
        gear_alerts = []
        total_distance = 0
        
        for gear in gear_data:
            name = gear.get('name', 'Unknown')
            distance = gear.get('distance', 0) / 1000  # Convert to km
            total_distance += distance
            
            # Check for maintenance reminders
            if 'reminders' in gear:
                for reminder in gear['reminders']:
                    if reminder.get('due_soon'):
                        gear_alerts.append({
                            "gear": name,
                            "reminder": reminder.get('name'),
                            "distance": round(distance)
                        })
        
        return {
            "total_gear_items": len(gear_data),
            "total_distance_km": round(total_distance),
            "maintenance_alerts": gear_alerts,
            "needs_attention": len(gear_alerts) > 0
        }

    def _analyze_plan_adherence(self, training_plan: Dict) -> Dict:
        """Analyze training plan adherence."""
        if not training_plan:
            return {"status": "No training plan data"}
        
        plan_name = training_plan.get('name', 'Unknown Plan')
        start_date = training_plan.get('start_date')
        
        return {
            "plan_name": plan_name,
            "start_date": start_date,
            "status": "Active training plan found"
        }

    def _calculate_wellness_score(self, records: List[Dict]) -> int:
        """Calculate wellness score from 1-10."""
        if not records:
            return 5
        
        score = 5  # Base score
        
        # Sleep quality impact
        avg_sleep_quality = sum(r.get('sleep_quality', 3) for r in records) / len(records)
        if avg_sleep_quality >= 4:
            score += 1
        elif avg_sleep_quality <= 2:
            score -= 1
        
        # Motivation impact
        avg_motivation = sum(r.get('motivation', 3) for r in records) / len(records)
        if avg_motivation >= 4:
            score += 1
        elif avg_motivation <= 2:
            score -= 1
        
        return max(1, min(10, int(score)))

    def _calculate_readiness_score(self, analysis: Dict) -> int:
        """Calculate overall readiness score from 1-10."""
        base_score = 5
        
        # Wellness contribution (±2 points)
        wellness_trend = analysis.get("wellness_trend", {})
        wellness_score = wellness_trend.get("wellness_score", 5)
        base_score += (wellness_score - 5) * 0.4
        
        # Training load contribution (±2 points)
        load_trend = analysis.get("training_load_trend", {})
        if load_trend.get("trend") == "increasing":
            base_score -= 1  # Higher load = lower readiness
        elif load_trend.get("trend") == "decreasing":
            base_score += 1  # Lower load = higher readiness
        
        # Gear status contribution (±1 point)
        gear_status = analysis.get("gear_status", {})
        if gear_status.get("needs_attention"):
            base_score -= 0.5
        
        return max(1, min(10, int(round(base_score))))

    def _generate_ai_recommendations(self, analysis: Dict) -> List[str]:
        """Generate AI-powered training recommendations."""
        recommendations = []
        
        readiness = analysis["readiness_score"]
        
        # Readiness-based recommendations
        if readiness >= 8:
            recommendations.append("🚀 High readiness - good time for intense training or testing FTP")
        elif readiness >= 6:
            recommendations.append("✅ Good readiness - proceed with planned training")
        elif readiness >= 4:
            recommendations.append("⚠️ Moderate readiness - consider easier intensity today")
        else:
            recommendations.append("🛑 Low readiness - prioritize recovery and easy training")
        
        # Wellness-based recommendations
        wellness_trend = analysis.get("wellness_trend", {})
        if wellness_trend.get("avg_sleep_hours") and wellness_trend["avg_sleep_hours"] < 7:
            recommendations.append("😴 Sleep is low - prioritize sleep quality and duration")
        
        # Training load recommendations
        load_trend = analysis.get("training_load_trend", {})
        if load_trend.get("trend") == "increasing" and load_trend.get("avg_daily_tss", 0) > 80:
            recommendations.append("📉 High training load - consider a recovery week")
        
        # Gear maintenance
        gear_status = analysis.get("gear_status", {})
        if gear_status.get("maintenance_alerts"):
            for alert in gear_status["maintenance_alerts"]:
                recommendations.append(f"🔧 {alert['gear']}: {alert['reminder']} due")
        
        return recommendations

    def generate_detailed_report(self, days_back: int = 30) -> str:
        """Generate comprehensive coaching report."""
        
        analysis = self.analyze_comprehensive_fitness(days_back)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        report = f"""# 🏆 AI INTERVALS COACH - COMPREHENSIVE ANALYSIS
Generated: {timestamp}

## 📊 READINESS SCORE: {analysis['readiness_score']}/10

## 💪 WELLNESS ANALYSIS
"""
        
        wellness = analysis.get("wellness_trend", {})
        if wellness.get("avg_sleep_hours"):
            report += f"- **Average Sleep**: {wellness['avg_sleep_hours']} hours/night\n"
        if wellness.get("avg_resting_hr"):
            report += f"- **Resting HR**: {wellness['avg_resting_hr']} bpm\n"
        if wellness.get("avg_hrv"):
            report += f"- **HRV**: {wellness['avg_hrv']} ms\n"
        report += f"- **Wellness Score**: {wellness.get('wellness_score', 'N/A')}/10\n"
        
        report += "\n## ⚡ POWER ANALYSIS\n"
        power_analysis = analysis.get("power_curve_analysis", {})
        if power_analysis.get("key_powers"):
            for duration, data in power_analysis["key_powers"].items():
                duration_name = {
                    "power_60s": "1min",
                    "power_300s": "5min", 
                    "power_1200s": "20min",
                    "power_3600s": "1hr"
                }.get(duration, duration)
                report += f"- **{duration_name} Power**: {data['watts']}W ({data['watts_per_kg']}W/kg)\n"
        
        if power_analysis.get("estimated_ftp"):
            report += f"- **Estimated FTP**: {int(power_analysis['estimated_ftp'])}W\n"
        
        report += "\n## 📈 TRAINING LOAD\n"
        load_trend = analysis.get("training_load_trend", {})
        report += f"- **Daily Average TSS**: {load_trend.get('avg_daily_tss', 'N/A')}\n"
        report += f"- **This Week**: {load_trend.get('week1_tss', 0)} TSS\n"
        report += f"- **Last Week**: {load_trend.get('week2_tss', 0)} TSS\n"
        report += f"- **Trend**: {load_trend.get('trend', 'unknown').title()}\n"
        
        gear_status = analysis.get("gear_status", {})
        if gear_status.get("maintenance_alerts"):
            report += "\n## 🔧 GEAR MAINTENANCE\n"
            for alert in gear_status["maintenance_alerts"]:
                report += f"- **{alert['gear']}**: {alert['reminder']} ({alert['distance']}km)\n"
        
        report += "\n## 🎯 AI RECOMMENDATIONS\n"
        for rec in analysis.get("recommendations", []):
            report += f"- {rec}\n"
        
        return report

    def save_comprehensive_report(self, days_back: int = 30) -> str:
        """Save comprehensive analysis report."""
        
        report = self.generate_detailed_report(days_back)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/comprehensive_coaching_report_{timestamp}.md"
        
        with open(filename, "w") as f:
            f.write(report)
        
        print(f"💾 Comprehensive report saved: {filename}")
        return filename

def main():
    """Main function for enhanced coaching analysis."""
    
    print("🧠 ENHANCED AI INTERVALS COACH")
    print("=" * 70)
    print("Comprehensive fitness analysis with advanced API integration...")
    
    coach = EnhancedWorkoutCoach()
    
    try:
        # Generate and save comprehensive report
        filename = coach.save_comprehensive_report(days_back=30)
        
        # Also display key metrics
        analysis = coach.analyze_comprehensive_fitness(days_back=30)
        
        print(f"\n🎯 QUICK SUMMARY:")
        print(f"📊 Readiness Score: {analysis['readiness_score']}/10")
        print(f"💪 Recommendations: {len(analysis.get('recommendations', []))} items")
        
        wellness = analysis.get('wellness_trend', {})
        if wellness.get('wellness_score'):
            print(f"😌 Wellness Score: {wellness['wellness_score']}/10")
        
        load_trend = analysis.get('training_load_trend', {})
        if load_trend.get('avg_daily_tss'):
            print(f"📈 Daily TSS: {load_trend['avg_daily_tss']}")
        
        print(f"\n📄 Full report: {filename}")
        
    except Exception as e:
        print(f"❌ Error in enhanced coaching analysis: {e}")
        print("💡 Check your API configuration and internet connection")

if __name__ == "__main__":
    main()
