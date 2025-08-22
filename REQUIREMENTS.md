# 📋 EcoPulse Requirements & Setup Guide

## 🎯 System Requirements

### Hardware Requirements
- **CPU**: Dual-core processor or better
- **RAM**: Minimum 1GB RAM, 2GB recommended
- **Storage**: At least 100MB free disk space
- **Network**: Internet connection for initial setup

### Software Requirements
- **Python**: Version 3.8 or higher
- **Operating System**: Windows 10+, macOS 10.14+, or Ubuntu 18.04+
- **Web Browser**: Chrome, Firefox, Safari, or Edge (latest versions)

## 📦 Installation Methods

### Method 1: Quick Start (Recommended)
```bash
# 1. Download/clone the project
git clone <repository-url> ecopulse
cd ecopulse

# 2. Install dependencies
pip install streamlit pandas numpy plotly

# 3. Run the application
streamlit run main.py
```

### Method 2: Using setup.py
```bash
# 1. Download/clone the project
cd ecopulse

# 2. Install using setup.py
pip install -e .

# 3. Run the application
python run.py
```

### Method 3: Using requirements.txt
```bash
# 1. Create requirements.txt with:
echo "streamlit>=1.48.0" > requirements.txt
echo "pandas>=2.0.0" >> requirements.txt  
echo "numpy>=1.24.0" >> requirements.txt
echo "plotly>=5.15.0" >> requirements.txt

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
streamlit run main.py
```

## 🔧 Configuration

### Default Configuration
The application works out of the box with these defaults:
- **Port**: 8501 (Streamlit default) or 5000 (Replit)
- **Host**: localhost (local) or 0.0.0.0 (server)
- **Auto-refresh**: Every 3 seconds
- **Data cache**: 5 seconds TTL
- **MQTT simulation**: Enabled with 5-second intervals

### Custom Configuration Options

#### 1. Server Settings
Create `.streamlit/config.toml`:
```toml
[server]
headless = true
address = "0.0.0.0"
port = 5000
```

#### 2. Factory Configuration
Edit `factory_config.json`:
```json
{
  "factory1": {
    "name": "Green Energy Plant",
    "baseline_co2": 400,
    "baseline_no2": 45,
    "baseline_so2": 25,
    "location": "North District"
  }
}
```

#### 3. Alert Thresholds
Modify thresholds in `alerts.py`:
```python
THRESHOLDS = {
    'co2_warning': 450,
    'co2_critical': 500,
    'no2_warning': 50,
    'no2_critical': 80,
    'so2_warning': 30,
    'so2_critical': 50
}
```

## 🚀 Deployment Options

### Local Development
```bash
# Standard local deployment
streamlit run main.py

# With custom port
streamlit run main.py --server.port 8080

# Server mode (accessible from network)
streamlit run main.py --server.address 0.0.0.0
```

### Cloud Deployment

#### Replit (Current Platform)
- Already configured with workflows
- Uses port 5000 automatically
- Includes auto-restart functionality

