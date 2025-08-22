"""
Data ingestion module for EcoPulse
Simulates MQTT data feed for real-time gas monitoring
"""

import time
import random
import json
import threading
import math
from datetime import datetime
import pandas as pd
from data_handler import update_data_with_mqtt, get_factory_parameters

# MQTT simulation configuration
MQTT_CONFIG = {
    'update_interval': 5,  # seconds between updates
    'factories': ['factory1', 'factory2', 'factory3', 'factory4'],
    'simulation_enabled': True
}

# Global simulation state
simulation_running = False
simulation_thread = None

def start_mqtt_simulation():
    """
    Start the MQTT data simulation in a background thread
    """
    global simulation_running, simulation_thread
    
    if simulation_running:
        return
    
    simulation_running = True
    
    # Start simulation in a separate thread
    simulation_thread = threading.Thread(target=mqtt_simulation_loop, daemon=True)
    simulation_thread.start()
    
    print("MQTT simulation started")

def stop_mqtt_simulation():
    """
    Stop the MQTT data simulation
    """
    global simulation_running
    simulation_running = False
    print("MQTT simulation stopped")

def mqtt_simulation_loop():
    """
    Main simulation loop that generates and publishes sensor data
    """
    while simulation_running:
        try:
            # Generate data for each factory
            for factory_id in MQTT_CONFIG['factories']:
                sensor_data = generate_sensor_reading(factory_id)
                
                # Simulate MQTT message
                mqtt_message = create_mqtt_message(factory_id, sensor_data)
                
                # Process the message (simulate receiving MQTT data)
                process_mqtt_message(mqtt_message)
            
            # Wait before next update
            time.sleep(MQTT_CONFIG['update_interval'])
            
        except Exception as e:
            print(f"Error in MQTT simulation: {e}")
            time.sleep(1)  # Brief pause before retrying

def generate_sensor_reading(factory_id):
    """
    Generate realistic sensor reading for a factory
    
    Args:
        factory_id: Factory identifier
    
    Returns:
        dict: Sensor readings
    """
    # Get factory-specific parameters
    params = get_factory_parameters(factory_id)
    
    # Current time factors
    current_hour = datetime.now().hour
    current_weekday = datetime.now().weekday()
    
    # Calculate activity factors
    daily_factor = calculate_daily_factor(current_hour, factory_id)
    weekly_factor = 0.7 if current_weekday >= 5 else 1.0  # Weekend reduction
    
    # Generate base readings
    co2_reading = generate_realistic_value(
        params['co2_base'], 
        params['co2_variation'], 
        daily_factor, 
        weekly_factor
    )
    
    no2_reading = generate_realistic_value(
        params['no2_base'],
        params['no2_variation'],
        daily_factor,
        weekly_factor
    )
    
    so2_reading = generate_realistic_value(
        params['so2_base'],
        params['so2_variation'],
        daily_factor,
        weekly_factor
    )
    
    # Add sensor noise and drift
    co2_reading = add_sensor_effects(co2_reading, 'co2')
    no2_reading = add_sensor_effects(no2_reading, 'no2')
    so2_reading = add_sensor_effects(so2_reading, 'so2')
    
    return {
        'co2': round(max(0, co2_reading), 2),
        'no2': round(max(0, no2_reading), 2),
        'so2': round(max(0, so2_reading), 2),
        'timestamp': datetime.now().isoformat(),
        'sensor_status': 'online',
        'data_quality': calculate_data_quality()
    }

def calculate_daily_factor(hour, factory_id):
    """
    Calculate daily activity factor based on hour and factory type
    
    Args:
        hour: Hour of day (0-23)
        factory_id: Factory identifier
    
    Returns:
        float: Activity factor
    """
    
    # Base daily patterns
    if 6 <= hour <= 8:  # Morning startup
        base_factor = 1.1
    elif 9 <= hour <= 17:  # Peak operations
        base_factor = 1.3
    elif 18 <= hour <= 22:  # Evening operations
        base_factor = 0.9
    elif 23 <= hour or hour <= 5:  # Night/minimal operations
        base_factor = 0.5
    else:  # Transition periods
        base_factor = 0.8
    
    # Factory-specific adjustments
    factory_adjustments = {
        'factory1': 0.8,   # Cleaner operations
        'factory2': 1.0,   # Standard operations
        'factory3': 1.4,   # Heavy industrial
        'factory4': 1.1    # Power generation
    }
    
    adjustment = factory_adjustments.get(factory_id, 1.0)
    
    # Special patterns for specific factories
    if factory_id == 'factory3':  # 24/7 heavy industrial
        base_factor = max(0.8, base_factor)
    elif factory_id == 'factory1':  # Eco-friendly with strict schedules
        if hour < 7 or hour > 19:
            base_factor *= 0.3
    
    return base_factor * adjustment

