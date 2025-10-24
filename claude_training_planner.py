#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude AI Training Plan Adjuster
Automatically adjusts your intervals.icu training plan based on Claude's comprehensive coaching recommendations.

Usage:
    python claude_training_planner.py [--activity-id ID] [--days-ahead 7] [--apply-changes]
"""

import requests
import json
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import argparse
import re

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

try:
    from ai_intervals_coach import IntervalsClient
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("WARNING: Some imports not available - basic functionality will still work")

from master_claude_coach import MasterClaudeCoach

class ClaudeTrainingPlanner(MasterClaudeCoach):
    """Enhanced Claude coach that can modify training plans based on recommendations."""
    
    def __init__(self, intervals_api_key: str, anthropic_api_key: str, athlete_id: str = "0"):
        super().__init__(intervals_api_key, anthropic_api_key, athlete_id)
    
    def get_planned_workouts_extended(self, days_ahead: int = 7) -> List[Dict]:
        """Get detailed planned workouts for the next N days."""
        today = datetime.now()
        future = today + timedelta(days=days_ahead)
        
        url = f"{self.base_url}/athlete/{self.athlete_id}/events"
        params = {
            "oldest": today.strftime("%Y-%m-%d"),
            "newest": future.strftime("%Y-%m-%d")
        }
        
        try:
            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()
            events = response.json()
            
            workouts = []
            for event in events:
                if event.get('category') == 'WORKOUT':
                    # Get detailed workout info
                    detailed_workout = self.get_detailed_workout(event['id'])
                    if detailed_workout:
                        workouts.append(detailed_workout)
                    else:
                        workouts.append(event)
            
            return workouts
        except requests.RequestException as e:
            print(f"Error fetching planned workouts: {e}")
            return []
    
    def get_detailed_workout(self, workout_id: str) -> Optional[Dict]:
        """Get detailed workout information including structure."""
        url = f"{self.base_url}/athlete/{self.athlete_id}/events/{workout_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching detailed workout {workout_id}: {e}")
            return None
    
    def get_claude_training_plan_analysis(self, analysis_data: str, planned_workouts: List[Dict]) -> str:
        """Get Claude's training plan adjustments based on comprehensive analysis."""
        
        # Format planned workouts for Claude
        planned_workouts_text = ""
        for i, workout in enumerate(planned_workouts, 1):
            date = workout['start_date_local'][:10]
            name = workout.get('name', 'Unnamed')
            tss = workout.get('icu_training_load', 'Unknown')
            description = workout.get('description', 'No description')[:100]
            
            planned_workouts_text += f"""
WORKOUT {i}:
- Date: {date}
- Name: {name}
- Planned TSS: {tss}
- Description: {description}"""
        
        # Extract comment analysis from the comprehensive data for emphasis
        comment_emphasis = ""
        if "COMMENT ANALYSIS:" in analysis_data:
            comment_start = analysis_data.find("COMMENT ANALYSIS:")
            comment_end = analysis_data.find("\n\nRULE-BASED COACHING INSIGHTS:", comment_start)
            if comment_end > comment_start:
                comment_section = analysis_data[comment_start:comment_end]
                comment_emphasis = f"\n\n[COMMENT] CRITICAL: PAY SPECIAL ATTENTION TO WORKOUT COMMENTS:\n{comment_section}\n"
        
        planning_prompt = f"""You are an expert cycling coach with deep training periodization knowledge. Based on your comprehensive analysis of the athlete's recent workout and current state, provide specific training plan adjustments.

[RACE] RACE PREPARATION PRIORITY: If upcoming races are mentioned in the analysis data, ALL training plan adjustments must prioritize race-specific periodization and peaking strategies. Race preparation takes precedence over general fitness development.

CRITICAL CONSTRAINT: You MUST NOT increase workout intensity or duration unless the previous workout's Feel rating = 1 (where 1=strongest/best, 5=worst). This is a hard rule - no increases without Feel=1.

IMPORTANT: Pay special attention to the athlete's subjective feedback in workout comments. These comments often reveal crucial information about fatigue, motivation, and recovery that objective metrics might miss.

CRITICAL COACHING PRINCIPLE: Balance immediate recovery needs with PROGRESSIVE OVERLOAD for continued fitness development. However, if races are present, adjust this principle for optimal race performance:
- For races <7 days: Focus on taper, race prep, maintaining sharpness (minimal progressive overload)
- For races 7-21 days: Final race-specific work, avoid overreaching (race-specific adaptations)
- For races 21-42 days: Peak race preparation, build race fitness (targeted progressive overload)
- For races >42 days: General preparation phase (normal progressive overload applies)

PROGRESSIVE OVERLOAD CONSIDERATIONS:
- How can we modify workouts to allow recovery while still providing appropriate training stimulus?
- What aspects of training can be progressed even during a recovery-focused week?
- How do we prevent fitness stagnation during necessary recovery periods?
- Consider volume progression, technique work, or aerobic capacity building during intensity reductions

PREVIOUS COMPREHENSIVE ANALYSIS:
{analysis_data}{comment_emphasis}

CURRENT PLANNED WORKOUTS (Next 7 days):
{planned_workouts_text}

Based on your comprehensive analysis above, provide SPECIFIC training plan modifications. Give EXTRA WEIGHT to any subjective feedback from workout comments when making decisions, BUT also ensure PROGRESSIVE OVERLOAD principles are maintained for continued fitness development:

[UPDATE] TRAINING PLAN ADJUSTMENTS
============================

For EACH planned workout above, provide specific modifications following this format:

**WORKOUT 1 - [Date] - [Current Name]:**
- Modification: [KEEP AS-IS / REDUCE INTENSITY / REDUCE VOLUME / REPLACE / CANCEL]
- New TSS Target: [Number] (from [original])
- Intensity Changes: [Specific power/zone adjustments]
- Volume Changes: [Duration modifications]
- Workout Type: [Recovery/Endurance/Tempo/Threshold/VO2/etc.]
- Progressive Element: [How this workout still contributes to fitness development]
- Comment Influence: [How workout comments specifically influenced this decision]
- Recovery vs. Progress Balance: [How this balances immediate recovery with continued adaptation]
- Rationale: [Why this change based on analysis, emphasizing comment insights and progressive overload]

IMPORTANT: Use exactly these modification types: KEEP AS-IS, REDUCE INTENSITY, REDUCE VOLUME, REPLACE, or CANCEL

**WORKOUT 2 - [Date] - [Current Name]:**
[Same format...]

[TARGET] WEEKLY TRAINING LOAD ADJUSTMENTS
===================================
- Target Weekly TSS: [Number] (adjusted from current plan)
- Training Stress Balance Goal: [Target TSB by week end]
- Key Priority Sessions: [Which workouts are most important]
- Recovery Requirements: [Specific recovery recommendations]

[PROGRESS] PROGRESSIVE OVERLOAD STRATEGY
===============================
- Fitness Development Focus: [What aspect of fitness will be developed this week]
- Progressive Elements Maintained: [How training stimulus is preserved during recovery]
- Volume/Intensity Balance: [How to progress without excessive fatigue]
- Technique/Skills Opportunities: [Areas for improvement during lower-intensity periods]
- Next Week Preparation: [How this week sets up future progression]

[SCHEDULE] PERIODIZATION RECOMMENDATIONS  
=================================
- Immediate Phase (Next 3-5 days): [Recovery/Build/Peak/etc.]
- Training Focus: [Aerobic/Threshold/VO2/Recovery/etc.]
- Adaptation Timeline: [When athlete should be ready for next intensity block]

[RACE] RACE PREPARATION STRATEGY (If races present)
===============================================
- Days to Key Race: [Number from analysis]
- Current Periodization Phase: [Base/Build/Peak/Taper based on timeline]
- Race-Specific Fitness Priorities: [What fitness elements need development]
- Taper Timeline: [When and how to begin taper]
- Peak Performance Window: [When athlete should be at peak fitness]
- Race Week Modifications: [Specific changes for race week]
- Post-Race Recovery Plan: [Immediate post-race training considerations]

[COMMENT] COMMENT-DRIVEN INSIGHTS
===========================
[Summarize key insights from workout comments that influenced your plan adjustments]
- Subjective Fatigue Signals: [What the athlete said about how they felt]
- Recovery Indicators: [Positive signs mentioned in comments]
- Motivation/Mental State: [Athlete's attitude reflected in comments]
- Physical Symptoms: [Any specific issues mentioned like soreness, energy levels]

[WARNING] CRITICAL MODIFICATIONS
=========================
[Any urgent changes needed based on fatigue/form analysis AND comment insights]

[MODIFY] SPECIFIC WORKOUT PRESCRIPTIONS
=================================
[For any workouts marked as REPLACE, provide detailed new workout structure]

Be specific with power targets, durations, and training zones. Reference the athlete's FTP of 275W for all recommendations.

IMPORTANT: For workout structures, use this exact format for easy copy/paste into intervals.icu:
- 25m 180-220w (25 minutes at 180-220 watts)
- 8m 275w (8 minutes at 275 watts)
- 4m 100w (4 minutes at 100 watts)

For repetitions, use:
4x
- 8m 275w
- 4m 100w

Use watts (not % FTP) and lowercase 'm' for minutes, lowercase 'w' for watts."""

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
                "content": planning_prompt
            }]
        }
        
        try:
            response = requests.post(self.claude_api_url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result["content"][0]["text"]
        except requests.RequestException as e:
            return f"[ERROR] Error getting Claude training plan analysis: {e}"
        except (KeyError, IndexError) as e:
            return f"[ERROR] Error parsing Claude response: {e}"
    
    def parse_claude_adjustments(self, claude_plan: str, planned_workouts: List[Dict] = None) -> List[Dict]:
        """Parse Claude's training plan adjustments into structured data."""
        
        adjustments = []
        
        # Look for workout modifications with more flexible pattern
        workout_pattern = r'\*\*WORKOUT (\d+) - ([\d-]+) - (.+?):\*\*\s*\n- Modification: (.+?)\n- New TSS Target: ([\d]+).*?\n- Intensity Changes: (.+?)\n- Volume Changes: (.+?)\n- Workout Type: (.+?)\n- Rationale: (.+?)(?=\n\*\*|\n\n#|$)'
        
        matches = re.finditer(workout_pattern, claude_plan, re.DOTALL | re.MULTILINE)
        
        for match in matches:
            workout_num = int(match.group(1))
            date = match.group(2).strip()
            name = match.group(3).strip()
            
            # Clean up modification type - remove any markdown formatting
            modification = match.group(4).strip()
            modification = re.sub(r'\*\*(.+?)\*\*', r'\1', modification)  # Remove **text**
            modification = modification.upper().strip()
            
            # Extract TSS number more carefully
            tss_text = match.group(5)
            new_tss = int(tss_text) if tss_text and tss_text.isdigit() else None
            
            intensity_changes = match.group(6).strip()
            volume_changes = match.group(7).strip()
            workout_type = match.group(8).strip()
            rationale = match.group(9).strip()
            
            adjustments.append({
                'workout_number': workout_num,
                'date': date,
                'name': name,
                'modification': modification,
                'new_tss': new_tss,
                'intensity_changes': intensity_changes,
                'volume_changes': volume_changes,
                'workout_type': workout_type,
                'rationale': rationale
            })
        
        # If regex parsing failed, try alternative parsing
        if not adjustments and planned_workouts:
            print("[DEBUG] Regex parsing failed, trying alternative parsing...")
            adjustments = self._parse_claude_alternative(claude_plan, planned_workouts)
        
        # Debug: print what we parsed
        print(f"\n[DEBUG] PARSED ADJUSTMENTS DEBUG:")
        for adj in adjustments:
            print(f"   - {adj['date']}: '{adj['modification']}' (TSS: {adj['new_tss']})")
        
        return adjustments
    
    def _parse_claude_alternative(self, claude_plan: str, planned_workouts: List[Dict]) -> List[Dict]:
        """Alternative parsing method for Claude responses that don't match the strict format."""
        
        adjustments = []
        
        # Look for lines that mention workout dates from our planned workouts
        for workout in planned_workouts:
            workout_date = workout['start_date_local'][:10]
            workout_name = workout.get('name', 'Unnamed')
            
            # Search for mentions of this workout in Claude's response
            lines = claude_plan.split('\n')
            
            for i, line in enumerate(lines):
                if workout_date in line and ('WORKOUT' in line.upper() or workout_name in line):
                    # Found a workout reference, try to extract modification info from nearby lines
                    modification = 'KEEP AS-IS'  # default
                    new_tss = workout.get('icu_training_load', 0)
                    rationale = "Based on Claude's general recommendations"
                    
                    # Look at the next few lines for modification details
                    for j in range(i+1, min(i+10, len(lines))):
                        next_line = lines[j].strip()
                        
                        if 'Modification:' in next_line or 'modification:' in next_line.lower():
                            mod_text = next_line.split(':', 1)[1].strip()
                            mod_text = re.sub(r'\*\*(.+?)\*\*', r'\1', mod_text)  # Remove **text**
                            modification = mod_text.upper()
                        
                        elif 'TSS Target:' in next_line or 'tss target:' in next_line.lower():
                            tss_match = re.search(r'(\d+)', next_line)
                            if tss_match:
                                new_tss = int(tss_match.group(1))
                        
                        elif 'Rationale:' in next_line or 'rationale:' in next_line.lower():
                            rationale = next_line.split(':', 1)[1].strip()[:200]  # First 200 chars
                        
                        elif next_line.startswith('**WORKOUT') or next_line.startswith('#'):
                            break  # Next section started
                    
                    adjustments.append({
                        'workout_number': len(adjustments) + 1,
                        'date': workout_date,
                        'name': workout_name,
                        'modification': modification,
                        'new_tss': new_tss,
                        'intensity_changes': 'See Claude recommendations',
                        'volume_changes': 'See Claude recommendations',
                        'workout_type': 'As recommended',
                        'rationale': rationale
                    })
                    break  # Found this workout, move to next
        
        return adjustments
    
    def apply_workout_modification(self, workout: Dict, adjustment: Dict) -> bool:
        """Apply a specific workout modification to intervals.icu."""
        
        workout_id = workout['id']
        modification_type = adjustment['modification'].upper().strip()
        
        # Clean up any remaining formatting or extra text
        if 'KEEP AS-IS' in modification_type or 'KEEP' in modification_type:
            modification_type = 'KEEP AS-IS'
        elif 'CANCEL' in modification_type:
            modification_type = 'CANCEL'
        elif 'REPLACE' in modification_type:
            modification_type = 'REPLACE'
        elif 'REDUCE INTENSITY' in modification_type and 'VOLUME' in modification_type:
            modification_type = 'REDUCE INTENSITY'
        elif 'REDUCE INTENSITY' in modification_type:
            modification_type = 'REDUCE INTENSITY'
        elif 'REDUCE VOLUME' in modification_type:
            modification_type = 'REDUCE VOLUME'
        elif 'MODIFY' in modification_type or 'ADJUST' in modification_type:
            modification_type = 'MODIFY'  # Keep as modify for better handling
        
        print(f"[MODIFY] Applying '{modification_type}' to workout: {workout['name']}")
        
        try:
            if modification_type == 'CANCEL':
                return self.cancel_workout(workout_id)
            elif modification_type in ['REDUCE INTENSITY', 'REDUCE VOLUME', 'REPLACE', 'MODIFY']:
                return self.modify_workout(workout_id, adjustment)
            elif modification_type == 'KEEP AS-IS':
                print(f"[SUCCESS] Keeping workout '{workout['name']}' unchanged")
                return True
            else:
                print(f"[WARNING]  Unknown modification type: '{modification_type}'")
                print(f"   Original text: '{adjustment['modification']}'")
                return False
                
        except Exception as e:
            print(f"[ERROR] Error applying modification to workout {workout_id}: {e}")
            return False
    
    def cancel_workout(self, workout_id: str) -> bool:
        """Cancel a planned workout."""
        url = f"{self.base_url}/athlete/{self.athlete_id}/events/{workout_id}"
        
        try:
            response = requests.delete(url, auth=self.auth)
            response.raise_for_status()
            print(f"[SUCCESS] Cancelled workout {workout_id}")
            return True
        except requests.RequestException as e:
            print(f"[ERROR] Error cancelling workout {workout_id}: {e}")
            return False
    
    def modify_workout(self, workout_id: str, adjustment: Dict) -> bool:
        """Modify a planned workout based on adjustment."""
        
        # Get current workout details
        url = f"{self.base_url}/athlete/{self.athlete_id}/events/{workout_id}"
        
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            workout = response.json()
            
            # Prepare modification data
            modification_data = {}
            
            # Update TSS if specified
            if adjustment.get('new_tss'):
                modification_data['icu_training_load'] = adjustment['new_tss']
            
            # Update name to indicate modification
            original_name = workout.get('name', 'Workout')
            modification_data['name'] = f"{original_name} [CLAUDE ADJUSTED]"
            
            # Add Claude's recommendations to description with structured workout
            current_description = workout.get('description', '')
            
            # Extract workout structure from Claude's recommendations if available
            workout_structure = self._extract_workout_structure_from_claude(adjustment)
            
            claude_note = f"\n\n[AI] CLAUDE AI ADJUSTMENT:\n{adjustment.get('rationale', 'Modified based on current form/fatigue')}\n\nRecommended Changes:\n- Intensity: {adjustment.get('intensity_changes', 'As prescribed')}\n- Volume: {adjustment.get('volume_changes', 'As prescribed')}"
            
            if workout_structure:
                claude_note += f"\n\n[STRUCTURE] CLAUDE'S RECOMMENDED WORKOUT STRUCTURE:\n{workout_structure}\n\n[WARNING] Note: Please manually update the workout structure above, or create a new workout with Claude's recommended structure."
            
            modification_data['description'] = current_description + claude_note
            
            # Apply the modification
            response = requests.put(url, auth=self.auth, json=modification_data)
            response.raise_for_status()
            
            print(f"[SUCCESS] Modified workout '{original_name}' -> '{modification_data['name']}'")
            print(f"   New TSS: {adjustment.get('new_tss', 'unchanged')}")
            print(f"   [NOTE] Added Claude's workout structure to description")
            print(f"   [WARNING]  You'll need to manually update the workout intervals in intervals.icu")
            
            return True
            
        except requests.RequestException as e:
            print(f"[ERROR] Error modifying workout {workout_id}: {e}")
            return False
    
    def _extract_workout_structure_from_claude(self, adjustment: Dict) -> str:
        """Extract workout structure recommendations from Claude's response."""
        
        # Look for structured workout recommendations in the rationale or other fields
        text_to_search = f"{adjustment.get('rationale', '')} {adjustment.get('intensity_changes', '')} {adjustment.get('volume_changes', '')}"
        
        # Look for common workout structure patterns
        structure_lines = []
        lines = text_to_search.split('\n')
        
        capturing_structure = False
        for line in lines:
            line = line.strip()
            
            # Start capturing when we see structure indicators
            if any(indicator in line.lower() for indicator in ['structure:', 'workout:', 'intervals:', 'duration:', 'warm-up:', 'main set:', 'cool-down:']):
                capturing_structure = True
            
            # Stop capturing at certain indicators
            if capturing_structure and any(stop in line.lower() for stop in ['rationale:', 'focus:', 'notes:', 'important:']):
                capturing_structure = False
                continue
            
            # Capture lines that look like workout steps
            if capturing_structure and (re.search(r'\d+\s*min', line) or re.search(r'\d+W', line) or re.search(r'\d+%', line)):
                # Convert to intervals.icu format
                formatted_line = self._format_for_intervals_icu(line)
                structure_lines.append(formatted_line)
        
        return '\n'.join(structure_lines) if structure_lines else None
    
    def _format_for_intervals_icu(self, line: str) -> str:
        """Format workout line to intervals.icu format: 25m 100-180w"""
        
        # Convert "X minutes" or "X min" to "Xm" (lowercase m)
        line = re.sub(r'(\d+)\s*minutes?', r'\1m', line)
        line = re.sub(r'(\d+)\s*mins?', r'\1m', line)
        
        # Convert "X seconds" or "X sec" to "Xs" (lowercase s)
        line = re.sub(r'(\d+)\s*seconds?', r'\1s', line)
        line = re.sub(r'(\d+)\s*secs?', r'\1s', line)
        
        # Handle repetitions: "3 x" or "3x" -> "3x"
        line = re.sub(r'(\d+)\s*[xX]\s*', r'\1x\n', line)
        
        # Convert wattages to lowercase w format
        # Convert percentage FTP back to watts (using your 275W FTP)
        def convert_ftp_to_watts(match):
            percent = int(match.group(1))
            watts = round((percent / 100) * 275)
            return f"{watts}w"
        
        def convert_ftp_range_to_watts(match):
            low_percent = int(match.group(1))
            high_percent = int(match.group(2))
            low_watts = round((low_percent / 100) * 275)
            high_watts = round((high_percent / 100) * 275)
            return f"{low_watts}-{high_watts}w"
        
        # Convert % FTP to watts
        line = re.sub(r'(\d+)%\s*FTP', convert_ftp_to_watts, line)
        line = re.sub(r'(\d+)-(\d+)%\s*FTP', convert_ftp_range_to_watts, line)
        
        # Convert uppercase W to lowercase w
        line = re.sub(r'(\d+)W', r'\1w', line)
        line = re.sub(r'(\d+)-(\d+)W', r'\1-\2w', line)
        
        # Remove parentheses and extra descriptive text
        line = re.sub(r'\([^)]*\)', '', line)  # Remove all parentheses content
        
        # Clean up common descriptive words to make it cleaner
        line = re.sub(r'\b(warm-?up|cool-?down|recovery|threshold|interval|effort)\b:?\s*', '', line, flags=re.IGNORECASE)
        
        # Format as "- Xm Yw" or "- Xm Y-Zw"
        # Look for time and power patterns
        time_power_match = re.search(r'(\d+[ms])\s+([0-9-]+w)', line)
        if time_power_match:
            time = time_power_match.group(1)
            power = time_power_match.group(2)
            return f"- {time} {power}"
        
        # If no clear time+power pattern, clean up and return
        line = re.sub(r'^-?\s*', '- ', line)  # Ensure starts with "- "
        line = re.sub(r'\s+', ' ', line)  # Multiple spaces to single space
        line = line.strip()
        
        return line
    
    def create_replacement_workout(self, date: str, adjustment: Dict) -> bool:
        """Create a new workout to replace an existing one."""
        
        # Extract workout structure from Claude's recommendations
        workout_structure = self._extract_workout_structure_from_claude(adjustment)
        
        description = f"[AI] CLAUDE AI PRESCRIBED WORKOUT\n\nReplacement for: {adjustment.get('name', 'Previous workout')}\n\nRationale: {adjustment.get('rationale', 'Based on current form analysis')}\n\nRecommended Changes:\n- Intensity: {adjustment.get('intensity_changes', 'TBD')}\n- Volume: {adjustment.get('volume_changes', 'TBD')}"
        
        if workout_structure:
            description += f"\n\n[STRUCTURE] CLAUDE'S RECOMMENDED STRUCTURE:\n{workout_structure}\n\n[NOTE] Please create the intervals above in the workout builder."
        
        workout_data = {
            'category': 'WORKOUT',
            'name': f"{adjustment.get('workout_type', 'Recovery')} - Claude Prescribed",
            'start_date_local': date,
            'description': description,
            'icu_training_load': adjustment.get('new_tss', 50)
        }
        
        url = f"{self.base_url}/athlete/{self.athlete_id}/events"
        
        try:
            response = requests.post(url, auth=self.auth, json=workout_data)
            response.raise_for_status()
            print(f"[SUCCESS] Created replacement workout: {workout_data['name']}")
            print(f"   [NOTE] Claude's recommended structure added to description")
            print(f"   [MODIFY] You'll need to build the intervals manually in intervals.icu")
            return True
        except requests.RequestException as e:
            print(f"[ERROR] Error creating replacement workout: {e}")
            return False
    
    def get_historical_training_context(self, days_back: int = 180) -> Optional[Dict]:
        """Fetch and analyze historical training data for context."""
        from datetime import datetime, timedelta
        import math
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # Format dates for API
        start_str = start_date.strftime('%Y-%m-%d')
        end_str = end_date.strftime('%Y-%m-%d')
        
        # API endpoint for activities
        url = f"{self.base_url}/athlete/{self.athlete_id}/activities"
        
        # Parameters
        params = {
            'oldest': start_str,
            'newest': end_str
        }
        
        try:
            response = requests.get(url, params=params, auth=self.auth)
            response.raise_for_status()
            activities = response.json()
            
            # Filter activities with Load and IF data
            valid_activities = []
            for activity in activities:
                if activity.get('icu_training_load') and activity.get('icu_intensity'):
                    valid_activities.append({
                        'date': activity.get('start_date_local', '').split('T')[0],
                        'name': activity.get('name', 'Untitled'),
                        'type': activity.get('type', 'Unknown'),
                        'load': float(activity['icu_training_load']),
                        'if': float(activity['icu_intensity']) / 100.0,  # Convert percentage to decimal
                        'moving_time': activity.get('moving_time', 0),
                        'distance': activity.get('distance', 0)
                    })
            
            if not valid_activities:
                return None
            
            # Sort by date (most recent first)
            valid_activities.sort(key=lambda x: x['date'], reverse=True)
            
            # Extract Load and IF values
            loads = [a['load'] for a in valid_activities]
            ifs = [a['if'] for a in valid_activities]
            
            # Calculate statistics manually (Python 3.6 compatible)
            def calc_stats(values):
                if not values:
                    return {'mean': 0, 'median': 0, 'stdev': 0, 'min': 0, 'max': 0}

                n = len(values)
                sorted_vals = sorted(values)
                mean_val = sum(values) / n
                median_val = sorted_vals[n // 2] if n % 2 == 1 else (sorted_vals[n // 2 - 1] + sorted_vals[n // 2]) / 2

                # Standard deviation
                variance = sum((x - mean_val) ** 2 for x in values) / (n - 1) if n > 1 else 0
                stdev_val = math.sqrt(variance) if variance > 0 else 0

                return {
                    'mean': mean_val,
                    'median': median_val,
                    'stdev': stdev_val,
                    'min': min(values),
                    'max': max(values),
                    'percentile_75': sorted_vals[int(n * 0.75)],
                    'percentile_90': sorted_vals[int(n * 0.90)],
                    'percentile_95': sorted_vals[int(n * 0.95)]
                }

            load_stats = calc_stats(loads)
            
            if_stats = calc_stats(ifs)
            
            # Get recent workouts (last 7 days)
            recent_activities = [a for a in valid_activities if 
                                (datetime.now() - datetime.strptime(a['date'], '%Y-%m-%d')).days <= 7]
            
            return {
                'total_activities': len(valid_activities),
                'recent_activities': recent_activities[:5],  # Last 5 activities
                'load_statistics': load_stats,
                'if_statistics': if_stats,
                'analysis_period': f"{valid_activities[-1]['date']} to {valid_activities[0]['date']}",
                'days_analyzed': days_back
            }
            
        except requests.RequestException as e:
            print(f"[WARNING] Could not fetch historical training data: {e}")
            return None
    
    def run_training_plan_adjustment(self, activity_id: Optional[str] = None, days_ahead: int = 7, apply_changes: bool = False) -> None:
        """Run complete training plan adjustment based on comprehensive analysis with historical context."""
        
        print("[TARGET] CLAUDE AI TRAINING PLAN ADJUSTER WITH HISTORICAL CONTEXT")
        print("=" * 70)
        print("Analyzing current state and adjusting training plan...")
        
        # Step 0: Get historical training context
        print("\n[PROGRESS] STEP 0: Fetching 180-day historical training context...")
        historical_context = self.get_historical_training_context(180)
        
        if historical_context:
            load_stats = historical_context['load_statistics']
            print(f"[SUCCESS] Analyzed {historical_context['total_activities']} activities ({historical_context['analysis_period']})")
            print(f"   [ANALYSIS] Load baseline: {load_stats['mean']:.1f} TSS average, {load_stats['percentile_95']:.1f} TSS 95th percentile")
            
            # Show recent high-load context
            recent = historical_context['recent_activities']
            if recent:
                print(f"   [HIGH] Recent high-load activities:")
                for activity in recent[:3]:
                    percentile = "?"
                    if activity['load'] >= load_stats['percentile_95']:
                        percentile = "95th+ (Exceptional)"
                    elif activity['load'] >= load_stats['percentile_90']:
                        percentile = "90th+ (High)"
                    elif activity['load'] >= load_stats['percentile_75']:
                        percentile = "75th+ (Above Average)"
                    print(f"      - {activity['date']}: {activity['load']:.0f} TSS ({percentile})")
        else:
            print("[WARNING] Could not fetch historical context - proceeding without baseline data")
        
        # Step 1: Get comprehensive analysis
        print("\n[ANALYSIS] STEP 1: Running comprehensive workout analysis...")
        comprehensive_data = self.get_comprehensive_workout_data(activity_id)
        
        if not comprehensive_data:
            print("[ERROR] Could not fetch workout data")
            return
        
        claude_data = self.prepare_comprehensive_data_for_claude(comprehensive_data)
        
        # Add historical context to Claude data if available
        if historical_context:
            claude_data += f"\n\nHISTORICAL TRAINING CONTEXT (180-day analysis):\n"
            claude_data += f"=" * 50 + "\n"
            claude_data += f"Total activities analyzed: {historical_context['total_activities']}\n"
            claude_data += f"Analysis period: {historical_context['analysis_period']}\n\n"
            
            load_stats = historical_context['load_statistics']
            claude_data += f"LOAD (TSS) STATISTICS:\n"
            claude_data += f"- Mean: {load_stats['mean']:.1f} TSS\n"
            claude_data += f"- Median: {load_stats['median']:.1f} TSS\n"
            claude_data += f"- 75th percentile: {load_stats['percentile_75']:.1f} TSS\n"
            claude_data += f"- 90th percentile: {load_stats['percentile_90']:.1f} TSS\n"
            claude_data += f"- 95th percentile: {load_stats['percentile_95']:.1f} TSS\n"
            claude_data += f"- Maximum: {load_stats['max']:.1f} TSS\n\n"
            
            if_stats = historical_context['if_statistics']
            claude_data += f"INTENSITY FACTOR (IF) STATISTICS:\n"
            claude_data += f"- Mean: {if_stats['mean']:.3f}\n"
            claude_data += f"- Median: {if_stats['median']:.3f}\n"
            claude_data += f"- 90th percentile: {if_stats['percentile_90']:.3f}\n"
            claude_data += f"- 95th percentile: {if_stats['percentile_95']:.3f}\n"
            claude_data += f"- Maximum: {if_stats['max']:.3f}\n\n"
            
            recent = historical_context['recent_activities']
            if recent:
                claude_data += f"RECENT ACTIVITIES CONTEXT:\n"
                for activity in recent:
                    load_percentile = "Unknown"
                    if activity['load'] >= load_stats['percentile_95']:
                        load_percentile = "95th+ (Exceptional)"
                    elif activity['load'] >= load_stats['percentile_90']:
                        load_percentile = "90-95th (High)"
                    elif activity['load'] >= load_stats['percentile_75']:
                        load_percentile = "75-90th (Above Average)"
                    elif activity['load'] >= load_stats['median']:
                        load_percentile = "50-75th (Average)"
                    else:
                        load_percentile = "Below 50th (Low)"
                        
                    if_percentile = "Unknown"
                    if activity['if'] >= if_stats['percentile_95']:
                        if_percentile = "95th+ (Exceptional)"
                    elif activity['if'] >= if_stats['percentile_90']:
                        if_percentile = "90-95th (High)"
                    elif activity['if'] >= if_stats['percentile_75']:
                        if_percentile = "75-90th (Above Average)"
                    elif activity['if'] >= if_stats['median']:
                        if_percentile = "50-75th (Average)"
                    else:
                        if_percentile = "Below 50th (Low)"
                    
                    duration_hours = activity['moving_time'] // 3600
                    duration_mins = (activity['moving_time'] % 3600) // 60
                    
                    claude_data += f"- {activity['date']} - {activity['name'][:40]}\n"
                    claude_data += f"  Load: {activity['load']:.0f} TSS ({load_percentile})\n"
                    claude_data += f"  IF: {activity['if']:.3f} ({if_percentile})\n"
                    claude_data += f"  Duration: {duration_hours}h {duration_mins}m\n\n"
            
            claude_data += f"CRITICAL CONTEXT FOR TRAINING ADJUSTMENTS:\n"
            claude_data += f"Use this historical data to contextualize recent training load and justify\n"
            claude_data += f"any proposed workout modifications. Compare recent sessions against the\n"
            claude_data += f"athlete's established patterns and percentile rankings. Modifications should\n"
            claude_data += f"be evidence-based responses to exceptional training stress, not conservative\n"
            claude_data += f"reactions. Include specific percentile comparisons in your rationale.\n\n"
        
        analysis = self.get_claude_comprehensive_analysis(claude_data)
        
        # Step 2: Get planned workouts
        print(f"\n[SCHEDULE] STEP 2: Fetching planned workouts for next {days_ahead} days...")
        planned_workouts = self.get_planned_workouts_extended(days_ahead)
        
        if not planned_workouts:
            print("[ERROR] No planned workouts found")
            return
        
        print(f"[SUCCESS] Found {len(planned_workouts)} planned workouts")
        for workout in planned_workouts:
            date = workout['start_date_local'][:10]
            name = workout.get('name', 'Unnamed')
            tss = workout.get('icu_training_load', 'Unknown')
            print(f"   - {date}: {name} ({tss} TSS)")
        
        # Step 3: Get Claude's training plan recommendations
        print(f"\n[AI] STEP 3: Getting Claude's training plan adjustments...")
        training_plan_analysis = self.get_claude_training_plan_analysis(analysis, planned_workouts)
        
        # Display the recommendations
        print("\n" + "=" * 80)
        print("[TARGET] CLAUDE AI TRAINING PLAN RECOMMENDATIONS")
        print("=" * 80)
        print(training_plan_analysis)
        print("=" * 80)
        
        # Debug: Save raw response for troubleshooting
        debug_filename = f"claude_raw_response_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(debug_filename, 'w') as f:
            f.write("RAW CLAUDE RESPONSE FOR DEBUGGING:\n")
            f.write("=" * 50 + "\n")
            f.write(training_plan_analysis)
        print(f"[DEBUG] Debug: Raw response saved to {debug_filename}")
        
        # Step 4: Parse and optionally apply changes
        adjustments = self.parse_claude_adjustments(training_plan_analysis, planned_workouts)
        
        if not adjustments:
            print("\n[WARNING]  Could not parse specific workout adjustments from Claude's response")
            print("[NOTE] Review the recommendations above for manual implementation")
        else:
            print(f"\n[MODIFY] STEP 4: Parsed {len(adjustments)} specific workout adjustments")
            
            # Show preview of changes
            print(f"\n[STRUCTURE] PROPOSED CHANGES SUMMARY:")
            print("=" * 50)
            for adjustment in adjustments:
                print(f"[SCHEDULE] {adjustment['date']} - {adjustment['name']}")
                print(f"   [UPDATE] Action: {adjustment['modification']}")
                print(f"   [ANALYSIS] New TSS: {adjustment.get('new_tss', 'unchanged')}")
                print(f"   [TIP] Rationale: {adjustment['rationale'][:80]}{'...' if len(adjustment['rationale']) > 80 else ''}")
                print()
            
            # Interactive prompt for applying changes (unless already specified)
            should_apply = apply_changes
            if not apply_changes:
                # Check if we're running in a GUI environment (no interactive terminal)
                try:
                    # Try to get terminal info - this will fail in GUI mode
                    import sys
                    if not sys.stdin.isatty():
                        # No interactive terminal - default to preview mode
                        print("\n[PREVIEW] Running in preview mode - changes will NOT be applied")
                        print("[NOTE] To apply changes automatically, use the GUI checkbox or --apply-changes flag")
                        should_apply = False
                    else:
                        # Interactive terminal available
                        print("\n" + "=" * 60)
                        print("[QUESTION] DO YOU WANT TO APPLY THESE CHANGES TO INTERVALS.ICU?")
                        print("=" * 60)
                        print("[WARNING]  This will MODIFY your actual training plan in intervals.icu")
                        print("[SUCCESS] Changes are reversible - you can manually edit workouts back if needed")
                        print("[NOTE] Claude's rationale will be added to workout descriptions")
                        print()

                        while True:
                            response = input("Apply changes to your intervals.icu training plan? (y/N): ").strip().lower()
                            if response in ['y', 'yes']:
                                should_apply = True
                                break
                            elif response in ['n', 'no', '']:
                                should_apply = False
                                break
                            else:
                                print("Please enter 'y' for yes or 'n' for no (or press Enter for no)")
                except:
                    # Any error - default to preview mode
                    print("\n[PREVIEW] Running in non-interactive mode - changes will NOT be applied")
                    should_apply = False
            
            if should_apply:
                print(f"\n[APPLY] APPLYING CHANGES TO INTERVALS.ICU...")
                print("=" * 50)
                success_count = 0
                
                for adjustment in adjustments:
                    # Find matching workout
                    matching_workout = None
                    for workout in planned_workouts:
                        if workout['start_date_local'][:10] == adjustment['date']:
                            matching_workout = workout
                            break
                    
                    if matching_workout:
                        if self.apply_workout_modification(matching_workout, adjustment):
                            success_count += 1
                    else:
                        print(f"[WARNING]  Could not find workout for {adjustment['date']}")
                
                print(f"\n[SUCCESS] Successfully applied {success_count}/{len(adjustments)} modifications")
                print(f"[LINK] Check your intervals.icu calendar to see the updated workouts")
                print(f"\n[NOTE] IMPORTANT: Claude's specific workout structures are now in your workout descriptions.")
                print(f"[MODIFY] You'll need to manually update the actual workout intervals to match Claude's recommendations.")
                print(f"[ANALYSIS] The TSS targets have been updated automatically where possible.")
                
            else:
                print(f"\n[ERROR] Changes NOT applied - your training plan remains unchanged")
                print(f"[TIP] You can run this again anytime with the same recommendations")
        
        # Save complete report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"training_plan_adjustment_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write("CLAUDE AI TRAINING PLAN ADJUSTMENT WITH HISTORICAL CONTEXT\n")
            f.write("=" * 65 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
            f.write(f"Based on workout: {comprehensive_data['activity']['name']}\n")
            f.write(f"Date: {comprehensive_data['activity']['start_date_local'][:10]}\n\n")
            
            # Add historical context summary
            if historical_context:
                f.write("HISTORICAL TRAINING CONTEXT SUMMARY:\n")
                f.write("-" * 40 + "\n")
                load_stats = historical_context['load_statistics']
                f.write(f"Analysis period: {historical_context['analysis_period']}\n")
                f.write(f"Total activities: {historical_context['total_activities']}\n")
                f.write(f"Load baseline - Mean: {load_stats['mean']:.1f} TSS, 95th percentile: {load_stats['percentile_95']:.1f} TSS\n")
                
                recent = historical_context['recent_activities']
                if recent:
                    f.write(f"\nRecent high-load context:\n")
                    for activity in recent[:3]:
                        percentile = "Unknown"
                        if activity['load'] >= load_stats['percentile_95']:
                            percentile = "95th+ (Exceptional)"
                        elif activity['load'] >= load_stats['percentile_90']:
                            percentile = "90th+ (High)"
                        elif activity['load'] >= load_stats['percentile_75']:
                            percentile = "75th+ (Above Average)"
                        f.write(f"- {activity['date']}: {activity['load']:.0f} TSS ({percentile})\n")
                f.write("\n")
            
            f.write("COMPREHENSIVE ANALYSIS:\n")
            f.write("-" * 30 + "\n")
            f.write(analysis)
            f.write("\n\nTRAINING PLAN ADJUSTMENTS:\n")
            f.write("-" * 30 + "\n")
            f.write(training_plan_analysis)
        
        print(f"\n[REPORT] Complete report saved to: {filename}")
        
        print(f"\n[TARGET] Next Steps:")
        print(f"   1. Review Claude's recommendations above")
        if not should_apply and not apply_changes:
            print(f"   2. Run this again anytime - you'll get the same recommendations")
            print(f"   3. Or use --apply-changes flag to skip the prompt next time")
        elif should_apply:
            print(f"   2. Check intervals.icu to see your updated workouts")
            print(f"   3. Monitor your response to the adjusted training load")
        print(f"   4. Remember: changes are reversible if you need to adjust manually")

def main():
    parser = argparse.ArgumentParser(description='Claude AI Training Plan Adjuster - Modify planned workouts based on comprehensive analysis')
    parser.add_argument('--activity-id', help='Specific activity ID to base analysis on')
    parser.add_argument('--days-ahead', type=int, default=7, help='Number of days ahead to adjust (default: 7)')
    parser.add_argument('--apply-changes', action='store_true', help='Actually apply changes to intervals.icu (default: preview only)')
    parser.add_argument('--intervals-key', help='Intervals.icu API key')
    parser.add_argument('--claude-key', help='Anthropic/Claude API key')
    
    args = parser.parse_args()
    
    # Get API keys
    intervals_key = args.intervals_key or os.getenv('INTERVALS_API_KEY')
    claude_key = args.claude_key or os.getenv('ANTHROPIC_API_KEY')
    
    if not intervals_key:
        print("[ERROR] Intervals.icu API key required.")
        print("Set INTERVALS_API_KEY env var or use --intervals-key")
        print("Get your key from: https://intervals.icu/settings")
        sys.exit(1)
    
    if not claude_key:
        print("[ERROR] Claude/Anthropic API key required.")
        print("Set ANTHROPIC_API_KEY env var or use --claude-key") 
        print("Get your key from: https://console.anthropic.com/")
        sys.exit(1)
    
    # Run training plan adjustment
    planner = ClaudeTrainingPlanner(intervals_key, claude_key)
    planner.run_training_plan_adjustment(args.activity_id, args.days_ahead, args.apply_changes)

if __name__ == "__main__":
    main()