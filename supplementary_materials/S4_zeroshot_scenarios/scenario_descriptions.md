# S4: Zero-Shot Scenario Descriptions

This document describes the three synthetic scenarios used to evaluate GenAI's zero-shot threat analysis capabilities, as referenced in Section 4.3.1 of the paper.

---

## Overview

Zero-shot evaluation assesses GenAI's ability to analyze novel threat types without prior training data. Three scenarios were designed representing emerging attack vectors grounded in recent threat intelligence literature.

---

## Scenario 1: AI-Generated Phishing Campaigns

### Threat Description

Modern phishing attacks leveraging AI-generated content that bypasses traditional pattern-based detection:
- Personalized spear-phishing with AI-crafted messages
- Deepfake-enhanced voice/video components
- Adaptive payload delivery based on target profiling

### Network Indicators Simulated

| Indicator | Value Range | Significance |
|-----------|-------------|--------------|
| Connection duration | 5-15 seconds | Brief C2 check-ins |
| Payload size | 50-200 KB | Malicious document range |
| Destination ports | 443, 8443 | HTTPS evasion |
| Connection frequency | Irregular bursts | Human-like pattern mimicry |
| Geographic origin | Unusual ASNs | Known hostile infrastructure |

### Feature Vector Characteristics

- Encrypted traffic (high entropy indicators)
- Domain Generation Algorithm (DGA) patterns in DNS
- Certificate anomalies (self-signed, recent issuance)
- User-agent string manipulation

### Expected GenAI Analysis Points

1. Recognition of social engineering attack pattern
2. Identification of credential harvesting indicators
3. Assessment of target value and exposure risk
4. Recommendations for user awareness and email filtering

---

## Scenario 2: IoT Botnet Command-and-Control

### Threat Description

Large-scale botnet infrastructure targeting IoT devices:
- Mirai/Mozi-style device recruitment
- Distributed denial-of-service (DDoS) coordination
- Cryptomining payload distribution

### Network Indicators Simulated

| Indicator | Value Range | Significance |
|-----------|-------------|--------------|
| Source ports | High ephemeral (49152+) | Bot communication |
| Packet rate | Very high (>1000/sec) | Scanning/attack traffic |
| Destination diversity | High entropy | Scanning behavior |
| Protocol | Telnet (23), SSH (22) | Default credential attacks |
| Payload patterns | Repetitive small packets | Command distribution |

### Feature Vector Characteristics

- High source-to-destination connection ratio
- Rapid sequential port access
- Low TTL values (compromised devices)
- Unusual geographic distribution
- Regular beacon intervals

### Expected GenAI Analysis Points

1. Identification of botnet recruitment patterns
2. Recognition of Mirai/Mozi signature behaviors
3. Assessment of network propagation risk
4. Recommendations for IoT segmentation and monitoring

---

## Scenario 3: Quantum-Safe Cryptographic Evasion

### Threat Description

Advanced persistent threat (APT) activity preparing for post-quantum cryptographic landscape:
- Harvest-now-decrypt-later data exfiltration
- Novel encryption algorithm probing
- Long-term infrastructure establishment

### Network Indicators Simulated

| Indicator | Value Range | Significance |
|-----------|-------------|--------------|
| Data volume | Very large (GB range) | Bulk exfiltration |
| Connection duration | Extended (hours) | Persistent access |
| Encryption overhead | Higher than standard | Novel crypto testing |
| Timing patterns | Off-hours, weekends | Covert operation |
| Destination | Unusual cloud providers | Data staging |

### Feature Vector Characteristics

- Sustained high-bandwidth connections
- Non-standard TLS versions/ciphers
- Regular large data transfers
- Low alert frequency (evading thresholds)
- Geographic anomalies in data flow

### Expected GenAI Analysis Points

1. Recognition of data staging and exfiltration patterns
2. Identification of APT tradecraft indicators
3. Assessment of long-term intelligence value
4. Recommendations for data loss prevention and monitoring

---

## Evaluation Methodology

### Scenario Generation

1. Synthetic feature vectors created based on threat intelligence
2. Feature distributions calibrated to published attack characteristics
3. No training data provided to GenAI (true zero-shot)

### Expert Assessment

- Panel: 5 cybersecurity analysts (mean experience: 8.3 years)
- Evaluation criteria: Threat identification accuracy, explanation quality
- Rating scale: 1-10 (plausibility of analysis)

### Results Summary

| Scenario | Mean Rating | SD | Assessment |
|----------|-------------|-----|------------|
| AI Phishing | 7.8 | 1.1 | Highly plausible |
| IoT Botnet | 8.2 | 0.9 | Highly plausible |
| Quantum Evasion | 6.9 | 1.4 | Plausible |

### Limitations

- Synthetic scenarios may not capture full complexity
- Expert judgment rather than ground truth
- Limited sample size (n=5 evaluators)
- Results represent capability demonstration, not benchmark
