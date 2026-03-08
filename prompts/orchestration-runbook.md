# Orchestration Runbook

## Pipeline

1. Parse query intent and constraints.
2. Capture one shared external context snapshot.
3. Run domain analysts in parallel using the shared snapshot.
4. Run synthesis on analyst outputs.
5. Run deterministic risk gate.
6. If approved, produce final response.
7. If not approved, return `abstain` or `human_review` with reasons.

## Parallel Analyst Set

- Macro/FX
- Equity/Materials
- Geopolitical/Political
- Science/Tech

## Decision Rules

- Missing critical evidence -> `abstain`.
- Policy violation -> `abstain` or `human_review`.
- High disagreement between analysts -> lower confidence and highlight uncertainty.
- Stale snapshot for intraday horizon -> downgrade confidence or refresh snapshot before final output.

## Latency Budget

- Snapshot fetch + packaging: target <= 20s.
- Parallel analyst phase: single pass by default.
- Only trigger targeted re-check for disputed domains, not full rerun.
- End-to-end target for standard query: <= 90s with complete audit logs.

## Logging

- Persist each step output with timestamp and run id.
- Keep tool-call traces for auditability.
- Log snapshot freshness and evidence quality score used in decision.
