"""
Live updater component for continuous data refresh
Handles real-time data updates without full page refresh
"""

import streamlit as st
import time
from datetime import datetime
import threading
import asyncio

class LiveUpdater:
    """Manages live data updates for the dashboard"""
    
    def __init__(self, update_interval=3):
        self.update_interval = update_interval
        self.last_update = datetime.now()
        
    def create_live_placeholder(self, key="live_data"):
        """Create a placeholder for live updating content"""
        if f"{key}_placeholder" not in st.session_state:
            st.session_state[f"{key}_placeholder"] = st.empty()
        
        return st.session_state[f"{key}_placeholder"]
    
    def force_refresh_data(self):
        """Force refresh all cached data"""
        try:
            # Clear all streamlit caches
            st.cache_data.clear()
            
            # Update last refresh time
            st.session_state.last_refresh = time.time()
            
            # Increment refresh counter
            if 'refresh_counter' not in st.session_state:
                st.session_state.refresh_counter = 0
            st.session_state.refresh_counter += 1
            
            return True
        except Exception as e:
            st.error(f"Error refreshing data: {e}")
            return False
    
    def auto_refresh_component(self):
        """Component that handles automatic refresh"""
        
        # Initialize session state
        if 'auto_refresh_enabled' not in st.session_state:
            st.session_state.auto_refresh_enabled = True
        
        if 'last_auto_refresh' not in st.session_state:
            st.session_state.last_auto_refresh = time.time()
        
        # Check if it's time to refresh
        if st.session_state.auto_refresh_enabled:
            current_time = time.time()
            time_since_last = current_time - st.session_state.last_auto_refresh
            
            if time_since_last >= self.update_interval:
                # Force data refresh
                self.force_refresh_data()
                st.session_state.last_auto_refresh = current_time
                st.rerun()
    
    def create_countdown_timer(self):
        """Create a live countdown timer for next refresh"""
        
        if not st.session_state.get('auto_refresh_enabled', True):
            return
        
        current_time = time.time()
        last_refresh = st.session_state.get('last_auto_refresh', current_time)
        time_since = current_time - last_refresh
        seconds_left = max(0, self.update_interval - int(time_since))
        
        # Create progress bar for countdown
        progress = max(0, 1 - (seconds_left / self.update_interval))
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.progress(progress)
        with col2:
            st.markdown(f"**{seconds_left}s**")
    
    def create_live_status_indicator(self):
        """Show live status and data freshness"""
        
        try:
            from data_handler import load_gas_data
            
            data = load_gas_data()
            if not data.empty:
                latest_timestamp = data['timestamp'].max()
                time_diff = datetime.now() - latest_timestamp
                
                if time_diff.total_seconds() < 30:
                    status_color = "🟢"
                    status_text = "LIVE"
                elif time_diff.total_seconds() < 120:
                    status_color = "🟡" 
                    status_text = "RECENT"
                else:
                    status_color = "🔴"
                    status_text = "STALE"
                
                refresh_count = st.session_state.get('refresh_counter', 0)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"**Status:** {status_color} {status_text}")
                with col2:
                    st.markdown(f"**Data Age:** {time_diff.total_seconds():.0f}s")
                with col3:
                    st.markdown(f"**Refreshes:** {refresh_count}")
                    
            else:
                st.markdown("**Status:** 🔴 NO DATA")
                
        except Exception as e:
            st.markdown("**Status:** ⚠️ ERROR")

# Global updater instance
live_updater = LiveUpdater(update_interval=3)