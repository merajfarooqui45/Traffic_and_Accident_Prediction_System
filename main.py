"""
Main Training Orchestration Script
Complete pipeline from data collection to model deployment
"""

import os
import sys
from pathlib import Path
import argparse
from datetime import datetime
import json

# Create necessary directories
os.makedirs('data', exist_ok=True)
os.makedirs('models', exist_ok=True)
os.makedirs('logs', exist_ok=True)
os.makedirs('data/eda_reports', exist_ok=True)


def print_header(text: str):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def print_step(step: int, total: int, text: str):
    """Print step progress"""
    print(f"\n[{step}/{total}] {text}")
    print("-" * 70)


def run_data_collection():
    """Step 1: Collect data from multiple sources"""
    print_step(1, 6, "📊 DATA COLLECTION")
    
    try:
        from data_collection import TrafficDataCollector, DataValidator
        
        collector = TrafficDataCollector()
        raw_data = collector.collect_all_data()
        
        # Validate data
        validator = DataValidator()
        quality_report = validator.check_data_quality(raw_data)
        
        print(f"\n✅ Data Collection Complete!")
        print(f"   Total Records: {quality_report['total_records']:,}")
        print(f"   Features: {quality_report['total_features']}")
        print(f"   Missing Values: {quality_report['missing_values']}")
        print(f"   Duplicates: {quality_report['duplicates']}")
        
        # Save raw data
        raw_data.to_csv('data/raw_traffic_data.csv', index=False)
        print(f"   📁 Saved: data/raw_traffic_data.csv")
        
        return raw_data
    
    except Exception as e:
        print(f"❌ Error in data collection: {str(e)}")
        raise


