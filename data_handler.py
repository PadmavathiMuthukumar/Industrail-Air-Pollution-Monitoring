"""
Data handling module for EcoPulse
Manages data loading, caching, processing, and export functionality
"""

import streamlit as st
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from pathlib import Path

# No caching for real-time updates
def load_gas_data():
    """
    Load and cache gas concentration data from CSV
    
    Returns:
        DataFrame: Gas concentration data with timestamps
    """
    try:
        # Try to load existing data
        data = pd.read_csv('gas_data.csv')
        
        # Convert timestamp column to datetime
        data['timestamp'] = pd.to_datetime(data['timestamp'])
        
        # Sort by timestamp
        data = data.sort_values('timestamp')
        
        return data
    
    except FileNotFoundError:
        # Generate initial sample data if file doesn't exist
        return generate_sample_data()
    
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

def generate_sample_data(num_hours=168, num_factories=4):  # Default: 1 week, 4 factories
    """
    Generate sample gas concentration data for testing
    
    Args:
        num_hours: Number of hours of data to generate
        num_factories: Number of factories to simulate
    
    Returns:
        DataFrame: Generated sample data
    """
    
    # Time range
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=num_hours)
    timestamps = pd.date_range(start=start_time, end=end_time, freq='H')
    
    data = []
    
    for factory_num in range(1, num_factories + 1):
        factory_id = f"factory{factory_num}"
        
        # Factory-specific base levels and patterns
        factory_params = get_factory_parameters(factory_id)
        
        for timestamp in timestamps:
            # Generate realistic variations based on time of day and factory
            hour = timestamp.hour
            day_of_week = timestamp.weekday()
            
            # Daily patterns (higher during business hours for most factories)
            daily_factor = get_daily_factor(hour, factory_id)
            
            # Weekly patterns (lower on weekends)
            weekly_factor = 0.7 if day_of_week >= 5 else 1.0
            
            # Generate gas concentrations with realistic variations
            co2 = generate_gas_value(
                factory_params['co2_base'], 
                factory_params['co2_variation'],
                daily_factor, weekly_factor
            )
            
            no2 = generate_gas_value(
                factory_params['no2_base'],
                factory_params['no2_variation'],
                daily_factor, weekly_factor
            )
            
            so2 = generate_gas_value(
                factory_params['so2_base'],
                factory_params['so2_variation'],
                daily_factor, weekly_factor
            )
            
            data.append({
                'timestamp': timestamp,
                'factory_id': factory_id,
                'co2': round(co2, 2),
                'no2': round(no2, 2),
                'so2': round(so2, 2)
            })
    
    return pd.DataFrame(data)

def get_factory_parameters(factory_id):
    """
    Get factory-specific parameters for data generation
    
    Args:
        factory_id: Factory identifier
    
    Returns:
        dict: Factory parameters
    """
    
    # Factory-specific configurations
    factory_configs = {
        'factory1': {  # Clean factory
            'co2_base': 420,
            'co2_variation': 50,
            'no2_base': 30,
            'no2_variation': 15,
            'so2_base': 15,
            'so2_variation': 8
        },
        'factory2': {  # Moderate factory
            'co2_base': 550,
            'co2_variation': 80,
            'no2_base': 60,
            'no2_variation': 25,
            'so2_base': 35,
            'so2_variation': 15
        },
        'factory3': {  # Heavy industrial
            'co2_base': 750,
            'co2_variation': 120,
            'no2_base': 120,
            'no2_variation': 40,
            'so2_base': 80,
            'so2_variation': 30
        },
        'factory4': {  # Variable factory
            'co2_base': 650,
            'co2_variation': 150,
            'no2_base': 90,
            'no2_variation': 35,
            'so2_base': 55,
            'so2_variation': 25
        }
    }
    
    return factory_configs.get(factory_id, factory_configs['factory1'])

def get_daily_factor(hour, factory_id):
    """
    Get daily activity factor based on hour and factory type
    
    Args:
        hour: Hour of day (0-23)
        factory_id: Factory identifier
    
    Returns:
        float: Activity factor
    """
    
    # Most factories have peak activity during business hours
    if 8 <= hour <= 17:  # Business hours
        base_factor = 1.2
    elif 18 <= hour <= 22:  # Evening
        base_factor = 0.9
    elif 23 <= hour or hour <= 6:  # Night
        base_factor = 0.6
    else:  # Early morning
        base_factor = 0.8
    
    # Add some factory-specific variation
    if factory_id == 'factory3':  # 24/7 heavy industrial
        base_factor = max(0.8, base_factor)
    elif factory_id == 'factory1':  # Clean factory with strict schedules
        if hour < 7 or hour > 19:
            base_factor *= 0.5
    
    return base_factor

