# 📦 Installation & Quick Start Guide

Complete step-by-step guide to get the Traffic & Accident Prediction System up and running.

## System Requirements

- **OS**: Windows, macOS, or Linux
- **Python**: 3.11 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 2GB for dependencies and models
- **Internet**: For initial setup and API calls

## Installation Steps

### 1. Download the System

Download the complete project from GitHub:

```bash
git clone https://github.com/yourusername/traffic-prediction-system.git
cd traffic-prediction-system
```

Or download the ZIP file and extract it.

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Expected Output:**
```
Successfully installed pandas-2.1.0 numpy-1.24.3 scikit-learn-1.3.0 ...
```

### 4. Create Required Directories

```bash
mkdir data models logs
mkdir data/eda_reports
```

### 5. Configure Environment (Optional)

Copy and customize environment variables:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:
- OpenWeather API Key (optional)
- Google Maps API Key (optional)

## Running the System

### Option 1: Complete Pipeline (Recommended First Time)

Trains models and generates all reports:

```bash
python main.py
```

**Duration**: ~2-5 minutes (depending on your system)

**Output**:
- ✅ Raw data collection
- ✅ Data preprocessing and feature engineering
- ✅ EDA visualizations (saved to `data/eda_reports/`)
- ✅ Model training and evaluation
- ✅ Trained models saved to `models/`

### Option 2: Run Backend & Frontend Separately

**Terminal 1 - Start Backend:**
```bash
python backend.py
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Terminal 2 - Start Frontend:**
```bash
streamlit run frontend.py
```

Expected output:
```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### Option 3: Using Docker (Easiest)

```bash
# Build and run all services
docker-compose up --build

# Access:
# - Backend: http://localhost:8000
# - Frontend: http://localhost:8501
# - API Docs: http://localhost:8000/docs
```

## Verification Checklist

### ✅ System Status

1. **Backend Health Check:**
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "models_loaded": true
}
```

2. **Frontend Access:**
Open browser: `http://localhost:8501`

3. **Make a Prediction:**
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "hour": 8,
    "day_of_week": 1,
    "is_weekend": 0,
    "temperature": 15.5,
    "humidity": 65,
    "precipitation": 2.5,
    "visibility": 10.0,
    "wind_speed": 12,
    "weather_condition": "Clear",
    "traffic_density": 45,
    "vehicle_count": 100,
    "average_speed": 50,
    "latitude": 40.7128,
    "longitude": -74.0060
  }'
```

## Usage Examples

### Python Integration

```python
from data_collection import TrafficDataCollector
from data_preprocessing import DataPreprocessor
from model_training import TrafficAccidentModel

# Collect data
collector = TrafficDataCollector()
raw_data = collector.collect_all_data()

# Preprocess
preprocessor = DataPreprocessor()
processed_data = preprocessor.preprocess(raw_data)

# Train models
trainer = TrafficAccidentModel()
trainer.train_baseline_model(X_train, y_train)
trainer.train_advanced_model(X_train, y_train)

# Make prediction
prediction = trainer.make_prediction(features)
print(f"Accident probability: {prediction['accident_probability']:.2%}")
```

### API Integration

```python
import requests

# Make prediction via API
response = requests.post(
    "http://localhost:8000/predict",
    json={
        "hour": 8,
        "day_of_week": 1,
        "is_weekend": 0,
        "temperature": 15.5,
        "humidity": 65,
        "precipitation": 2.5,
        "visibility": 10.0,
        "wind_speed": 12,
        "weather_condition": "Clear",
        "traffic_density": 45,
        "vehicle_count": 100,
        "average_speed": 50,
        "latitude": 40.7128,
        "longitude": -74.0060
    }
)

result = response.json()
print(f"Risk Level: {result['accident_risk_level']}")
print(f"Recommendations: {result['recommendations']}")
```

### JavaScript/Web Integration

```javascript
// Fetch prediction from API
const prediction = await fetch('http://localhost:8000/predict', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    hour: 8,
    day_of_week: 1,
    is_weekend: 0,
    temperature: 15.5,
    humidity: 65,
    precipitation: 2.5,
    visibility: 10.0,
    wind_speed: 12,
    weather_condition: 'Clear',
    traffic_density: 45,
    vehicle_count: 100,
    average_speed: 50,
    latitude: 40.7128,
    longitude: -74.0060
  })
});

