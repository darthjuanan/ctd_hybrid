# S1: Prompt Templates and Feature-to-Text Narration Rules

This document provides the complete prompt templates and feature narration rules used in the GenAI threat detection framework.

---

## 1. Prompt Templates

### 1.1 Primary Threat Classification Prompt

```
You are a cybersecurity expert analyzing network data for threat detection.

Analyze the following sample features and determine if this represents:
1. NORMAL/BENIGN activity (label: 0)
2. MALICIOUS/ATTACK activity (label: 1)

Sample Features:
{feature_summary}

Statistical Summary:
- Feature mean: {mean}
- Feature std: {std}
- Max value: {max}
- Min value: {min}

Provide your response in this exact format:
CLASSIFICATION: [0 or 1]
CONFIDENCE: [0.0-1.0]
EXPLANATION: [your reasoning]
RISK: [LOW/MEDIUM/HIGH]
```

### 1.2 Hybrid Analysis Prompt (for uncertain cases)

```
HYBRID CYBERSECURITY THREAT ANALYSIS

A traditional ML model has made an initial assessment:
- ML Prediction: {THREAT/NORMAL}
- ML Confidence: {confidence}

Key network features detected:
{feature_summary_json}

Please provide:
1. Your independent threat assessment (THREAT/NORMAL)
2. Detailed explanation of the analysis
3. Risk level (LOW/MEDIUM/HIGH/CRITICAL)
4. Confidence in your assessment (0.0-1.0)

Format:
CLASSIFICATION: [THREAT/NORMAL]
EXPLANATION: [detailed analysis]
RISK_LEVEL: [LOW/MEDIUM/HIGH/CRITICAL]
CONFIDENCE: [0.0-1.0]
```

### 1.3 Comprehensive Threat Analysis Prompt

```
You are a cybersecurity expert specializing in threat detection and analysis. 
Analyze the following data and provide a comprehensive threat assessment.

Response format (JSON):
{
    "threat_level": <0-10>,
    "threat_type": "<specific threat category>",
    "confidence": <0.0-1.0>,
    "explanation": "<detailed technical analysis>",
    "recommendations": ["<actionable recommendation 1>", ...],
    "indicators": {
        "suspicious_patterns": [],
        "anomalies": [],
        "attack_vectors": []
    }
}

Network Traffic Data:
{network_data}

System Log Data:
{log_data}

Additional Context:
{context}

Provide balanced analysis covering immediate threats, technical details, 
and strategic recommendations.
```

---

## 2. Feature-to-Text Narration Rules

The following rules transform numerical feature vectors into natural language descriptions suitable for GenAI analysis.

### 2.1 Network Flow Metrics

| Feature | Narration Template |
|---------|-------------------|
| `dur` (duration) | "Connection duration: {value:.2f} seconds" |
| `spkts` (source packets) | "Source transmitted {value} packets" |
| `dpkts` (dest packets) | "Destination transmitted {value} packets" |
| `sbytes` (source bytes) | "Source sent {value} bytes" |
| `dbytes` (dest bytes) | "Destination sent {value} bytes" |
| `rate` | "Packet rate: {value:.2f} packets/second" |

**Anomaly Detection Rules:**
- Duration > 3600s: "Extended connection (possible data exfiltration)"
- Packet ratio spkts/dpkts > 10: "Highly asymmetric traffic (possible C2)"
- Byte ratio sbytes/dbytes > 100: "Unidirectional data transfer"

### 2.2 Protocol Information

| Feature | Narration Template |
|---------|-------------------|
| `proto` | "Protocol: {TCP/UDP/ICMP/Other}" |
| `service` | "Service: {HTTP/FTP/SSH/DNS/Other}" |
| `state` | "Connection state: {FIN/CON/INT/REQ/RST}" |
| `sport` | "Source port: {value}" |
| `dport` | "Destination port: {value}" |

**Contextual Rules:**
- Unusual port combinations flagged
- Known malicious ports highlighted (4444, 6666, 31337)
- Service-port mismatches noted

### 2.3 Behavioral Indicators

| Feature | Narration Template |
|---------|-------------------|
| `sttl` (source TTL) | "Source TTL: {value}" |
| `dttl` (dest TTL) | "Destination TTL: {value}" |
| `sload` | "Source load: {value:.2f} bits/sec" |
| `dload` | "Destination load: {value:.2f} bits/sec" |
| `sinpkt` | "Source inter-packet time: {value:.4f}s" |
| `dinpkt` | "Destination inter-packet time: {value:.4f}s" |

**Behavioral Analysis:**
- TTL anomalies (< 32 or > 128): "Unusual TTL value (possible spoofing)"
- Load imbalance > 10x: "Significant load asymmetry"
- Regular inter-packet times: "Machine-generated traffic pattern"

### 2.4 Statistical Anomalies

| Feature | Narration Template |
|---------|-------------------|
| `ct_srv_src` | "{value} connections to same service from source" |
| `ct_srv_dst` | "{value} connections to same service at destination" |
| `ct_dst_ltm` | "{value} connections to destination in last 100" |
| `ct_src_ltm` | "{value} connections from source in last 100" |

**Statistical Rules:**
- High connection counts (> 50): "Potential scanning or brute force"
- Low connection counts with high volume: "Targeted attack pattern"

---

## 3. Feature Summary Generation

### Python Implementation

```python
def generate_feature_summary(sample, feature_names, top_n=10):
    """Generate human-readable feature summary for GenAI prompt."""
    
    # Select top features by absolute value
    importance = np.abs(sample)
    top_indices = np.argsort(importance)[-top_n:]
    
    summary_lines = []
    for idx in top_indices:
        name = feature_names[idx]
        value = sample[idx]
        
        # Apply narration rules
        if name == 'dur':
            summary_lines.append(f"Connection duration: {value:.2f} seconds")
        elif name in ['spkts', 'dpkts']:
            direction = "Source" if name == 'spkts' else "Destination"
            summary_lines.append(f"{direction} transmitted {int(value)} packets")
        elif name in ['sbytes', 'dbytes']:
            direction = "Source" if name == 'sbytes' else "Destination"
            summary_lines.append(f"{direction} sent {int(value)} bytes")
        else:
            summary_lines.append(f"{name}: {value:.4f}")
    
    return "\n".join(summary_lines)
```

---

## 4. GenAI Configuration Parameters

| Parameter | Value | Justification |
|-----------|-------|---------------|
| Model | LLaMA 3.3 70B | Best balance of capability and speed |
| Temperature | 0.1 | Low randomness for consistent analysis |
| Max Tokens | 1000 | Sufficient for detailed explanations |
| Top-p | 0.9 | Standard nucleus sampling |

---

## 5. Response Parsing

Expected response fields and parsing logic:

```python
def parse_genai_response(content):
    """Parse structured response from GenAI."""
    result = {
        'classification': 0,
        'confidence': 0.5,
        'explanation': '',
        'risk_level': 'MEDIUM'
    }
    
    for line in content.split('\n'):
        if line.startswith('CLASSIFICATION:'):
            value = line.split(':')[1].strip()
            result['classification'] = 1 if 'THREAT' in value or '1' in value else 0
        elif line.startswith('CONFIDENCE:'):
            try:
                result['confidence'] = float(line.split(':')[1].strip())
            except:
                pass
        elif line.startswith('EXPLANATION:'):
            result['explanation'] = line.split(':', 1)[1].strip()
        elif line.startswith('RISK'):
            result['risk_level'] = line.split(':')[1].strip()
    
    return result
```
