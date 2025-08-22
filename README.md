# 🌱 EcoPulse - Live Air Quality Monitoring Dashboard

A comprehensive, live-updating Streamlit-based air quality monitoring system with role-based dashboards, real-time data feeds, and intelligent recommendations.

## ✨ Features

### 🔴 Live Real-Time Updates
- **Continuously updating Impact Score** - Updates every 3 seconds automatically
- **Live gas concentration charts** (CO₂, NO₂, SO₂) with trend analysis
- **Real-time alerts** and threshold monitoring
- **Auto-refresh controls** with customizable intervals

### 👥 Role-Based Dashboards
- **Factory Dashboard**: Live monitoring for individual factories with recommendations
- **Government Dashboard**: System-wide oversight of all factories with compliance tracking

### 📊 Advanced Analytics
- **EcoPulse Impact Score (EIS)**: Proprietary 0-100 air quality rating system
- **Interactive forecasting** with emission reduction scenarios
- **Moving averages** and trend predictions
- **Color-coded alerts** (Green/Yellow/Orange/Red)

### 💡 Smart Recommendations
- **Live recommendations** based on current gas levels
- **Actionable emission reduction strategies**
- **Expected impact predictions**
- **Implementation tracking**

### 🎯 Unique Features
- **Multi-factory comparison** views
- **Historical trend analysis**
- **Compliance violation tracking**
- **Data freshness indicators**
- **Portable deployment** (works on any system)

## 🚀 Quick Start

### Local Installation

1. **Clone or download** this project to your local machine
2. **Install dependencies**:
   ```bash
   pip install streamlit pandas numpy plotly
   ```
3. **Run the application**:
   ```bash
   streamlit run main.py
   ```
4. **Open your browser** and go to `http://localhost:8501`

### Demo Credentials

- **Factory User**: `factory1` / `password123`
- **Government User**: `admin` / `admin123`

## 📁 Project Structure

```
ecopulse/
├── main.py                 # Application entry point
├── dashboard.py            # Main dashboard UI and navigation
├── live_dashboard.py       # Live updating components and auto-refresh
├── auth.py                 # User authentication and role management
├── impact_score.py         # EcoPulse Impact Score calculation and gauges
├── forecasting.py          # Emission forecasting and scenario analysis
├── alerts.py               # Alert system and threshold monitoring
├── data_handler.py         # Data loading, caching, and CSV operations
├── ingest.py              # MQTT simulation for real-time data feeds
├── gas_data.csv           # Sample emission data (auto-generated)
├── factory_config.json    # Factory configuration settings
├── user_credentials.json  # User authentication data
└── README.md              # This file
```

## ⚙️ System Requirements

- **Python**: 3.8 or higher
- **Memory**: 512MB RAM minimum
- **Storage**: 50MB free space
- **OS**: Windows, macOS, or Linux

## 🔧 Configuration

### Auto-Refresh Settings
- Default refresh interval: 3 seconds
- Adjustable via sidebar controls (1-10 seconds)
- Can be disabled for manual control

### Factory Configuration
Edit `factory_config.json` to modify:
- Factory names and parameters
- Baseline emission levels
- Alert thresholds

### Alert Thresholds
Default thresholds (configurable in alerts.py):
- CO₂: 450 ppm (warning), 500 ppm (critical)
- NO₂: 50 ppb (warning), 80 ppb (critical)  
- SO₂: 30 ppb (warning), 50 ppb (critical)
- Impact Score: 70 (warning), 85 (critical)

## 📈 Using the Dashboard

### Factory Dashboard
1. Login with factory credentials
2. View live gas concentrations and Impact Score
3. Monitor real-time alerts and recommendations
4. Use forecasting tools for emission planning
5. Track improvement progress

### Government Dashboard  
1. Login with government credentials
2. Monitor all factories simultaneously
3. View system-wide alerts and violations
4. Compare factory performance
5. Access compliance reports

## 🛠️ Technical Details

### Live Update Mechanism
- Uses Streamlit's `st.rerun()` for automatic refresh
- Background MQTT simulation generates realistic data
- Caching optimized for performance (60-second TTL)
- Thread-safe data updates

### Data Simulation
- Realistic daily/seasonal patterns
- Factory-specific baseline parameters
- Random variations and events
- Time-series data with proper indexing

### Performance Optimization
- Streamlit caching for data loading
- Efficient pandas operations
- Minimal memory footprint
- Responsive UI design

## 🔒 Security Notes

This is a demonstration system with simplified authentication:
- Plaintext passwords (not for production)
- Local file storage (not for production)
- No encryption (not for production)

For production deployment, implement:
- Secure database storage
- Encrypted authentication
- HTTPS/TLS connections
- Role-based access control

## 🐛 Troubleshooting

### Common Issues

**Application won't start**:
- Verify Python version (3.8+)
- Install all dependencies: `pip install streamlit pandas numpy plotly`
- Check file permissions

**No data showing**:
- Wait 5-10 seconds for MQTT simulation to start
- Check browser console for errors
- Refresh the page manually

**Slow performance**:
- Reduce auto-refresh interval
- Close other browser tabs
- Check available system memory

### Support

For issues or questions:
1. Check this README file
2. Verify system requirements
3. Test with demo credentials
4. Check browser console for errors

## 📄 License

This project is for demonstration purposes. Modify and use as needed for your air quality monitoring requirements.

---

**Built with ❤️ using Streamlit, Pandas, NumPy, and Plotly**