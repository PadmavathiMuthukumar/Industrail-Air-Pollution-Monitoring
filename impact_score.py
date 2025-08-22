"""
Impact Score calculation and visualization module
Combines CO₂, NO₂, SO₂ into a comprehensive 0-100 EcoPulse Impact Score (EIS)
"""

import plotly.graph_objects as go
import numpy as np

# Threshold definitions for gas concentrations
CO2_THRESHOLDS = {
    'good': 400,      # ppm
    'moderate': 600,  # ppm
    'poor': 800       # ppm
}

NO2_THRESHOLDS = {
    'good': 50,       # ppb
    'moderate': 100,  # ppb
    'poor': 200       # ppb
}

SO2_THRESHOLDS = {
    'good': 20,       # ppb
    'moderate': 75,   # ppb
    'poor': 150       # ppb
}

def calculate_gas_score(value, thresholds):
    """
    Calculate individual gas score (0-100)
    Lower concentrations = lower scores = better air quality
    """
    if value <= thresholds['good']:
        # Linear scaling from 0 to 30
        return (value / thresholds['good']) * 30
    elif value <= thresholds['moderate']:
        # Linear scaling from 30 to 60
        ratio = (value - thresholds['good']) / (thresholds['moderate'] - thresholds['good'])
        return 30 + (ratio * 30)
    elif value <= thresholds['poor']:
        # Linear scaling from 60 to 85
        ratio = (value - thresholds['moderate']) / (thresholds['poor'] - thresholds['moderate'])
        return 60 + (ratio * 25)
    else:
        # Exponential scaling above 85
        excess_ratio = (value - thresholds['poor']) / thresholds['poor']
        return min(100, 85 + (excess_ratio * 15))

def calculate_impact_score(co2, no2, so2):
    """
    Calculate EcoPulse Impact Score (EIS)
    Combines CO₂, NO₂, SO₂ into a weighted 0-100 score
    
    Args:
        co2: CO₂ concentration in ppm
        no2: NO₂ concentration in ppb
        so2: SO₂ concentration in ppb
    
    Returns:
        float: Impact score (0-100, lower is better)
    """
    
    # Calculate individual gas scores
    co2_score = calculate_gas_score(co2, CO2_THRESHOLDS)
    no2_score = calculate_gas_score(no2, NO2_THRESHOLDS)
    so2_score = calculate_gas_score(so2, SO2_THRESHOLDS)
    
    # Weighted combination (CO₂ has higher weight due to climate impact)
    weights = {
        'co2': 0.5,  # 50% weight
        'no2': 0.3,  # 30% weight
        'so2': 0.2   # 20% weight
    }
    
    impact_score = (
        co2_score * weights['co2'] +
        no2_score * weights['no2'] +
        so2_score * weights['so2']
    )
    
    return round(impact_score, 1)

def get_impact_category(score):
    """
    Get impact category based on score
    
    Args:
        score: Impact score (0-100)
    
    Returns:
        tuple: (category, color, description)
    """
    if score <= 30:
        return ("Excellent", "#4CAF50", "Air quality is excellent")
    elif score <= 50:
        return ("Good", "#8BC34A", "Air quality is acceptable")
    elif score <= 70:
        return ("Moderate", "#FF9800", "Air quality is of moderate concern")
    elif score <= 85:
        return ("Poor", "#FF5722", "Air quality is poor - action needed")
    else:
        return ("Critical", "#F44336", "Critical air quality - immediate action required")