#### Streamlit Cloud
1. Push code to GitHub repository
2. Connect at [share.streamlit.io](https://share.streamlit.io)
3. Deploy with one click

#### Heroku
Create `Procfile`:
```
web: streamlit run main.py --server.port=$PORT --server.address=0.0.0.0
```

#### AWS/GCP/Azure
- Use Docker container with Python 3.8+
- Install dependencies via pip
- Expose port 8501 or configure custom port
- Set up load balancer if needed

## 🔐 Security Considerations

### Current Implementation (Demo Only)
- ⚠️ Plain text passwords
- ⚠️ Local file storage
- ⚠️ No encryption
- ⚠️ Simple session management

### Production Recommendations
```python
# Use proper authentication
import bcrypt
import jwt
from databases import Database

# Environment variables for secrets
import os
SECRET_KEY = os.getenv('SECRET_KEY')
DATABASE_URL = os.getenv('DATABASE_URL')

# HTTPS/TLS required
# Rate limiting
# Input validation
# SQL injection protection
```

## 📊 Data Sources & Integration

### Current Data Simulation
- **MQTT Simulator**: Generates realistic emission data
- **CSV Storage**: Local file-based data persistence
- **Real-time Updates**: Background thread generates new data every 5 seconds

### Production Integration Options

#### 1. Database Integration
```python
# PostgreSQL example
import psycopg2
conn = psycopg2.connect(
    host="localhost",
    database="ecopulse",
    user="username",
    password="password"
)
```

#### 2. Real MQTT Broker
```python
import paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, rc):
    client.subscribe("factory/+/emissions")

client = mqtt.Client()
client.on_connect = on_connect
client.connect("mqtt.broker.com", 1883, 60)
```

#### 3. API Integration
```python
import requests

def fetch_sensor_data(factory_id):
    response = requests.get(f"https://api.sensors.com/{factory_id}")
    return response.json()
```

## 🧪 Testing & Validation

### Manual Testing Checklist
- [ ] Login with both user types (factory1/password123, admin/admin123)
- [ ] Verify live data updates every 3 seconds
- [ ] Check Impact Score calculations
- [ ] Test alert thresholds
- [ ] Validate forecasting functionality
- [ ] Confirm data export features
- [ ] Test responsive design on mobile

### Performance Testing
```python
# Load testing with multiple users
import concurrent.futures
import requests

def test_user_session():
    # Simulate user interactions
    pass

with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(test_user_session) for _ in range(100)]
```

### Data Validation
```python
# Validate gas concentration ranges
assert 350 <= co2_value <= 600  # Typical industrial range
assert 20 <= no2_value <= 100   # ppb range
assert 10 <= so2_value <= 80    # ppb range
assert 0 <= impact_score <= 100 # EIS range
```

## 🐛 Troubleshooting Guide

### Common Issues & Solutions

#### Issue: "Module not found" errors
```bash
# Solution: Install missing packages
pip install streamlit pandas numpy plotly
```

#### Issue: Port already in use
```bash
# Solution: Use different port
streamlit run main.py --server.port 8502
```

#### Issue: Permission denied
```bash
# Solution: Check file permissions
chmod +x run.py
sudo chown -R $USER:$USER .
```

#### Issue: Live data not updating
```bash
# Solution: Check browser console and restart
# 1. Press F12 to open developer tools
# 2. Look for JavaScript errors
# 3. Hard refresh: Ctrl+F5 or Cmd+Shift+R
# 4. Restart application if needed
```

#### Issue: Slow performance
```bash
# Solutions:
# 1. Reduce auto-refresh interval
# 2. Clear browser cache
# 3. Check system resources
# 4. Disable other applications
```

### Debug Mode
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Streamlit debug mode
streamlit run main.py --logger.level=debug
```

## 📈 Monitoring & Maintenance

### Log Files
- **Streamlit logs**: Check terminal output
- **Application logs**: Custom logging in each module
- **Error tracking**: Browser console for frontend issues

### Performance Monitoring
```python
import time
import psutil

def monitor_performance():
    cpu_percent = psutil.cpu_percent()
    memory_info = psutil.virtual_memory()
    return {
        'cpu': cpu_percent,
        'memory': memory_info.percent,
        'timestamp': time.time()
    }
```

### Backup & Recovery
```bash
# Backup data files
cp gas_data.csv gas_data_backup_$(date +%Y%m%d).csv
cp factory_config.json factory_config_backup_$(date +%Y%m%d).json

# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p backups/$DATE
cp *.csv *.json backups/$DATE/
```

## 🔄 Updates & Upgrades

### Version Management
```bash
# Check current versions
pip freeze | grep streamlit
pip freeze | grep pandas

# Update packages
pip install --upgrade streamlit pandas numpy plotly

# Verify compatibility
python -c "import streamlit; print(streamlit.__version__)"
```

### Migration Guide
When upgrading from older versions:
1. Backup current data files
2. Update dependencies
3. Test functionality
4. Update configuration files if needed
5. Deploy with minimal downtime

## 📞 Support & Documentation

### Getting Help
1. **README.md**: Basic setup and usage
2. **This file**: Detailed requirements and troubleshooting  
3. **Code comments**: Inline documentation in source files
4. **Streamlit docs**: [docs.streamlit.io](https://docs.streamlit.io)

### Reporting Issues
When reporting problems, include:
- Operating system and Python version
- Complete error messages
- Steps to reproduce the issue
- Screenshots if relevant
- Browser and version (for UI issues)

---

**✅ System Status: Ready for deployment with all requirements satisfied**