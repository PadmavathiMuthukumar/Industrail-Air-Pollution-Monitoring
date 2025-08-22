"""
Alert and notification system for EcoPulse
Monitors thresholds and generates real-time alerts
"""

import streamlit as st
from datetime import datetime, timedelta
from impact_score import calculate_impact_score, get_impact_category

# Alert threshold definitions
ALERT_THRESHOLDS = {
    'co2': {
        'warning': 600,    # ppm
        'critical': 800    # ppm
    },
    'no2': {
        'warning': 100,    # ppb
        'critical': 200    # ppb
    },
    'so2': {
        'warning': 75,     # ppb
        'critical': 150    # ppb
    },
    'impact_score': {
        'warning': 50,
        'critical': 70
    }
}

# Alert message templates
ALERT_MESSAGES = {
    'co2_warning': "⚠️ CO₂ levels above warning threshold ({value:.1f} ppm)",
    'co2_critical': "🚨 CRITICAL: CO₂ levels dangerously high ({value:.1f} ppm)",
    'no2_warning': "⚠️ NO₂ levels above warning threshold ({value:.1f} ppb)",
    'no2_critical': "🚨 CRITICAL: NO₂ levels dangerously high ({value:.1f} ppb)",
    'so2_warning': "⚠️ SO₂ levels above warning threshold ({value:.1f} ppb)",
    'so2_critical': "🚨 CRITICAL: SO₂ levels dangerously high ({value:.1f} ppb)",
    'impact_warning': "⚠️ Air quality impact score concerning ({value:.1f}/100)",
    'impact_critical': "🚨 CRITICAL: Air quality impact score at dangerous levels ({value:.1f}/100)"
}

def check_thresholds(current_data, factory_id=None):
    """
    Check current data against all thresholds and generate alerts
    
    Args:
        current_data: Current sensor readings (Series or dict)
        factory_id: Factory identifier (optional)
    
    Returns:
        list: List of alert messages
    """
    alerts = []
    
    # Individual gas alerts
    for gas in ['co2', 'no2', 'so2']:
        value = current_data[gas]
        
        if value >= ALERT_THRESHOLDS[gas]['critical']:
            message = ALERT_MESSAGES[f'{gas}_critical'].format(value=value)
            alerts.append({
                'type': 'critical',
                'gas': gas,
                'message': message,
                'value': value,
                'threshold': ALERT_THRESHOLDS[gas]['critical'],
                'factory_id': factory_id,
                'timestamp': datetime.now()
            })
        elif value >= ALERT_THRESHOLDS[gas]['warning']:
            message = ALERT_MESSAGES[f'{gas}_warning'].format(value=value)
            alerts.append({
                'type': 'warning',
                'gas': gas,
                'message': message,
                'value': value,
                'threshold': ALERT_THRESHOLDS[gas]['warning'],
                'factory_id': factory_id,
                'timestamp': datetime.now()
            })
    
    # Impact score alert
    impact_score = calculate_impact_score(
        current_data['co2'], current_data['no2'], current_data['so2']
    )
    
    if impact_score >= ALERT_THRESHOLDS['impact_score']['critical']:
        message = ALERT_MESSAGES['impact_critical'].format(value=impact_score)
        alerts.append({
            'type': 'critical',
            'gas': 'impact_score',
            'message': message,
            'value': impact_score,
            'threshold': ALERT_THRESHOLDS['impact_score']['critical'],
            'factory_id': factory_id,
            'timestamp': datetime.now()
        })
    elif impact_score >= ALERT_THRESHOLDS['impact_score']['warning']:
        message = ALERT_MESSAGES['impact_warning'].format(value=impact_score)
        alerts.append({
            'type': 'warning',
            'gas': 'impact_score',
            'message': message,
            'value': impact_score,
            'threshold': ALERT_THRESHOLDS['impact_score']['warning'],
            'factory_id': factory_id,
            'timestamp': datetime.now()
        })
    
    return alerts

def display_alerts(alerts):
    """
    Display alerts in Streamlit interface
    
    Args:
        alerts: List of alert dictionaries
    """
    if not alerts:
        return
    
    # Separate critical and warning alerts
    critical_alerts = [alert for alert in alerts if alert['type'] == 'critical']
    warning_alerts = [alert for alert in alerts if alert['type'] == 'warning']
    
    # Display critical alerts first
    if critical_alerts:
        st.error("🚨 **CRITICAL ALERTS**")
        for alert in critical_alerts:
            display_single_alert(alert)
    
    # Display warning alerts
    if warning_alerts:
        st.warning("⚠️ **WARNING ALERTS**")
        for alert in warning_alerts:
            display_single_alert(alert)