def generate_gas_value(base_value, variation, daily_factor, weekly_factor):
    """
    Generate individual gas concentration value
    
    Args:
        base_value: Base concentration level
        variation: Maximum variation from base
        daily_factor: Daily activity factor
        weekly_factor: Weekly activity factor
    
    Returns:
        float: Generated gas concentration
    """
    
    # Apply factors
    adjusted_base = base_value * daily_factor * weekly_factor
    
    # Add random variation
    random_factor = np.random.normal(1.0, 0.1)  # Normal distribution around 1.0
    noise = np.random.uniform(-variation, variation)
    
    value = adjusted_base * random_factor + noise
    
    # Ensure positive values
    return max(0, value)

@st.cache_data(ttl=30)  # Cache for 30 seconds
def get_factory_data(factory_id):
    """
    Get data for a specific factory
    
    Args:
        factory_id: Factory identifier
    
    Returns:
        DataFrame: Factory-specific data
    """
    all_data = load_gas_data()
    
    if all_data.empty:
        return pd.DataFrame()
    
    if 'factory_id' in all_data.columns:
        factory_data = all_data[all_data['factory_id'] == factory_id].copy()
    else:
        # If no factory_id column, assume single factory
        factory_data = all_data.copy()
        factory_data['factory_id'] = factory_id
    
    return factory_data.sort_values('timestamp') if not factory_data.empty else factory_data

def update_data_with_mqtt(new_data):
    """
    Update gas data with new MQTT readings
    
    Args:
        new_data: Dictionary with new sensor readings
    """
    try:
        # Load existing data
        existing_data = load_gas_data()
        
        # Create new row
        new_row = pd.DataFrame([{
            'timestamp': datetime.now(),
            'factory_id': new_data.get('factory_id', 'factory1'),
            'co2': new_data['co2'],
            'no2': new_data['no2'],
            'so2': new_data['so2']
        }])
        
        # Append to existing data
        updated_data = pd.concat([existing_data, new_row], ignore_index=True)
        
        # Keep only last 7 days of data to prevent file from growing too large
        cutoff_time = datetime.now() - timedelta(days=7)
        updated_data = updated_data[updated_data['timestamp'] > cutoff_time]
        
        # Save updated data
        updated_data.to_csv('gas_data.csv', index=False)
        
        # Clear cache to ensure fresh data is loaded
        st.cache_data.clear()
        
    except Exception as e:
        st.error(f"Error updating data: {e}")

