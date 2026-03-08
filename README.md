# Codex Decision Engine Kit

This directory contains reusable artifacts to run the decision engine with a Codex-style analyst stack (macro, equity, geopolitical, science/tech, risk gate).

## Structure

- `AGENTS.md`: catalog of available decision agents and their skill specs.
- `harnesses/`: runbooks for orchestrating the overall decision engine and the parallel analyst passes.
- `prompts/`: prompt markdown templates for system, analyst, synthesis, risk gate, and user response steps.
- `skills/`: role-specific skill specs for analysts, the orchestrator, and the risk-policy gate.
- `tools/`: tool catalog and JSON schemas for structured tool calls.

## Recommended Flow

1. Load `prompts/system-decision-engine.md` as the base system prompt.
2. Select and attach relevant skill files from `skills/` based on query scope (see `AGENTS.md`).
3. Register tools from `tools/tool-catalog.json`.
4. Capture one shared external context snapshot (`tools/fetch_latest_context.py`) and attach it to all analyst streams.
5. Execute analyst passes -> synthesis -> risk gate using the guidance in `harnesses/`.
6. Use targeted re-checks only for disputed domains (avoid full reruns unless required).
7. Format the final user recommendation with `prompts/user-response-template.md`.

## Output Contract

Every final answer should include:

- Recommendation (`buy`, `sell`, `hold`, or `abstain`)
- Confidence (`0.0` to `1.0`)
- Top drivers and counterarguments
- Risk flags and policy status
- Plain-language rationale for user

## Speed + Accuracy Defaults

- One snapshot per decision run, reused by all analysts.
- Confidence must incorporate evidence freshness and quality.
- If critical evidence is stale or missing, downgrade confidence or abstain.
