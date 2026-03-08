# Prompt Template: User Response

Convert structured decision outputs into a clear user-facing answer.

## Inputs

- Final decision bundle: `{{final_decision_json}}`

## Style Rules

- Short, direct, plain language.
- Recommendation first.
- Include key reasons and risks.
- State confidence and what would invalidate the call.

## Output Format

```text
Recommendation: <buy|sell|hold|abstain>
Confidence: <0.00>
Why: <top 2-3 reasons>
Risks: <top 1-3 risks>
What would change this: <conditions>
```
