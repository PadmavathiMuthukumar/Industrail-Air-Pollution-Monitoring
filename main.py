"""
EcoPulse Air Quality Monitoring Dashboard
Entry point for the application
"""

import streamlit as st
import sys
import os
import threading
import time
from dashboard import run_dashboard
from ingest import start_mqtt_simulation

def main():
    """Main entry point for the EcoPulse application"""
    
    # Configure Streamlit page
    st.set_page_config(
        page_title="EcoPulse - Air Quality Monitor",
        page_icon="🌱",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    if 'mqtt_started' not in st.session_state:
        st.session_state.mqtt_started = False
    
    # Start MQTT simulation in background if not already started
    if not st.session_state.mqtt_started:
        try:
            mqtt_thread = threading.Thread(target=start_mqtt_simulation, daemon=True)
            mqtt_thread.start()
            st.session_state.mqtt_started = True
        except Exception as e:
            st.error(f"Failed to start MQTT simulation: {e}")
    
    # Run the main dashboard
    run_dashboard()

if __name__ == "__main__":
    main()