const result = await prediction.json();
console.log(`Risk Level: ${result.accident_risk_level}`);
console.log(`Probability: ${(result.accident_probability * 100).toFixed(1)}%`);
```

## File Structure Overview

```
traffic-prediction-system/
├── 📄 README.md                    # Project overview
├── 📄 INSTALLATION_GUIDE.md        # This file
├── 📄 DEPLOYMENT.md                # Deployment instructions
├── 📄 requirements.txt              # Python dependencies
├── 📄 config.json                  # Configuration file
├── 📄 .env.example                 # Environment variables template
│
├── 🔧 main.py                      # Complete training pipeline
├── 🔧 backend.py                   # FastAPI application
├── 🔧 frontend.py                  # Streamlit dashboard
│
├── 📊 data_collection.py           # Data collection module
├── 📊 data_preprocessing.py        # Preprocessing & feature engineering
├── 📊 eda.py                       # Exploratory Data Analysis
├── 📊 model_training.py            # ML model training
│
├── 🐳 Dockerfile                   # Docker image configuration
├── 🐳 docker-compose.yml           # Multi-container setup
├── 📋 Procfile                     # Heroku deployment config
│
├── 📁 data/                        # Data directory
│   ├── raw_traffic_data.csv
│   ├── processed_traffic_data.csv
│   └── eda_reports/                # EDA visualizations
│
├── 📁 models/                      # Trained models
│   ├── baseline_model.pkl
│   ├── advanced_model.pkl
│   └── preprocessor.pkl
│
└── 📁 logs/                        # Application logs
    └── training_report.json
```

## Troubleshooting

### Issue: "Module not found" error

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Reinstall requirements
pip install --force-reinstall -r requirements.txt
```

### Issue: Port already in use

**Solution:**
```bash
# Kill process on port 8000
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

### Issue: Out of memory

**Solution:**
```bash
# Reduce data size in data_collection.py
# Change: n_records=5000 to n_records=1000

# Or increase virtual memory
# Windows: Set up page file
# macOS/Linux: Configure swap
```

### Issue: API not responding

**Solution:**
```bash
# Check backend is running
curl http://localhost:8000/health

# Check logs
tail -f logs/app.log

# Restart backend
python backend.py
```

### Issue: Models not loading

**Solution:**
```bash
# Rebuild models
python main.py

# Check models directory
ls -la models/

# Verify model files exist
python -c "import pickle; pickle.load(open('models/advanced_model.pkl', 'rb'))"
```

## Performance Tips

1. **Faster Training:**
   - Reduce data size in `data_collection.py`
   - Use `--skip-eda` flag for quick runs

2. **Better Predictions:**
   - Provide accurate real-time data
   - Use multiple features for context

3. **Smoother Frontend:**
   - Close unnecessary browser tabs
   - Ensure sufficient system RAM

4. **API Performance:**
   - Enable caching for repeated locations
   - Use batch predictions for bulk operations

## Next Steps

1. ✅ **Installation Complete!** - System is ready to use
2. 📊 **Explore Data** - Check `data/eda_reports/` for insights
3. 🤖 **Try Predictions** - Use frontend or API endpoints
4. 📱 **Integrate** - Connect to your applications
5. 🚀 **Deploy** - Follow `DEPLOYMENT.md` for production

## Getting Help

- 📖 Check `README.md` for detailed documentation
- 📋 Review `DEPLOYMENT.md` for production setup
- 🐛 Open issues on GitHub
- 💬 Email: support@example.com

## Quick Commands Reference

```bash
# Virtual environment
source venv/bin/activate          # Activate (macOS/Linux)
venv\Scripts\activate             # Activate (Windows)
deactivate                        # Deactivate

# Installation
pip install -r requirements.txt   # Install dependencies
pip list                          # List installed packages

# Running services
python main.py                    # Complete pipeline
python backend.py                 # Start backend only
streamlit run frontend.py         # Start frontend only

# Docker
docker-compose up                 # Start all services
docker-compose down               # Stop all services
docker-compose logs -f            # View logs

# Testing
curl http://localhost:8000/health # Health check
curl http://localhost:8501        # Frontend access
```

---

**You're all set! 🎉 Start with `python main.py` or `docker-compose up`**
