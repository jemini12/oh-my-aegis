# Tool Catalog

`tool-catalog.json` defines Codex-callable tools using JSON input/output schemas.

## Intended Use

- Register these tools in your Codex runtime.
- Validate every tool call payload against `input_schema`.
- Validate every tool result against `output_schema`.
- Feed validated outputs into synthesis and risk-gate prompts.

## Minimum Required Tool Path

1. `fetch_*_context`
2. `score_decision_factors`
3. `run_risk_policy_gate`
4. `format_user_recommendation`

## External Snapshot Helper

`fetch_latest_context.py` is a lightweight helper that queries Yahoo Finance and Google News RSS before analyst passes. Example:

```bash
python3 tools/fetch_latest_context.py \
  --symbols "^KS11,^KS200,KRW=X,CL=F,SOXX" \
  --news-query "Korea stock market" \
  --timeout 12 \
  --retries 2 \
  --output data/latest-context.json
```

Attach the resulting JSON to analyst packets. Required fields to cite in memos:

- `fetched_at`
- Per-source timestamps in `quotes` / `news`
- `quality.score` and quality checks (`quote_coverage`, `error_count`, freshness ages)

Use one snapshot per decision run and share it across all analyst streams.
