#!/usr/bin/env python3
"""
Quick setup and run script for BioRisk Analyzer Flask App
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages."""
    print("Installing requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def check_env():
    """Check if .env file exists and has API key."""
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        return False
    
    with open('.env', 'r') as f:
        content = f.read()
        if 'GROQ_API_KEY=' not in content:
            print("❌ GROQ_API_KEY not found in .env file!")
            return False
    
    print("✅ Environment configured!")
    return True

def run_app():
    """Run the Flask application."""
    print("Starting BioRisk Analyzer...")
    try:
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n👋 BioRisk Analyzer stopped!")

if __name__ == "__main__":
    print("🧬 BioRisk Analyzer Setup")
    print("=" * 40)
    
    if not install_requirements():
        sys.exit(1)
    
    if not check_env():
        print("Please create .env file with: GROQ_API_KEY=your_key_here")
        sys.exit(1)
    
    print("\n🚀 Starting application...")
    print("Open http://localhost:5000 in your browser")
    print("Press Ctrl+C to stop")
    print("=" * 40)
    
    run_app()