def generate_realistic_value(base_value, variation, daily_factor, weekly_factor):
    """
    Generate realistic sensor value with multiple variation sources
    
    Args:
        base_value: Base sensor reading
        variation: Maximum variation amount
        daily_factor: Daily activity factor
        weekly_factor: Weekly activity factor
    
    Returns:
        float: Generated sensor value
    """
    
    # Apply activity factors
    adjusted_base = base_value * daily_factor * weekly_factor
    
    # Add multiple sources of variation
    
    # 1. Process variation (normal distribution)
    process_variation = random.normalvariate(0, variation * 0.3)
    
    # 2. Equipment cycling (sine wave component)
    cycle_time = time.time() / 300  # 5-minute cycles
    equipment_cycle = variation * 0.2 * math.sin(cycle_time * 2 * 3.14159)
    
    # 3. Random events (occasional spikes)
    event_probability = 0.02  # 2% chance per reading
    if random.random() < event_probability:
        event_magnitude = random.uniform(0.5, 2.0) * variation
        event_variation = random.choice([-1, 1]) * event_magnitude
    else:
        event_variation = 0
    
    # 4. Trend component (very slow drift)
    trend_component = variation * 0.1 * math.sin(time.time() / 3600)  # 1-hour period
    
    # Combine all variations
    total_value = (adjusted_base + 
                   process_variation + 
                   equipment_cycle + 
                   event_variation + 
                   trend_component)
    
    return total_value

def add_sensor_effects(value, sensor_type):
    """
    Add realistic sensor effects (noise, drift, calibration errors)
    
    Args:
        value: Base sensor value
        sensor_type: Type of sensor ('co2', 'no2', 'so2')
    
    Returns:
        float: Value with sensor effects applied
    """
    
    # Sensor-specific characteristics
    sensor_specs = {
        'co2': {'accuracy': 0.02, 'drift': 0.001, 'noise': 0.01},
        'no2': {'accuracy': 0.03, 'drift': 0.002, 'noise': 0.015},
        'so2': {'accuracy': 0.025, 'drift': 0.0015, 'noise': 0.012}
    }
    
    specs = sensor_specs.get(sensor_type, sensor_specs['co2'])
    
    # 1. Calibration accuracy (systematic error)
    calibration_error = value * random.normalvariate(0, specs['accuracy'])
    
    # 2. Sensor drift (time-based drift)
    drift_time = time.time() / 86400  # Days
    drift_error = value * specs['drift'] * drift_time * random.normalvariate(0, 0.5)
    
    # 3. Electronic noise
    noise_error = value * random.normalvariate(0, specs['noise'])
    
    # 4. Temperature effects (simplified)
    temp_factor = 1 + random.normalvariate(0, 0.005)  # ±0.5% temperature effect
    
    # Apply all effects
    final_value = value * temp_factor + calibration_error + drift_error + noise_error
    
    return final_value

def calculate_data_quality():
    """
    Calculate simulated data quality score
    
    Returns:
        float: Quality score (0.0 - 1.0)
    """
    
    # Simulate various quality factors
    base_quality = 0.95  # High-quality sensors
    
    # Environmental factors
    environmental_factor = random.uniform(0.98, 1.0)
    
    # Maintenance status
    maintenance_factor = random.uniform(0.95, 1.0)
    
    # Communication quality
    comm_factor = random.uniform(0.99, 1.0)
    
    overall_quality = base_quality * environmental_factor * maintenance_factor * comm_factor
    
    return round(min(1.0, overall_quality), 3)

