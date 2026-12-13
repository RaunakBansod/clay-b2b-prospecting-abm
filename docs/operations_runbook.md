# Operations runbook

## Pre-run checks

- Confirm the input export is from the intended Clay table and campaign segment.
- Verify that the approved-source and do-not-contact columns are present and correctly mapped.
- Confirm the ICP and score configuration version for this campaign.
- Check that the file contains no unexpected production data before committing or sharing it.
- For API mode, verify HTTPS, configured API key, request limits and service health.

## Run the batch pipeline

```bash
prospect-pipeline --input clay_export.csv --output-dir output
```

The CLI prints counts for input rows, unique contacts, duplicates removed, unique accounts, outbound-ready contacts and held records.

## Review outputs

1. Review `scored_accounts.csv` to prioritize ABM accounts.
2. Review `scored_prospects.csv` for scores, tiers and reason codes.
3. Review `outbound_ready.csv` as a candidate handoff only; recheck suppression and business approval before activation.
4. Spot-check high-score and low-score records against source evidence.
5. Investigate unexpected shifts in duplicate counts, missing-field rates, verification statuses or tier distribution.

## Common issues

| Symptom | Likely cause | Action |
|---|---|---|
| Many rows have blank domains | Source website missing, malformed, or company matching failed. | Review source URLs and domain resolution; do not guess domains. |
| Most scores are low | ICP config is too narrow, input fields are not normalized, or enrichment is missing. | Inspect component scores and compare input values to config categories. |
| No rows are outbound-ready | Verification statuses are unmapped, source flag is false/missing, email missing, or suppression values are wrong. | Inspect `eligibility_reasons`; validate field mappings with synthetic test records. |
| Duplicate count jumps | Source list contains repeated contacts, email casing differs, or identity keys changed. | Inspect duplicate email/domain/name combinations and source behavior. |
| API responds 503 | `PIPELINE_API_KEY` is not configured. | Set the key in the service environment and restart. |
| API responds 401 | Header is missing or key does not match. | Confirm `X-API-Key` mapping; never print secrets in logs. |
| API responds 422 | JSON body does not match `{ "records": [...] }` or batch is empty/too large. | Confirm request schema and send at most 500 records per request. |

## Safe change process

1. Update `configs/icp.json` or `configs/scoring.json` in a branch.
2. Add or update tests for expected score and eligibility behavior.
3. Run `pytest -q` and the sample CLI.
4. Compare account-tier and outbound-ready counts before and after the change.
5. Get campaign-owner approval before using the new thresholds.
6. Record the reason for the change in the commit message or campaign documentation.

## Monitoring suggestions for a production implementation

Track operational metrics such as rows processed, provider error rates, enrichment coverage, duplicate rate, email-status distribution, API latency, held-record reasons and handoff failures. Track business outcomes separately, such as positive reply rate, meetings, qualified opportunities and account engagement. Do not label sample outputs from this repository as live operating metrics.
