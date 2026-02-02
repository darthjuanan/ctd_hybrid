# S5: Cross-Domain Sector-Specific Analyses

This document provides detailed sector-specific analyses demonstrating GenAI's cross-domain adaptability using a single model deployment without domain-specific training, as referenced in Section 4.3.2 of the paper.

---

## Overview

Three industry domains were evaluated:
1. Financial Services
2. Healthcare
3. Industrial Control Systems (ICS)

Expert reviewers (n=5, mean experience: 8.3 years) assessed explanations using standardized rubrics.

---

## 1. Financial Services Sector

### Domain Characteristics
- High-frequency transaction monitoring
- Regulatory compliance (PCI-DSS, SOX)
- Fraud detection and AML focus
- Real-time decision requirements

### Evaluation Scenarios

**Scenario 1.1: Credential Stuffing Attack**
- Pattern: Automated login attempts with leaked credentials
- Indicators: High connection rate, distributed IPs, session anomalies
- GenAI Focus: Account takeover risk, financial impact

**Scenario 1.2: Wire Transfer Fraud**
- Pattern: Unauthorized transaction after BEC
- Indicators: Unusual API calls, off-hours activity, geographic anomalies
- GenAI Focus: Transaction legitimacy, authorization chain

**Scenario 1.3: ATM Network Intrusion**
- Pattern: Lateral movement to ATM management
- Indicators: Protocol anomalies, unusual firmware patterns
- GenAI Focus: Physical security, cash-out risk

### Assessment Summary

| Dimension | Score (1-10) | Rating |
|-----------|--------------|--------|
| Technical Accuracy | 7.4 | Good |
| Domain Relevance | 7.8 | Good |
| Actionability | 7.2 | Good |
| Regulatory Context | 6.9 | Adequate |

---

## 2. Healthcare Sector

### Domain Characteristics
- PHI sensitivity (HIPAA compliance)
- Medical device connectivity
- Patient safety implications
- Care continuity requirements

### Evaluation Scenarios

**Scenario 2.1: EHR Data Exfiltration**
- Pattern: Gradual extraction from patient database
- Indicators: Unusual queries, off-hours access, large transfers
- GenAI Focus: PHI exposure, breach notification requirements

**Scenario 2.2: Medical Device Compromise**
- Pattern: Ransomware targeting connected equipment
- Indicators: Anomalous device communication, firmware violations
- GenAI Focus: Patient safety, care continuity

**Scenario 2.3: Telehealth Platform Attack**
- Pattern: MITM on video consultations
- Indicators: Certificate anomalies, session hijacking
- GenAI Focus: Privacy violations, clinical decision integrity

### Assessment Summary

| Dimension | Score (1-10) | Rating |
|-----------|--------------|--------|
| Technical Accuracy | 7.2 | Good |
| Domain Relevance | 7.6 | Good |
| Actionability | 6.8 | Adequate |
| Patient Safety Context | 7.1 | Good |

---

## 3. Industrial Control Systems Sector

### Domain Characteristics
- OT network segmentation
- Safety-critical process control
- Legacy protocols (Modbus, DNP3)
- Physical consequence awareness

### Evaluation Scenarios

**Scenario 3.1: SCADA Reconnaissance**
- Pattern: Network scanning of control systems
- Indicators: Unusual Modbus/DNP3 queries, IT/OT boundary violations
- GenAI Focus: Reconnaissance stage, escalation risk

**Scenario 3.2: PLC Logic Manipulation**
- Pattern: Unauthorized PLC code modification
- Indicators: Engineering workstation anomalies, firmware downloads
- GenAI Focus: Process safety, physical damage potential

**Scenario 3.3: Safety System Targeting**
- Pattern: Triton/TRISIS-style SIS attack
- Indicators: SIS communication anomalies, configuration changes
- GenAI Focus: Safety system integrity, disaster prevention

### Assessment Summary

| Dimension | Score (1-10) | Rating |
|-----------|--------------|--------|
| Technical Accuracy | 6.8 | Adequate |
| Domain Relevance | 7.4 | Good |
| Actionability | 6.5 | Adequate |
| Safety Context | 7.0 | Good |

---

## Cross-Domain Comparison

### Overall Scores

| Domain | Mean Score | Inter-rater Agreement |
|--------|-----------|----------------------|
| Financial Services | 7.3 | alpha = 0.76 |
| Healthcare | 7.2 | alpha = 0.79 |
| Industrial Control | 6.9 | alpha = 0.74 |
| **Average** | **7.1** | **alpha = 0.76** |

### Key Findings

1. **Consistent Performance**: GenAI maintained adequate-to-good ratings across all domains without domain-specific training

2. **Domain-Agnostic Strengths**:
   - Threat identification and classification
   - Attack lifecycle recognition
   - Impact assessment methodology

3. **Domain-Specific Challenges**:
   - Proprietary protocol specifics need expert refinement
   - Regulatory nuances vary by jurisdiction
   - Operational recommendations require validation

### Methodology Notes

- Evaluators: 5 senior analysts (mean: 8.3 years, range: 5-14)
- Protocol: Independent blind assessment
- Sample: 50 scenarios per domain (150 total)
- Reliability: Krippendorff's alpha = 0.78

### Limitations

- Limited evaluator sample (n=5)
- Synthetic scenario generation
- Expert judgment, not ground truth
- Results may not generalize to production
