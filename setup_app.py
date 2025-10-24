"""
Setup script for creating macOS app using py2app
"""
from setuptools import setup

APP = ['gui_wrapper.py']
DATA_FILES = [
    ('', [
        'claude_coach_py36.py',
        'master_claude_coach.py',
        'claude_training_planner.py',
        'comment_aware_coach.py',
        'advanced_workout_adjuster.py',
        '.env'
    ])
]
OPTIONS = {
    'argv_emulation': True,
    'semi_standalone': False,
    'excludes': ['matplotlib', 'numpy', 'pandas', 'scipy', 'sklearn', 'seaborn',
                 'claude_coach_py36', 'master_claude_coach', 'claude_training_planner',
                 'comment_aware_coach', 'advanced_workout_adjuster'],
    'includes': ['requests', 'json', 'sys', 'os', 'datetime', 'argparse', 'tkinter', 'threading'],
    'packages': [],
    'site_packages': False,
    'plist': {
        'CFBundleName': 'AI Intervals Coach',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleVersion': '1.0.0',
        'CFBundleIdentifier': 'com.intervals.ai-coach',
        'NSHighResolutionCapable': True,
        'NSAppleScriptEnabled': False,
    }
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)