def create_impact_gauge(score):
    """
    Create a Plotly gauge chart for Impact Score
    
    Args:
        score: Impact score (0-100)
    
    Returns:
        plotly.graph_objects.Figure: Gauge chart
    """
    category, color, description = get_impact_category(score)
    
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "EcoPulse Impact Score (EIS)", 'font': {'size': 24}},
        delta = {'reference': 50, 'increasing': {'color': "red"}, 'decreasing': {'color': "green"}},
        gauge = {
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 30], 'color': '#E8F5E8'},
                {'range': [30, 50], 'color': '#FFF3E0'},
                {'range': [50, 70], 'color': '#FFF3E0'},
                {'range': [70, 85], 'color': '#FFEBEE'},
                {'range': [85, 100], 'color': '#FFEBEE'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    # Add category annotation
    fig.add_annotation(
        x=0.5, y=0.15,
        text=f"<b>{category}</b><br>{description}",
        showarrow=False,
        font=dict(size=14, color=color),
        align="center"
    )
    
    fig.update_layout(
        height=400,
        margin=dict(l=20, r=20, t=40, b=20),
        font={'color': "darkblue", 'family': "Arial"}
    )
    
    return fig

def create_impact_trend_chart(data):
    """
    Create trend chart for Impact Score over time
    
    Args:
        data: DataFrame with timestamp and gas concentration columns
    
    Returns:
        plotly.graph_objects.Figure: Trend chart
    """
    # Calculate impact scores for all data points
    impact_scores = []
    for _, row in data.iterrows():
        score = calculate_impact_score(row['co2'], row['no2'], row['so2'])
        impact_scores.append(score)
    
    # Create the trend chart
    fig = go.Figure()
    
    # Add impact score line
    fig.add_trace(go.Scatter(
        x=data['timestamp'],
        y=impact_scores,
        mode='lines+markers',
        name='Impact Score',
        line=dict(color='blue', width=3),
        marker=dict(size=6)
    ))
    
    # Add threshold lines
    fig.add_hline(y=30, line_dash="dash", line_color="green", 
                  annotation_text="Good Threshold", annotation_position="bottom right")
    fig.add_hline(y=70, line_dash="dash", line_color="orange", 
                  annotation_text="Moderate Threshold", annotation_position="top right")
    fig.add_hline(y=85, line_dash="dash", line_color="red", 
                  annotation_text="Critical Threshold", annotation_position="top right")
    
    fig.update_layout(
        title="EcoPulse Impact Score Trend",
        xaxis_title="Time",
        yaxis_title="Impact Score",
        yaxis=dict(range=[0, 100]),
        hovermode='x unified',
        height=400
    )
    
    return fig

def get_improvement_suggestions(score, co2, no2, so2):
    """
    Get specific improvement suggestions based on Impact Score components
    
    Args:
        score: Overall impact score
        co2: CO₂ concentration
        no2: NO₂ concentration  
        so2: SO₂ concentration
    
    Returns:
        list: List of improvement suggestions
    """
    suggestions = []
    
    # CO₂ specific suggestions
    if co2 > CO2_THRESHOLDS['poor']:
        suggestions.append("🔥 URGENT: Reduce CO₂ emissions - switch to renewable energy sources")
        suggestions.append("⚡ Implement energy efficiency measures immediately")
    elif co2 > CO2_THRESHOLDS['moderate']:
        suggestions.append("🌱 Consider carbon capture technologies")
        suggestions.append("🔧 Optimize combustion processes")
    
    # NO₂ specific suggestions
    if no2 > NO2_THRESHOLDS['poor']:
        suggestions.append("🚗 URGENT: Address NO₂ sources - check vehicle emissions and combustion")
        suggestions.append("🏭 Install selective catalytic reduction (SCR) systems")
    elif no2 > NO2_THRESHOLDS['moderate']:
        suggestions.append("⚙️ Optimize nitrogen oxide control systems")
        suggestions.append("🌡️ Monitor and control combustion temperatures")
    
    # SO₂ specific suggestions
    if so2 > SO2_THRESHOLDS['poor']:
        suggestions.append("⛽ URGENT: Switch to low-sulfur fuels immediately")
        suggestions.append("🧪 Install flue gas desulfurization systems")
    elif so2 > SO2_THRESHOLDS['moderate']:
        suggestions.append("🔍 Regular monitoring of sulfur content in fuels")
        suggestions.append("🛠️ Maintain sulfur removal equipment")
    
    # General suggestions based on overall score
    if score > 85:
        suggestions.append("🚨 CRITICAL: Implement emergency protocols")
        suggestions.append("📞 Contact environmental authorities immediately")
    elif score > 70:
        suggestions.append("📋 Develop immediate action plan")
        suggestions.append("🔍 Conduct comprehensive emissions audit")
    elif score > 50:
        suggestions.append("📊 Increase monitoring frequency")
        suggestions.append("🎯 Set emission reduction targets")
    
    return suggestions[:5]  # Return top 5 suggestions

def calculate_improvement_potential(current_score, target_reduction_percent):
    """
    Calculate potential impact score improvement
    
    Args:
        current_score: Current impact score
        target_reduction_percent: Target emission reduction percentage
    
    Returns:
        tuple: (new_score, improvement)
    """
    # Simplified calculation - in practice would be more complex
    reduction_factor = target_reduction_percent / 100
    improvement = current_score * reduction_factor * 0.8  # 80% efficiency factor
    new_score = max(0, current_score - improvement)
    
    return round(new_score, 1), round(improvement, 1)

def export_impact_analysis(data, filename="impact_analysis.csv"):
    """
    Export impact score analysis to CSV
    
    Args:
        data: DataFrame with gas concentration data
        filename: Output filename
    
    Returns:
        str: CSV content as string
    """
    # Calculate impact scores and categories
    analysis_data = data.copy()
    analysis_data['impact_score'] = analysis_data.apply(
        lambda row: calculate_impact_score(row['co2'], row['no2'], row['so2']), axis=1
    )
    
    analysis_data['impact_category'] = analysis_data['impact_score'].apply(
        lambda score: get_impact_category(score)[0]
    )
    
    # Add component scores
    analysis_data['co2_score'] = analysis_data['co2'].apply(
        lambda x: calculate_gas_score(x, CO2_THRESHOLDS)
    )
    analysis_data['no2_score'] = analysis_data['no2'].apply(
        lambda x: calculate_gas_score(x, NO2_THRESHOLDS)
    )
    analysis_data['so2_score'] = analysis_data['so2'].apply(
        lambda x: calculate_gas_score(x, SO2_THRESHOLDS)
    )
    
    return analysis_data.to_csv(index=False)
