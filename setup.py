#!/usr/bin/env python3
"""
Setup script for PATHCAM
"""

import subprocess
import sys
import os

def run_command(command):
    """Run a command and return success status"""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error: {e.stderr}")
        return False

def main():
    print("PATHCAM Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        return False
    
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Check if virtual environment exists
    if not os.path.exists(".venv"):
        print("Creating virtual environment...")
        if not run_command("python -m venv .venv"):
            print("❌ Failed to create virtual environment")
            return False
        print("✓ Virtual environment created")
    else:
        print("✓ Virtual environment already exists")
    
    # Install dependencies
    print("Installing dependencies...")
    if os.name == 'nt':  # Windows
        activate_cmd = ".venv\\Scripts\\activate && pip install -r requirements.txt"
    else:  # Unix/Linux/macOS
        activate_cmd = "source .venv/bin/activate && pip install -r requirements.txt"
    
    if not run_command(activate_cmd):
        print("❌ Failed to install dependencies")
        return False
    
    print("✓ Dependencies installed successfully")
    
    # Test the installation
    print("Testing installation...")
    if not run_command(f"{activate_cmd.split(' && ')[0]} && python test_dependencies.py"):
        print("❌ Installation test failed")
        return False
    
    print("\n🎉 PATHCAM setup complete!")
    print("\nTo run PATHCAM:")
    if os.name == 'nt':
        print("  run.bat")
    else:
        print("  ./run.sh")
    print("  or: source .venv/bin/activate && python main.py")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 