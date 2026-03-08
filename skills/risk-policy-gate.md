# Skill: Risk and Policy Gate

## Purpose

Enforce deterministic constraints before a recommendation is returned to the user.

## Inputs

- Candidate recommendation
- Risk profile and policy rules
- Market/liquidity/volatility checks

## Must Do

- Validate recommendation against hard limits.
- Trigger `abstain` when confidence or policy compliance is insufficient.
- Produce explicit violations and required mitigations.

## Must Not Do

- Never override hard policy violations.
- Never hide risk violations in user-facing output.

## Output

```json
{
  "approved": true,
  "violations": [],
  "warnings": [],
  "required_action": "none|reduce|abstain|human_review"
}
```