def run_data_preprocessing(raw_data):
    """Step 2: Preprocess and engineer features"""
    print_step(2, 6, "🧹 DATA PREPROCESSING & FEATURE ENGINEERING")
    
    try:
        from data_preprocessing import DataPreprocessor
        
        preprocessor = DataPreprocessor()
        processed_data = preprocessor.preprocess(raw_data)
        
        print(f"\n✅ Preprocessing Complete!")
        print(f"   Final Shape: {processed_data.shape}")
        print(f"   Memory Usage: {processed_data.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        # Save processed data
        processed_data.to_csv('data/processed_traffic_data.csv', index=False)
        print(f"   📁 Saved: data/processed_traffic_data.csv")
        
        # Save preprocessor
        import pickle
        with open('models/preprocessor.pkl', 'wb') as f:
            pickle.dump(preprocessor, f)
        print(f"   📁 Saved: models/preprocessor.pkl")
        
        return processed_data, preprocessor
    
    except Exception as e:
        print(f"❌ Error in preprocessing: {str(e)}")
        raise


def run_eda(processed_data):
    """Step 3: Exploratory Data Analysis"""
    print_step(3, 6, "📈 EXPLORATORY DATA ANALYSIS")
    
    try:
        from eda import ExploratoryDataAnalysis
        
        eda = ExploratoryDataAnalysis()
        stats = eda.run_full_eda(processed_data)
        
        print(f"\n✅ EDA Complete!")
        print(f"   Key Findings:")
        print(f"   • Accident Rate: {stats['accident_rate']:.2f}%")
        print(f"   • Total Records: {stats['total_records']:,}")
        print(f"   📁 Reports saved to: data/eda_reports/")
        
        return stats
    
    except Exception as e:
        print(f"❌ Error in EDA: {str(e)}")
        raise


def run_model_training(processed_data):
    """Step 4: Train machine learning models"""
    print_step(4, 6, "🤖 MODEL TRAINING & EVALUATION")
    
    try:
        from data_preprocessing import DataPreprocessor
        from model_training import TrafficAccidentModel
        
        # Split data
        preprocessor = DataPreprocessor()
        X_train, X_test, y_train, y_test = preprocessor.prepare_train_test_split(
            processed_data, target_col='accident'
        )
        
        # Train models
        print("\n🔧 Training baseline and advanced models...")
        model_trainer = TrafficAccidentModel()
        
        # Baseline
        model_trainer.train_baseline_model(X_train, y_train)
        
        # Advanced
        model_trainer.train_advanced_model(X_train, y_train)
        
        # Evaluate
        print("\n📊 Evaluating models...")
        baseline_metrics, baseline_pred, baseline_proba, baseline_cm = \
            model_trainer.evaluate_model(
                model_trainer.baseline_model, X_test, y_test, "Baseline Model"
            )
        
        advanced_metrics, advanced_pred, advanced_proba, advanced_cm = \
            model_trainer.evaluate_model(
                model_trainer.advanced_model, X_test, y_test, "Advanced Model"
            )
        
        # Visualizations
        print("\n📈 Creating visualizations...")
        model_trainer.visualize_model_comparison(baseline_metrics, advanced_metrics)
        model_trainer.visualize_confusion_matrices(baseline_cm, advanced_cm)
        model_trainer.get_feature_importance(model_trainer.advanced_model, X_train)
        
        # Save models
        model_trainer.save_models()
        
        print(f"\n✅ Model Training Complete!")
        print(f"\n📊 Model Performance Summary:")
        print(f"\n   Baseline Model (Logistic Regression):")
        print(f"   • Accuracy:  {baseline_metrics['accuracy']:.4f}")
        print(f"   • Precision: {baseline_metrics['precision']:.4f}")
        print(f"   • Recall:    {baseline_metrics['recall']:.4f}")
        print(f"   • F1-Score:  {baseline_metrics['f1']:.4f}")
        print(f"   • ROC-AUC:   {baseline_metrics['roc_auc']:.4f}")
        
        print(f"\n   Advanced Model (XGBoost):")
        print(f"   • Accuracy:  {advanced_metrics['accuracy']:.4f}")
        print(f"   • Precision: {advanced_metrics['precision']:.4f}")
        print(f"   • Recall:    {advanced_metrics['recall']:.4f}")
        print(f"   • F1-Score:  {advanced_metrics['f1']:.4f}")
        print(f"   • ROC-AUC:   {advanced_metrics['roc_auc']:.4f}")
        
        print(f"\n📁 Models saved to: models/")
        print(f"📁 Visualizations saved to: data/")
        
        return model_trainer, {
            'baseline': baseline_metrics,
            'advanced': advanced_metrics
        }
    
    except Exception as e:
        print(f"❌ Error in model training: {str(e)}")
        raise


def create_config_file():
    """Step 5: Create deployment configuration"""
    print_step(5, 6, "⚙️  DEPLOYMENT CONFIGURATION")
    
    try:
        config = {
            'app_name': 'Traffic & Accident Prediction System',
            'version': '1.0.0',
            'timestamp': datetime.now().isoformat(),
            'backend': {
                'host': '0.0.0.0',
                'port': 8000,
                'framework': 'FastAPI',
                'workers': 4
            },
            'frontend': {
                'host': '0.0.0.0',
                'port': 8501,
                'framework': 'Streamlit'
            },
            'models': {
                'baseline': 'models/baseline_model.pkl',
                'advanced': 'models/advanced_model.pkl'
            },
            'data_paths': {
                'raw': 'data/raw_traffic_data.csv',
                'processed': 'data/processed_traffic_data.csv',
                'eda_reports': 'data/eda_reports/'
            },
            'deployment_options': {
                'docker': {
                    'enabled': True,
                    'image': 'traffic-prediction:latest'
                },
                'heroku': {
                    'enabled': True,
                    'buildpack': 'heroku/python'
                },
                'aws': {
                    'enabled': True,
                    'service': 'ECS/Fargate'
                },
                'gcp': {
                    'enabled': True,
                    'service': 'Cloud Run'
                }
            }
        }
        
        # Save config
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"\n✅ Configuration Created!")
        print(f"   📁 Saved: config.json")
        print(f"   Backend: {config['backend']['host']}:{config['backend']['port']}")
        print(f"   Frontend: {config['frontend']['host']}:{config['frontend']['port']}")
        
        return config
    
    except Exception as e:
        print(f"❌ Error creating config: {str(e)}")
        raise