def create_mqtt_message(factory_id, sensor_data):
    """
    Create MQTT message format
    
    Args:
        factory_id: Factory identifier
        sensor_data: Sensor reading data
    
    Returns:
        dict: MQTT message
    """
    
    message = {
        'topic': f'ecopulse/factories/{factory_id}/sensors',
        'payload': {
            'factory_id': factory_id,
            'timestamp': sensor_data['timestamp'],
            'measurements': {
                'co2': {
                    'value': sensor_data['co2'],
                    'unit': 'ppm',
                    'sensor_id': f'{factory_id}_co2_001'
                },
                'no2': {
                    'value': sensor_data['no2'],
                    'unit': 'ppb',
                    'sensor_id': f'{factory_id}_no2_001'
                },
                'so2': {
                    'value': sensor_data['so2'],
                    'unit': 'ppb',
                    'sensor_id': f'{factory_id}_so2_001'
                }
            },
            'metadata': {
                'sensor_status': sensor_data['sensor_status'],
                'data_quality': sensor_data['data_quality'],
                'message_id': generate_message_id()
            }
        },
        'qos': 1,
        'retain': False
    }
    
    return message

def generate_message_id():
    """
    Generate unique message ID
    
    Returns:
        str: Unique message identifier
    """
    timestamp = int(time.time() * 1000)  # Milliseconds
    random_component = random.randint(1000, 9999)
    return f"msg_{timestamp}_{random_component}"

def process_mqtt_message(mqtt_message):
    """
    Process incoming MQTT message and update data store
    
    Args:
        mqtt_message: MQTT message dictionary
    """
    try:
        payload = mqtt_message['payload']
        
        # Extract sensor data
        measurements = payload['measurements']
        
        sensor_data = {
            'factory_id': payload['factory_id'],
            'co2': measurements['co2']['value'],
            'no2': measurements['no2']['value'],
            'so2': measurements['so2']['value']
        }
        
        # Update data store
        update_data_with_mqtt(sensor_data)
        
        # Log successful processing (in production, use proper logging)
        # print(f"Processed MQTT data for {payload['factory_id']}")
        
    except Exception as e:
        print(f"Error processing MQTT message: {e}")

def simulate_sensor_malfunction(factory_id, malfunction_type='noise'):
    """
    Simulate sensor malfunction for testing alert systems
    
    Args:
        factory_id: Factory to simulate malfunction for
        malfunction_type: Type of malfunction ('noise', 'drift', 'spike', 'offline')
    """
    
    # This would modify the sensor reading generation for the specified factory
    # For now, just log the simulation
    print(f"Simulating {malfunction_type} malfunction for {factory_id}")

def get_mqtt_status():
    """
    Get current MQTT simulation status
    
    Returns:
        dict: Status information
    """
    return {
        'simulation_running': simulation_running,
        'update_interval': MQTT_CONFIG['update_interval'],
        'factories_monitored': len(MQTT_CONFIG['factories']),
        'last_update': datetime.now().isoformat() if simulation_running else None
    }

def configure_mqtt_simulation(config):
    """
    Configure MQTT simulation parameters
    
    Args:
        config: Configuration dictionary
    """
    global MQTT_CONFIG
    
    if 'update_interval' in config:
        MQTT_CONFIG['update_interval'] = max(1, config['update_interval'])
    
    if 'factories' in config:
        MQTT_CONFIG['factories'] = config['factories']
    
    if 'simulation_enabled' in config:
        MQTT_CONFIG['simulation_enabled'] = config['simulation_enabled']

def test_mqtt_connectivity():
    """
    Test MQTT connectivity (simulation)
    
    Returns:
        dict: Connection test results
    """
    # Simulate connectivity test
    test_results = {
        'connection_status': 'connected',
        'latency_ms': random.randint(10, 50),
        'packet_loss': random.uniform(0, 0.01),
        'last_test': datetime.now().isoformat()
    }
    
    return test_results

# Simulation control functions for the dashboard
def get_simulation_controls():
    """
    Get simulation control interface for debugging/testing
    
    Returns:
        dict: Available controls
    """
    return {
        'start_simulation': start_mqtt_simulation,
        'stop_simulation': stop_mqtt_simulation,
        'get_status': get_mqtt_status,
        'test_connectivity': test_mqtt_connectivity,
        'simulate_malfunction': simulate_sensor_malfunction,
        'configure': configure_mqtt_simulation
    }

# Initialize simulation on module import
if __name__ == "__main__":
    # Start simulation if run directly
    start_mqtt_simulation()
    
    try:
        # Keep the simulation running
        while True:
            time.sleep(10)
            status = get_mqtt_status()
            print(f"Simulation status: {status}")
    except KeyboardInterrupt:
        print("Stopping simulation...")
        stop_mqtt_simulation()
