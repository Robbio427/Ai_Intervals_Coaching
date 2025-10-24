#!/usr/bin/env python3
"""
Simple macOS app creator that wraps the GUI in a way that works with system Python 3.6
"""
import os
import shutil
import stat

# Create the app bundle structure
app_name = "AI Intervals Coach"
app_path = f"dist/{app_name}.app"

# Remove existing app if it exists
if os.path.exists(app_path):
    shutil.rmtree(app_path)

# Create app bundle directories
os.makedirs(f"{app_path}/Contents/MacOS")
os.makedirs(f"{app_path}/Contents/Resources")

# Copy all the Python files to Resources
files_to_copy = [
    "gui_wrapper.py",
    "claude_coach_py36.py",
    "master_claude_coach.py",
    "claude_training_planner.py",
    "comment_aware_coach.py",
    "advanced_workout_adjuster.py",
    ".env"
]

for file in files_to_copy:
    if os.path.exists(file):
        shutil.copy2(file, f"{app_path}/Contents/Resources/")
        print(f"Copied {file}")

# Create the executable shell script
launcher_script = f"""#!/bin/bash
# AI Intervals Coach Launcher
cd "$(dirname "$0")/../Resources"
export PYTHONPATH="$(dirname "$0")/../Resources:$PYTHONPATH"
/Library/Frameworks/Python.framework/Versions/3.6/bin/python3 gui_wrapper.py
"""

launcher_path = f"{app_path}/Contents/MacOS/{app_name}"
with open(launcher_path, 'w') as f:
    f.write(launcher_script)

# Make the launcher executable
os.chmod(launcher_path, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)

# Create Info.plist
info_plist = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>AI Intervals Coach</string>
    <key>CFBundleIdentifier</key>
    <string>com.intervals.ai-coach</string>
    <key>CFBundleName</key>
    <string>AI Intervals Coach</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
    <key>CFBundleVersion</key>
    <string>1.0.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>LSMinimumSystemVersion</key>
    <string>10.9</string>
</dict>
</plist>
"""

with open(f"{app_path}/Contents/Info.plist", 'w') as f:
    f.write(info_plist)

print(f"\n✅ Successfully created {app_path}")
print(f"📁 App bundle created with native Python 3.6 support")
print(f"🚀 You can now double-click the app to launch it")