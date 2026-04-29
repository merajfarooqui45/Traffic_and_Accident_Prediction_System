"""
Data Preprocessing & Feature Engineering Module
Handles missing values, encoding, normalization, and feature creation
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from typing import Tuple, Dict
import warnings
warnings.filterwarnings('ignore')

class DataPreprocessor:
    """Preprocesses and engineers features for traffic prediction"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = None
    
    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values intelligently"""
        print("🧹 Handling missing values...")
        
        # Numeric columns: fill with median
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].median(), inplace=True)
        
        # Categorical columns: fill with mode
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].mode()[0], inplace=True)
        
        print(f"   ✅ Missing values handled")
        return df
    
    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate records"""
        print("🔄 Removing duplicates...")
        initial_count = len(df)
        df = df.drop_duplicates()
        removed = initial_count - len(df)
        print(f"   ✅ Removed {removed} duplicate records")
        return df
    
    def remove_outliers(self, df: pd.DataFrame, columns: list = None, threshold: float = 3.0) -> pd.DataFrame:
        """Remove outliers using IQR method"""
        print("🎯 Removing outliers...")
        
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns
        
        for col in columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            
            initial_count = len(df)
            df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
            removed = initial_count - len(df)
            
            if removed > 0:
                print(f"   ✅ Removed {removed} outliers from {col}")
        
        return df
    
    def encode_categorical_features(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """Encode categorical variables"""
        print("🏷️  Encoding categorical features...")
        
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        for col in categorical_cols:
            if col == 'timestamp':
                continue
            
            if fit:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
            else:
                if col in self.label_encoders:
                    le = self.label_encoders[col]
                    df[col] = le.transform(df[col].astype(str))
        
        print(f"   ✅ Encoded {len(categorical_cols)} categorical features")
        return df
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create intelligent feature engineering"""
        print("⚙️  Engineering features...")
        
        # Ensure timestamp is datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Time-based features
        if 'hour' not in df.columns and 'timestamp' in df.columns:
            df['hour'] = df['timestamp'].dt.hour
        if 'day_of_week' not in df.columns and 'timestamp' in df.columns:
            df['day_of_week'] = df['timestamp'].dt.dayofweek
        if 'month' not in df.columns and 'timestamp' in df.columns:
            df['month'] = df['timestamp'].dt.month
        
        # Rush hour flag (7-9 AM and 5-7 PM)
        df['is_rush_hour'] = df['hour'].isin([7, 8, 9, 17, 18, 19]).astype(int)
        
        # Peak hours (morning vs evening)
        df['is_morning_peak'] = df['hour'].isin([7, 8, 9]).astype(int)
        df['is_evening_peak'] = df['hour'].isin([17, 18, 19]).astype(int)
        
        # Weekend flag
        if 'is_weekend' not in df.columns:
            df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        # Weather severity score (0-10)
        weather_severity = {
            'Clear': 1,
            'Cloudy': 2,
            'Rainy': 7,
            'Foggy': 8,
            'Snowy': 9
        }
        if 'weather_condition' in df.columns:
            df['weather_severity'] = df['weather_condition'].map(weather_severity).fillna(1)
        
        # Road risk factor based on type
        road_risk = {
            'Highway': 2,
            'Urban Street': 5,
            'Rural Road': 4,
            'Expressway': 3,
            'Local Road': 4
        }
        if 'road_type' in df.columns:
            df['road_risk_factor'] = df['road_type'].map(road_risk).fillna(3)
        
        # Combined risk score
        risk_components = []
        if 'is_rush_hour' in df.columns:
            risk_components.append(df['is_rush_hour'] * 2)
        if 'weather_severity' in df.columns:
            risk_components.append(df['weather_severity'])
        if 'traffic_density' in df.columns:
            risk_components.append(df['traffic_density'] / 10)
        
        if risk_components:
            df['combined_risk_score'] = sum(risk_components) / len(risk_components)
        
        # Speed deviation from limit
        if 'average_speed' in df.columns and 'speed_limit' in df.columns:
            df['speed_deviation'] = df['average_speed'] - df['speed_limit']
        
        # Traffic intensity levels
        if 'vehicle_count' in df.columns:
            df['vehicle_count_bin'] = pd.qcut(df['vehicle_count'], q=4, labels=[0, 1, 2, 3], duplicates='drop')
        
        print(f"   ✅ Created {df.shape[1] - len(df.columns) + len(df.columns)} feature engineering features")
        return df
    
    def normalize_features(self, df: pd.DataFrame, fit: bool = True, 
                          exclude_cols: list = None) -> pd.DataFrame:
        """Normalize numerical features"""
        print("📊 Normalizing features...")
        
        if exclude_cols is None:
            exclude_cols = ['accident', 'traffic_level', 'timestamp']
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        cols_to_normalize = [col for col in numeric_cols if col not in exclude_cols]
        
        if fit:
            df[cols_to_normalize] = self.scaler.fit_transform(df[cols_to_normalize])
        else:
            df[cols_to_normalize] = self.scaler.transform(df[cols_to_normalize])
        
        print(f"   ✅ Normalized {len(cols_to_normalize)} features")
        return df
    
    def preprocess(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """Complete preprocessing pipeline"""
        print("\n" + "="*60)
        print("🔧 STARTING DATA PREPROCESSING PIPELINE")
        print("="*60 + "\n")
        
        # Step 1: Handle missing values
        df = self.handle_missing_values(df)
        
        # Step 2: Remove duplicates
        df = self.remove_duplicates(df)
        
        # Step 3: Remove outliers
        df = self.remove_outliers(df)
        
        # Step 4: Engineer features
        df = self.engineer_features(df)
        
        # Step 5: Encode categorical features
        df = self.encode_categorical_features(df, fit=fit)
        
        # Step 6: Normalize features
        df = self.normalize_features(df, fit=fit)
        
        print("\n" + "="*60)
        print("✅ DATA PREPROCESSING COMPLETE")
        print("="*60)
        print(f"Final dataset shape: {df.shape}")
        print(f"Final features: {list(df.columns)}\n")
        
        self.feature_names = df.columns.tolist()
        return df
    
    def prepare_train_test_split(self, df: pd.DataFrame, target_col: str = 'accident',
                                test_size: float = 0.2, random_state: int = 42) -> Tuple:
        """Split data into train and test sets"""
        print(f"\n📂 Splitting data ({100-test_size*100:.0f}% train, {test_size*100:.0f}% test)...")
        
        # Separate features and target
        if target_col in df.columns:
            X = df.drop(columns=[target_col, 'timestamp'], errors='ignore')
            y = df[target_col]
        else:
            X = df.drop(columns=['timestamp'], errors='ignore')
            y = None
        
        if y is not None:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=random_state, stratify=y
            )
        else:
            X_train, X_test = train_test_split(
                X, test_size=test_size, random_state=random_state
            )
            y_train, y_test = None, None
        
        print(f"   ✅ Training set: {X_train.shape}")
        print(f"   ✅ Test set: {X_test.shape}")
        
        if y is not None:
            return X_train, X_test, y_train, y_test
        else:
            return X_train, X_test


if __name__ == "__main__":
    from data_collection import TrafficDataCollector
    
    # Collect data
    collector = TrafficDataCollector()
    raw_data = collector.collect_all_data()
    
    # Preprocess
    preprocessor = DataPreprocessor()
    processed_data = preprocessor.preprocess(raw_data)
    
    # Split
    X_train, X_test, y_train, y_test = preprocessor.prepare_train_test_split(
        processed_data, target_col='accident'
    )
    
    # Save processed data
    processed_data.to_csv('data/processed_traffic_data.csv', index=False)
    print("✅ Processed data saved to data/processed_traffic_data.csv")
