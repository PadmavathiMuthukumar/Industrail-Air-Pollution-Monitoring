"""
Live updating dashboard components for EcoPulse
Provides real-time updates for Impact Score, charts, and recommendations
"""

import streamlit as st
import time
import threading
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

from impact_score import calculate_impact_score, create_impact_gauge
from data_handler import load_gas_data, get_factory_data
from alerts import check_thresholds

class LiveDashboard:
    """Live dashboard manager with auto-refresh capabilities"""
    
    def __init__(self):
        self.refresh_interval = 3  # seconds
        self.data_cache = {}
        self.last_update = datetime.now()
        
    def setup_auto_refresh(self):
        """Setup automatic page refresh with placeholder for continuous updates"""
        if 'auto_refresh' not in st.session_state:
            st.session_state.auto_refresh = True
            
        if 'last_refresh' not in st.session_state:
            st.session_state.last_refresh = time.time()
            
        if 'refresh_counter' not in st.session_state:
            st.session_state.refresh_counter = 0
        
        # Clear cache to ensure fresh data
        if st.session_state.auto_refresh:
            current_time = time.time()
            if current_time - st.session_state.last_refresh > self.refresh_interval:
                # Clear streamlit cache to force data reload
                st.cache_data.clear()
                st.session_state.last_refresh = current_time
                st.session_state.refresh_counter += 1
                st.rerun()
                
    def create_live_metrics(self, factory_id=None):
        """Create live updating metrics display"""
        
        # Clear cache to ensure fresh data
        st.cache_data.clear()
        
        # Create placeholder containers
        metrics_container = st.container()
        
        with metrics_container:
            if factory_id:
                # Single factory metrics
                data = get_factory_data(factory_id)
                if data.empty:
                    st.error(f"No data available for {factory_id}")
                    return None, None
                    
                current_data = data.iloc[-1]
                previous_data = data.iloc[-2] if len(data) > 1 else current_data
                
                # Calculate impact score
                impact_score = calculate_impact_score(
                    current_data['co2'], current_data['no2'], current_data['so2']
                )
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    co2_delta = current_data['co2'] - previous_data['co2']
                    st.metric(
                        "CO₂ (ppm)", 
                        f"{current_data['co2']:.1f}",
                        delta=f"{co2_delta:.1f}" if co2_delta != 0 else None,
                        delta_color="inverse"
                    )
                
                with col2:
                    no2_delta = current_data['no2'] - previous_data['no2']
                    st.metric(
                        "NO₂ (ppb)", 
                        f"{current_data['no2']:.1f}",
                        delta=f"{no2_delta:.1f}" if no2_delta != 0 else None,
                        delta_color="inverse"
                    )
                
                with col3:
                    so2_delta = current_data['so2'] - previous_data['so2']
                    st.metric(
                        "SO₂ (ppb)", 
                        f"{current_data['so2']:.1f}",
                        delta=f"{so2_delta:.1f}" if so2_delta != 0 else None,
                        delta_color="inverse"
                    )
                
                with col4:
                    # Impact score with color coding
                    if impact_score <= 30:
                        score_color = "🟢"
                    elif impact_score <= 60:
                        score_color = "🟡"
                    elif impact_score <= 85:
                        score_color = "🟠"
                    else:
                        score_color = "🔴"
                        
                    st.metric(
                        "Impact Score", 
                        f"{score_color} {impact_score:.1f}",
                        delta=None
                    )
                
                return current_data, impact_score
                
            else:
                # Multi-factory government view
                all_data = load_gas_data()
                if all_data.empty:
                    st.error("No data available")
                    return None, None
                    
                latest_data = all_data.groupby('factory_id').last().reset_index()
                latest_data['impact_score'] = latest_data.apply(
                    lambda row: calculate_impact_score(row['co2'], row['no2'], row['so2']), axis=1
                )
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Factories", len(latest_data))
                
                with col2:
                    avg_impact = latest_data['impact_score'].mean()
                    st.metric("Avg Impact Score", f"{avg_impact:.1f}")
                
                with col3:
                    violations = len(latest_data[latest_data['impact_score'] > 70])
                    st.metric("Violations", violations, delta_color="inverse")
                
                with col4:
                    critical = len(latest_data[latest_data['impact_score'] > 85])
                    st.metric("Critical", critical, delta_color="inverse")
                
                return latest_data, avg_impact

    def create_live_charts(self, factory_id=None, num_points=50):
        """Create live updating charts"""
        
        # Clear cache to ensure fresh data
        st.cache_data.clear()
        
        if factory_id:
            # Single factory charts
            data = get_factory_data(factory_id)
            if data.empty:
                st.warning("No data available for charts")
                return
                
            # Get recent data
            recent_data = data.tail(num_points)
            
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('CO₂ Trends', 'NO₂ Trends', 'SO₂ Trends', 'Impact Score Timeline'),
                specs=[[{"secondary_y": False}, {"secondary_y": False}],
                       [{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            # CO₂ chart with trend line
            fig.add_trace(
                go.Scatter(
                    x=recent_data['timestamp'], 
                    y=recent_data['co2'],
                    mode='lines+markers',
                    name='CO₂',
                    line=dict(color='#FF6B6B', width=2),
                    marker=dict(size=4),
                    hovertemplate='<b>CO₂</b><br>%{y:.1f} ppm<br>%{x}<extra></extra>'
                ),
                row=1, col=1
            )
            
            # Add moving average for CO₂
            if len(recent_data) > 5:
                co2_ma = recent_data['co2'].rolling(window=5).mean()
                fig.add_trace(
                    go.Scatter(
                        x=recent_data['timestamp'], 
                        y=co2_ma,
                        mode='lines',
                        name='CO₂ Trend',
                        line=dict(color='#FF6B6B', width=1, dash='dash'),
                        opacity=0.7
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
                    line=dict(color='#4ECDC4', width=2),
                    marker=dict(size=4),
                    hovertemplate='<b>NO₂</b><br>%{y:.1f} ppb<br>%{x}<extra></extra>'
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
                    line=dict(color='#45B7D1', width=2),
                    marker=dict(size=4),
                    hovertemplate='<b>SO₂</b><br>%{y:.1f} ppb<br>%{x}<extra></extra>'
                ),
                row=2, col=1
            )
            
            # Impact Score timeline
            impact_scores = []
            for _, row in recent_data.iterrows():
                score = calculate_impact_score(row['co2'], row['no2'], row['so2'])
                impact_scores.append(score)
            
            colors = ['green' if score <= 30 else 'yellow' if score <= 60 else 'orange' if score <= 85 else 'red' 
                     for score in impact_scores]
            
            fig.add_trace(
                go.Scatter(
                    x=recent_data['timestamp'], 
                    y=impact_scores,
                    mode='lines+markers',
                    name='Impact Score',
                    line=dict(color='#9B59B6', width=3),
                    marker=dict(size=6, color=colors),
                    hovertemplate='<b>Impact Score</b><br>%{y:.1f}/100<br>%{x}<extra></extra>'
                ),
                row=2, col=2
            )
            
            # Add threshold lines for impact score
            for threshold, color, name in [(30, 'green', 'Good'), (60, 'yellow', 'Moderate'), (85, 'red', 'Critical')]:
                fig.add_hline(
                    y=threshold, 
                    line_dash="dash", 
                    line_color=color, 
                    line_width=1,
                    row=2, col=2,
                    annotation_text=name,
                    annotation_position="right"
                )
            
            # Update layout
            fig.update_layout(
                height=600,
                showlegend=False,
                title_text=f"Live Monitoring - {factory_id}",
                title_x=0.5
            )
            
            # Update axes
            fig.update_xaxes(title_text="Time")
            fig.update_yaxes(title_text="ppm", row=1, col=1)
            fig.update_yaxes(title_text="ppb", row=1, col=2)
            fig.update_yaxes(title_text="ppb", row=2, col=1)
            fig.update_yaxes(title_text="Score", row=2, col=2, range=[0, 100])
            
            return fig
            
        else:
            # Multi-factory comparison chart
            all_data = load_gas_data()
            if all_data.empty:
                st.warning("No data available")
                return
                
            latest_data = all_data.groupby('factory_id').last().reset_index()
            latest_data['impact_score'] = latest_data.apply(
                lambda row: calculate_impact_score(row['co2'], row['no2'], row['so2']), axis=1
            )
            
            fig = go.Figure()
            
            # Create color-coded bar chart
            colors = ['#FF4444' if score > 85 else '#FF8C00' if score > 70 else '#FFD700' if score > 50 else '#32CD32' 
                     for score in latest_data['impact_score']]
            
            fig.add_trace(go.Bar(
                x=latest_data['factory_id'],
                y=latest_data['impact_score'],
                marker_color=colors,
                text=[f"{score:.1f}" for score in latest_data['impact_score']],
                textposition='auto',
                hovertemplate='<b>%{x}</b><br>Impact Score: %{y:.1f}<extra></extra>'
            ))
            
            fig.update_layout(
                title="Real-time Factory Impact Scores",
                xaxis_title="Factory ID",
                yaxis_title="Impact Score",
                yaxis=dict(range=[0, 100]),
                height=400
            )
            
            return fig

    def create_live_alerts(self, factory_id=None):
        """Create live alert system"""
        
        alerts_container = st.container()
        
        with alerts_container:
            if factory_id:
                # Single factory alerts
                data = get_factory_data(factory_id)
                if not data.empty:
                    current_data = data.iloc[-1]
                    alerts = check_thresholds(current_data, factory_id)
                    
                    if alerts:
                        st.error("🚨 **ACTIVE ALERTS**")
                        for alert in alerts:
                            st.write(f"• {alert}")
                    else:
                        st.success("✅ **All Systems Normal**")
            else:
                # Government view - system-wide alerts
                all_data = load_gas_data()
                if not all_data.empty:
                    latest_data = all_data.groupby('factory_id').last().reset_index()
                    
                    all_alerts = []
                    for _, factory_data in latest_data.iterrows():
                        factory_alerts = check_thresholds(factory_data, factory_data['factory_id'])
                        all_alerts.extend(factory_alerts)
                    
                    if all_alerts:
                        st.error(f"🚨 **{len(all_alerts)} SYSTEM-WIDE ALERTS**")
                        for alert in all_alerts[:5]:  # Show top 5
                            st.write(f"• {alert}")
                        if len(all_alerts) > 5:
                            st.info(f"... and {len(all_alerts) - 5} more alerts")
                    else:
                        st.success("✅ **All Factories Operating Normally**")

    def create_recommendations(self, current_data, impact_score, factory_id):
        """Generate specific recommendations based on current readings"""
        
        recommendations = []
        
        # CO₂ recommendations
        if current_data['co2'] > 450:
            recommendations.append({
                'type': 'CO₂ Reduction',
                'priority': 'High' if current_data['co2'] > 500 else 'Medium',
                'action': 'Optimize combustion processes and improve energy efficiency',
                'impact': f'Could reduce CO₂ by 15-25%'
            })
        
        # NO₂ recommendations
        if current_data['no2'] > 50:
            recommendations.append({
                'type': 'NO₂ Control',
                'priority': 'High' if current_data['no2'] > 80 else 'Medium',
                'action': 'Install selective catalytic reduction (SCR) systems',
                'impact': f'Could reduce NO₂ by 20-30%'
            })
        
        # SO₂ recommendations
        if current_data['so2'] > 30:
            recommendations.append({
                'type': 'SO₂ Mitigation',
                'priority': 'High' if current_data['so2'] > 50 else 'Medium',
                'action': 'Implement flue gas desulfurization (FGD) technology',
                'impact': f'Could reduce SO₂ by 25-40%'
            })
        
        # Overall impact score recommendations
        if impact_score > 70:
            recommendations.append({
                'type': 'Immediate Action',
                'priority': 'Critical',
                'action': 'Implement emergency emission reduction protocols',
                'impact': 'Could reduce Impact Score to acceptable levels within 24-48 hours'
            })
        elif impact_score > 50:
            recommendations.append({
                'type': 'Preventive Measures',
                'priority': 'Medium',
                'action': 'Schedule maintenance and optimize operational parameters',
                'impact': 'Could prevent escalation to critical levels'
            })
        
        # Display recommendations
        if recommendations:
            st.markdown("### 💡 Live Recommendations")
            
            for i, rec in enumerate(recommendations):
                priority_color = {
                    'Critical': '🔴',
                    'High': '🟠', 
                    'Medium': '🟡',
                    'Low': '🟢'
                }.get(rec['priority'], '🟢')
                
                with st.expander(f"{priority_color} {rec['type']} - {rec['priority']} Priority"):
                    st.write(f"**Action:** {rec['action']}")
                    st.write(f"**Expected Impact:** {rec['impact']}")
                    
                    # Add action button
                    if st.button(f"Mark as Implemented", key=f"action_{factory_id}_{i}"):
                        st.success("Action marked as implemented! Monitor results over next few hours.")
        else:
            st.success("✅ **No immediate actions required** - All parameters within acceptable ranges")

    def create_data_freshness_indicator(self):
        """Show how fresh the data is"""
        
        try:
            all_data = load_gas_data()
            if not all_data.empty:
                latest_timestamp = all_data['timestamp'].max()
                time_diff = datetime.now() - latest_timestamp
                
                if time_diff.total_seconds() < 60:
                    status = "🟢 Live Data"
                    color = "green"
                elif time_diff.total_seconds() < 300:
                    status = "🟡 Recent Data"
                    color = "orange"
                else:
                    status = "🔴 Stale Data"
                    color = "red"
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**Data Status:** {status}")
                with col2:
                    st.markdown(f"*{time_diff.total_seconds():.0f}s ago*")
            else:
                st.markdown("**Data Status:** 🔴 No Data Available")
        except Exception as e:
            st.markdown(f"**Data Status:** ⚠️ Error loading data")

    def create_refresh_controls(self):
        """Create controls for refresh settings"""
        
        with st.sidebar:
            st.markdown("### 🔄 Live Dashboard Controls")
            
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
                    "Update Interval (seconds)", 
                    min_value=1, max_value=10, 
                    value=self.refresh_interval,
                    step=1
                )
                self.refresh_interval = interval
            
            # Manual refresh button
            if st.button("🔄 Refresh Now", use_container_width=True):
                st.cache_data.clear()  # Clear cache for fresh data
                st.rerun()
            
            # Refresh counter and status
            refresh_count = st.session_state.get('refresh_counter', 0)
            current_time = datetime.now().strftime("%H:%M:%S")
            st.markdown(f"**Last Update:** {current_time}")
            st.markdown(f"**Updates:** {refresh_count}")
            
            # Auto-refresh countdown
            if auto_refresh:
                placeholder = st.empty()
                time_since_refresh = time.time() - st.session_state.get('last_refresh', time.time())
                seconds_left = max(0, self.refresh_interval - int(time_since_refresh))
                placeholder.markdown(f"**Next refresh in:** {seconds_left}s")

# Global instance
live_dashboard = LiveDashboard()