def generate_summary_report(all_stats: dict):
    """Step 6: Generate summary report"""
    print_step(6, 6, "📋 GENERATING SUMMARY REPORT")
    
    try:
        summary = {
            'timestamp': datetime.now().isoformat(),
            'pipeline_status': 'SUCCESS',
            'components_trained': [
                'Data Collection',
                'Data Preprocessing',
                'Feature Engineering',
                'EDA',
                'Baseline Model',
                'Advanced Model'
            ],
            'data_statistics': all_stats.get('eda_stats', {}),
            'model_performance': all_stats.get('model_metrics', {}),
            'artifacts_created': [
                'data/raw_traffic_data.csv',
                'data/processed_traffic_data.csv',
                'data/eda_reports/',
                'models/baseline_model.pkl',
                'models/advanced_model.pkl',
                'models/preprocessor.pkl',
                'config.json',
                'README.md',
                'backend.py',
                'frontend.py',
                'requirements.txt'
            ]
        }
        
        # Save report
        with open('logs/training_report.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n✅ Summary Report Generated!")
        print(f"   📁 Saved: logs/training_report.json")
        print(f"\n📊 Pipeline Summary:")
        print(f"   ✓ Data Collection & Validation")
        print(f"   ✓ Data Preprocessing & Feature Engineering")
        print(f"   ✓ Exploratory Data Analysis")
        print(f"   ✓ Baseline Model Training")
        print(f"   ✓ Advanced Model Training")
        print(f"   ✓ Model Evaluation & Comparison")
        print(f"   ✓ Deployment Configuration")
        
        print(f"\n🚀 Next Steps:")
        print(f"   1. Start Backend: python backend.py")
        print(f"   2. Start Frontend: streamlit run frontend.py")
        print(f"   3. Visit http://localhost:8501 for dashboard")
        print(f"   4. Or use Docker: docker-compose up")
        
        return summary
    
    except Exception as e:
        print(f"❌ Error generating report: {str(e)}")
        raise


def main():
    """Main orchestration function"""
    
    print_header("🚗 TRAFFIC & ACCIDENT PREDICTION SYSTEM")
    print("Complete ML Pipeline - Data → Models → Deployment")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    try:
        all_stats = {}
        
        # Step 1: Data Collection
        raw_data = run_data_collection()
        all_stats['raw_data_shape'] = raw_data.shape
        
        # Step 2: Data Preprocessing
        processed_data, preprocessor = run_data_preprocessing(raw_data)
        all_stats['processed_data_shape'] = processed_data.shape
        
        # Step 3: EDA
        eda_stats = run_eda(processed_data)
        all_stats['eda_stats'] = eda_stats
        
        # Step 4: Model Training
        model_trainer, model_metrics = run_model_training(processed_data)
        all_stats['model_metrics'] = model_metrics
        
        # Step 5: Configuration
        config = create_config_file()
        all_stats['config'] = config
        
        # Step 6: Summary Report
        summary = generate_summary_report(all_stats)
        
        # Final message
        print_header("✅ PIPELINE COMPLETE - ALL SYSTEMS GO!")
        print("🎉 Traffic & Accident Prediction System is ready for deployment!\n")
        
    except Exception as e:
        print_header("❌ PIPELINE FAILED")
        print(f"Error: {str(e)}\n")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Traffic & Accident Prediction System - ML Pipeline'
    )
    parser.add_argument(
        '--skip-eda',
        action='store_true',
        help='Skip EDA to save time'
    )
    parser.add_argument(
        '--quick',
        action='store_true',
        help='Run quick version with limited data'
    )
    
    args = parser.parse_args()
    
    main()
