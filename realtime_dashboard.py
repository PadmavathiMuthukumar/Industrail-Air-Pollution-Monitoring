"""
Real-time dashboard module for EcoPulse
Provides live updating capabilities and real-time data visualization
"""

import streamlit as st
import time
import threading
from datetime import datetime
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from impact_score import calculate_impact_score, create_impact_gauge
from data_handler import get_factory_data, load_gas_data
from alerts import check_thresholds, display_alerts

def setup_realtime_config():
    """Configure Streamlit for real-time updates"""
    # Set page refresh interval
    if 'last_update' not in st.session_state:
        st.session_state.last_update = datetime.now()
    
    # Auto-refresh configuration
    if 'auto_refresh' not in st.session_state:
        st.session_state.auto_refresh = True
    
    if 'refresh_interval' not in st.session_state:
        st.session_state.refresh_interval = 5  # seconds

def create_realtime_metrics_display(factory_id):
    """Create real-time updating metrics display"""
    
    # Get current data
    data = get_factory_data(factory_id)
    if data.empty:
        st.error(f"No data available for {factory_id}")
        return
    
    # Get latest readings
    current_data = data.iloc[-1]
    previous_data = data.iloc[-2] if len(data) > 1 else current_data
    
    # Calculate impact score
    impact_score = calculate_impact_score(
        current_data['co2'], current_data['no2'], current_data['so2']
    )
    
    # Create metrics containers that will update
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        co2_delta = current_data['co2'] - previous_data['co2']
        st.metric(
            "CO₂ (ppm)", 
            f"{current_data['co2']:.1f}",
            delta=f"{co2_delta:.1f}"
        )
    
    with col2:
        no2_delta = current_data['no2'] - previous_data['no2']
        st.metric(
            "NO₂ (ppb)", 
            f"{current_data['no2']:.1f}",
            delta=f"{no2_delta:.1f}"
        )
    
    with col3:
        so2_delta = current_data['so2'] - previous_data['so2']
        st.metric(
            "SO₂ (ppb)", 
            f"{current_data['so2']:.1f}",
            delta=f"{so2_delta:.1f}"
        )
    
    with col4:
        st.metric(
            "Impact Score", 
            f"{impact_score:.1f}",
            delta=None
        )
    
    return current_data, impact_score

def create_realtime_charts(data, factory_id, num_points=50):
    """Create real-time updating charts"""
    
    if data.empty:
        st.warning("No data available for charts")
        return
    
    # Get recent data points
    recent_data = data.tail(num_points)
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('CO₂ Concentration', 'NO₂ Concentration', 
                       'SO₂ Concentration', 'Impact Score Trend'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # CO₂ chart
    fig.add_trace(
        go.Scatter(
            x=recent_data['timestamp'], 
            y=recent_data['co2'],
            mode='lines+markers',
            name='CO₂',
            line=dict(color='red', width=2),
            marker=dict(size=4)
        ),
        row=1, col=1
    )
    
    # NO₂ chart
    fig.add_trace(
        go.Scatter(
            x=recent_data['timestamp'], 
            y=recent_data['no2'],
            mode='lines+markers',
            name='NO₂',
            line=dict(color='blue', width=2),
            marker=dict(size=4)
        ),
        row=1, col=2
    )
    
    # SO₂ chart
    fig.add_trace(
        go.Scatter(
            x=recent_data['timestamp'], 
            y=recent_data['so2'],
            mode='lines+markers',
            name='SO₂',
            line=dict(color='green', width=2),
            marker=dict(size=4)
        ),
        row=2, col=1
    )
    
    # Impact Score trend
    impact_scores = []
    for _, row in recent_data.iterrows():
        score = calculate_impact_score(row['co2'], row['no2'], row['so2'])
        impact_scores.append(score)
    
    fig.add_trace(
        go.Scatter(
            x=recent_data['timestamp'], 
            y=impact_scores,
            mode='lines+markers',
            name='Impact Score',
            line=dict(color='orange', width=3),
            marker=dict(size=4)
        ),
        row=2, col=2
    )
    
    # Add threshold lines for impact score
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=2)
    fig.add_hline(y=70, line_dash="dash", line_color="orange", row=2, col=2)
    fig.add_hline(y=85, line_dash="dash", line_color="red", row=2, col=2)
    
    # Update layout
    fig.update_layout(
        height=600,
        showlegend=False,
        title_text=f"Real-time Monitoring - {factory_id}",
        title_x=0.5
    )
    
    # Update axes
    fig.update_xaxes(title_text="Time")
    fig.update_yaxes(title_text="ppm", row=1, col=1)
    fig.update_yaxes(title_text="ppb", row=1, col=2)
    fig.update_yaxes(title_text="ppb", row=2, col=1)
    fig.update_yaxes(title_text="Score", row=2, col=2, range=[0, 100])
    
    return fig

