"""
Exploratory Data Analysis (EDA) Module
Comprehensive visualizations and statistical analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict
import warnings
warnings.filterwarnings('ignore')

class ExploratoryDataAnalysis:
    """Comprehensive EDA for traffic and accident data"""
    
    def __init__(self, output_dir: str = 'data/eda_reports'):
        self.output_dir = output_dir
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        sns.set_style("darkgrid")
        plt.rcParams['figure.figsize'] = (14, 8)
    
    def analyze_target_distribution(self, df: pd.DataFrame):
        """Analyze target variable distributions"""
        print("\n📊 Analyzing Target Distribution...")
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Accident distribution
        if 'accident' in df.columns:
            accident_counts = df['accident'].value_counts()
            axes[0].bar(['No Accident', 'Accident'], accident_counts.values, 
                       color=['#2ecc71', '#e74c3c'], alpha=0.7, edgecolor='black')
            axes[0].set_title('Accident Distribution', fontsize=14, fontweight='bold')
            axes[0].set_ylabel('Count')
            for i, v in enumerate(accident_counts.values):
                axes[0].text(i, v + 10, str(v), ha='center', fontweight='bold')
        
        # Traffic level distribution
        if 'traffic_level' in df.columns:
            traffic_counts = df['traffic_level'].value_counts().sort_index()
            colors = ['#2ecc71', '#f39c12', '#e74c3c']
            axes[1].bar(['Low', 'Medium', 'High'], 
                       [traffic_counts.get(i, 0) for i in range(3)],
                       color=colors, alpha=0.7, edgecolor='black')
            axes[1].set_title('Traffic Level Distribution', fontsize=14, fontweight='bold')
            axes[1].set_ylabel('Count')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/01_target_distribution.png', dpi=300, bbox_inches='tight')
        print("   ✅ Target distribution analysis saved")
        plt.close()
    
    def analyze_temporal_patterns(self, df: pd.DataFrame):
        """Analyze temporal patterns"""
        print("\n⏰ Analyzing Temporal Patterns...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        
        # Accidents by hour
        if 'hour' in df.columns and 'accident' in df.columns:
            hourly_accidents = df.groupby('hour')['accident'].agg(['sum', 'count', 'mean'])
            axes[0, 0].plot(hourly_accidents.index, hourly_accidents['mean'] * 100, 
                           marker='o', linewidth=2, color='#e74c3c')
            axes[0, 0].fill_between(hourly_accidents.index, 
                                   hourly_accidents['mean'] * 100, alpha=0.3, color='#e74c3c')
            axes[0, 0].set_title('Accident Rate by Hour of Day', fontsize=12, fontweight='bold')
            axes[0, 0].set_xlabel('Hour')
            axes[0, 0].set_ylabel('Accident Rate (%)')
            axes[0, 0].grid(True, alpha=0.3)
        
        # Traffic by hour
        if 'hour' in df.columns and 'traffic_density' in df.columns:
            hourly_traffic = df.groupby('hour')['traffic_density'].mean()
            axes[0, 1].bar(hourly_traffic.index, hourly_traffic.values, 
                          color='#3498db', alpha=0.7, edgecolor='black')
            axes[0, 1].set_title('Traffic Density by Hour', fontsize=12, fontweight='bold')
            axes[0, 1].set_xlabel('Hour')
            axes[0, 1].set_ylabel('Avg Traffic Density')
        
        # Accidents by day of week
        if 'day_of_week' in df.columns and 'accident' in df.columns:
            daily_accidents = df.groupby('day_of_week')['accident'].mean() * 100
            days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            colors = ['#3498db'] * 5 + ['#f39c12', '#f39c12']
            axes[1, 0].bar(range(7), [daily_accidents.get(i, 0) for i in range(7)],
                          color=colors, alpha=0.7, edgecolor='black')
            axes[1, 0].set_title('Accident Rate by Day of Week', fontsize=12, fontweight='bold')
            axes[1, 0].set_xticks(range(7))
            axes[1, 0].set_xticklabels(days)
            axes[1, 0].set_ylabel('Accident Rate (%)')
        
        # Rush hour vs non-rush hour
        if 'is_rush_hour' in df.columns and 'accident' in df.columns:
            rush_hour_data = df.groupby('is_rush_hour')['accident'].agg(['sum', 'count', 'mean'])
            rush_hour_rates = [rush_hour_data.loc[0, 'mean'] * 100, 
                              rush_hour_data.loc[1, 'mean'] * 100]
            axes[1, 1].bar(['Non-Rush Hour', 'Rush Hour'], rush_hour_rates,
                          color=['#2ecc71', '#e74c3c'], alpha=0.7, edgecolor='black')
            axes[1, 1].set_title('Accident Rate: Rush Hour vs Non-Rush Hour', 
                                fontsize=12, fontweight='bold')
            axes[1, 1].set_ylabel('Accident Rate (%)')
            for i, v in enumerate(rush_hour_rates):
                axes[1, 1].text(i, v + 1, f'{v:.1f}%', ha='center', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/02_temporal_patterns.png', dpi=300, bbox_inches='tight')
        print("   ✅ Temporal patterns analysis saved")
        plt.close()
    
    def analyze_weather_impact(self, df: pd.DataFrame):
        """Analyze weather impact on accidents"""
        print("\n🌤️  Analyzing Weather Impact...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        
        # Weather condition impact
        if 'weather_condition' in df.columns and 'accident' in df.columns:
            weather_accidents = df.groupby('weather_condition')['accident'].agg(['sum', 'count', 'mean'])
            if len(weather_accidents) > 0:
                weather_accidents['mean'] = weather_accidents['mean'] * 100
                axes[0, 0].bar(range(len(weather_accidents)), weather_accidents['mean'].values,
                              color=['#2ecc71', '#95a5a6', '#3498db', '#9b59b6', '#e74c3c'],
                              alpha=0.7, edgecolor='black')
                axes[0, 0].set_xticks(range(len(weather_accidents)))
                axes[0, 0].set_xticklabels(weather_accidents.index, rotation=45, ha='right')
                axes[0, 0].set_title('Accident Rate by Weather Condition', fontsize=12, fontweight='bold')
                axes[0, 0].set_ylabel('Accident Rate (%)')
        
        # Temperature impact
        if 'temperature' in df.columns and 'accident' in df.columns:
            temp_bins = pd.cut(df['temperature'], bins=6)
            temp_accidents = df.groupby(temp_bins)['accident'].mean() * 100
            axes[0, 1].plot(range(len(temp_accidents)), temp_accidents.values, 
                           marker='o', linewidth=2, color='#e67e22', markersize=8)
            axes[0, 1].set_title('Accident Rate by Temperature Range', fontsize=12, fontweight='bold')
            axes[0, 1].set_xlabel('Temperature Range')
            axes[0, 1].set_ylabel('Accident Rate (%)')
            axes[0, 1].grid(True, alpha=0.3)
        
        # Precipitation impact
        if 'precipitation' in df.columns and 'accident' in df.columns:
            precip_bins = pd.cut(df['precipitation'], bins=5)
            precip_accidents = df.groupby(precip_bins)['accident'].mean() * 100
            axes[1, 0].bar(range(len(precip_accidents)), precip_accidents.values,
                          color='#3498db', alpha=0.7, edgecolor='black')
            axes[1, 0].set_title('Accident Rate by Precipitation Level', fontsize=12, fontweight='bold')
            axes[1, 0].set_ylabel('Accident Rate (%)')
        
        # Visibility impact
        if 'visibility' in df.columns and 'accident' in df.columns:
            vis_bins = pd.cut(df['visibility'], bins=5)
            vis_accidents = df.groupby(vis_bins)['accident'].mean() * 100
            axes[1, 1].plot(range(len(vis_accidents)), vis_accidents.values,
                           marker='s', linewidth=2, color='#9b59b6', markersize=8)
            axes[1, 1].set_title('Accident Rate by Visibility', fontsize=12, fontweight='bold')
            axes[1, 1].set_xlabel('Visibility Range')
            axes[1, 1].set_ylabel('Accident Rate (%)')
            axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/03_weather_impact.png', dpi=300, bbox_inches='tight')
        print("   ✅ Weather impact analysis saved")
        plt.close()
    
    def analyze_traffic_impact(self, df: pd.DataFrame):
        """Analyze traffic characteristics"""
        print("\n🚗 Analyzing Traffic Impact...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        
        # Traffic density vs accidents
        if 'traffic_density' in df.columns and 'accident' in df.columns:
            density_bins = pd.cut(df['traffic_density'], bins=5)
            density_accidents = df.groupby(density_bins)['accident'].mean() * 100
            axes[0, 0].bar(range(len(density_accidents)), density_accidents.values,
                          color='#e74c3c', alpha=0.7, edgecolor='black')
            axes[0, 0].set_title('Accident Rate by Traffic Density', fontsize=12, fontweight='bold')
            axes[0, 0].set_ylabel('Accident Rate (%)')
        
        # Road type impact
        if 'road_type' in df.columns and 'accident' in df.columns:
            road_accidents = df.groupby('road_type')['accident'].mean() * 100
            axes[0, 1].barh(range(len(road_accidents)), road_accidents.values,
                           color=['#e74c3c', '#f39c12', '#3498db', '#2ecc71', '#9b59b6'],
                           alpha=0.7, edgecolor='black')
            axes[0, 1].set_yticks(range(len(road_accidents)))
            axes[0, 1].set_yticklabels(road_accidents.index)
            axes[0, 1].set_title('Accident Rate by Road Type', fontsize=12, fontweight='bold')
            axes[0, 1].set_xlabel('Accident Rate (%)')
        
        # Vehicle count vs accidents
        if 'vehicle_count' in df.columns and 'accident' in df.columns:
            vehicle_bins = pd.cut(df['vehicle_count'], bins=5)
            vehicle_accidents = df.groupby(vehicle_bins)['accident'].mean() * 100
            axes[1, 0].plot(range(len(vehicle_accidents)), vehicle_accidents.values,
                           marker='D', linewidth=2, color='#16a085', markersize=8)
            axes[1, 0].set_title('Accident Rate by Vehicle Count', fontsize=12, fontweight='bold')
            axes[1, 0].set_ylabel('Accident Rate (%)')
            axes[1, 0].grid(True, alpha=0.3)
        
        # Speed deviation impact
        if 'speed_deviation' in df.columns and 'accident' in df.columns:
            speed_bins = pd.cut(df['speed_deviation'], bins=5)
            speed_accidents = df.groupby(speed_bins)['accident'].mean() * 100
            axes[1, 1].bar(range(len(speed_accidents)), speed_accidents.values,
                          color='#c0392b', alpha=0.7, edgecolor='black')
            axes[1, 1].set_title('Accident Rate by Speed Deviation', fontsize=12, fontweight='bold')
            axes[1, 1].set_ylabel('Accident Rate (%)')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/04_traffic_impact.png', dpi=300, bbox_inches='tight')
        print("   ✅ Traffic impact analysis saved")
        plt.close()
    
    def analyze_correlations(self, df: pd.DataFrame):
        """Analyze feature correlations"""
        print("\n🔗 Analyzing Feature Correlations...")
        
        # Select numeric columns
        numeric_df = df.select_dtypes(include=[np.number]).copy()
        
        # Correlation with accident
        if 'accident' in numeric_df.columns:
            correlations = numeric_df.corr()['accident'].sort_values(ascending=False)
            
            fig, axes = plt.subplots(1, 2, figsize=(16, 6))
            
            # Top correlations
            top_corr = correlations.drop('accident').head(10)
            axes[0].barh(range(len(top_corr)), top_corr.values,
                        color=['#2ecc71' if x > 0 else '#e74c3c' for x in top_corr.values],
                        alpha=0.7, edgecolor='black')
            axes[0].set_yticks(range(len(top_corr)))
            axes[0].set_yticklabels(top_corr.index)
            axes[0].set_title('Top Features Correlated with Accidents', fontsize=12, fontweight='bold')
            axes[0].set_xlabel('Correlation Coefficient')
            
            # Heatmap
            top_features = list(correlations.head(8).index)
            if len(top_features) > 1:
                corr_matrix = numeric_df[top_features].corr()
                sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                           center=0, ax=axes[1], cbar_kws={'label': 'Correlation'})
                axes[1].set_title('Feature Correlation Heatmap', fontsize=12, fontweight='bold')
            
            plt.tight_layout()
            plt.savefig(f'{self.output_dir}/05_correlations.png', dpi=300, bbox_inches='tight')
            print("   ✅ Correlation analysis saved")
            plt.close()
    
    def generate_summary_statistics(self, df: pd.DataFrame) -> Dict:
        """Generate summary statistics"""
        print("\n📈 Generating Summary Statistics...")
        
        stats = {
            'total_records': len(df),
            'total_features': df.shape[1],
            'accident_rate': (df['accident'].sum() / len(df) * 100) if 'accident' in df.columns else 0,
            'feature_statistics': {}
        }
        
        numeric_df = df.select_dtypes(include=[np.number])
        for col in numeric_df.columns:
            stats['feature_statistics'][col] = {
                'mean': float(numeric_df[col].mean()),
                'median': float(numeric_df[col].median()),
                'std': float(numeric_df[col].std()),
                'min': float(numeric_df[col].min()),
                'max': float(numeric_df[col].max())
            }
        
        return stats
    
    def run_full_eda(self, df: pd.DataFrame) -> Dict:
        """Run complete EDA pipeline"""
        print("\n" + "="*60)
        print("📊 STARTING EXPLORATORY DATA ANALYSIS")
        print("="*60)
        
        self.analyze_target_distribution(df)
        self.analyze_temporal_patterns(df)
        self.analyze_weather_impact(df)
        self.analyze_traffic_impact(df)
        self.analyze_correlations(df)
        
        stats = self.generate_summary_statistics(df)
        
        print("\n" + "="*60)
        print("✅ EDA COMPLETE - Reports saved to data/eda_reports/")
        print("="*60)
        print(f"\nKey Findings:")
        print(f"  • Total Records: {stats['total_records']:,}")
        print(f"  • Accident Rate: {stats['accident_rate']:.2f}%")
        print(f"  • Total Features: {stats['total_features']}")
        
        return stats


if __name__ == "__main__":
    from data_collection import TrafficDataCollector
    from data_preprocessing import DataPreprocessor
    
    # Collect and preprocess data
    collector = TrafficDataCollector()
    raw_data = collector.collect_all_data()
    
    preprocessor = DataPreprocessor()
    processed_data = preprocessor.preprocess(raw_data)
    
    # Run EDA
    eda = ExploratoryDataAnalysis()
    stats = eda.run_full_eda(processed_data)
