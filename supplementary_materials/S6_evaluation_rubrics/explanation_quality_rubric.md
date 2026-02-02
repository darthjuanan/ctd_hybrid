# S6: Explanation Quality Evaluation Rubric

This document provides the standardized rubric used by human evaluators for explanation quality assessment, as referenced in Section 3.4 of the paper.

---

## Evaluation Overview

- **Evaluator Panel**: 5 senior cybersecurity analysts
- **Experience**: Mean 8.3 years (range: 5-14 years)
- **Organizations**: Financial services, healthcare, government
- **Samples Evaluated**: 50 randomly selected per evaluator
- **Inter-rater Reliability**: Krippendorff's alpha = 0.78

---

## Evaluation Dimensions

### Dimension 1: Clarity (1-10 scale)

How clearly does the explanation communicate the threat assessment?

| Score | Description |
|-------|-------------|
| 1-2 | **Unintelligible**: Cannot understand the explanation |
| 3-4 | **Poor**: Major confusion, significant interpretation required |
| 5-6 | **Adequate**: Understandable with some effort, minor ambiguities |
| 7-8 | **Good**: Clear and well-structured, easy to follow |
| 9-10 | **Excellent**: Crystal clear, no ambiguity, professionally written |

**Evaluation Criteria**:
- Logical structure and flow
- Use of appropriate terminology
- Absence of contradictions
- Conciseness without sacrificing completeness

---

### Dimension 2: Actionability (1-10 scale)

How useful is the explanation for taking concrete security actions?

| Score | Description |
|-------|-------------|
| 1-2 | **Not actionable**: No guidance for response |
| 3-4 | **Limited**: Vague suggestions, not specific enough |
| 5-6 | **Moderate**: Some actionable items, but incomplete |
| 7-8 | **Good**: Clear action items, prioritized recommendations |
| 9-10 | **Excellent**: Comprehensive, prioritized, immediately executable |

**Evaluation Criteria**:
- Specific remediation steps provided
- Prioritization of actions
- Feasibility of recommendations
- Alignment with standard incident response procedures

---

### Dimension 3: Usefulness (1-10 scale)

How useful is the explanation for incident response workflows?

| Score | Description |
|-------|-------------|
| 1-2 | **Not useful**: Would not inform any decision |
| 3-4 | **Limited**: Marginal value in incident response |
| 5-6 | **Moderate**: Provides some useful context |
| 7-8 | **Good**: Significantly aids investigation and response |
| 9-10 | **Excellent**: Essential for effective incident handling |

**Evaluation Criteria**:
- Relevance to analyst workflow
- Time savings in investigation
- Decision support quality
- Documentation value

---

## Comparison Baseline

For each sample, evaluators also rated SHAP-based feature importance explanations using the same rubric. SHAP outputs consisted of:
- Top 10 features with importance scores
- Feature contribution direction (positive/negative)
- No natural language context

This within-subject comparison enabled direct assessment of GenAI vs traditional explainability approaches.

---

## Evaluation Protocol

### Step 1: Sample Presentation
- Evaluator receives network traffic sample features
- Ground truth label provided (for context)
- Both GenAI and SHAP explanations presented (randomized order)

### Step 2: Independent Rating
- Evaluator rates each explanation on all three dimensions
- No discussion between evaluators during rating
- Rating time tracked (not limited)

### Step 3: Consensus Discussion (for high-variance items)
- Items with SD > 1.5 across raters flagged
- Evaluators review and justify ratings
- Final consensus score recorded
- Affected 8% of evaluations

---

## Scoring Guidelines

### For GenAI Explanations

**High scores (7-10) when**:
- Explanation correctly identifies threat type
- Technical analysis is accurate
- Recommendations are specific and appropriate
- Context is relevant to organizational needs

**Low scores (1-4) when**:
- Explanation misidentifies threat
- Technical details are incorrect
- Recommendations are generic or inappropriate
- Explanation is verbose without substance

### For SHAP Explanations

**High scores (7-10) when**:
- Feature importance aligns with analyst intuition
- Key indicators are highlighted
- Contribution directions are correct
- Format supports quick interpretation

**Low scores (1-4) when**:
- Important features are missing
- Feature names are not interpretable
- Importance scores seem arbitrary
- No context for decision-making

---

## Results Summary

### GenAI Explanations

| Dimension | Mean | SD | Range |
|-----------|------|-----|-------|
| Clarity | 7.6 | 1.2 | 5-10 |
| Actionability | 7.2 | 1.4 | 4-10 |
| Usefulness | 7.8 | 1.1 | 5-10 |

### SHAP Explanations

| Dimension | Mean | SD | Range |
|-----------|------|-----|-------|
| Clarity | 4.8 | 1.6 | 2-8 |
| Actionability | 3.2 | 1.3 | 1-6 |
| Usefulness | 4.1 | 1.5 | 2-7 |

### Comparative Improvement

| Dimension | GenAI - SHAP | Relative Improvement |
|-----------|-------------|---------------------|
| Clarity | +2.8 | +58% |
| Actionability | +4.0 | +125% |
| Usefulness | +3.7 | +90% |

---

## Limitations

- Subjective evaluation dependent on evaluator expertise
- Limited to English-language explanations
- May not generalize to all organizational contexts
- Evaluator fatigue may affect later ratings