def create_government_realtime_overview():
    """Create real-time overview for government dashboard"""
    
    all_data = load_gas_data()
    if all_data.empty:
        st.error("No data available")
        return
    
    # Get latest data for each factory
    latest_data = all_data.groupby('factory_id').last().reset_index()
    
    # Calculate impact scores
    latest_data['impact_score'] = latest_data.apply(
        lambda row: calculate_impact_score(row['co2'], row['no2'], row['so2']), axis=1
    )
    
    # Create metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_factories = len(latest_data)
        st.metric("Active Factories", total_factories)
    
    with col2:
        avg_impact = latest_data['impact_score'].mean()
        st.metric("Avg Impact Score", f"{avg_impact:.1f}")
    
    with col3:
        violations = len(latest_data[latest_data['impact_score'] > 70])
        st.metric("Violations", violations)
    
    with col4:
        critical_alerts = len(latest_data[latest_data['impact_score'] > 85])
        st.metric("Critical Alerts", critical_alerts)
    
    # Real-time factory comparison
    fig = go.Figure(data=[
        go.Bar(
            x=latest_data['factory_id'],
            y=latest_data['impact_score'],
            marker_color=['red' if score > 85 else 'orange' if score > 70 else 'yellow' if score > 50 else 'green' 
                         for score in latest_data['impact_score']],
            text=[f"{score:.1f}" for score in latest_data['impact_score']],
            textposition='auto'
        )
    ])
    
    fig.update_layout(
        title="Real-time Factory Impact Scores",
        xaxis_title="Factory ID",
        yaxis_title="Impact Score",
        yaxis=dict(range=[0, 100]),
        height=400
    )
    
    return fig, latest_data

def auto_refresh_page():
    """Automatically refresh the page at intervals"""
    if st.session_state.auto_refresh:
        time.sleep(st.session_state.refresh_interval)
        st.rerun()

def create_refresh_controls():
    """Create controls for refresh settings"""
    with st.sidebar:
        st.markdown("### 🔄 Real-time Controls")
        
        # Auto-refresh toggle
        auto_refresh = st.checkbox(
            "Auto Refresh", 
            value=st.session_state.get('auto_refresh', True),
            help="Automatically refresh data every few seconds"
        )
        st.session_state.auto_refresh = auto_refresh
        
        # Refresh interval
        if auto_refresh:
            interval = st.slider(
                "Refresh Interval (seconds)", 
                min_value=2, max_value=30, 
                value=st.session_state.get('refresh_interval', 5),
                step=1
            )
            st.session_state.refresh_interval = interval
        
        # Manual refresh button
        if st.button("🔄 Refresh Now", use_container_width=True):
            st.rerun()
        
        # Last update time
        current_time = datetime.now().strftime("%H:%M:%S")
        st.markdown(f"**Last Update:** {current_time}")

def show_realtime_alerts(factory_id=None):
    """Show real-time alerts for factory or all factories"""
    
    if factory_id:
        # Single factory alerts
        data = get_factory_data(factory_id)
        if not data.empty:
            current_data = data.iloc[-1]
            alerts = check_thresholds(current_data, factory_id)
            
            if alerts:
                st.error("🚨 **ACTIVE ALERTS**")
                display_alerts(alerts)
            else:
                st.success("✅ **All Systems Normal**")
    else:
        # Government view - all factory alerts
        all_data = load_gas_data()
        if not all_data.empty:
            latest_data = all_data.groupby('factory_id').last().reset_index()
            
            all_alerts = []
            for _, factory_data in latest_data.iterrows():
                factory_alerts = check_thresholds(factory_data, factory_data['factory_id'])
                all_alerts.extend(factory_alerts)
            
            if all_alerts:
                st.error(f"🚨 **{len(all_alerts)} ACTIVE ALERTS SYSTEM-WIDE**")
                display_alerts(all_alerts[:5])  # Show top 5 alerts
                
                if len(all_alerts) > 5:
                    st.info(f"... and {len(all_alerts) - 5} more alerts")
            else:
                st.success("✅ **All Factories Operating Normally**")

def create_data_freshness_indicator():
    """Show how fresh the data is"""
    all_data = load_gas_data()
    if not all_data.empty:
        latest_timestamp = all_data['timestamp'].max()
        time_diff = datetime.now() - latest_timestamp
        
        if time_diff.total_seconds() < 60:
            status = "🟢 Live"
            color = "green"
        elif time_diff.total_seconds() < 300:
            status = "🟡 Recent"
            color = "orange"
        else:
            status = "🔴 Stale"
            color = "red"
        
        st.markdown(f"**Data Status:** {status} (*{time_diff.total_seconds():.0f}s ago*)")
    else:
        st.markdown("**Data Status:** 🔴 No Data")

def run_realtime_dashboard():
    """Main function to run real-time dashboard"""
    
    # Setup real-time configuration
    setup_realtime_config()
    
    # Create refresh controls
    create_refresh_controls()
    
    # Add data freshness indicator
    create_data_freshness_indicator()
    
    # Auto-refresh logic
    if st.session_state.auto_refresh:
        # Use a placeholder for countdown
        countdown_placeholder = st.empty()
        
        # JavaScript for client-side refresh
        refresh_script = f"""
        <script>
        setTimeout(function(){{
            window.location.reload();
        }}, {st.session_state.refresh_interval * 1000});
        </script>
        """
        
        # Note: Auto-refresh would be handled via st.rerun() in a production app
        pass