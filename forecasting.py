"""
Forecasting module for EcoPulse
Generates emission predictions and scenario analysis
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta
from impact_score import calculate_impact_score

def generate_forecast(historical_data, factory_id, forecast_hours=24, reduction_percent=0):
    """
    Generate emission forecast based on historical data
    
    Args:
        historical_data: DataFrame with historical emissions
        factory_id: Factory identifier
        forecast_hours: Number of hours to forecast
        reduction_percent: Emission reduction percentage to simulate
    
    Returns:
        DataFrame: Forecast data
    """
    
    # Filter data for specific factory if needed
    if 'factory_id' in historical_data.columns:
        factory_data = historical_data[historical_data['factory_id'] == factory_id].copy()
    else:
        factory_data = historical_data.copy()
    
    if factory_data.empty:
        return pd.DataFrame()
    
    # Use last 48 hours for trend analysis
    recent_data = factory_data.tail(48)
    
    # Calculate trends and patterns
    trends = calculate_emission_trends(recent_data)
    patterns = detect_emission_patterns(recent_data)
    
    # Generate forecast timestamps
    last_timestamp = recent_data['timestamp'].iloc[-1]
    forecast_timestamps = [
        last_timestamp + timedelta(hours=i+1) for i in range(forecast_hours)
    ]
    
    # Generate forecast values
    forecast_data = []
    
    for i, timestamp in enumerate(forecast_timestamps):
        hour = timestamp.hour
        
        # Base prediction using trends and patterns
        co2_pred = predict_gas_value(recent_data['co2'], trends['co2'], patterns, hour, i)
        no2_pred = predict_gas_value(recent_data['no2'], trends['no2'], patterns, hour, i)
        so2_pred = predict_gas_value(recent_data['so2'], trends['so2'], patterns, hour, i)
        
        # Apply reduction scenario
        if reduction_percent > 0:
            reduction_factor = 1 - (reduction_percent / 100)
            co2_pred *= reduction_factor
            no2_pred *= reduction_factor
            so2_pred *= reduction_factor
        
        # Add some realistic noise
        co2_pred += np.random.normal(0, co2_pred * 0.05)
        no2_pred += np.random.normal(0, no2_pred * 0.05)
        so2_pred += np.random.normal(0, so2_pred * 0.05)
        
        # Ensure non-negative values
        co2_pred = max(0, co2_pred)
        no2_pred = max(0, no2_pred)
        so2_pred = max(0, so2_pred)
        
        forecast_data.append({
            'timestamp': timestamp,
            'co2': round(co2_pred, 2),
            'no2': round(no2_pred, 2),
            'so2': round(so2_pred, 2),
            'factory_id': factory_id
        })
    
    return pd.DataFrame(forecast_data)

def calculate_emission_trends(data):
    """
    Calculate emission trends from historical data
    
    Args:
        data: DataFrame with emission data
    
    Returns:
        dict: Trends for each gas type
    """
    trends = {}
    
    for gas in ['co2', 'no2', 'so2']:
        if len(data) > 1:
            # Simple linear trend calculation
            x = np.arange(len(data))
            y = data[gas].values
            
            # Calculate slope using least squares
            slope = np.polyfit(x, y, 1)[0]
            trends[gas] = slope
        else:
            trends[gas] = 0
    
    return trends

def detect_emission_patterns(data):
    """
    Detect daily and weekly patterns in emissions
    
    Args:
        data: DataFrame with emission data
    
    Returns:
        dict: Detected patterns
    """
    patterns = {
        'hourly_avg': {},
        'weekday_factor': 1.0,
        'seasonal_factor': 1.0
    }
    
    # Calculate hourly averages
    if len(data) > 24:
        for hour in range(24):
            hour_data = data[data['timestamp'].dt.hour == hour]
            if not hour_data.empty:
                patterns['hourly_avg'][hour] = {
                    'co2': hour_data['co2'].mean(),
                    'no2': hour_data['no2'].mean(),
                    'so2': hour_data['so2'].mean()
                }
    
    # Simple weekday/weekend factor
    if len(data) > 7:
        weekday_avg = data[data['timestamp'].dt.weekday < 5][['co2', 'no2', 'so2']].mean()
        weekend_avg = data[data['timestamp'].dt.weekday >= 5][['co2', 'no2', 'so2']].mean()
        
        if weekend_avg.sum() > 0 and weekday_avg.sum() > 0:
            patterns['weekday_factor'] = weekday_avg.sum() / weekend_avg.sum()
    
    return patterns

def predict_gas_value(historical_values, trend, patterns, hour, forecast_step):
    """
    Predict individual gas value
    
    Args:
        historical_values: Historical values for the gas
        trend: Calculated trend
        patterns: Detected patterns
        hour: Hour of day
        forecast_step: Steps into the future
    
    Returns:
        float: Predicted value
    """
    # Base value from recent average
    base_value = historical_values.tail(6).mean()
    
    # Apply trend
    trend_adjustment = trend * forecast_step
    
    # Apply hourly pattern if available
    hourly_adjustment = 0
    if hour in patterns['hourly_avg']:
        # Use pattern relative to daily average
        daily_avg = np.mean(list(patterns['hourly_avg'].values()))
        if hasattr(daily_avg, '__iter__') and not isinstance(daily_avg, (int, float)):
            daily_avg = np.mean([v for subdict in daily_avg for v in subdict.values()])
        
        hourly_pattern = patterns['hourly_avg'][hour]
        if isinstance(hourly_pattern, dict):
            # Take average of all gases for pattern
            hourly_value = np.mean(list(hourly_pattern.values()))
        else:
            hourly_value = hourly_pattern
        
        if daily_avg > 0:
            hourly_adjustment = base_value * (hourly_value / daily_avg - 1) * 0.3
    
    # Combine all factors
    predicted_value = base_value + trend_adjustment + hourly_adjustment
    
    return predicted_value

def create_forecast_chart(historical_data, forecast_data, reduction_percent=0):
    """
    Create forecast visualization chart
    
    Args:
        historical_data: Historical emission data
        forecast_data: Forecast emission data
        reduction_percent: Applied reduction percentage
    
    Returns:
        plotly.graph_objects.Figure: Forecast chart
    """
    fig = go.Figure()
    
    # Get recent historical data for context
    recent_historical = historical_data.tail(24)
    
    # Historical data traces
    fig.add_trace(go.Scatter(
        x=recent_historical['timestamp'],
        y=recent_historical['co2'],
        mode='lines+markers',
        name='CO₂ (Historical)',
        line=dict(color='red', width=2),
        opacity=0.8
    ))
    
    fig.add_trace(go.Scatter(
        x=recent_historical['timestamp'],
        y=recent_historical['no2'],
        mode='lines+markers',
        name='NO₂ (Historical)',
        line=dict(color='blue', width=2),
        opacity=0.8
    ))
    
    fig.add_trace(go.Scatter(
        x=recent_historical['timestamp'],
        y=recent_historical['so2'],
        mode='lines+markers',
        name='SO₂ (Historical)',
        line=dict(color='green', width=2),
        opacity=0.8
    ))
    
    # Forecast data traces
    if not forecast_data.empty:
        line_style = dict(dash='dash' if reduction_percent > 0 else 'solid', width=3)
        
        fig.add_trace(go.Scatter(
            x=forecast_data['timestamp'],
            y=forecast_data['co2'],
            mode='lines+markers',
            name=f'CO₂ Forecast ({reduction_percent}% reduction)' if reduction_percent > 0 else 'CO₂ Forecast',
            line=dict(color='red', **line_style),
            marker=dict(size=8, symbol='diamond')
        ))
        
        fig.add_trace(go.Scatter(
            x=forecast_data['timestamp'],
            y=forecast_data['no2'],
            mode='lines+markers',
            name=f'NO₂ Forecast ({reduction_percent}% reduction)' if reduction_percent > 0 else 'NO₂ Forecast',
            line=dict(color='blue', **line_style),
            marker=dict(size=8, symbol='diamond')
        ))
        
        fig.add_trace(go.Scatter(
            x=forecast_data['timestamp'],
            y=forecast_data['so2'],
            mode='lines+markers',
            name=f'SO₂ Forecast ({reduction_percent}% reduction)' if reduction_percent > 0 else 'SO₂ Forecast',
            line=dict(color='green', **line_style),
            marker=dict(size=8, symbol='diamond')
        ))
        
        # Add vertical line to separate historical and forecast
        if len(recent_historical) > 0:
            last_historical_time = recent_historical['timestamp'].iloc[-1]
            fig.add_vline(
                x=last_historical_time,
                line_dash="dot",
                line_color="gray",
                annotation_text="Forecast Start",
                annotation_position="top"
            )
    
    fig.update_layout(
        title=f"Emission Forecast {f'with {reduction_percent}% Reduction Scenario' if reduction_percent > 0 else ''}",
        xaxis_title="Time",
        yaxis_title="Concentration",
        hovermode='x unified',
        height=500,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig

def create_scenario_comparison_chart(historical_data, scenarios):
    """
    Create comparison chart for multiple scenarios
    
    Args:
        historical_data: Historical data
        scenarios: List of scenario dictionaries with 'data' and 'reduction_percent'
    
    Returns:
        plotly.graph_objects.Figure: Comparison chart
    """
    fig = go.Figure()
    
    colors = ['red', 'orange', 'green', 'blue', 'purple']
    
    for i, scenario in enumerate(scenarios):
        forecast_data = scenario['data']
        reduction_percent = scenario['reduction_percent']
        color = colors[i % len(colors)]
        
        # Calculate impact scores for this scenario
        impact_scores = []
        for _, row in forecast_data.iterrows():
            score = calculate_impact_score(row['co2'], row['no2'], row['so2'])
            impact_scores.append(score)
        
        fig.add_trace(go.Scatter(
            x=forecast_data['timestamp'],
            y=impact_scores,
            mode='lines+markers',
            name=f'{reduction_percent}% Reduction',
            line=dict(color=color, width=3),
            marker=dict(size=6)
        ))
    
    # Add threshold lines
    fig.add_hline(y=30, line_dash="dash", line_color="green", 
                  annotation_text="Good", annotation_position="bottom right")
    fig.add_hline(y=70, line_dash="dash", line_color="orange", 
                  annotation_text="Moderate", annotation_position="top right")
    fig.add_hline(y=85, line_dash="dash", line_color="red", 
                  annotation_text="Critical", annotation_position="top right")
    
    fig.update_layout(
        title="Impact Score Forecast - Scenario Comparison",
        xaxis_title="Time",
        yaxis_title="Impact Score",
        yaxis=dict(range=[0, 100]),
        hovermode='x unified',
        height=500
    )
    
    return fig

def calculate_forecast_accuracy(actual_data, forecast_data):
    """
    Calculate forecast accuracy metrics
    
    Args:
        actual_data: Actual observed data
        forecast_data: Previously generated forecast
    
    Returns:
        dict: Accuracy metrics
    """
    if actual_data.empty or forecast_data.empty:
        return {}
    
    # Align timestamps
    common_timestamps = set(actual_data['timestamp']).intersection(set(forecast_data['timestamp']))
    
    if not common_timestamps:
        return {}
    
    actual_aligned = actual_data[actual_data['timestamp'].isin(common_timestamps)].sort_values('timestamp')
    forecast_aligned = forecast_data[forecast_data['timestamp'].isin(common_timestamps)].sort_values('timestamp')
    
    accuracy = {}
    
    for gas in ['co2', 'no2', 'so2']:
        actual_values = actual_aligned[gas].values
        forecast_values = forecast_aligned[gas].values
        
        # Mean Absolute Percentage Error (MAPE)
        mape = np.mean(np.abs((actual_values - forecast_values) / actual_values)) * 100
        
        # Root Mean Square Error (RMSE)
        rmse = np.sqrt(np.mean((actual_values - forecast_values) ** 2))
        
        accuracy[gas] = {
            'mape': round(mape, 2),
            'rmse': round(rmse, 2)
        }
    
    return accuracy

def generate_forecast_report(forecast_data, reduction_percent=0):
    """
    Generate a summary report for forecast data
    
    Args:
        forecast_data: Forecast DataFrame
        reduction_percent: Applied reduction percentage
    
    Returns:
        dict: Report summary
    """
    if forecast_data.empty:
        return {}
    
    # Calculate statistics
    report = {
        'forecast_period': f"{forecast_data['timestamp'].min()} to {forecast_data['timestamp'].max()}",
        'reduction_scenario': f"{reduction_percent}%",
        'gas_averages': {
            'co2': round(forecast_data['co2'].mean(), 2),
            'no2': round(forecast_data['no2'].mean(), 2),
            'so2': round(forecast_data['so2'].mean(), 2)
        },
        'gas_peaks': {
            'co2': round(forecast_data['co2'].max(), 2),
            'no2': round(forecast_data['no2'].max(), 2),
            'so2': round(forecast_data['so2'].max(), 2)
        }
    }
    
    # Calculate average impact score
    impact_scores = []
    for _, row in forecast_data.iterrows():
        score = calculate_impact_score(row['co2'], row['no2'], row['so2'])
        impact_scores.append(score)
    
    report['average_impact_score'] = round(np.mean(impact_scores), 1)
    report['peak_impact_score'] = round(max(impact_scores), 1)
    
    # Determine risk periods
    high_risk_periods = []
    for i, score in enumerate(impact_scores):
        if score > 70:
            high_risk_periods.append(forecast_data.iloc[i]['timestamp'])
    
    report['high_risk_periods'] = len(high_risk_periods)
    report['risk_percentage'] = round((len(high_risk_periods) / len(impact_scores)) * 100, 1)
    
    return report

def export_forecast_data(forecast_data, filename="forecast_export.csv"):
    """
    Export forecast data with calculated impact scores
    
    Args:
        forecast_data: Forecast DataFrame
        filename: Output filename
    
    Returns:
        str: CSV content
    """
    if forecast_data.empty:
        return ""
    
    export_data = forecast_data.copy()
    
    # Add impact scores
    export_data['impact_score'] = export_data.apply(
        lambda row: calculate_impact_score(row['co2'], row['no2'], row['so2']), axis=1
    )
    
    # Add risk categories
    export_data['risk_category'] = export_data['impact_score'].apply(
        lambda score: 'Critical' if score > 85 else 'High' if score > 70 else 'Moderate' if score > 50 else 'Low'
    )
    
    return export_data.to_csv(index=False)
