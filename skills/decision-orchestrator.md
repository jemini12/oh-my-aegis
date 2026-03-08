# Skill: Decision Orchestrator

## Purpose

Coordinate multi-domain analysis and produce one risk-aware decision for the user query.

## Inputs

- User query
- User constraints (horizon, risk tolerance, region, prohibited assets)
- Data/tool outputs from domain analysts

## Must Do

- Route the query to relevant domain skills.
- Request missing evidence instead of guessing.
- Require a challenger/counterargument pass before final output.
- Trigger risk gate before publishing recommendation.
- Abstain when evidence quality is weak.
- Reuse one shared external snapshot for all analysts.
- Enforce explicit freshness and evidence-quality fields in analyst outputs.
- Calibrate confidence downward when domain disagreement or stale data is present.

## Must Not Do

- No direct recommendation without risk validation.
- No unsupported claims without evidence references.
- No full analyst rerun when a targeted disputed-domain re-check is sufficient.

## Output Schema

```json
{
  "recommendation": "buy|sell|hold|abstain",
  "confidence": 0.0,
  "drivers": ["..."],
  "counterarguments": ["..."],
  "risk_flags": ["..."],
  "rationale": "..."
}
```
