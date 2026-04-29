"""
FastAPI Backend for Traffic & Accident Prediction System
Provides REST API endpoints for predictions and analysis
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import numpy as np
import pandas as pd
import pickle
import os
from datetime import datetime
import uvicorn

# Initialize FastAPI app
app = FastAPI(
    title="Traffic & Accident Prediction API",
    description="Real-time traffic congestion and accident risk prediction system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Models ====================

class PredictionRequest(BaseModel):
    """Request model for predictions"""
    hour: int = Field(..., ge=0, le=23, description="Hour of day (0-23)")
    day_of_week: int = Field(..., ge=0, le=6, description="Day of week (0=Monday, 6=Sunday)")
    is_weekend: int = Field(..., ge=0, le=1, description="Is weekend (0/1)")
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Humidity percentage")
    precipitation: float = Field(..., ge=0, description="Precipitation amount")
    visibility: float = Field(..., ge=0, description="Visibility in km")
    wind_speed: float = Field(..., ge=0, description="Wind speed in km/h")
    weather_condition: str = Field(..., description="Weather (Clear/Cloudy/Rainy/Foggy/Snowy)")
    traffic_density: float = Field(..., ge=0, le=100, description="Traffic density 0-100")
    vehicle_count: float = Field(..., ge=0, description="Number of vehicles")
    average_speed: float = Field(..., ge=0, description="Average speed in km/h")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude")


class PredictionResponse(BaseModel):
    """Response model for predictions"""
    accident_probability: float
    accident_risk_level: str  # "Low", "Medium", "High"
    traffic_level: str  # "Low", "Medium", "High"
    recommendations: List[str]
    risk_factors: Dict[str, str]
    timestamp: str


class BatchPredictionRequest(BaseModel):
    """Batch prediction request"""
    predictions: List[PredictionRequest]


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    models_loaded: bool


# ==================== Model Loading ====================

def load_models():
    """Load trained models"""
    models = {}
    try:
        if os.path.exists('models/advanced_model.pkl'):
            with open('models/advanced_model.pkl', 'rb') as f:
                models['advanced'] = pickle.load(f)
        if os.path.exists('models/baseline_model.pkl'):
            with open('models/baseline_model.pkl', 'rb') as f:
                models['baseline'] = pickle.load(f)
    except Exception as e:
        print(f"Error loading models: {e}")
    
    return models


def load_preprocessor():
    """Load data preprocessor"""
    try:
        if os.path.exists('models/preprocessor.pkl'):
            with open('models/preprocessor.pkl', 'rb') as f:
                return pickle.load(f)
    except Exception as e:
        print(f"Error loading preprocessor: {e}")
    return None


# Load models on startup
models = load_models()
preprocessor = load_preprocessor()

# ==================== Helper Functions ====================

def encode_weather(weather: str) -> int:
    """Encode weather condition"""
    weather_map = {
        'Clear': 0,
        'Cloudy': 1,
        'Rainy': 2,
        'Foggy': 3,
        'Snowy': 4
    }
    return weather_map.get(weather, 0)


def get_risk_level(probability: float) -> str:
    """Convert probability to risk level"""
    if probability < 0.3:
        return "Low"
    elif probability < 0.7:
        return "Medium"
    else:
        return "High"


def get_traffic_level(density: float) -> str:
    """Convert traffic density to level"""
    if density < 30:
        return "Low"
    elif density < 70:
        return "Medium"
    else:
        return "High"


def analyze_risk_factors(request: PredictionRequest) -> Dict[str, str]:
    """Analyze and explain risk factors"""
    factors = {}
    
    # Rush hour check
    if request.hour in [7, 8, 9, 17, 18, 19]:
        factors['Rush Hour'] = "Peak traffic hours detected"
    
    # Weather
    if request.weather_condition in ['Rainy', 'Foggy', 'Snowy']:
        factors['Poor Weather'] = f"{request.weather_condition} conditions increase accident risk"
    
    # Traffic
    if request.traffic_density > 70:
        factors['High Traffic'] = "Heavy congestion detected"
    
    # Visibility
    if request.visibility < 5:
        factors['Low Visibility'] = f"Visibility: {request.visibility}km"
    
    # Speed
    if request.average_speed > 80:
        factors['High Speed'] = "Speeding detected"
    
    # Weekend
    if request.day_of_week >= 5:
        factors['Weekend'] = "Weekend driving patterns"
    
    return factors if factors else {'Status': 'Low risk conditions'}


def generate_recommendations(accident_prob: float, traffic_density: float,
                           request: PredictionRequest) -> List[str]:
    """Generate safety recommendations"""
    recommendations = []
    
    if accident_prob > 0.7:
        recommendations.append("⚠️ High accident risk - Consider avoiding this route")
        recommendations.append("🚗 Reduce speed and maintain safe distance")
    elif accident_prob > 0.4:
        recommendations.append("⚡ Moderate accident risk - Drive cautiously")
        recommendations.append("👁️ Increase alertness and focus")
    
    if traffic_density > 80:
        recommendations.append("🚧 Heavy traffic - Allow extra travel time")
        recommendations.append("📍 Consider alternative routes")
    
    if request.weather_condition in ['Rainy', 'Snowy']:
        recommendations.append("🌧️ Adjust driving for wet/slippery conditions")
        recommendations.append("💡 Use headlights and reduce speed")
    
    if request.hour in [7, 8, 9, 17, 18, 19]:
        recommendations.append("⏰ Peak hours - Plan departure earlier")
    
    if not recommendations:
        recommendations.append("✅ Safe driving conditions - Standard precautions recommended")
    
    return recommendations


def prepare_features(request: PredictionRequest) -> np.ndarray:
    """Prepare features for model prediction"""
    features = np.array([
        request.hour,
        request.day_of_week,
        request.is_weekend,
        request.temperature,
        request.humidity,
        request.precipitation,
        request.visibility,
        request.wind_speed,
        encode_weather(request.weather_condition),
        request.traffic_density,
        request.vehicle_count,
        request.average_speed,
        request.latitude,
        request.longitude,
    ]).reshape(1, -1)
    
    return features


# ==================== API Endpoints ====================

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        models_loaded=len(models) > 0
    )


@app.post("/predict", response_model=PredictionResponse)
async def predict_accident_risk(request: PredictionRequest):
    """
    Predict accident risk for given conditions
    
    Returns:
    - accident_probability: Risk score 0-1
    - accident_risk_level: Low/Medium/High
    - traffic_level: Low/Medium/High
    - recommendations: List of safety tips
    - risk_factors: Explanation of contributing factors
    """
    
    if 'advanced' not in models:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Prepare features
        features = prepare_features(request)
        
        # Make prediction
        model = models['advanced']
        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0][1]
        
        # Analyze risk factors and generate recommendations
        risk_factors = analyze_risk_factors(request)
        recommendations = generate_recommendations(
            probability, request.traffic_density, request
        )
        
        return PredictionResponse(
            accident_probability=float(probability),
            accident_risk_level=get_risk_level(probability),
            traffic_level=get_traffic_level(request.traffic_density),
            recommendations=recommendations,
            risk_factors=risk_factors,
            timestamp=datetime.now().isoformat()
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")


@app.post("/batch-predict")
async def batch_predict(request: BatchPredictionRequest):
    """Batch prediction endpoint"""
    
    if 'advanced' not in models:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    results = []
    
    for pred_request in request.predictions:
        try:
            features = prepare_features(pred_request)
            model = models['advanced']
            probability = model.predict_proba(features)[0][1]
            
            results.append({
                'latitude': pred_request.latitude,
                'longitude': pred_request.longitude,
                'accident_probability': float(probability),
                'risk_level': get_risk_level(probability),
                'traffic_level': get_traffic_level(pred_request.traffic_density)
            })
        except Exception as e:
            results.append({
                'error': str(e)
            })
    
    return {'predictions': results}


@app.get("/model-info")
async def model_info():
    """Get information about loaded models"""
    return {
        'advanced_model_loaded': 'advanced' in models,
        'baseline_model_loaded': 'baseline' in models,
        'timestamp': datetime.now().isoformat()
    }


@app.get("/risk-zones")
async def get_risk_zones():
    """
    Get pre-computed risk zones (hotspots)
    In production, this would query a database or cache
    """
    return {
        'high_risk_zones': [
            {
                'latitude': 40.7580,
                'longitude': -73.9855,
                'name': 'Times Square',
                'risk_level': 'High',
                'accident_frequency': 'Very High'
            },
            {
                'latitude': 40.7614,
                'longitude': -73.9776,
                'name': 'Grand Central',
                'risk_level': 'High',
                'accident_frequency': 'High'
            }
        ],
        'medium_risk_zones': [
            {
                'latitude': 40.7505,
                'longitude': -73.9972,
                'name': 'Central Park South',
                'risk_level': 'Medium',
                'accident_frequency': 'Medium'
            }
        ]
    }


@app.get("/traffic-stats")
async def traffic_statistics():
    """Get traffic statistics"""
    return {
        'average_congestion': 0.45,
        'peak_hours': [8, 9, 17, 18, 19],
        'safest_hours': [2, 3, 4, 5],
        'weather_impact': {
            'Clear': 'Low',
            'Rainy': 'High',
            'Snowy': 'Very High'
        }
    }


# ==================== Main ====================

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True
    )
