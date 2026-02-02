# Hybrid GenAI-ML Framework for Cybersecurity Threat Detection

Supplementary code and materials for the paper:

> **"Beyond Performance Metrics: Demonstrating Generative AI's Unique Value Propositions in Cybersecurity Threat Detection through Hybrid Framework Integration"**
>
> *Frontiers in Big Data*, 2025

## Repository Structure

```
├── README.md
├── requirements.txt
├── config.example.yaml        # Configuration template
├── src/
│   ├── run_baseline_models.py      # Traditional ML classifiers
│   ├── run_genai_evaluation.py     # GenAI evaluation script
│   └── hybrid_framework.py         # Hybrid pipeline implementation
└── supplementary_materials/
    ├── S1_prompts_and_narration/
    ├── S2_S3_case_studies_scalability/
    ├── S4_zeroshot_scenarios/
    ├── S5_cross_domain_analyses/
    └── S6_evaluation_rubrics/
```

## Configuration

The GenAI component is designed to work with any OpenAI-compatible API. Configure your preferred provider:

```yaml
# config.yaml
genai:
  api_base_url: "https://api.openai.com/v1"  # or your provider
  model: "gpt-4"                              # or any compatible model
  temperature: 0.1
  max_tokens: 1000

# Environment variable for API key
# export GENAI_API_KEY="your-api-key"
```

### Supported Providers

| Provider | Base URL | Example Models |
|----------|----------|----------------|
| OpenAI | `https://api.openai.com/v1` | gpt-4, gpt-3.5-turbo |
| Local vLLM | `http://localhost:8000/v1` | Any hosted model |
| Ollama | `http://localhost:11434/v1` | llama3, mistral |
| Any OpenAI-compatible | Custom URL | Varies |

## Installation

```bash
pip install -r requirements.txt

# Copy and edit configuration
cp config.example.yaml config.yaml

# Set your API key
export GENAI_API_KEY="your-api-key"
```

## GenAI Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `temperature` | 0.1 | Low for consistent outputs |
| `max_tokens` | 1000 | Sufficient for explanations |
| `model` | Configurable | User's choice |

## Traditional ML Component

- Python 3.8+ with scikit-learn
- Models: Logistic Regression, SVM, Random Forest, MLP

## Datasets

1. **BODMAS**: Blue Hexagon Open Dataset for Malware Analysis
2. **UNSW-NB15**: Network intrusion detection benchmark

## Reproducibility Notes

Complete reproducibility of GenAI outputs is inherently limited due to:
1. Model version updates by API providers
2. Non-deterministic elements even with low temperature
3. Infrastructure-specific optimizations

Model versions and parameters are documented to maximize reproducibility.

## Citation

```bibtex
@article{hybrid_genai_cybersecurity_2025,
  title={Beyond Performance Metrics: Demonstrating Generative AI's Unique Value 
         Propositions in Cybersecurity Threat Detection through Hybrid Framework 
         Integration},
  journal={Frontiers in Big Data},
  year={2025},
  publisher={Frontiers Media SA}
}
```

## License

This project is released under the Unlicense - see [LICENSE](LICENSE) for details.
Free for any use without restriction
