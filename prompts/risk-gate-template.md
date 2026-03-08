# Prompt Template: Risk Gate

## Inputs

- Candidate decision: `{{candidate_decision_json}}`
- Policy profile: `{{policy_json}}`
- Market conditions: `{{risk_context_json}}`

## Task

Validate decision against deterministic constraints. Return approval status and required adjustments.

## Gate Rules

- Reject or downgrade when evidence freshness is insufficient for the stated horizon.
- Reject when recommendation confidence is high but evidence quality is low.
- Require `abstain` or `human_review` when policy violations are unresolved.

## Required Output

```json
{
  "approved": true,
  "violations": [],
  "warnings": [],
  "required_action": "none|reduce|abstain|human_review",
  "freshness_check": {
    "passed": true,
    "details": ["..."]
  },
  "evidence_quality_check": {
    "passed": true,
    "details": ["..."]
  },
  "rationale": "..."
}
```
