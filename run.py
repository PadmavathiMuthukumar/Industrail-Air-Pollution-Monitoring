#!/usr/bin/env python3
"""
Alternative entry point for EcoPulse Dashboard
Use this if you prefer 'python run.py' instead of 'streamlit run main.py'
"""

import subprocess
import sys
import os

def main():
    """Run the EcoPulse dashboard"""
    
    print("🌱 Starting EcoPulse Air Quality Dashboard...")
    print("📊 Live monitoring system with real-time updates")
    print("-" * 50)
    
    try:
        # Check if streamlit is installed
        import streamlit
        print("✅ Streamlit found")
    except ImportError:
        print("❌ Streamlit not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
        print("✅ Streamlit installed")
    
    try:
        # Check other dependencies
        import pandas, numpy, plotly
        print("✅ All dependencies available")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Installing required packages...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "pandas", "numpy", "plotly"
        ])
        print("✅ Dependencies installed")
    
    # Run the Streamlit app
    print("\n🚀 Launching dashboard...")
    print("🌐 Open your browser to: http://localhost:8501")
    print("\n📋 Demo Credentials:")
    print("   Factory User: factory1 / password123")
    print("   Government User: admin / admin123")
    print("\n" + "="*50)
    
    # Run streamlit
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "main.py",
        "--server.headless", "true"
    ])

if __name__ == "__main__":
    main()