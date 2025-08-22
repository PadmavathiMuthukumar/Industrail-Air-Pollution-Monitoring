"""
EcoPulse Dashboard - Main Streamlit UI
Handles role-based authentication and dashboard rendering
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json
import time
from auth import authenticate_user, get_user_role, logout_user
from impact_score import calculate_impact_score, create_impact_gauge
from forecasting import generate_forecast, create_forecast_chart
from alerts import check_thresholds, display_alerts
from data_handler import load_gas_data, get_factory_data, export_data
from live_dashboard import live_dashboard
from live_updater import live_updater

def run_dashboard():
    """Main dashboard runner with role-based access"""
    
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None
    if 'factory_id' not in st.session_state:
        st.session_state.factory_id = None
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False
    
    # Authentication check
    if not st.session_state.authenticated:
        show_login_page()
        return
    
    # Main dashboard layout
    create_sidebar()
    
    # Role-based dashboard rendering
    if st.session_state.user_role == "factory":
        show_factory_dashboard()
    elif st.session_state.user_role == "government":
        show_government_dashboard()
    else:
        st.error("Invalid user role")

def show_login_page():
    """Display login interface"""
    st.title("🌱 AIRIVIVE An Air Quality Monitor")
    st.markdown("### Please log in to access the dashboard")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login", use_container_width=True)
            
            if login_button:
                if authenticate_user(username, password):
                    st.session_state.authenticated = True
                    st.session_state.user_role = get_user_role(username)
                    if st.session_state.user_role == "factory":
                        # Extract factory ID from username (assuming format: factory1, factory2, etc.)
                        st.session_state.factory_id = username
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please try again.")
        
        # Demo credentials info
        st.markdown("---")
        st.markdown("**Demo Credentials:**")
        st.markdown("- Factory User: `factory1` / `password123`")
        st.markdown("- Government User: `admin` / `admin123`")

def create_sidebar():
    """Create sidebar navigation"""
    with st.sidebar:
        st.title("AIRIVIE")
        st.markdown(f"**Role:** {st.session_state.user_role.title()}")
        
        if st.session_state.user_role == "factory":
            st.markdown(f"**Factory:** {st.session_state.factory_id}")
        
        st.markdown("---")
        
        # Live dashboard controls
        live_dashboard.create_refresh_controls()
        
        # Enhanced live controls  
        st.markdown("---")
        if st.button("💨 Force Refresh Data", use_container_width=True):
            live_updater.force_refresh_data()
            st.success("Data refreshed!")
            st.rerun()
        
        st.markdown("---")
        
        # Theme toggle
        if st.button("🌓 Toggle Theme"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()
        
        st.markdown("---")
        
        # Navigation menu
        if st.session_state.user_role == "factory":
            st.markdown("### Navigation")
            nav_option = st.radio(
                "Select View:",
                ["📊 Dashboard", "📈 Forecasting", "⚠️ Alerts", "📄 Reports"],
                key="factory_nav"
            )
            st.session_state.nav_selection = nav_option
        
        elif st.session_state.user_role == "government":
            st.markdown("### Navigation")
            nav_option = st.radio(
                "Select View:",
                ["📊 Overview", "🏭 Multi-Factory", "📈 Trends", "⚠️ Compliance", "📄 Reports"],
                key="gov_nav"
            )
            st.session_state.nav_selection = nav_option
        
        st.markdown("---")
        
        # Logout button
        if st.button("🚪 Logout", use_container_width=True):
            logout_user()
            st.rerun()

def show_factory_dashboard():
    """Display factory-specific dashboard"""
    factory_id = st.session_state.factory_id
    
    # Load factory data
    data = get_factory_data(factory_id)
    
    if data.empty:
        st.error(f"No data available for {factory_id}")
        return
    
    # Get current values
    current_data = data.iloc[-1]
    
    # Calculate Impact Score
    impact_score = calculate_impact_score(
        current_data['co2'], current_data['no2'], current_data['so2']
    )
    
    # Display alerts
    alerts = check_thresholds(current_data, factory_id)
    if alerts:
        display_alerts(alerts)
    
    # Main dashboard content based on navigation
    nav_selection = getattr(st.session_state, 'nav_selection', "📊 Dashboard")
    
    if nav_selection == "📊 Dashboard":
        show_factory_main_dashboard(data, impact_score, current_data)
    elif nav_selection == "📈 Forecasting":
        show_forecasting_section(data, factory_id)
    elif nav_selection == "⚠️ Alerts":
        show_alerts_section(factory_id)
    elif nav_selection == "📄 Reports":
        show_reports_section(data, factory_id)

def show_factory_main_dashboard(data, impact_score, current_data):
    """Main factory dashboard view with live updates"""
    
    factory_id = st.session_state.factory_id
    
    # Header with Impact Score
    st.title(f"🏭 Live Factory Dashboard - {factory_id}")
    
    # Setup live updates with forced refresh
    live_updater.auto_refresh_component()
    
    # Live status indicator with countdown
    live_updater.create_live_status_indicator()
    live_updater.create_countdown_timer()
    
    # Live metrics display
    current_data, impact_score = live_dashboard.create_live_metrics(factory_id)
    
    if current_data is not None and impact_score is not None:
        # Impact Score Gauge and Live Alerts
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig_gauge = create_impact_gauge(impact_score)
            st.plotly_chart(fig_gauge, use_container_width=True)
        
        with col2:
            # Live alerts
            live_dashboard.create_live_alerts(factory_id)
        
        # Live charts
        st.markdown("### 📊 Live Gas Concentration Monitoring")
        fig_live_charts = live_dashboard.create_live_charts(factory_id)
        if fig_live_charts:
            st.plotly_chart(fig_live_charts, use_container_width=True)
        
        # Live recommendations
        st.markdown("### 💡 Smart Recommendations")
        live_dashboard.create_recommendations(current_data, impact_score, factory_id)
        
    else:
        st.error("Unable to load live data. Please check your connection.")

def show_forecasting_section(data, factory_id):
    """Interactive forecasting section"""
    st.title("📈 Emission Forecasting")
    
    # Scenario simulation slider
    st.markdown("### Emission Reduction Scenarios")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        reduction_percent = st.slider(
            "Emission Reduction (%)",
            min_value=0, max_value=50, value=0, step=5,
            help="Simulate the impact of emission reductions"
        )
        
        forecast_hours = st.selectbox(
            "Forecast Duration",
            [24, 48, 72],
            index=1,
            help="Hours to forecast ahead"
        )
        
        if st.button("🔮 Generate Forecast"):
            st.session_state.forecast_generated = True
            st.session_state.reduction_percent = reduction_percent
            st.session_state.forecast_hours = forecast_hours
    
    with col2:
        if getattr(st.session_state, 'forecast_generated', False):
            # Generate forecast
            forecast_data = generate_forecast(
                data, factory_id, 
                st.session_state.forecast_hours, 
                st.session_state.reduction_percent
            )
            
            # Create forecast chart
            fig_forecast = create_forecast_chart(data, forecast_data, st.session_state.reduction_percent)
            st.plotly_chart(fig_forecast, use_container_width=True)
            
            # Impact prediction
            if st.session_state.reduction_percent > 0:
                predicted_impact = calculate_impact_score(
                    forecast_data['co2'].mean() * (1 - st.session_state.reduction_percent/100),
                    forecast_data['no2'].mean() * (1 - st.session_state.reduction_percent/100),
                    forecast_data['so2'].mean() * (1 - st.session_state.reduction_percent/100)
                )
                
                st.success(f"🎯 Predicted Impact Score with {st.session_state.reduction_percent}% reduction: **{predicted_impact:.1f}**")

def show_government_dashboard():
    """Display government/admin dashboard"""
    
    # Load all factory data
    all_data = load_gas_data()
    
    nav_selection = getattr(st.session_state, 'nav_selection', "📊 Overview")
    
    if nav_selection == "📊 Overview":
        show_government_overview(all_data)
    elif nav_selection == "🏭 Multi-Factory":
        show_multi_factory_view(all_data)
    elif nav_selection == "📈 Trends":
        show_trends_analysis(all_data)
    elif nav_selection == "⚠️ Compliance":
        show_compliance_monitoring(all_data)
    elif nav_selection == "📄 Reports":
        show_government_reports(all_data)

def show_government_overview(all_data):
    """Government overview dashboard with live monitoring"""
    st.title("🏛️ Live Government Air Quality Overview")
    
    # Setup live updates with forced refresh
    live_updater.auto_refresh_component()
    
    # Live status indicator with countdown
    live_updater.create_live_status_indicator()
    live_updater.create_countdown_timer()
    
    # Live system overview
    if not all_data.empty:
        # Live metrics for government view
        latest_data, avg_impact = live_dashboard.create_live_metrics()
        
        # Live factory comparison chart
        fig_live_charts = live_dashboard.create_live_charts()
        if fig_live_charts:
            st.plotly_chart(fig_live_charts, use_container_width=True)
        
        # System-wide live alerts
        st.markdown("### 🚨 System-wide Live Alerts")
        live_dashboard.create_live_alerts()
        
        # Recent activity
        st.markdown("### 📋 Recent Activity")
        show_recent_alerts_government()
        
    else:
        st.error("No data available for monitoring")

def show_multi_factory_view(all_data):
    """Multi-factory detailed view"""
    st.title("🏭 Multi-Factory Analysis")
    
    # Factory selection
    factories = all_data['factory_id'].unique()
    selected_factories = st.multiselect(
        "Select Factories to Compare:",
        factories,
        default=factories[:3] if len(factories) > 3 else factories
    )
    
    if not selected_factories:
        st.warning("Please select at least one factory to display data.")
        return
    
    # Filter data
    filtered_data = all_data[all_data['factory_id'].isin(selected_factories)]
    
    # Time series comparison
    st.markdown("### Gas Concentration Trends")
    
    gas_type = st.selectbox("Select Gas Type:", ["co2", "no2", "so2"])
    
    fig_multi = go.Figure()
    
    for factory in selected_factories:
        factory_data = filtered_data[filtered_data['factory_id'] == factory].tail(24)
        fig_multi.add_trace(go.Scatter(
            x=factory_data['timestamp'],
            y=factory_data[gas_type],
            mode='lines+markers',
            name=factory
        ))
    
    fig_multi.update_layout(
        title=f"{gas_type.upper()} Concentrations - Factory Comparison",
        xaxis_title="Time",
        yaxis_title=f"Concentration ({'ppm' if gas_type == 'co2' else 'ppb'})"
    )
    
    st.plotly_chart(fig_multi, use_container_width=True)
    
    # Factory details table
    st.markdown("### Factory Details")
    factory_summary = create_factory_summary_table(filtered_data)
    st.dataframe(factory_summary, use_container_width=True)

def show_recommendations(impact_score, current_data):
    """Display emission reduction recommendations"""
    
    if impact_score >= 70:
        st.error("🚨 **CRITICAL**: Immediate action required!")
        recommendations = [
            "Implement emergency emission controls",
            "Reduce production capacity by 30-50%",
            "Switch to cleaner fuel sources immediately",
            "Activate all available pollution control equipment"
        ]
    elif impact_score >= 40:
        st.warning("⚠️ **MODERATE**: Emission reduction recommended")
        recommendations = [
            "Optimize combustion processes",
            "Increase use of renewable energy sources",
            "Schedule maintenance for emission control systems",
            "Consider production scheduling adjustments"
        ]
    else:
        st.success("✅ **GOOD**: Maintain current practices")
        recommendations = [
            "Continue current emission control practices",
            "Monitor for any equipment degradation",
            "Consider further efficiency improvements",
            "Share best practices with other facilities"
        ]
    
    for i, rec in enumerate(recommendations, 1):
        st.markdown(f"{i}. {rec}")

def show_alerts_section(factory_id):
    """Show alerts and notifications for factory"""
    st.title("⚠️ Alerts & Notifications")
    
    # Current alert status
    data = get_factory_data(factory_id)
    if not data.empty:
        current_data = data.iloc[-1]
        alerts = check_thresholds(current_data, factory_id)
        
        if alerts:
            st.error("🚨 **ACTIVE ALERTS**")
            for alert in alerts:
                st.warning(f"• {alert}")
        else:
            st.success("✅ **ALL SYSTEMS NORMAL** - No active alerts")
    
    # Alert history
    st.markdown("### Alert History")
    # This would typically come from a database
    st.info("Alert history feature coming soon...")

def show_reports_section(data, factory_id):
    """Show reports and export functionality"""
    st.title("📄 Reports & Data Export")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Data Export")
        
        export_format = st.selectbox("Export Format:", ["CSV", "JSON"])
        date_range = st.date_input(
            "Select Date Range:",
            value=[datetime.now().date() - timedelta(days=7), datetime.now().date()],
            max_value=datetime.now().date()
        )
        
        if st.button("📥 Export Data"):
            exported_data = export_data(data, export_format, date_range)
            if export_format == "CSV":
                st.download_button(
                    label="Download CSV",
                    data=exported_data,
                    file_name=f"{factory_id}_emissions_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
    
    with col2:
        st.markdown("### Report Summary")
        
        if not data.empty:
            recent_data = data.tail(24)
            
            st.write("**Last 24 Hours Summary:**")
            st.write(f"- Average CO₂: {recent_data['co2'].mean():.1f} ppm")
            st.write(f"- Average NO₂: {recent_data['no2'].mean():.1f} ppb")
            st.write(f"- Average SO₂: {recent_data['so2'].mean():.1f} ppb")
            
            avg_impact = recent_data.apply(
                lambda row: calculate_impact_score(row['co2'], row['no2'], row['so2']), axis=1
            ).mean()
            st.write(f"- Average Impact Score: {avg_impact:.1f}")

def show_recent_alerts_government():
    """Show recent alerts for government dashboard"""
    # This would typically come from a centralized alert system
    alert_data = [
        {"factory": "factory2", "type": "CO₂ Threshold", "time": "2 hours ago", "severity": "High"},
        {"factory": "factory4", "type": "NO₂ Spike", "time": "5 hours ago", "severity": "Medium"},
        {"factory": "factory1", "type": "Equipment Maintenance", "time": "1 day ago", "severity": "Low"}
    ]
    
    for alert in alert_data:
        severity_color = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}
        st.write(f"{severity_color[alert['severity']]} **{alert['factory']}**: {alert['type']} - {alert['time']}")

def create_factory_summary_table(data):
    """Create summary table for factories"""
    summary = data.groupby('factory_id').agg({
        'co2': ['mean', 'max'],
        'no2': ['mean', 'max'],
        'so2': ['mean', 'max'],
        'timestamp': 'max'
    }).round(2)
    
    # Flatten column names
    summary.columns = ['_'.join(col).strip() for col in summary.columns]
    
    # Calculate impact scores
    summary['impact_score'] = summary.apply(
        lambda row: calculate_impact_score(
            row['co2_mean'], row['no2_mean'], row['so2_mean']
        ), axis=1
    )
    
    return summary.reset_index()

def show_trends_analysis(all_data):
    """Show trends analysis for government"""
    st.title("📈 Emission Trends Analysis")
    
    # Time period selection
    period = st.selectbox("Analysis Period:", ["Last 24 Hours", "Last Week", "Last Month"])
    
    # Aggregate trends
    if period == "Last 24 Hours":
        trend_data = all_data.tail(24 * len(all_data['factory_id'].unique()))
    else:
        trend_data = all_data  # Would implement proper filtering in production
    
    # Overall emission trends
    hourly_avg = trend_data.groupby(trend_data['timestamp'].dt.hour).agg({
        'co2': 'mean',
        'no2': 'mean',
        'so2': 'mean'
    }).reset_index()
    
    fig_trends = go.Figure()
    fig_trends.add_trace(go.Scatter(x=hourly_avg['timestamp'], y=hourly_avg['co2'], 
                                   name='CO₂', line=dict(color='red')))
    fig_trends.add_trace(go.Scatter(x=hourly_avg['timestamp'], y=hourly_avg['no2'], 
                                   name='NO₂', line=dict(color='blue')))
    fig_trends.add_trace(go.Scatter(x=hourly_avg['timestamp'], y=hourly_avg['so2'], 
                                   name='SO₂', line=dict(color='green')))
    
    fig_trends.update_layout(title="Regional Average Emissions by Hour", 
                           xaxis_title="Hour of Day", yaxis_title="Concentration")
    
    st.plotly_chart(fig_trends, use_container_width=True)

def show_compliance_monitoring(all_data):
    """Show compliance monitoring for government"""
    st.title("⚠️ Compliance Monitoring")
    
    # Get latest data for each factory
    latest_data = all_data.groupby('factory_id').last().reset_index()
    
    # Calculate compliance status
    latest_data['impact_score'] = latest_data.apply(
        lambda row: calculate_impact_score(row['co2'], row['no2'], row['so2']), axis=1
    )
    
    latest_data['compliance_status'] = latest_data['impact_score'].apply(
        lambda x: 'Violation' if x > 70 else 'Warning' if x > 40 else 'Compliant'
    )
    
    # Compliance summary
    compliance_counts = latest_data['compliance_status'].value_counts()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Compliant Factories", compliance_counts.get('Compliant', 0))
    with col2:
        st.metric("Warning Level", compliance_counts.get('Warning', 0))
    with col3:
        st.metric("Violations", compliance_counts.get('Violation', 0))
    
    # Detailed compliance table
    st.markdown("### Detailed Compliance Status")
    compliance_table = latest_data[['factory_id', 'impact_score', 'compliance_status', 'co2', 'no2', 'so2']]
    
    # Color code the table
    def highlight_compliance(row):
        if row['compliance_status'] == 'Violation':
            return ['background-color: #ffebee'] * len(row)
        elif row['compliance_status'] == 'Warning':
            return ['background-color: #fff3e0'] * len(row)
        else:
            return ['background-color: #e8f5e8'] * len(row)
    
    styled_table = compliance_table.style.apply(highlight_compliance, axis=1)
    st.dataframe(styled_table, use_container_width=True)

def show_government_reports(all_data):
    """Show government reports section"""
    st.title("📄 Government Reports")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Regional Summary Report")
        
        if st.button("📊 Generate Regional Report"):
            # Calculate regional statistics
            latest_data = all_data.groupby('factory_id').last().reset_index()
            
            total_factories = len(latest_data)
            avg_co2 = latest_data['co2'].mean()
            avg_no2 = latest_data['no2'].mean()
            avg_so2 = latest_data['so2'].mean()
            
            # Impact scores
            impact_scores = latest_data.apply(
                lambda row: calculate_impact_score(row['co2'], row['no2'], row['so2']), axis=1
            )
            avg_impact = impact_scores.mean()
            violations = len(impact_scores[impact_scores > 70])
            
            st.success("✅ Report Generated Successfully")
            st.markdown(f"""
            **Regional Air Quality Report**
            
            - **Total Monitored Factories:** {total_factories}
            - **Average CO₂ Level:** {avg_co2:.1f} ppm
            - **Average NO₂ Level:** {avg_no2:.1f} ppb
            - **Average SO₂ Level:** {avg_so2:.1f} ppb
            - **Regional Impact Score:** {avg_impact:.1f}/100
            - **Compliance Violations:** {violations}
            - **Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """)
    
    with col2:
        st.markdown("### Data Export")
        
        export_scope = st.selectbox("Export Scope:", ["All Factories", "Violations Only", "Compliant Only"])
        export_format = st.selectbox("Format:", ["CSV", "JSON"])
        
        if st.button("📥 Export Regional Data"):
            # Filter data based on scope
            if export_scope == "All Factories":
                export_data_filtered = all_data
            else:
                # Would implement filtering logic here
                export_data_filtered = all_data
            
            if export_format == "CSV":
                csv_data = export_data_filtered.to_csv(index=False)
                st.download_button(
                    label="Download Regional Data CSV",
                    data=csv_data,
                    file_name=f"regional_emissions_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