def load_factory_config():
    """
    Load factory configuration from JSON file
    
    Returns:
        dict: Factory configuration
    """
    try:
        with open('factory_config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Return default configuration
        return {
            "factories": {
                "factory1": {
                    "name": "GreenTech Manufacturing",
                    "location": "Industrial Zone A",
                    "type": "Electronics Manufacturing",
                    "capacity": "Medium",
                    "environmental_rating": "A"
                },
                "factory2": {
                    "name": "SteelWorks Industrial",
                    "location": "Industrial Zone B", 
                    "type": "Steel Production",
                    "capacity": "Large",
                    "environmental_rating": "B"
                },
                "factory3": {
                    "name": "ChemCore Processing",
                    "location": "Industrial Zone C",
                    "type": "Chemical Processing",
                    "capacity": "Large",
                    "environmental_rating": "C"
                },
                "factory4": {
                    "name": "PowerGen Facility",
                    "location": "Industrial Zone D",
                    "type": "Power Generation",
                    "capacity": "Extra Large",
                    "environmental_rating": "B"
                }
            }
        }

def get_factory_info(factory_id):
    """
    Get information about a specific factory
    
    Args:
        factory_id: Factory identifier
    
    Returns:
        dict: Factory information
    """
    config = load_factory_config()
    return config.get('factories', {}).get(factory_id, {
        'name': factory_id.title(),
        'location': 'Unknown',
        'type': 'Unknown',
        'capacity': 'Unknown',
        'environmental_rating': 'Unknown'
    })

def export_data(data, format_type='CSV', date_range=None):
    """
    Export data in specified format
    
    Args:
        data: DataFrame to export
        format_type: 'CSV' or 'JSON'
        date_range: Tuple of (start_date, end_date) or None
    
    Returns:
        str: Exported data as string
    """
    if data.empty:
        return ""
    
    # Filter by date range if provided
    if date_range and len(date_range) == 2:
        start_date, end_date = date_range
        
        # Convert to datetime if needed
        if hasattr(data, 'timestamp'):
            mask = (data['timestamp'].dt.date >= start_date) & (data['timestamp'].dt.date <= end_date)
            data = data[mask]
    
    # Export in requested format
    if format_type.upper() == 'CSV':
        return data.to_csv(index=False)
    elif format_type.upper() == 'JSON':
        return data.to_json(orient='records', date_format='iso', indent=2)
    else:
        raise ValueError(f"Unsupported export format: {format_type}")

def calculate_data_statistics(data):
    """
    Calculate summary statistics for gas data
    
    Args:
        data: DataFrame with gas concentration data
    
    Returns:
        dict: Summary statistics
    """
    if data.empty:
        return {}
    
    stats = {}
    
    for gas in ['co2', 'no2', 'so2']:
        if gas in data.columns:
            stats[gas] = {
                'mean': round(data[gas].mean(), 2),
                'median': round(data[gas].median(), 2),
                'std': round(data[gas].std(), 2),
                'min': round(data[gas].min(), 2),
                'max': round(data[gas].max(), 2),
                'count': len(data[gas])
            }
    
    # Time range
    if 'timestamp' in data.columns:
        stats['time_range'] = {
            'start': data['timestamp'].min(),
            'end': data['timestamp'].max(),
            'duration_hours': (data['timestamp'].max() - data['timestamp'].min()).total_seconds() / 3600
        }
    
    return stats

def validate_data_quality(data):
    """
    Validate data quality and identify issues
    
    Args:
        data: DataFrame to validate
    
    Returns:
        dict: Validation results
    """
    issues = []
    warnings = []
    
    if data.empty:
        issues.append("Dataset is empty")
        return {'issues': issues, 'warnings': warnings, 'quality_score': 0}
    
    # Check for required columns
    required_columns = ['timestamp', 'co2', 'no2', 'so2']
    missing_columns = [col for col in required_columns if col not in data.columns]
    if missing_columns:
        issues.append(f"Missing required columns: {missing_columns}")
    
    # Check for null values
    for col in ['co2', 'no2', 'so2']:
        if col in data.columns:
            null_count = data[col].isnull().sum()
            if null_count > 0:
                warnings.append(f"{col} has {null_count} null values")
    
    # Check for unrealistic values
    realistic_ranges = {
        'co2': (300, 2000),  # ppm
        'no2': (0, 500),     # ppb
        'so2': (0, 300)      # ppb
    }
    
    for gas, (min_val, max_val) in realistic_ranges.items():
        if gas in data.columns:
            out_of_range = data[(data[gas] < min_val) | (data[gas] > max_val)]
            if len(out_of_range) > 0:
                warnings.append(f"{gas} has {len(out_of_range)} values outside realistic range ({min_val}-{max_val})")
    
    # Check for time gaps
    if 'timestamp' in data.columns and len(data) > 1:
        data_sorted = data.sort_values('timestamp')
        time_diffs = data_sorted['timestamp'].diff().dt.total_seconds() / 3600  # Hours
        large_gaps = time_diffs[time_diffs > 2]  # Gaps larger than 2 hours
        if len(large_gaps) > 0:
            warnings.append(f"Found {len(large_gaps)} time gaps larger than 2 hours")
    
    # Calculate quality score
    total_checks = 10
    failed_checks = len(issues) + len(warnings)
    quality_score = max(0, 100 - (failed_checks / total_checks * 100))
    
    return {
        'issues': issues,
        'warnings': warnings,
        'quality_score': round(quality_score, 1)
    }

def aggregate_data_by_period(data, period='H'):
    """
    Aggregate data by time period
    
    Args:
        data: DataFrame with timestamp and gas data
        period: Pandas frequency string ('H', 'D', 'W', 'M')
    
    Returns:
        DataFrame: Aggregated data
    """
    if data.empty or 'timestamp' not in data.columns:
        return pd.DataFrame()
    
    # Set timestamp as index for resampling
    data_indexed = data.set_index('timestamp')
    
    # Group by factory_id if present
    if 'factory_id' in data.columns:
        aggregated = data_indexed.groupby('factory_id').resample(period).agg({
            'co2': ['mean', 'min', 'max'],
            'no2': ['mean', 'min', 'max'],
            'so2': ['mean', 'min', 'max']
        }).reset_index()
        
        # Flatten column names
        aggregated.columns = ['factory_id', 'timestamp'] + [f"{gas}_{stat}" for gas in ['co2', 'no2', 'so2'] for stat in ['mean', 'min', 'max']]
    else:
        aggregated = data_indexed.resample(period).agg({
            'co2': ['mean', 'min', 'max'],
            'no2': ['mean', 'min', 'max'],
            'so2': ['mean', 'min', 'max']
        }).reset_index()
        
        # Flatten column names
        aggregated.columns = ['timestamp'] + [f"{gas}_{stat}" for gas in ['co2', 'no2', 'so2'] for stat in ['mean', 'min', 'max']]
    
    return aggregated

def save_data_backup():
    """
    Create a backup of current data
    
    Returns:
        str: Backup filename
    """
    try:
        data = load_gas_data()
        
        if not data.empty:
            backup_filename = f"gas_data_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            data.to_csv(backup_filename, index=False)
            return backup_filename
        
    except Exception as e:
        st.error(f"Error creating backup: {e}")
    
    return None

def restore_data_from_backup(backup_filename):
    """
    Restore data from backup file
    
    Args:
        backup_filename: Backup file to restore from
    
    Returns:
        bool: Success status
    """
    try:
        if Path(backup_filename).exists():
            # Load backup data
            backup_data = pd.read_csv(backup_filename)
            
            # Save as current data
            backup_data.to_csv('gas_data.csv', index=False)
            
            # Clear cache
            st.cache_data.clear()
            
            return True
        
    except Exception as e:
        st.error(f"Error restoring backup: {e}")
    
    return False
