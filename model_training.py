"""
Model Training & Evaluation Module
Baseline and advanced models with comprehensive evaluation
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import cross_val_score, GridSearchCV
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except:
    XGBOOST_AVAILABLE = False

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, 
    roc_auc_score, confusion_matrix, classification_report, roc_curve, auc
)
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
import warnings
warnings.filterwarnings('ignore')

class TrafficAccidentModel:
    """Train and evaluate traffic accident prediction models"""
    
    def __init__(self):
        self.baseline_model = None
        self.advanced_model = None
        self.feature_names = None
        self.scaler = None
        self.performance_metrics = {}
    
    def train_baseline_model(self, X_train: pd.DataFrame, y_train: pd.Series):
        """Train baseline Logistic Regression model"""
        print("\n🔧 Training Baseline Model (Logistic Regression)...")
        
        self.baseline_model = LogisticRegression(
            max_iter=1000,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced'
        )
        
        self.baseline_model.fit(X_train, y_train)
        
        # Cross-validation
        cv_scores = cross_val_score(
            self.baseline_model, X_train, y_train, 
            cv=5, scoring='f1_weighted'
        )
        
        print(f"   ✅ Baseline model trained")
        print(f"   Cross-validation F1 Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        return self.baseline_model
    
    def train_advanced_model(self, X_train: pd.DataFrame, y_train: pd.Series):
        """Train advanced XGBoost model"""
        print("\n🚀 Training Advanced Model (XGBoost)...")
        
        if not XGBOOST_AVAILABLE:
            print("   ⚠️  XGBoost not available, training Random Forest instead...")
            self.advanced_model = RandomForestClassifier(
                n_estimators=200,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'
            )
        else:
            self.advanced_model = xgb.XGBClassifier(
                n_estimators=200,
                max_depth=7,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                n_jobs=-1,
                scale_pos_weight=1,
                eval_metric='logloss'
            )
        
        self.advanced_model.fit(X_train, y_train)
        
        # Cross-validation
        cv_scores = cross_val_score(
            self.advanced_model, X_train, y_train,
            cv=5, scoring='f1_weighted'
        )
        
        print(f"   ✅ Advanced model trained")
        print(f"   Cross-validation F1 Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        return self.advanced_model
    
    def evaluate_model(self, model, X_test: pd.DataFrame, y_test: pd.Series, 
                      model_name: str = "Model") -> Dict:
        """Comprehensive model evaluation"""
        print(f"\n📊 Evaluating {model_name}...")
        
        # Predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # Metrics
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_test, y_pred, average='weighted', zero_division=0),
            'f1': f1_score(y_test, y_pred, average='weighted', zero_division=0),
            'roc_auc': roc_auc_score(y_test, y_pred_proba)
        }
        
        print(f"   ✅ {model_name} Performance:")
        print(f"      Accuracy:  {metrics['accuracy']:.4f}")
        print(f"      Precision: {metrics['precision']:.4f}")
        print(f"      Recall:    {metrics['recall']:.4f}")
        print(f"      F1-Score:  {metrics['f1']:.4f}")
        print(f"      ROC-AUC:   {metrics['roc_auc']:.4f}")
        
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        
        # Classification Report
        print(f"\n   Classification Report:")
        print(classification_report(y_test, y_pred, zero_division=0))
        
        return metrics, y_pred, y_pred_proba, cm
    
    def visualize_model_comparison(self, baseline_metrics: Dict, advanced_metrics: Dict):
        """Visualize model performance comparison"""
        print("\n📈 Creating model comparison visualization...")
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Metrics comparison
        metrics_names = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
        baseline_scores = [baseline_metrics[m] for m in metrics_names]
        advanced_scores = [advanced_metrics[m] for m in metrics_names]
        
        x = np.arange(len(metrics_names))
        width = 0.35
        
        axes[0].bar(x - width/2, baseline_scores, width, label='Baseline (Logistic Regression)',
                   color='#3498db', alpha=0.7, edgecolor='black')
        axes[0].bar(x + width/2, advanced_scores, width, label='Advanced (XGBoost)',
                   color='#e74c3c', alpha=0.7, edgecolor='black')
        
        axes[0].set_ylabel('Score')
        axes[0].set_title('Model Performance Comparison', fontsize=13, fontweight='bold')
        axes[0].set_xticks(x)
        axes[0].set_xticklabels(metrics_names, rotation=45, ha='right')
        axes[0].legend()
        axes[0].set_ylim([0, 1])
        axes[0].grid(True, alpha=0.3, axis='y')
        
        # Overall score
        models = ['Baseline', 'Advanced']
        overall_scores = [
            np.mean(baseline_scores),
            np.mean(advanced_scores)
        ]
        
        axes[1].bar(models, overall_scores, color=['#3498db', '#e74c3c'], 
                   alpha=0.7, edgecolor='black', width=0.5)
        axes[1].set_ylabel('Overall Score')
        axes[1].set_title('Overall Model Performance', fontsize=13, fontweight='bold')
        axes[1].set_ylim([0, 1])
        
        for i, v in enumerate(overall_scores):
            axes[1].text(i, v + 0.02, f'{v:.4f}', ha='center', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('data/model_comparison.png', dpi=300, bbox_inches='tight')
        print("   ✅ Model comparison saved")
        plt.close()
    
    def visualize_confusion_matrices(self, baseline_cm, advanced_cm):
        """Visualize confusion matrices"""
        print("\n📊 Creating confusion matrix visualizations...")
        
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        
        sns.heatmap(baseline_cm, annot=True, fmt='d', cmap='Blues', ax=axes[0],
                   cbar_kws={'label': 'Count'})
        axes[0].set_title('Baseline Model - Confusion Matrix', fontsize=12, fontweight='bold')
        axes[0].set_ylabel('True Label')
        axes[0].set_xlabel('Predicted Label')
        
        sns.heatmap(advanced_cm, annot=True, fmt='d', cmap='Oranges', ax=axes[1],
                   cbar_kws={'label': 'Count'})
        axes[1].set_title('Advanced Model - Confusion Matrix', fontsize=12, fontweight='bold')
        axes[1].set_ylabel('True Label')
        axes[1].set_xlabel('Predicted Label')
        
        plt.tight_layout()
        plt.savefig('data/confusion_matrices.png', dpi=300, bbox_inches='tight')
        print("   ✅ Confusion matrices saved")
        plt.close()
    
    def get_feature_importance(self, model, X_train: pd.DataFrame, top_n: int = 15):
        """Extract feature importance"""
        print(f"\n🎯 Extracting top {top_n} feature importances...")
        
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importances = np.abs(model.coef_[0])
        else:
            print("   ⚠️  Feature importance not available for this model")
            return None
        
        feature_importance_df = pd.DataFrame({
            'feature': X_train.columns,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        # Visualize
        fig, ax = plt.subplots(figsize=(10, 6))
        
        top_features = feature_importance_df.head(top_n)
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(top_features)))
        
        ax.barh(range(len(top_features)), top_features['importance'].values,
               color=colors, edgecolor='black', alpha=0.8)
        ax.set_yticks(range(len(top_features)))
        ax.set_yticklabels(top_features['feature'].values)
        ax.set_xlabel('Importance Score')
        ax.set_title(f'Top {top_n} Feature Importances', fontsize=13, fontweight='bold')
        ax.invert_yaxis()
        
        plt.tight_layout()
        plt.savefig('data/feature_importance.png', dpi=300, bbox_inches='tight')
        print("   ✅ Feature importance visualization saved")
        plt.close()
        
        return feature_importance_df
    
    def save_models(self, baseline_path: str = 'models/baseline_model.pkl',
                   advanced_path: str = 'models/advanced_model.pkl'):
        """Save trained models"""
        print("\n💾 Saving models...")
        
        import os
        os.makedirs('models', exist_ok=True)
        
        if self.baseline_model:
            with open(baseline_path, 'wb') as f:
                pickle.dump(self.baseline_model, f)
            print(f"   ✅ Baseline model saved to {baseline_path}")
        
        if self.advanced_model:
            with open(advanced_path, 'wb') as f:
                pickle.dump(self.advanced_model, f)
            print(f"   ✅ Advanced model saved to {advanced_path}")
    
    def make_prediction(self, features: np.ndarray, use_advanced: bool = True):
        """Make prediction on new data"""
        model = self.advanced_model if use_advanced else self.baseline_model
        
        if model is None:
            raise ValueError("Model not trained. Train model first.")
        
        prediction = model.predict([features])[0]
        probability = model.predict_proba([features])[0]
        
        return {
            'prediction': int(prediction),
            'accident_probability': float(probability[1]),
            'no_accident_probability': float(probability[0]),
            'confidence': float(max(probability))
        }


if __name__ == "__main__":
    from data_collection import TrafficDataCollector
    from data_preprocessing import DataPreprocessor
    
    print("\n" + "="*60)
    print("🤖 MACHINE LEARNING PIPELINE")
    print("="*60)
    
    # Collect and preprocess data
    collector = TrafficDataCollector()
    raw_data = collector.collect_all_data()
    
    preprocessor = DataPreprocessor()
    processed_data = preprocessor.preprocess(raw_data)
    
    # Split data
    X_train, X_test, y_train, y_test = preprocessor.prepare_train_test_split(
        processed_data, target_col='accident'
    )
    
    # Train models
    model_trainer = TrafficAccidentModel()
    model_trainer.train_baseline_model(X_train, y_train)
    model_trainer.train_advanced_model(X_train, y_train)
    
    # Evaluate models
    baseline_metrics, baseline_pred, baseline_proba, baseline_cm = model_trainer.evaluate_model(
        model_trainer.baseline_model, X_test, y_test, "Baseline Model"
    )
    
    advanced_metrics, advanced_pred, advanced_proba, advanced_cm = model_trainer.evaluate_model(
        model_trainer.advanced_model, X_test, y_test, "Advanced Model"
    )
    
    # Visualizations
    model_trainer.visualize_model_comparison(baseline_metrics, advanced_metrics)
    model_trainer.visualize_confusion_matrices(baseline_cm, advanced_cm)
    model_trainer.get_feature_importance(model_trainer.advanced_model, X_train)
    
    # Save models
    model_trainer.save_models()
    
    print("\n" + "="*60)
    print("✅ MODEL TRAINING COMPLETE")
    print("="*60)
