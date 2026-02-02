#!/usr/bin/env python3
"""
GenAI Framework Evaluation Script

Configurable GenAI evaluation for cybersecurity threat detection.
Supports any OpenAI-compatible API (OpenAI, vLLM, Ollama, etc.)

Reference:
    "Beyond Performance Metrics: Demonstrating Generative AI's Unique Value 
    Propositions in Cybersecurity Threat Detection through Hybrid Framework 
    Integration" - Frontiers in Big Data, 2025
"""

import os
import json
import time
import warnings
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

from sklearn.metrics import accuracy_score, precision_recall_fscore_support

warnings.filterwarnings('ignore')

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
    print("OpenAI client not available. Install with: pip install openai")

PROJECT_ROOT = Path(__file__).parent
DATA_PATH = PROJECT_ROOT / "data" / "processed"
RESULTS_PATH = PROJECT_ROOT / "results"
RESULTS_PATH.mkdir(exist_ok=True)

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
    
    # Environment variable overrides
    if os.getenv('GENAI_API_BASE_URL'):
        config['api_base_url'] = os.getenv('GENAI_API_BASE_URL')
    if os.getenv('GENAI_MODEL'):
        config['model'] = os.getenv('GENAI_MODEL')
    if os.getenv('GENAI_TEMPERATURE'):
        config['temperature'] = float(os.getenv('GENAI_TEMPERATURE'))
    if os.getenv('GENAI_MAX_TOKENS'):
        config['max_tokens'] = int(os.getenv('GENAI_MAX_TOKENS'))
    
    return config


class GenAIThreatDetector:
    """
    GenAI-powered cybersecurity threat detection.
    
    Configurable to work with any OpenAI-compatible API endpoint.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        if not OPENAI_AVAILABLE:
            raise ImportError("OpenAI client required. Install: pip install openai")
        
        self.config = config or load_config()
        
        api_key = os.getenv('GENAI_API_KEY') or os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("API key not set. Set GENAI_API_KEY environment variable.")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url=self.config['api_base_url'],
            timeout=self.config.get('timeout', 60)
        )
        self.model = self.config['model']
        self.temperature = self.config['temperature']
        self.max_tokens = self.config['max_tokens']
        
        print(f"Initialized GenAI detector")
        print(f"  API: {self.config['api_base_url']}")
        print(f"  Model: {self.model}")
    
    def create_threat_prompt(self, features: np.ndarray, 
                           feature_names: List[str]) -> str:
        """Create prompt for threat analysis."""
        feature_summary = []
        for name, value in zip(feature_names[:10], features[:10]):
            feature_summary.append(f"{name}: {value:.4f}")
        
        prompt = f"""You are a cybersecurity expert analyzing network data for threat detection.

Analyze the following sample features and determine if this represents:
1. NORMAL/BENIGN activity (label: 0)
2. MALICIOUS/ATTACK activity (label: 1)

Sample Features:
{chr(10).join(feature_summary)}
... (and {len(features)-10} more features)

Statistical Summary:
- Feature mean: {np.mean(features):.4f}
- Feature std: {np.std(features):.4f}
- Max value: {np.max(features):.4f}
- Min value: {np.min(features):.4f}

