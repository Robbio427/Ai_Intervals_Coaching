#!/usr/bin/env python3
"""
GUI wrapper for the AI Intervals Coach command-line tool
Runs analysis directly in the GUI without opening Terminal
"""
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import threading
import sys
import os
import subprocess
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the current directory to sys.path for imports
sys.path.insert(0, os.path.dirname(__file__))

# Pre-filled API keys from environment
DEFAULT_INTERVALS_KEY = os.getenv('INTERVALS_API_KEY', 'fedzxtxm5pa4fnp07buu52t4')
DEFAULT_CLAUDE_KEY = os.getenv('ANTHROPIC_API_KEY', '')  # Add your Claude key to .env file

# Coaching modules configuration
COACHING_MODULES = {
    "CLAUDE COACH PY36": {
        "file": "claude_coach_py36.py",
        "description": "Basic race-aware Claude AI coach with fundamental insights"
    },
    "MASTER CLAUDE COACH": {
        "file": "master_claude_coach.py",
        "description": "Comprehensive analysis with full race context and detailed insights"
    },
    "CLAUDE TRAINING PLANNER": {
        "file": "claude_training_planner.py",
        "description": "Training plan adjustments and periodization recommendations"
    },
    "COMMENT AWARE COACH": {
        "file": "comment_aware_coach.py",
        "description": "Next-day workout adjustments based on previous workout comments"
    },
    "ADVANCED WORKOUT ADJUSTER": {
        "file": "advanced_workout_adjuster.py",
        "description": "Advanced workout modifications and power-based adjustments"
    },
    "TRAINING PLAN ADJUSTER": {
        "file": "claude_training_planner.py",
        "description": "Claude modifies your 7-day intervals.icu plan"
    }
}

# Don't import coaching modules to avoid py2app compatibility issues
# The modules will be executed as separate Python scripts

class AICoachGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Intervals Coach")
        self.root.geometry("700x798")
        self.is_running = False  # Prevent multiple simultaneous runs

        # Initialize log file
        self.log_file = None

        # Main frame
        main_frame = tk.Frame(root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title = tk.Label(main_frame, text="AI Intervals Coach", font=("Arial", 18, "bold"))
        title.pack(pady=(0, 20))

        # API Keys section (hidden - using environment defaults)
        # Create hidden entry widgets to maintain functionality
        self.intervals_key = tk.Entry(main_frame, width=50)
        self.intervals_key.insert(0, DEFAULT_INTERVALS_KEY)
        # Don't pack - keeps it hidden

        self.claude_key = tk.Entry(main_frame, width=50, show="*")
        self.claude_key.insert(0, DEFAULT_CLAUDE_KEY)
        # Don't pack - keeps it hidden

        # Coaching Module Selection
        module_frame = tk.LabelFrame(main_frame, text="Select Coaching Module", font=("Arial", 12, "bold"))
        module_frame.pack(fill=tk.X, pady=(0, 15))

        self.selected_module = tk.StringVar(value="TRAINING PLAN ADJUSTER")

        for i, (module_name, module_info) in enumerate(COACHING_MODULES.items()):
            rb = tk.Radiobutton(module_frame, text=module_name, variable=self.selected_module,
                               value=module_name, font=("Arial", 11))
            rb.pack(anchor=tk.W, padx=15, pady=2)

            # Description label
            desc_label = tk.Label(module_frame, text="   → {}".format(module_info['description']),
                                 font=("Arial", 9), fg="gray60")
            desc_label.pack(anchor=tk.W, padx=25, pady=(0, 5))

        # Options section
        options_frame = tk.LabelFrame(main_frame, text="Options", font=("Arial", 12, "bold"))
        options_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(options_frame, text="Activity ID (optional):").pack(anchor=tk.W, padx=10, pady=(10, 2))
        self.activity_id = tk.Entry(options_frame, width=50)
        self.activity_id.pack(fill=tk.X, padx=10, pady=(0, 8))

        # Training Plan Auto-Apply Option
        self.auto_apply_changes = tk.BooleanVar(value=False)  # Default to False (unchecked)
        auto_apply_checkbox = tk.Checkbutton(options_frame,
                                           text="Automatically apply training plan changes to intervals.icu",
                                           variable=self.auto_apply_changes,
                                           font=("Arial", 10))
        auto_apply_checkbox.pack(anchor=tk.W, padx=10, pady=(5, 10))

        # Buttons
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 15))

        self.run_btn = tk.Button(button_frame, text=">> RUN ANALYSIS <<", command=self.run_analysis,
                                bg="#28a745", fg="white", font=("Arial", 14, "bold"),
                                relief=tk.RAISED, bd=3, padx=20, pady=8)
        self.run_btn.pack(side=tk.LEFT, padx=(0, 15))

        help_btn = tk.Button(button_frame, text="Help", command=self.show_help,
                            font=("Arial", 11), relief=tk.RAISED, bd=2, padx=10, pady=5)
        help_btn.pack(side=tk.LEFT, padx=(0, 10))

        clear_btn = tk.Button(button_frame, text="Clear", command=self.clear_output,
                             font=("Arial", 11), relief=tk.RAISED, bd=2, padx=10, pady=5)
        clear_btn.pack(side=tk.LEFT)

        # Output area
        output_label = tk.Label(main_frame, text="Analysis Output:", font=("Arial", 12, "bold"))
        output_label.pack(anchor=tk.W, pady=(10, 5))

        self.output_text = scrolledtext.ScrolledText(main_frame, height=12, wrap=tk.WORD,
                                                    font=("Monaco", 10))
        self.output_text.pack(fill=tk.BOTH, expand=True)

        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Select a coaching module and click Run Analysis")
        status_bar = tk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W,
                             font=("Arial", 10))
        status_bar.pack(fill=tk.X, pady=(5, 0))

    def log_output(self, message):
        """Add message to output text area and write to log file"""
        # Display in GUI
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.root.update_idletasks()

        # Write to log file
        if self.log_file:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(message + "\n")
                    f.flush()  # Ensure immediate write
            except Exception as e:
                print("Error writing to log file: {}".format(e))

    def clear_output(self):
        """Clear the output text area"""
        self.output_text.delete(1.0, tk.END)
        self.status_var.set("Ready - Select a coaching module and click Run Analysis")

    def run_analysis(self):
        """Run the analysis in a separate thread"""
        # Prevent multiple simultaneous runs
        if self.is_running:
            return

        self.is_running = True

        intervals_key = self.intervals_key.get().strip()
        claude_key = self.claude_key.get().strip()
        activity_id = self.activity_id.get().strip()
        selected_module = self.selected_module.get()

        if not intervals_key:
            messagebox.showerror("Error", "Please enter your Intervals.icu API key")
            self.is_running = False
            return

        if not claude_key:
            messagebox.showerror("Error", "Please enter your Anthropic/Claude API key")
            self.is_running = False
            return

        # Create log file for this analysis session
        today_date = datetime.now().strftime("%Y-%m-%d")  # Today's date in YYYY-MM-DD format
        timestamp = datetime.now().strftime("%H%M%S")     # Time only for uniqueness
        module_name_safe = selected_module.replace(" ", "_").lower()

        # Create reports directory if it doesn't exist (use Documents folder)
        reports_dir = os.path.expanduser("~/Documents/Ai Coach Workout Analysys Reports")
        try:
            if not os.path.exists(reports_dir):
                os.makedirs(reports_dir, exist_ok=True)
            self.log_output("Reports directory: {}".format(reports_dir))
        except Exception as e:
            self.log_output("Error creating directory: {}".format(e))
            # Fallback to Desktop
            reports_dir = os.path.expanduser("~/Desktop/Ai Coach Workout Analysys Reports")
            os.makedirs(reports_dir, exist_ok=True)
            self.log_output("Using fallback directory: {}".format(reports_dir))

        # Filename format: analysis_[module]_[YYYY-MM-DD]_[HHMMSS].txt
        filename = "analysis_{}_{}__{}.txt".format(module_name_safe, today_date, timestamp)
        self.log_file = os.path.join(reports_dir, filename)

        # Clear output and disable button
        self.output_text.delete(1.0, tk.END)
        self.log_output("=== STARTING {} ===".format(selected_module.upper()))
        self.log_output("Log file: {}".format(self.log_file))
        self.run_btn.config(state=tk.DISABLED)
        self.status_var.set("Running {}...".format(selected_module))

        # Run in separate thread to avoid freezing GUI
        thread = threading.Thread(target=self._run_analysis_thread,
                                 args=(intervals_key, claude_key, activity_id, selected_module))
        thread.daemon = True
        thread.start()

    def _run_analysis_thread(self, intervals_key, claude_key, activity_id, selected_module):
        """Run the actual analysis in a thread"""
        try:
            module_info = COACHING_MODULES[selected_module]

            # Check if running as app bundle or from source
            if getattr(sys, 'frozen', False):
                # Running as app bundle - files are in Resources
                app_dir = os.path.dirname(os.path.dirname(sys.executable))
                script_path = os.path.join(app_dir, 'Resources', module_info['file'])
            else:
                # Running from source
                script_path = os.path.join(os.path.dirname(__file__), module_info['file'])

            self.log_output("Running {}".format(selected_module))
            self.log_output("Using module: {}".format(module_info['file']))
            self.log_output("Script path: {}".format(script_path))
            self.log_output("Description: {}".format(module_info['description']))
            self.log_output("-" * 60)

            # Build command for the selected module
            cmd = [
                sys.executable, script_path,
                "--intervals-key", intervals_key,
                "--claude-key", claude_key
            ]

            # For Training Plan Adjuster, check if user wants to auto-apply changes
            if selected_module == "TRAINING PLAN ADJUSTER":
                if self.auto_apply_changes.get():
                    cmd.append("--apply-changes")
                    self.log_output("Auto-applying training plan changes to intervals.icu")
                else:
                    self.log_output("Preview mode - changes will NOT be applied to intervals.icu")

            if activity_id:
                cmd.extend(["--activity-id", activity_id])
                self.log_output("Analyzing activity: {}".format(activity_id))
            else:
                self.log_output("Running comprehensive analysis...")

            self.log_output("\nStarting analysis...\n")

            # Set environment variables
            env = os.environ.copy()
            env['INTERVALS_API_KEY'] = intervals_key
            env['ANTHROPIC_API_KEY'] = claude_key

            # Run the selected module
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                bufsize=1,
                universal_newlines=True,
                env=env
            )

            # Stream output in real-time
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    self.log_output(output.strip())

            # Get final return code
            return_code = process.poll()

            if return_code == 0:
                self.log_output("\n" + "="*60)
                self.log_output("Analysis completed successfully!")
                self.log_output("Complete output saved to: {}".format(self.log_file))
                self.status_var.set("Analysis completed successfully!")
            else:
                self.log_output("\nAnalysis failed with return code: {}".format(return_code))
                self.log_output("Output saved to: {}".format(self.log_file))
                self.status_var.set("Analysis failed - see output for details")

        except FileNotFoundError:
            error_msg = "Module file not found: {}".format(module_info['file'])
            self.log_output("\nERROR: {}".format(error_msg))
            self.status_var.set("Module file not found")

        except Exception as e:
            error_msg = "Error during analysis: {}".format(str(e))
            self.log_output("\nERROR: {}".format(error_msg))
            self.status_var.set("Analysis failed - see output for details")

        finally:
            # Re-enable the run button and reset running flag
            self.run_btn.config(state=tk.NORMAL)
            self.is_running = False

    def show_help(self):
        help_text = """AI Intervals Coach - Multi-Module Analysis Tool

COACHING MODULES:
• Basic Race-Aware Coach: Fundamental insights with race context
• Comprehensive Analysis: Full analysis with detailed race context
• Training Plan Adjustments: Periodization and plan modifications
• Comment-Aware Adjustments: Next-day workout changes based on comments
• Advanced Workout Modifier: Power-based workout modifications

CONFIGURATION:
• API keys are pre-filled from your .env file
• Select the coaching module you want to run
• Optionally specify an Activity ID for targeted analysis

ANALYSIS OPTIONS:
• Leave Activity ID blank for comprehensive analysis
• Enter specific Activity ID to analyze individual workouts
• Real-time output shows analysis progress

TIPS:
• Each module provides different types of insights
• Try different modules to get varied perspectives
• Results appear in real-time in the output area"""

        messagebox.showinfo("AI Intervals Coach - Help", help_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = AICoachGUI(root)
    root.mainloop()