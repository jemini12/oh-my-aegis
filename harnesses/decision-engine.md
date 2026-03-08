# Decision Engine Harness

This harness runs a fast, evidence-first decision pipeline: one shared context snapshot, parallel domain analysis, conflict-aware synthesis, and deterministic risk gating.

## Required Inputs

- **System Prompt**: `prompts/system-decision-engine.md`
- **Analyst Skills**: Attach relevant specs from `skills/` (macro, equity, geopolitical, science/tech, risk gate, decision orchestrator).
- **Tools**: Load every tool in `tools/tool-catalog.json` for auditable evidence and policy checks.

## Execution Flow

1. **Intent + Scope**
   - Parse query, horizon, constraints, and required domains.
   - Define the minimum evidence set needed to avoid unsupported recommendations.
2. **Single External Snapshot (Shared Cache)**
   - Run once per decision:
     - `python3 tools/fetch_latest_context.py --symbols "^KS11,^KS200,KRW=X,CL=F,SOXX" --news-query "<region> market" --output data/latest-context.json`
   - Attach one snapshot to all analysts to avoid duplicate network fetches.
   - Require analysts to cite `fetched_at`, `quality.score`, and source timestamps.
3. **Parallel Analyst Passes**
   - Run Macro/FX, Equity/Materials, Geopolitical/Political, and Science/Tech concurrently.
   - Enforce evidence-backed outputs with explicit counter-signals and confidence.
4. **Synthesis (Conflict-Aware)**
   - Use `prompts/synthesis-template.md`.
   - Resolve disagreement explicitly, calibrate confidence downward on unresolved conflicts.
5. **Risk Gate (Deterministic)**
   - Evaluate with `prompts/risk-gate-template.md` + `skills/risk-policy-gate.md`.
   - If freshness/coverage/policy checks fail, output `abstain` or `human_review`.
6. **User Formatting**
   - Render final answer with `prompts/user-response-template.md`.

## Latency + Accuracy Controls

- One shared external snapshot per run.
- No second analyst pass unless risk gate fails or confidence disagreement is high.
- Freshness-first rule: stale or missing critical data lowers confidence or forces `abstain`.

## Logging

- Persist run id, step outputs, and timestamps.
- Persist tool input/output payloads for each stage.
- Record evidence freshness (`fetched_at`, per-source timestamps, quality metrics).

## Output Contract

Final response must include:

1. Recommendation (`buy`, `sell`, `hold`, or `abstain`)
2. Confidence (`0.0-1.0`)
3. Top drivers and at least one counterargument
4. Risk flags and policy status
5. Plain-language rationale for the end user
