#!/usr/bin/env python3
"""
Hybrid GenAI-ML Framework for Cybersecurity Threat Detection

Combines Traditional ML for pattern detection with GenAI for explainability.
Supports any OpenAI-compatible API endpoint.

Reference:
    "Beyond Performance Metrics: Demonstrating Generative AI's Unique Value 
    Propositions in Cybersecurity Threat Detection through Hybrid Framework 
    Integration" - Frontiers in Big Data, 2025

Algorithm:
    Input: Network sample x, ML model M, GenAI model G, threshold tau
    
    1. (p_ml, c_ml) = M.predict(x)  # ML prediction and confidence
    2. if c_ml >= tau and p_ml == 0:  # High confidence benign
    3.     return p_ml, "Normal traffic"
    4. else:  # Uncertain or potentially malicious
    5.     (p_genai, explanation) = G.analyze(x, p_ml, c_ml)
    6.     p_hybrid = combine(p_ml, p_genai, c_ml)
    7.     return p_hybrid, explanation
"""

import os
import re
import json
import time
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Default configuration
DEFAULT_CONFIG = {
    'api_base_url': 'https://api.openai.com/v1',
    'model': 'gpt-4',
    'temperature': 0.1,
    'max_tokens': 1000,
    'timeout': 60
}


def load_config(config_path: str = "config.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file or environment variables."""
    config = DEFAULT_CONFIG.copy()
    
    if YAML_AVAILABLE and Path(config_path).exists():
        with open(config_path) as f:
            user_config = yaml.safe_load(f)
            if user_config and 'genai' in user_config:
                config.update(user_config['genai'])
            if user_config and 'hybrid' in user_config:
                config['confidence_threshold'] = user_config['hybrid'].get(
                    'confidence_threshold', 0.8
                )
    
    # Environment variable overrides
    if os.getenv('GENAI_API_BASE_URL'):
        config['api_base_url'] = os.getenv('GENAI_API_BASE_URL')
    if os.getenv('GENAI_MODEL'):
        config['model'] = os.getenv('GENAI_MODEL')
    
    return config


class HybridGenAIMLFramework:
    """
    Hybrid framework combining ML and GenAI.
    
    Routing strategy (configurable threshold tau):
    - High-confidence benign: ML only (fast)
    - Uncertain or malicious: ML + GenAI (explainable)
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize hybrid framework.
        
        Args:
            config: Configuration dict or None to load from file/env
        """
        self.config = config or load_config()
        self.threshold = self.config.get('confidence_threshold', 0.8)
        self.ml_model = None
        self.genai_client = None
        
        # Initialize GenAI client if available
        if OPENAI_AVAILABLE:
            api_key = os.getenv('GENAI_API_KEY') or os.getenv('OPENAI_API_KEY')
            if api_key:
                self.genai_client = OpenAI(
                    api_key=api_key,
                    base_url=self.config['api_base_url'],
                    timeout=self.config.get('timeout', 60)
                )
        
        self.results_dir = Path("results/hybrid_framework")
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
        self._routing_stats = {'ml_only': 0, 'genai_invoked': 0}
    
    def train_ml_model(self, X_train: np.ndarray, y_train: np.ndarray):
        """Train the traditional ML model (Random Forest)."""
        self.ml_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1
        )
        self.ml_model.fit(X_train, y_train)
        print("ML model trained successfully")
    
    def hybrid_classify(self, sample: np.ndarray, 
                       feature_names: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Classify a sample using the hybrid pipeline.
        """
        if self.ml_model is None:
            raise ValueError("ML model not trained. Call train_ml_model first.")
        
        # Step 1: ML prediction
        sample_2d = sample.reshape(1, -1)
        ml_prediction = self.ml_model.predict(sample_2d)[0]
        ml_probabilities = self.ml_model.predict_proba(sample_2d)[0]
        ml_confidence = max(ml_probabilities)
        
        # Step 2: Routing decision
        if ml_confidence >= self.threshold and ml_prediction == 0:
            # High confidence benign - ML only
            self._routing_stats['ml_only'] += 1
            return {
                'prediction': int(ml_prediction),
                'confidence': float(ml_confidence),
                'explanation': "Normal traffic pattern. High-confidence ML classification.",
                'routing': 'ML_ONLY',
                'ml_prediction': int(ml_prediction),
                'ml_confidence': float(ml_confidence),
                'genai_used': False
            }
        
        # Step 3: GenAI analysis for uncertain/malicious cases
        self._routing_stats['genai_invoked'] += 1
        
        if self.genai_client is None:
            return {
                'prediction': int(ml_prediction),
                'confidence': float(ml_confidence),
                'explanation': "GenAI unavailable. Using ML prediction.",
                'routing': 'ML_FALLBACK',
                'ml_prediction': int(ml_prediction),
                'ml_confidence': float(ml_confidence),
                'genai_used': False
            }
        
        # Get GenAI analysis
        genai_result = self._genai_analyze(
            sample, feature_names, ml_prediction, ml_confidence
        )
        
        # Step 4: Combine predictions
        final_pred, final_conf, rationale = self._combine_predictions(
            ml_prediction, ml_confidence,
            genai_result.get('classification', ml_prediction),
            genai_result.get('confidence', 0.5)
        )
        
        return {
            'prediction': final_pred,
            'confidence': final_conf,
            'explanation': genai_result.get('explanation', 'Analysis unavailable'),
            'routing': 'HYBRID',
            'rationale': rationale,
            'ml_prediction': int(ml_prediction),
            'ml_confidence': float(ml_confidence),
            'genai_prediction': genai_result.get('classification'),
            'genai_confidence': genai_result.get('confidence'),
            'risk_level': genai_result.get('risk_level'),
            'genai_used': True
        }
    
    def _genai_analyze(self, sample: np.ndarray, 
                      feature_names: Optional[List[str]],
                      ml_prediction: int, 
                      ml_confidence: float) -> Dict[str, Any]:
        """Get GenAI analysis for a sample."""
        if feature_names is None:
            feature_names = [f"feature_{i}" for i in range(len(sample))]
        
        # Create feature summary
        top_indices = np.argsort(np.abs(sample))[-10:]
        feature_summary = {
            feature_names[i]: float(sample[i]) 
            for i in top_indices if i < len(feature_names)
        }
        
        prompt = f"""HYBRID CYBERSECURITY THREAT ANALYSIS

A traditional ML model has made an initial assessment:
- ML Prediction: {'THREAT' if ml_prediction == 1 else 'NORMAL'}
- ML Confidence: {ml_confidence:.3f}

Key network features detected:
{json.dumps(feature_summary, indent=2)}

Please provide:
1. Your independent threat assessment (THREAT/NORMAL)
2. Detailed explanation of the analysis
3. Risk level (LOW/MEDIUM/HIGH/CRITICAL)
4. Confidence in your assessment (0.0-1.0)

Format:
CLASSIFICATION: [THREAT/NORMAL]
EXPLANATION: [detailed analysis]
RISK_LEVEL: [LOW/MEDIUM/HIGH/CRITICAL]
CONFIDENCE: [0.0-1.0]"""
        
        try:
            response = self.genai_client.chat.completions.create(
                model=self.config['model'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert cybersecurity analyst."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config['max_tokens'],
                temperature=self.config['temperature']
            )
            
            content = response.choices[0].message.content
            
            # Parse response
            classification = 1 if 'THREAT' in self._extract_field(content, 'CLASSIFICATION') else 0
            explanation = self._extract_field(content, 'EXPLANATION')
            risk_level = self._extract_field(content, 'RISK_LEVEL')
            
            conf_str = self._extract_field(content, 'CONFIDENCE')
            try:
                confidence = float(conf_str.split()[0])
            except:
                confidence = 0.5
            
            return {
                'classification': classification,
                'explanation': explanation,
                'risk_level': risk_level,
                'confidence': confidence
            }
            
        except Exception as e:
            return {
                'classification': ml_prediction,
                'explanation': f"GenAI analysis failed: {e}",
                'risk_level': 'UNKNOWN',
                'confidence': 0.5
            }
    
    def _extract_field(self, text: str, field_name: str) -> str:
        """Extract field from GenAI response."""
        pattern = f"{field_name}:?\\s*(.+?)(?:\\n|$)"
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else "Not specified"
    
    def _combine_predictions(self, ml_pred: int, ml_conf: float,
                           genai_pred: int, genai_conf: float):
        """Combine ML and GenAI predictions."""
        
        if ml_conf > 0.9 and genai_conf > 0.8:
            if ml_pred == genai_pred:
                return ml_pred, min(ml_conf, genai_conf), "High confidence agreement"
            else:
                return genai_pred, genai_conf * 0.8, "Disagreement resolved via GenAI context"
        elif ml_conf > 0.8:
            return ml_pred, ml_conf, "High ML confidence"
        elif genai_conf > 0.8:
            return genai_pred, genai_conf, "High GenAI confidence"
        else:
            # Conservative: flag as threat if either predicts threat
            pred = 1 if (ml_pred == 1 or genai_pred == 1) else 0
            conf = max(ml_conf, genai_conf) * 0.7
            return pred, conf, "Low confidence - conservative approach"
    
    def get_routing_statistics(self) -> Dict[str, Any]:
        """Get routing statistics."""
        total = self._routing_stats['ml_only'] + self._routing_stats['genai_invoked']
        if total == 0:
            return {'total': 0, 'ml_only_rate': 0.0, 'genai_rate': 0.0}
        
        return {
            'total': total,
            'ml_only': self._routing_stats['ml_only'],
            'genai_invoked': self._routing_stats['genai_invoked'],
            'ml_only_rate': self._routing_stats['ml_only'] / total,
            'genai_rate': self._routing_stats['genai_invoked'] / total
        }


def main():
    """Demonstrate hybrid framework."""
    print("="*60)
    print("HYBRID GENAI-ML FRAMEWORK")
    print(f"Timestamp: {datetime.now()}")
    print("="*60)
    
    config = load_config()
    print(f"\nConfiguration:")
    print(f"  API Base URL: {config.get('api_base_url', 'Not set')}")
    print(f"  Model: {config.get('model', 'Not set')}")
    print(f"  Threshold: {config.get('confidence_threshold', 0.8)}")
    
    framework = HybridGenAIMLFramework(config)
    
    # Load data
    data_path = Path("data/processed/bodmas_processed.npz")
    if not data_path.exists():
        print(f"Data not found: {data_path}")
        return
    
    data = np.load(data_path)
    X_train = data['X_train'][:10000]
    y_train = data['y_train'][:10000]
    X_test = data['X_test'][:100]
    y_test = data['y_test'][:100]
    
    # Train ML model
    framework.train_ml_model(X_train, y_train)
    
    # Run hybrid classification
    print("\nRunning hybrid classification...")
    results = []
    for i, (sample, label) in enumerate(zip(X_test, y_test)):
        if i % 20 == 0:
            print(f"  Progress: {i}/{len(X_test)}")
        result = framework.hybrid_classify(sample)
        result['true_label'] = int(label)
        results.append(result)
        time.sleep(0.3)
    
    # Evaluate
    predictions = [r['prediction'] for r in results]
    accuracy = accuracy_score(y_test, predictions)
    f1 = f1_score(y_test, predictions)
    
    stats = framework.get_routing_statistics()
    
    print("\n" + "="*60)
    print("RESULTS")
    print("="*60)
    print(f"Accuracy: {accuracy:.4f}")
    print(f"F1-Score: {f1:.4f}")
    print(f"ML-only routing: {stats['ml_only_rate']:.1%}")
    print(f"GenAI routing: {stats['genai_rate']:.1%}")
    
    print("\nHybrid framework demonstration complete!")


if __name__ == "__main__":
    main()
