#!/usr/bin/env python3
"""
Setup script for BioRisk Analyzer
Installs dependencies and verifies the environment.
"""

import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Install required packages."""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        return False

def verify_environment():
    """Verify that the environment is set up correctly."""
    print("\nVerifying environment...")
    
    # Check if .env file exists
    if not Path(".env").exists():
        print("❌ .env file not found!")
        print("Please ensure your .env file contains:")
        print("GROQ_API_KEY=your_groq_api_key_here")
        return False
    
    # Check if API key is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key.startswith("gsk_") and len(api_key) < 20:
        print("❌ GROQ_API_KEY not properly set in .env file!")
        return False
    
    print("✅ Environment verification passed!")
    return True

def test_imports():
    """Test that all required modules can be imported."""
    print("\nTesting imports...")
    
    required_modules = [
        "pandas",
        "numpy", 
        "rdkit",
        "groq",
        "dotenv",
        "crewai"
    ]
    
    failed_imports = []
    
    for module in required_modules:
        try:
            if module == "rdkit":
                import rdkit.Chem
            elif module == "dotenv":
                import dotenv
            else:
                __import__(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        return False
    
    print("✅ All imports successful!")
    return True

if __name__ == "__main__":
    print("BioRisk Analyzer Setup")
    print("=" * 40)
    
    success = True
    
    # Install requirements
    if not install_requirements():
        success = False
    
    # Test imports
    if success and not test_imports():
        success = False
    
    # Verify environment
    if success and not verify_environment():
        success = False
    
    print("\n" + "=" * 40)
    if success:
        print("🎉 Setup completed successfully!")
        print("You can now run: python main.py")
    else:
        print("❌ Setup failed. Please fix the issues above.")
        sys.exit(1)