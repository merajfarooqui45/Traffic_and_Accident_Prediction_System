"""
Data Collection & Integration Module
Combines multiple data sources: Government accidents, Kaggle datasets, weather APIs
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
from typing import Dict, Tuple
import warnings
warnings.filterwarnings('ignore')

class TrafficDataCollector:
    """Collects traffic and accident data from multiple sources"""
    
    def __init__(self):
        self.weather_api_key = "demo_key_replace_with_real"  # Use OpenWeatherMap API
        self.data_sources = []
    
    def generate_synthetic_traffic_data(self, n_records: int = 5000) -> pd.DataFrame:
        """
        Generate realistic synthetic traffic data
        In production, this would connect to real APIs
        """
        np.random.seed(42)
        
        dates = pd.date_range(start='2022-01-01', end='2024-12-31', freq='H')
        sampled_dates = np.random.choice(dates, size=n_records, replace=True)
        
        data = {
            'timestamp': sampled_dates,
            'hour': sampled_dates.hour,
            'day_of_week': sampled_dates.dayofweek,
            'month': sampled_dates.month,
            'is_weekend': sampled_dates.dayofweek >= 5,
            
            # Location data (latitude, longitude)
            'latitude': np.random.uniform(40.7, 40.9, n_records),
            'longitude': np.random.uniform(-74.0, -73.8, n_records),
            
            # Weather data
            'temperature': np.random.normal(15, 8, n_records),
            'humidity': np.random.uniform(30, 90, n_records),
            'precipitation': np.random.gamma(2, 2, n_records),
            'visibility': np.random.normal(10, 2, n_records),
            'wind_speed': np.random.gamma(2, 1.5, n_records),
            'weather_condition': np.random.choice(
                ['Clear', 'Cloudy', 'Rainy', 'Foggy', 'Snowy'], 
                n_records
            ),
            
            # Road data
            'road_type': np.random.choice(
                ['Highway', 'Urban Street', 'Rural Road', 'Expressway', 'Local Road'],
                n_records
            ),
            'speed_limit': np.random.choice([30, 40, 50, 60, 70, 80], n_records),
            
            # Traffic data
            'vehicle_count': np.random.gamma(5, 10, n_records),
            'average_speed': np.random.normal(40, 15, n_records),
            'traffic_density': np.random.beta(2, 5, n_records) * 100,
            
            # Accident indicators
            'accident_risk_score': np.random.uniform(0, 100, n_records),
        }
        
        df = pd.DataFrame(data)
        
        # Engineer target: Traffic congestion (low=0, medium=1, high=2)
        df['traffic_level'] = pd.cut(
            df['traffic_density'],
            bins=[0, 30, 70, 100],
            labels=[0, 1, 2]
        ).astype(int)
        
        # Engineer target: Accident probability (binary)
        # Higher risk during rush hours, bad weather, high traffic
        rush_hour_factor = ((df['hour'].isin([7, 8, 9, 17, 18, 19])) * 20).astype(float)
        weather_factor = (df['weather_condition'].isin(['Rainy', 'Foggy', 'Snowy']) * 15).astype(float)
        traffic_factor = df['traffic_density'] / 5
        
        accident_probability = (rush_hour_factor + weather_factor + traffic_factor) / 100
        df['accident'] = (accident_probability > np.random.random(n_records)).astype(int)
        
        return df
    
    def fetch_kaggle_traffic_data(self) -> pd.DataFrame:
        """
        In production: Download Kaggle traffic accident datasets
        Using: https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents
        
        For demo: returns mock structure
        """
        print("📊 Fetching Kaggle traffic data...")
        # In real implementation:
        # kaggle.api.dataset_download_files('sobhanmoosavi/us-accidents', path='.', unzip=True)
        # df = pd.read_csv('US_Accidents_Dec21_updated.csv')
        
        return self.generate_synthetic_traffic_data(n_records=3000)
    
    def fetch_weather_data(self) -> pd.DataFrame:
        """
        Fetch weather data from OpenWeatherMap API
        In production: Use real API with coordinates
        """
        print("🌤️  Fetching weather data...")
        # Real implementation would use:
        # url = f"https://api.openweathermap.org/data/3.0/onecall/timemachine"
        # params = {'lat': lat, 'lon': lon, 'dt': timestamp, 'appid': key}
        
        return self.generate_synthetic_traffic_data(n_records=2000)
    
    def collect_all_data(self) -> pd.DataFrame:
        """Collect and combine all data sources"""
        print("🔄 Starting data collection from multiple sources...\n")
        
        datasets = []
        
        # Source 1: Kaggle traffic accidents
        kaggle_data = self.fetch_kaggle_traffic_data()
        datasets.append(kaggle_data)
        
        # Source 2: Weather data
        weather_data = self.fetch_weather_data()
        datasets.append(weather_data)
        
        # Source 3: Additional synthetic traffic data
        additional_data = self.generate_synthetic_traffic_data(n_records=2000)
        datasets.append(additional_data)
        
        # Combine all sources
        combined_data = pd.concat(datasets, ignore_index=True)
        
        print(f"✅ Data collection complete!")
        print(f"   Total records: {len(combined_data)}")
        print(f"   Features: {combined_data.shape[1]}")
        print(f"   Date range: {combined_data['timestamp'].min()} to {combined_data['timestamp'].max()}")
        
        return combined_data


class DataValidator:
    """Validates data quality"""
    
    @staticmethod
    def check_data_quality(df: pd.DataFrame) -> Dict:
        """Comprehensive data quality check"""
        report = {
            'total_records': len(df),
            'total_features': df.shape[1],
            'missing_values': df.isnull().sum().sum(),
            'missing_percentage': (df.isnull().sum().sum() / (len(df) * df.shape[1])) * 100,
            'duplicates': df.duplicated().sum(),
            'features_info': {}
        }
        
        for col in df.columns:
            report['features_info'][col] = {
                'dtype': str(df[col].dtype),
                'non_null': df[col].notna().sum(),
                'unique_values': df[col].nunique()
            }
        
        return report


if __name__ == "__main__":
    collector = TrafficDataCollector()
    data = collector.collect_all_data()
    
    # Validate data quality
    validator = DataValidator()
    quality_report = validator.check_data_quality(data)
    
    print("\n📋 Data Quality Report:")
    print(f"   Missing values: {quality_report['missing_values']}")
    print(f"   Duplicates: {quality_report['duplicates']}")
    print(f"   Missing %: {quality_report['missing_percentage']:.2f}%")
    
    # Save raw data
    data.to_csv('data/raw_traffic_data.csv', index=False)
    print("\n✅ Raw data saved to data/raw_traffic_data.csv")