def display_single_alert(alert):
    """
    Display a single alert with details
    
    Args:
        alert: Alert dictionary
    """
    # Create columns for alert layout
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        st.write(alert['message'])
    
    with col2:
        if alert['gas'] != 'impact_score':
            unit = 'ppm' if alert['gas'] == 'co2' else 'ppb'
            st.write(f"**{alert['value']:.1f} {unit}**")
        else:
            st.write(f"**{alert['value']:.1f}/100**")
    
    with col3:
        time_str = alert['timestamp'].strftime("%H:%M:%S")
        st.write(f"*{time_str}*")

def create_alert_banner(alert_type, message):
    """
    Create a prominent alert banner
    
    Args:
        alert_type: 'critical', 'warning', or 'info'
        message: Alert message
    """
    if alert_type == 'critical':
        st.error(f"🚨 **CRITICAL ALERT**: {message}")
    elif alert_type == 'warning':
        st.warning(f"⚠️ **WARNING**: {message}")
    else:
        st.info(f"ℹ️ **INFO**: {message}")

def check_compliance_alerts(all_factory_data):
    """
    Check compliance alerts for government dashboard
    
    Args:
        all_factory_data: DataFrame with all factory data
    
    Returns:
        list: List of compliance alerts
    """
    compliance_alerts = []
    
    # Get latest data for each factory
    latest_data = all_factory_data.groupby('factory_id').last().reset_index()
    
    for _, factory_data in latest_data.iterrows():
        factory_id = factory_data['factory_id']
        
        # Check individual factory thresholds
        factory_alerts = check_thresholds(factory_data, factory_id)
        
        for alert in factory_alerts:
            if alert['type'] == 'critical':
                compliance_alerts.append({
                    'factory_id': factory_id,
                    'violation_type': 'Critical Threshold Breach',
                    'gas': alert['gas'],
                    'value': alert['value'],
                    'threshold': alert['threshold'],
                    'severity': 'High',
                    'timestamp': alert['timestamp']
                })
            elif alert['type'] == 'warning':
                compliance_alerts.append({
                    'factory_id': factory_id,
                    'violation_type': 'Warning Threshold Exceeded',
                    'gas': alert['gas'],
                    'value': alert['value'],
                    'threshold': alert['threshold'],
                    'severity': 'Medium',
                    'timestamp': alert['timestamp']
                })
    
    return compliance_alerts

def generate_alert_summary(alerts):
    """
    Generate summary statistics for alerts
    
    Args:
        alerts: List of alerts
    
    Returns:
        dict: Alert summary statistics
    """
    if not alerts:
        return {
            'total_alerts': 0,
            'critical_count': 0,
            'warning_count': 0,
            'most_common_gas': None,
            'factories_affected': 0
        }
    
    critical_count = len([a for a in alerts if a['type'] == 'critical'])
    warning_count = len([a for a in alerts if a['type'] == 'warning'])
    
    # Count gas types
    gas_counts = {}
    for alert in alerts:
        gas = alert['gas']
        gas_counts[gas] = gas_counts.get(gas, 0) + 1
    
    most_common_gas = max(gas_counts.keys(), key=lambda x: gas_counts[x]) if gas_counts else None
    
    # Count affected factories
    factories_affected = len(set(alert.get('factory_id', 'unknown') for alert in alerts if alert.get('factory_id')))
    
    return {
        'total_alerts': len(alerts),
        'critical_count': critical_count,
        'warning_count': warning_count,
        'most_common_gas': most_common_gas,
        'factories_affected': factories_affected,
        'gas_breakdown': gas_counts
    }