Provide your response in this exact format:
CLASSIFICATION: [0 or 1]
CONFIDENCE: [0.0-1.0]
EXPLANATION: [your reasoning]
RISK: [LOW/MEDIUM/HIGH]"""
        
        return prompt
    
    def analyze_sample(self, features: np.ndarray, 
                      feature_names: List[str]) -> Dict[str, Any]:
        """Analyze a single sample using GenAI."""
        prompt = self.create_threat_prompt(features, feature_names)
        
        try:
            start_time = time.time()
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert cybersecurity analyst."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            inference_time = time.time() - start_time
            content = response.choices[0].message.content
            
            # Parse response
            classification = 0
            confidence = 0.5
            explanation = "Analysis unavailable"
            risk = "MEDIUM"
            
            for line in content.split('\n'):
                if line.startswith('CLASSIFICATION:'):
                    try:
                        classification = int(line.split(':')[1].strip())
                    except:
                        pass
                elif line.startswith('CONFIDENCE:'):
                    try:
                        confidence = float(line.split(':')[1].strip())
                    except:
                        pass
                elif line.startswith('EXPLANATION:'):
                    explanation = line.split(':', 1)[1].strip()
                elif line.startswith('RISK:'):
                    risk = line.split(':', 1)[1].strip()
            
            tokens_used = 0
            if hasattr(response, 'usage') and response.usage:
                tokens_used = response.usage.total_tokens
            
            return {
                'classification': classification,
                'confidence': confidence,
                'explanation': explanation,
                'risk_level': risk,
                'inference_time': inference_time,
                'tokens_used': tokens_used
            }
            
        except Exception as e:
            return {
                'classification': 0,
                'confidence': 0.0,
                'explanation': f"Error: {str(e)}",
                'risk_level': "UNKNOWN",
                'inference_time': 0,
                'tokens_used': 0
            }
    
    def evaluate_dataset(self, X_test: np.ndarray, y_test: np.ndarray,
                        feature_names: List[str], dataset_name: str,
                        max_samples: int = 50) -> Dict[str, Any]:
        """Evaluate on a test dataset."""
        print(f"\nEvaluating on {dataset_name.upper()} dataset...")
        print(f"  Samples: {min(max_samples, len(X_test))}")
        
        n_samples = min(max_samples, len(X_test))
        indices = np.random.choice(len(X_test), n_samples, replace=False)
        X_sample = X_test[indices]
        y_sample = y_test[indices]
        
        predictions = []
        confidences = []
        explanations = []
        inference_times = []
        total_tokens = 0
        
        for i, (features, true_label) in enumerate(zip(X_sample, y_sample)):
            if i % 10 == 0:
                print(f"  Progress: {i}/{n_samples}")
            
            result = self.analyze_sample(features, feature_names)
            
            predictions.append(result['classification'])
            confidences.append(result['confidence'])
            explanations.append(result['explanation'])
            inference_times.append(result['inference_time'])
            total_tokens += result['tokens_used']
            
            time.sleep(0.5)  # Rate limiting
        
        predictions = np.array(predictions)
        confidences = np.array(confidences)
        
        accuracy = accuracy_score(y_sample, predictions)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_sample, predictions, average='weighted'
        )
        
        return {
            'dataset_name': dataset_name,
            'n_samples': n_samples,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'avg_confidence': float(np.mean(confidences)),
            'avg_inference_time': float(np.mean(inference_times)),
            'total_tokens': total_tokens,
            'sample_explanations': explanations[:3],
            'config': {
                'model': self.model,
                'api_base_url': self.config['api_base_url'],
                'temperature': self.temperature,
                'max_tokens': self.max_tokens
            }
        }


def main():
    print("="*60)
    print("GENAI THREAT DETECTION EVALUATION")
    print(f"Timestamp: {datetime.now()}")
    print("="*60)
    
    config = load_config()
    print(f"\nConfiguration:")
    print(f"  API Base URL: {config['api_base_url']}")
    print(f"  Model: {config['model']}")
    print(f"  Temperature: {config['temperature']}")
    
    if not OPENAI_AVAILABLE:
        print("Error: OpenAI client not available")
        return
    
    detector = GenAIThreatDetector(config)
    
    # Load datasets
    print("\nLoading datasets...")
    datasets = {}
    
    for name in ['bodmas', 'unsw']:
        path = DATA_PATH / f'{name}_processed.npz'
        if path.exists():
            data = np.load(path, allow_pickle=True)
            datasets[name] = {
                'X_test': data['X_test'],
                'y_test': data['y_test'],
                'feature_names': data['feature_names'].tolist()
            }
            print(f"  Loaded {name.upper()}: {data['X_test'].shape}")
    
    if not datasets:
        print("No datasets found!")
        return
    
    # Evaluate
    all_results = {}
    for name, data in datasets.items():
        result = detector.evaluate_dataset(
            data['X_test'],
            data['y_test'],
            data['feature_names'],
            name,
            max_samples=50
        )
        all_results[name] = result
        
        print(f"\n{name.upper()} Results:")
        print(f"  Accuracy: {result['accuracy']:.3f}")
        print(f"  F1-Score: {result['f1_score']:.3f}")
        print(f"  Avg Confidence: {result['avg_confidence']:.3f}")
    
    # Save results
    results_file = RESULTS_PATH / f'genai_results_{datetime.now():%Y%m%d_%H%M%S}.json'
    with open(results_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    
    print(f"\nResults saved to: {results_file}")
    print("\nEvaluation completed!")


if __name__ == "__main__":
    main()
