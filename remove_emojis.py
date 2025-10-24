#!/usr/bin/env python3
"""
Script to remove emojis from coaching modules for compatibility with older Tcl
"""
import re
import os

# Files to process
coaching_modules = [
    'claude_training_planner.py',
    'claude_coach_py36.py',
    'master_claude_coach.py',
    'comment_aware_coach.py',
    'advanced_workout_adjuster.py'
]

# Emoji replacement mapping
emoji_replacements = {
    '🗣️': '[COMMENT]',
    '🏁': '[RACE]',
    '🔄': '[UPDATE]',
    '🎯': '[TARGET]',
    '📈': '[PROGRESS]',
    '📅': '[SCHEDULE]',
    '💬': '[COMMENT]',
    '⚠️': '[WARNING]',
    '🔧': '[MODIFY]',
    '❌': '[ERROR]',
    '🔍': '[DEBUG]',
    '✅': '[SUCCESS]',
    '🤖': '[AI]',
    '📝': '[NOTE]',
    '📋': '[STRUCTURE]',
    '📊': '[ANALYSIS]',
    '🔥': '[HIGH]',
    '🤔': '[QUESTION]',
    '⚡': '[APPLY]',
    '🔗': '[LINK]',
    '💡': '[TIP]',
    '📄': '[REPORT]',
    '🏃': '[TRAINING]',
    '📱': '[APP]',
    '⏰': '[TIME]',
    '🚴': '[CYCLING]',
    '💪': '[POWER]',
    '🎨': '[CUSTOM]',
    '📐': '[MEASURE]',
    '🧠': '[SMART]',
    '⭐': '[STAR]',
    '🔑': '[KEY]',
    '📌': '[PIN]',
    '🌟': '[FEATURED]',
    '🏆': '[TROPHY]',
    '📉': '[DOWN]',
    '🎪': '[EVENT]',
    '🎵': '[RHYTHM]',
    '🎲': '[RANDOM]',
    '🎰': '[SLOT]'
}

def remove_emojis_from_file(filepath):
    """Remove emojis from a single file"""
    print(f"Processing {filepath}...")

    # Read the file
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    # Replace specific emojis first
    for emoji, replacement in emoji_replacements.items():
        if emoji in content:
            content = content.replace(emoji, replacement)
            print(f"  Replaced {emoji} with {replacement}")

    # Remove any remaining emojis (Unicode characters outside ASCII range)
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags (iOS)
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "]+",
        flags=re.UNICODE
    )

    content_after_pattern = emoji_pattern.sub(r'', content)

    if original_content != content_after_pattern:
        # Write back the modified content
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content_after_pattern)
        print(f"  ✓ Updated {filepath}")
        return True
    else:
        print(f"  - No changes needed for {filepath}")
        return False

def main():
    """Process all coaching modules"""
    print("Removing emojis from coaching modules for Tcl compatibility...")

    modified_count = 0

    for module in coaching_modules:
        if os.path.exists(module):
            if remove_emojis_from_file(module):
                modified_count += 1
        else:
            print(f"  ! {module} not found, skipping")

    print(f"\nComplete! Modified {modified_count} files.")
    print("All coaching modules should now be compatible with older Tcl versions.")

if __name__ == "__main__":
    main()