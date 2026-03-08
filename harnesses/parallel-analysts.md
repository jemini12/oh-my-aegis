# Parallel Analyst Harness

Use this harness when orchestrating the macro, equity/materials, geopolitical/political, and science/tech analysts before synthesis.

## Inputs

- **Skill Specs**: `skills/macro-fx-analyst.md`, `skills/equity-materials-analyst.md`, `skills/geopolitical-political-analyst.md`, `skills/science-tech-analyst.md`.
- **Prompt Template**: `prompts/analyst-template.md`.
- **Tools**: Context fetchers from `tools/tool-catalog.json` (`fetch_macro_fx_context`, `fetch_market_materials_context`, `fetch_event_risk_context`).

## Steps

1. Clone the user query and constraints for each analyst stream.
2. Pull external market/news context once before anyone writes. Run `python3 tools/fetch_latest_context.py --symbols "^KS11,^KS200,KRW=X,CL=F,SOXX" --news-query "Korea stock market" --output data/latest-context.json` (adjust symbols/query per brief).
3. Attach the same JSON snapshot to every analyst packet. Require citation of `fetched_at`, `quality.score`, and source timestamps. If script errors are present, analysts must downgrade confidence and note missing evidence.
4. Force each analyst to:
   - Identify key signals
   - State directional bias and confidence
   - Flag missing evidence or red-team counterarguments
   - Explicitly separate observed evidence from inference
5. Collect outputs and route them into the synthesis harness.

## Fast-Path Rules

- Skip second-pass analysis when confidence spread across analysts is <= 0.20 and no hard policy risk is flagged.
- Trigger targeted re-check (only disputed domains) when confidence spread is > 0.20 or risk gate reports violation candidates.
- Reuse existing snapshot unless it is older than 30 minutes for intraday decisions.

## Logging

- Persist each analyst memo with a timestamp + analyst identifier.
- Record the tool payloads/results used by that analyst for traceability.
- Record confidence spread and whether fast-path or re-check path was used.
