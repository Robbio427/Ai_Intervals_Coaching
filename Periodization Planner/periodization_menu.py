#!/usr/bin/env python3
"""
Periodization Planner Menu System
Interactive menu for accessing all periodization modules.
"""

import os
import sys
import subprocess
from datetime import datetime
from typing import Optional

class PeriodizationMenu:
    """Interactive menu system for periodization modules."""

    def __init__(self):
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.modules = {
            '1': {
                'name': 'Adaptive Deload Periodization',
                'file': 'adaptive_deload_periodization.py',
                'description': 'Enhanced periodization with adaptive deloading based on fatigue indicators'
            },
            '2': {
                'name': 'Claude Periodization Planner',
                'file': 'claude_periodization_planner.py',
                'description': 'AI-powered periodization planner with Intervals.icu integration'
            },
            '3': {
                'name': 'Concept Periodization Module',
                'file': 'concept_periodization_module.py',
                'description': 'Season periodization with macro-cycle planning and goal events'
            },
            '4': {
                'name': 'Enhanced Periodization (Py36)',
                'file': 'enhanced_periodization_py36.py',
                'description': 'Core periodization system with multiple training philosophies'
            },
            '5': {
                'name': 'Enhanced Periodization System',
                'file': 'enhanced_periodization_system.py',
                'description': 'Advanced periodization features and training distributions'
            },
            '6': {
                'name': 'Periodization Date Utils',
                'file': 'periodization_date_utils.py',
                'description': 'Date utilities and helpers for periodization calculations'
            }
        }

    def display_header(self):
        """Display the menu header."""
        print("\n" + "="*60)
        print("🏆 PERIODIZATION PLANNER MENU")
        print("="*60)
        print(f"📅 Current Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("="*60)

    def display_menu(self):
        """Display the main menu options."""
        print("\n📋 Available Modules:")
        print("-" * 40)

        for key, module in self.modules.items():
            print(f"[{key}] {module['name']}")
            print(f"    📝 {module['description']}")
            print()

        print("[h] Help - Show detailed module information")
        print("[q] Quit")
        print("-" * 40)

    def show_help(self):
        """Show detailed help information."""
        print("\n" + "="*60)
        print("📖 DETAILED MODULE INFORMATION")
        print("="*60)

        for key, module in self.modules.items():
            file_path = os.path.join(self.current_dir, module['file'])
            print(f"\n[{key}] {module['name']}")
            print(f"📁 File: {module['file']}")
            print(f"📝 Description: {module['description']}")

            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r') as f:
                        lines = f.readlines()
                        # Extract docstring or first few comment lines
                        docstring_lines = []
                        in_docstring = False
                        for line in lines[:20]:
                            if '"""' in line and not in_docstring:
                                in_docstring = True
                                docstring_lines.append(line.strip())
                            elif '"""' in line and in_docstring:
                                docstring_lines.append(line.strip())
                                break
                            elif in_docstring:
                                docstring_lines.append(line.strip())

                        if docstring_lines:
                            print("📖 Details:")
                            for doc_line in docstring_lines[:5]:  # First 5 lines
                                if doc_line and not doc_line.startswith('"""'):
                                    print(f"    {doc_line}")
                except Exception:
                    pass

            print("-" * 40)

    def run_module(self, choice: str):
        """Run the selected module."""
        if choice not in self.modules:
            print("❌ Invalid selection!")
            return

        module = self.modules[choice]
        file_path = os.path.join(self.current_dir, module['file'])

        if not os.path.exists(file_path):
            print(f"❌ File not found: {module['file']}")
            return

        print(f"\n🚀 Running {module['name']}...")
        print(f"📁 File: {module['file']}")
        print("-" * 40)

        try:
            # Change to the module directory
            os.chdir(self.current_dir)

            # Run the module
            result = subprocess.run([sys.executable, module['file']],
                                  capture_output=False,
                                  text=True)

            print("-" * 40)
            if result.returncode == 0:
                print("✅ Module completed successfully!")
            else:
                print(f"⚠️  Module exited with code: {result.returncode}")

        except KeyboardInterrupt:
            print("\n⚠️  Module interrupted by user")
        except Exception as e:
            print(f"❌ Error running module: {e}")

        input("\n📍 Press Enter to return to menu...")

    def run(self):
        """Run the interactive menu."""
        while True:
            self.display_header()
            self.display_menu()

            try:
                choice = input("\n🎯 Select an option: ").strip().lower()

                if choice == 'q':
                    print("\n👋 Goodbye!")
                    break
                elif choice == 'h':
                    self.show_help()
                    input("\n📍 Press Enter to continue...")
                elif choice in self.modules:
                    self.run_module(choice)
                else:
                    print("❌ Invalid selection! Please try again.")
                    input("\n📍 Press Enter to continue...")

            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                input("\n📍 Press Enter to continue...")

def main():
    """Main entry point."""
    menu = PeriodizationMenu()
    menu.run()

if __name__ == "__main__":
    main()