def create_alert_history_chart(alert_history):
    """
    Create chart showing alert history over time
    
    Args:
        alert_history: List of historical alerts
    
    Returns:
        plotly.graph_objects.Figure: Alert history chart
    """
    import plotly.graph_objects as go
    import pandas as pd
    
    if not alert_history:
        return go.Figure().add_annotation(
            text="No alert history available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
    
    # Convert to DataFrame for easier manipulation
    df = pd.DataFrame(alert_history)
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    
    # Count alerts by date and type
    daily_critical = df[df['type'] == 'critical'].groupby('date').size()
    daily_warning = df[df['type'] == 'warning'].groupby('date').size()
    
    # Create date range
    if len(df) > 0:
        date_range = pd.date_range(start=df['date'].min(), end=df['date'].max(), freq='D')
    else:
        date_range = [datetime.now().date()]
    
    fig = go.Figure()
    
    # Add critical alerts
    fig.add_trace(go.Bar(
        x=[d.date() for d in date_range],
        y=[daily_critical.get(d.date(), 0) for d in date_range],
        name='Critical Alerts',
        marker_color='red',
        opacity=0.8
    ))
    
    # Add warning alerts
    fig.add_trace(go.Bar(
        x=[d.date() for d in date_range],
        y=[daily_warning.get(d.date(), 0) for d in date_range],
        name='Warning Alerts',
        marker_color='orange',
        opacity=0.8
    ))
    
    fig.update_layout(
        title="Alert History",
        xaxis_title="Date",
        yaxis_title="Number of Alerts",
        barmode='stack',
        height=400
    )
    
    return fig

def send_notification(alert, notification_type='email'):
    """
    Send notification for alert (placeholder for external notification system)
    
    Args:
        alert: Alert dictionary
        notification_type: Type of notification ('email', 'sms', 'webhook')
    """
    # This would integrate with external notification systems
    # For now, we'll just log the notification
    
    notification_log = {
        'timestamp': datetime.now(),
        'alert_type': alert['type'],
        'factory_id': alert.get('factory_id', 'unknown'),
        'message': alert['message'],
        'notification_type': notification_type,
        'status': 'sent'
    }
    
    # In a real implementation, this would:
    # 1. Send email via SMTP
    # 2. Send SMS via SMS service
    # 3. Send webhook to external monitoring systems
    # 4. Log to external monitoring/alerting platform
    
    return notification_log

def get_alert_escalation_rules():
    """
    Get alert escalation rules configuration
    
    Returns:
        dict: Escalation rules
    """
    return {
        'critical_alerts': {
            'immediate_notification': True,
            'escalation_delay_minutes': 15,
            'max_escalation_levels': 3,
            'notification_methods': ['email', 'sms', 'webhook']
        },
        'warning_alerts': {
            'immediate_notification': False,
            'batch_notification_minutes': 60,
            'max_escalation_levels': 2,
            'notification_methods': ['email']
        },
        'repeat_alert_suppression_minutes': 30
    }

def update_alert_thresholds(new_thresholds):
    """
    Update alert thresholds (for admin configuration)
    
    Args:
        new_thresholds: Dictionary with new threshold values
    """
    global ALERT_THRESHOLDS
    
    # Validate new thresholds
    for gas in ['co2', 'no2', 'so2', 'impact_score']:
        if gas in new_thresholds:
            if 'warning' in new_thresholds[gas]:
                ALERT_THRESHOLDS[gas]['warning'] = new_thresholds[gas]['warning']
            if 'critical' in new_thresholds[gas]:
                ALERT_THRESHOLDS[gas]['critical'] = new_thresholds[gas]['critical']
    
    return ALERT_THRESHOLDS

def create_alert_configuration_ui():
    """
    Create UI for alert threshold configuration (admin feature)
    """
    st.subheader("Alert Threshold Configuration")
    
    with st.expander("Configure Alert Thresholds", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**CO₂ Thresholds (ppm)**")
            co2_warning = st.number_input("CO₂ Warning", value=ALERT_THRESHOLDS['co2']['warning'])
            co2_critical = st.number_input("CO₂ Critical", value=ALERT_THRESHOLDS['co2']['critical'])
            
            st.write("**NO₂ Thresholds (ppb)**")
            no2_warning = st.number_input("NO₂ Warning", value=ALERT_THRESHOLDS['no2']['warning'])
            no2_critical = st.number_input("NO₂ Critical", value=ALERT_THRESHOLDS['no2']['critical'])
        
        with col2:
            st.write("**SO₂ Thresholds (ppb)**")
            so2_warning = st.number_input("SO₂ Warning", value=ALERT_THRESHOLDS['so2']['warning'])
            so2_critical = st.number_input("SO₂ Critical", value=ALERT_THRESHOLDS['so2']['critical'])
            
            st.write("**Impact Score Thresholds**")
            impact_warning = st.number_input("Impact Warning", value=ALERT_THRESHOLDS['impact_score']['warning'])
            impact_critical = st.number_input("Impact Critical", value=ALERT_THRESHOLDS['impact_score']['critical'])
        
        if st.button("Update Thresholds"):
            new_thresholds = {
                'co2': {'warning': co2_warning, 'critical': co2_critical},
                'no2': {'warning': no2_warning, 'critical': no2_critical},
                'so2': {'warning': so2_warning, 'critical': so2_critical},
                'impact_score': {'warning': impact_warning, 'critical': impact_critical}
            }
            
            update_alert_thresholds(new_thresholds)
            st.success("Alert thresholds updated successfully!")
