# Decision Agent Catalog

Use this catalog to wire up the decision-engine harness. Each agent references a skill spec in `skills/` plus the relevant prompt or harness instructions.

| Agent | Scope | Skill Spec | Primary Prompt / Harness |
| --- | --- | --- | --- |
| Decision Orchestrator | Owns planning, synthesis, and final delivery. | `skills/decision-orchestrator.md` | `harnesses/decision-engine.md` |
| Macro / FX Analyst | Macro indicators, FX regimes, rates dynamics. | `skills/macro-fx-analyst.md` | `harnesses/parallel-analysts.md` + `prompts/analyst-template.md` |
| Equity / Materials Analyst | Equity indices, sectors, commodities, positioning. | `skills/equity-materials-analyst.md` | `harnesses/parallel-analysts.md` + `prompts/analyst-template.md` |
| Geopolitical / Political Analyst | Geopolitical risk, sanctions, policy shifts. | `skills/geopolitical-political-analyst.md` | `harnesses/parallel-analysts.md` + `prompts/analyst-template.md` |
| Science / Tech Analyst | Technology, innovation, supply-chain/semis. | `skills/science-tech-analyst.md` | `harnesses/parallel-analysts.md` + `prompts/analyst-template.md` |
| Risk / Policy Gate | Enforces deterministic policy guardrails. | `skills/risk-policy-gate.md` | `prompts/risk-gate-template.md` |

## How to Use

1. Determine which agents are required based on the user query.
2. Load the corresponding skill specs and prompt templates into your runtime.
3. Run analysts in parallel, gather their memos, then invoke the decision-engine harness for synthesis + risk gate.
4. Retain tool-call logs for each agent (see `tools/tool-catalog.json`) to preserve auditability.
