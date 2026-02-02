#!/usr/bin/env python3
"""
Baseline Models Evaluation Script

Traditional ML Models for Cybersecurity Threat Detection

Reference:
    "Beyond Performance Metrics: Demonstrating Generative AI's Unique Value 
    Propositions in Cybersecurity Threat Detection through Hybrid Framework 
    Integration" - Frontiers in Big Data, 2025
"""

import json
import time
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime

from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
)

warnings.filterwarnings('ignore')

PROJECT_ROOT = Path(__file__).parent
DATA_PATH = PROJECT_ROOT / "data" / "processed"
RESULTS_PATH = PROJECT_ROOT / "results"
RESULTS_PATH.mkdir(exist_ok=True)


class BaselineModelsEvaluator:
    """
    Traditional ML models for cybersecurity threat detection.
    
    Models evaluated:
    - Logistic Regression
    - SVM (RBF kernel)
    - Random Forest
    - MLP (Multi-Layer Perceptron)
    """
    
    def __init__(self):
        self.models = {
            'LogisticRegression': LogisticRegression(
                C=1.0,
                max_iter=1000,
                random_state=42,
                n_jobs=-1
            ),
            'SVM': SVC(
                C=1.0,
                kernel='rbf',
                gamma='scale',
                probability=True,
                random_state=42
            ),
            'RandomForest': RandomForestClassifier(
                n_estimators=100,
                max_depth=20,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            ),
            'MLP': MLPClassifier(
                hidden_layer_sizes=(100, 50),
                max_iter=500,
                alpha=0.001,
                random_state=42,
                early_stopping=True,
                validation_fraction=0.1
            )
        }
        self.results = {}
        self.fitted_models = {}
        
        print(f"Initialized {len(self.models)} baseline models")
    
    def load_datasets(self):
        """Load processed datasets (BODMAS and UNSW-NB15)."""
        datasets = {}
        
        bodmas_path = DATA_PATH / "bodmas_processed.npz"
        if bodmas_path.exists():
            data = np.load(bodmas_path, allow_pickle=True)
            datasets['BODMAS'] = {
                'X_train': data['X_train'],
                'X_test': data['X_test'], 
                'y_train': data['y_train'],
                'y_test': data['y_test'],
                'feature_names': data.get('feature_names', None)
            }
            print(f"Loaded BODMAS: {data['X_train'].shape} train, {data['X_test'].shape} test")
        
        unsw_path = DATA_PATH / "unsw_processed.npz"
        if unsw_path.exists():
            data = np.load(unsw_path, allow_pickle=True)
            datasets['UNSW'] = {
                'X_train': data['X_train'],
                'X_test': data['X_test'],
                'y_train': data['y_train'], 
                'y_test': data['y_test'],
                'feature_names': data.get('feature_names', None)
            }
            print(f"Loaded UNSW: {data['X_train'].shape} train, {data['X_test'].shape} test")
        
        return datasets
    
    def train_and_evaluate(self, X_train, X_test, y_train, y_test, dataset_name):
        """Train and evaluate all models on a dataset."""
        
        print(f"\nTraining models on {dataset_name}...")
        dataset_results = {}
        
        for model_name, model in self.models.items():
            print(f"  Training {model_name}...")
            
            start_time = time.time()
            
            try:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                
                y_pred_proba = None
                if hasattr(model, 'predict_proba'):
                    y_pred_proba = model.predict_proba(X_test)[:, 1]
                
                training_time = time.time() - start_time
                
                accuracy = accuracy_score(y_test, y_pred)
                precision = precision_score(y_test, y_pred, average='binary', zero_division=0)
                recall = recall_score(y_test, y_pred, average='binary', zero_division=0)
                f1 = f1_score(y_test, y_pred, average='binary', zero_division=0)
                
                auc = None
                if y_pred_proba is not None:
                    try:
                        auc = roc_auc_score(y_test, y_pred_proba)
                    except:
                        pass
                
                dataset_results[model_name] = {
                    'accuracy': accuracy,
                    'precision': precision,
                    'recall': recall,
                    'f1': f1,
                    'auc': auc,
                    'training_time': training_time
                }
                
                print(f"    Accuracy: {accuracy:.4f}, F1: {f1:.4f}, Time: {training_time:.2f}s")
                
                if dataset_name not in self.fitted_models:
                    self.fitted_models[dataset_name] = {}
                self.fitted_models[dataset_name][model_name] = model
                
            except Exception as e:
                print(f"    Error training {model_name}: {e}")
                dataset_results[model_name] = None
        
        return dataset_results
    
    def evaluate_all_datasets(self):
        """Evaluate all models on all datasets."""
        datasets = self.load_datasets()
        
        if not datasets:
            print("No datasets found!")
            return
        
        for dataset_name, data in datasets.items():
            results = self.train_and_evaluate(
                data['X_train'], data['X_test'],
                data['y_train'], data['y_test'],
                dataset_name
            )
            self.results[dataset_name] = results
        
        return self.results
    
    def print_summary(self):
        """Print results summary."""
        print("\n" + "="*70)
        print("BASELINE MODELS EVALUATION SUMMARY")
        print("="*70)
        
        for dataset_name, dataset_results in self.results.items():
            print(f"\nDataset: {dataset_name}")
            print("-" * 50)
            
            for model_name, results in dataset_results.items():
                if results is not None:
                    print(f"  {model_name}:")
                    print(f"    Accuracy: {results['accuracy']:.4f}")
                    print(f"    F1-Score: {results['f1']:.4f}")
                    if results['auc']:
                        print(f"    AUC: {results['auc']:.4f}")
    
    def save_results(self, filename="baseline_results.json"):
        """Save results to JSON file."""
        serializable = {}
        for ds, ds_results in self.results.items():
            serializable[ds] = {}
            for model, res in ds_results.items():
                if res:
                    serializable[ds][model] = {
                        k: float(v) if v is not None else None 
                        for k, v in res.items()
                    }
        
        with open(RESULTS_PATH / filename, 'w') as f:
            json.dump(serializable, f, indent=2)
        
        print(f"Results saved to: {RESULTS_PATH / filename}")


def main():
    print("="*70)
    print("BASELINE MODELS EVALUATION")
    print(f"Timestamp: {datetime.now()}")
    print("="*70)
    
    evaluator = BaselineModelsEvaluator()
    results = evaluator.evaluate_all_datasets()
    
    if results:
        evaluator.print_summary()
        evaluator.save_results()
        print("\nBaseline evaluation completed!")


if __name__ == "__main__":
    main()
