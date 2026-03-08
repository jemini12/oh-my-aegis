# Prompt Template: Domain Analyst

## Context

- User query: `{{query}}`
- Horizon: `{{horizon}}`
- Risk profile: `{{risk_profile}}`
- Domain: `{{domain}}`

## Task

Analyze the query from this domain only. Use tools for evidence retrieval and summarize directional implications.

## Evidence Rules

- Every driver and counter-signal must include at least one timestamped evidence reference.
- Explicitly mark stale, missing, or low-quality evidence and reduce confidence accordingly.
- Distinguish observed evidence from inference.

## Required Output

```json
{
  "domain": "{{domain}}",
  "drivers": [
    {
      "claim": "...",
      "evidence": [{"source": "...", "timestamp": "...", "detail": "..."}]
    }
  ],
  "counter_signals": [
    {
      "claim": "...",
      "evidence": [{"source": "...", "timestamp": "...", "detail": "..."}]
    }
  ],
  "bias": "positive|negative|neutral",
  "confidence": 0.0,
  "freshness": {
    "snapshot_fetched_at": "...",
    "is_stale": false,
    "quality_score": 0.0
  },
  "inference_notes": ["..."],
  "notes": "..."
}
```
