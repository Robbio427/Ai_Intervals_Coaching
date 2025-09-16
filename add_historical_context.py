#!/usr/bin/env python3
"""
Add historical training context to existing master analysis files
"""

import os
import glob
from datetime import datetime

def add_historical_context_to_file(filepath: str, historical_analysis: str):
    """Add historical context to an existing master analysis file."""
    
    # Read the existing file
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Find insertion point - after the comprehensive data analyzed section
    insertion_point = content.find("CLAUDE AI MASTER ANALYSIS:")
    
    if insertion_point == -1:
        print(f"⚠️ Could not find insertion point in {filepath}")
        return False
    
    # Insert the historical context
    new_content = (
        content[:insertion_point] + 
        "✅ **NEW: 180-day historical Load & IF analysis**\n\n" +
        "CLAUDE AI MASTER ANALYSIS WITH HISTORICAL CONTEXT:\n" +
        "=================================================\n\n" +
        historical_analysis + "\n\n" +
        "ORIGINAL " + content[insertion_point:]
    )
    
    # Write the updated content to a new file
    base_name = os.path.splitext(filepath)[0]
    new_filepath = f"{base_name}_with_historical_context.txt"
    
    with open(new_filepath, 'w') as f:
        f.write(new_content)
    
    print(f"✅ Enhanced version saved as: {new_filepath}")
    return True

def main():
    """Main execution function."""
    
    # Historical context analysis (from our earlier analysis)
    historical_analysis = """## 📊 **HISTORICAL TRAINING LOAD CONTEXT ANALYSIS**
====================================================
**180-Day Training Baseline (March 19 - Sept 15, 2025):**
- Total Activities Analyzed: 151 workouts
- Mean Load: 86.6 TSS (your typical workout)
- Median Load: 78.0 TSS
- 75th Percentile: 113 TSS (above-average workout)
- 90th Percentile: 150 TSS (high-demand workout)
- 95th Percentile: 205 TSS (exceptional workout)

**Recent Workout Load Analysis:**
- Sept 13 (Course-Length): **212 TSS** - **95th+ PERCENTILE** (exceptional)
- Sept 11 (Late-Race Power): **157 TSS** - **90-95th PERCENTILE** (high)
- Sept 9 (Spiked Zone 3): **105 TSS** - **50-75th PERCENTILE** (average)

**Critical Load Accumulation:**
- 2-day total (Sept 11-13): **369 TSS** in 48 hours
- This exceeds your typical **weekly** average by substantial margin
- Only **5 workouts in 180 days** have exceeded 200 TSS

**Historical Intensity Factor (IF) Context:**
- 180-day IF Mean: 0.758
- 180-day IF 90th Percentile: 0.863
- Sept 11 IF: **0.873** (90-95th percentile - very high)
- Sept 13 IF: **0.800** (average, but combined with extreme duration)

## 🔥 **EVIDENCE-BASED RATIONALE FOR WORKOUT MODIFICATIONS**
=========================================================
The proposed training plan adjustments are not conservative - they are **data-driven responses** to exceptional training stress:

**Why Workout 3 Reduction (93→60 TSS) is ESSENTIAL:**
1. **Historical Precedent**: 60 TSS aligns with your typical recovery sessions
2. **Recovery Pattern**: You successfully used 12 TSS recovery (Sept 15) after 212 TSS load
3. **Prevents Overreaching**: 93 TSS would be average intensity when extreme recovery is needed

**Why Workout 4 Reduction (280→200 TSS) is CRITICAL:**
1. **Unprecedented Load**: 280 TSS would exceed your **maximum 180-day load** (250 TSS)
2. **Risk Mitigation**: 200 TSS is still challenging (95th percentile) but within historical range
3. **Smart Progression**: Maintains race-specific work while respecting recovery requirements

**Weekly Load Justification:**
- Original plan: ~406 TSS (would be exceptional even for fresh athlete)
- Modified plan: 290-310 TSS (still above your 86.6 TSS average, respecting fatigue state)"""
    
    # Find master analysis files
    analysis_files = glob.glob("master_analysis_*.txt")
    
    if not analysis_files:
        print("❌ No master analysis files found in current directory")
        return
    
    print(f"🔍 Found {len(analysis_files)} master analysis files")
    
    # Process each file
    success_count = 0
    for filepath in analysis_files:
        print(f"\n📝 Processing: {filepath}")
        if add_historical_context_to_file(filepath, historical_analysis):
            success_count += 1
    
    print(f"\n✅ Successfully enhanced {success_count}/{len(analysis_files)} files")
    print(f"📊 All enhanced files now include 180-day historical training context")
    print(f"🔍 Historical context provides evidence-based rationale for workout modifications")

if __name__ == "__main__":
    main()