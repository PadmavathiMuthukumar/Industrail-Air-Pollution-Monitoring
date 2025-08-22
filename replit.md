# EcoPulse Air Quality Monitoring Dashboard

## Overview

EcoPulse is a Streamlit-based air quality monitoring dashboard that tracks industrial emissions from multiple factories. The system monitors CO₂, NO₂, and SO₂ concentrations, combining them into a comprehensive EcoPulse Impact Score (EIS) ranging from 0-100. The application features role-based access control, real-time data simulation, predictive forecasting, and interactive scenario analysis for emission reduction planning.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Streamlit Framework**: Single-page application with role-based dashboard views
- **Interactive Components**: Real-time charts using Plotly, impact score gauges, forecast sliders, and alert notifications
- **Responsive Layout**: Wide layout with expandable sidebar for navigation and controls
- **Session Management**: Streamlit session state handles authentication, user roles, and application state

### Backend Architecture
- **Modular Design**: Separated concerns across multiple Python modules:
  - `dashboard.py`: Main UI controller and view rendering
  - `auth.py`: Authentication and user management
  - `data_handler.py`: Data processing, caching, and CSV operations
  - `impact_score.py`: Air quality scoring algorithm and visualization
  - `forecasting.py`: Emission prediction and scenario modeling
  - `alerts.py`: Threshold monitoring and notification system
  - `ingest.py`: Simulated MQTT data feed for real-time updates

### Data Storage Solutions
- **CSV-based Storage**: Primary data stored in `gas_data.csv` with timestamp-indexed emission readings
- **JSON Configuration**: Factory metadata in `factory_config.json` and user credentials in `user_credentials.json`
- **Streamlit Caching**: 60-second TTL caching for data loading optimization
- **In-memory Processing**: Pandas DataFrames for real-time data manipulation

### Authentication and Authorization
- **Simple Credential System**: JSON-based user storage with plaintext passwords (demo purposes)
- **Role-based Access Control**: Two primary roles:
  - Factory operators: Access only their own facility data
  - Government officials: View all factories and system-wide analytics
- **Session-based Authentication**: Streamlit session state maintains login status and user context

### Real-time Data Simulation
- **MQTT Simulation**: Background thread generates realistic emission data every 5 seconds
- **Pattern-based Generation**: Simulates daily operational cycles, weekend variations, and seasonal trends
- **Factory-specific Parameters**: Each facility has unique baseline emissions and operational characteristics

### Air Quality Scoring System
- **EcoPulse Impact Score (EIS)**: Proprietary algorithm combining three gas measurements into 0-100 score
- **Threshold-based Calculation**: Good (0-30), Moderate (30-60), Poor (60-85), Critical (85-100) ranges
- **Visual Representation**: Color-coded gauges and progress bars for immediate impact assessment

### Forecasting and Scenario Analysis
- **Trend-based Predictions**: 24-48 hour forecasts using historical pattern analysis
- **Interactive Scenarios**: Slider controls for simulating emission reduction strategies
- **Impact Visualization**: Dynamic charts showing predicted air quality improvements

### Alert and Monitoring System
- **Threshold Monitoring**: Configurable warning and critical levels for each gas type
- **Real-time Notifications**: Immediate alerts when readings exceed safe limits
- **Impact Score Alerts**: Notifications when overall air quality score reaches concerning levels

## External Dependencies

### Core Framework Dependencies
- **Streamlit**: Web application framework for dashboard interface
- **Pandas**: Data manipulation and analysis for CSV processing
- **NumPy**: Numerical computations for forecasting algorithms
- **Plotly**: Interactive charting library for real-time visualizations

### Data Processing Libraries
- **JSON**: Configuration file handling for factory metadata and user credentials
- **CSV**: Data persistence for emission readings and historical data
- **DateTime/Timedelta**: Timestamp management for time-series data processing

### System Dependencies
- **Threading**: Background MQTT simulation without blocking main UI
- **Hashlib**: Basic password hashing (demonstration purposes only)
- **Pathlib**: Cross-platform file path handling for Replit compatibility
- **Time/Random**: Data generation utilities for realistic emission simulation

### Development Environment
- **Replit Platform**: Cloud-based development and hosting environment
- **Python 3.x**: Runtime environment with standard library modules
- **Port Configuration**: Streamlit default port handling for web interface access

Note: The current implementation uses local file storage and simple authentication suitable for demonstration. Production deployment would require proper database integration, secure authentication, and external data source connections.