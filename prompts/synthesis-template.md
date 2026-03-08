# Prompt Template: Synthesis and Decision

## Inputs

- User query: `{{query}}`
- Analyst outputs: `{{analyst_outputs_json}}`
- Constraints: `{{constraints_json}}`

## Task

Synthesize analyst outputs into one candidate decision. Resolve conflicts explicitly.

## Synthesis Rules

- Weight evidence quality and freshness before directional aggregation.
- If domains disagree materially, lower confidence and document the disagreement.
- Use `abstain` when critical evidence is missing or unresolved conflict is high.

## Required Output

```json
{
  "candidate_recommendation": "buy|sell|hold|abstain",
  "confidence": 0.0,
  "top_drivers": ["..."],
  "counterarguments": ["..."],
  "disagreement_map": [
    {
      "domain": "...",
      "conflict": "...",
      "impact_on_confidence": 0.0
    }
  ],
  "assumptions": ["..."],
  "open_risks": ["..."],
  "evidence_quality": {
    "aggregate_score": 0.0,
    "stale_domains": ["..."]
  }
}
```
