# Clay workflow setup guide

This document is a build sheet for a Clay table. It describes the columns, ordering, field mapping and quality gates expected by the downstream reference pipeline. The exact buttons, provider actions and available integrations can differ by Clay workspace and plan.

## 1. Create the source table

Create a new table for the target campaign or segment. Keep one row per company at the initial account-sourcing stage. Suggested inputs:

- Company name
- Company website or domain
- Source name (for example, approved event list, partner referral or licensed database)
- Source URL or provider record reference
- Date added / imported
- Source approval flag
- Existing CRM account ID, if available

Do not discard source provenance after enrichment. It is needed to investigate bad data and apply source-specific usage restrictions.

## 2. Resolve and enrich the account

For each company row:

1. Normalize the website/domain and remove URL paths, tracking parameters and `www` prefixes for matching.
2. Resolve the canonical company identity. If multiple organizations share a name or the domain is unclear, route the row to review rather than silently choosing a match.
3. Enrich firmographic fields: industry, employee count/range, headquarters country, revenue estimate and company description.
4. Enrich technographic signals only where a useful, permitted source exists. Save technologies as a consistent multi-value field.
5. Add dated business signals relevant to the campaign, such as hiring, funding, expansion or technology change. Store the signal date/source when available.
6. Retain the provider/source for each critical enrichment field where your Clay table design permits it.

**Suggested columns:** `company_name`, `website`, `domain`, `industry`, `employee_count`, `country`, `annual_revenue_usd`, `technology_keywords`, `intent_signals`, `source_name`, `source_url`, `record_last_enriched_at`.

## 3. Apply account-level filters

Apply the agreed ICP before discovering large numbers of contacts. For example:

- Target industry categories.
- Employee count and/or revenue range.
- Target geography.
- Relevant technology footprint.
- Current buying signals, when the source is reliable and recent.

Use the included [`configs/icp.json`](../configs/icp.json) as a sample configuration, not as a statement of Aerchain's real ICP. Keep excluded industries, regions and account types explicit so the workflow can be audited.

## 4. Discover contacts by buying role

Search within qualified accounts using the buying committee and campaign brief. A typical structure could include:

| Field | Purpose |
|---|---|
| `first_name`, `last_name` | Contact identity. |
| `job_title` | Original job title returned by the source. |
| `department` | Normalized function such as marketing, growth, sales, procurement or operations. |
| `seniority` | Normalized level such as manager, director, VP, head or founder. |
| `linkedin_url` | Optional professional profile URL where supplied by an approved source. |
| `contact_source` | Provider or source reference for contact data. |

Prefer a small, relevant buying committee over a large list of unrelated employees. Keep both the original job title and normalized department/seniority to make the fit decision explainable.

## 5. Configure a work-email waterfall

Use only work-email sources that are approved for the intended use. An example provider-neutral waterfall:

1. Reuse an existing CRM work email only if its source and freshness are acceptable.
2. Try the primary connected contact-data provider.
3. If no usable email is returned, try the next approved provider.
4. Stop when a candidate email is found or configured providers are exhausted.
5. Save the provider that returned the value and the enrichment timestamp.

Suggested output fields: `work_email`, `email_discovery_source`, `email_discovered_at`.

Do not use guessed personal addresses as substitutes for missing work emails. Do not infer that an email is valid simply because its syntax looks correct.

## 6. Verify emails and normalize status

Connect the email verification provider available in the workspace. Map its raw result to a normalized status:

| Normalized status | Meaning in this reference project | Default action |
|---|---|---|
| `verified` | The configured verifier returned its verified/deliverable classification. | Continue to score and eligibility gates. |
| `risky` | Catch-all, accept-all, unknown-risk or similar uncertain result. | Hold for policy/manual review. |
| `invalid` | Provider identified the address as invalid/undeliverable. | Exclude from outbound-ready output. |
| `unknown` | No result, verifier error, unsupported value or not yet checked. | Hold; do not treat as verified. |

Store the original provider status in an audit field if possible, and map it to `email_verification_status` for the downstream pipeline. Also store `email_verification_source` and `email_verified_at`.

The Python reference code performs a syntax check as a second defensive measure. It does **not** query a verifier, validate a mailbox, or prove deliverability.

## 7. Apply suppression and source controls

Before scoring/handoff, map the following controls:

- `source_is_approved`: true only when the source is approved for the intended purpose and market.
- `do_not_contact`: true when the person/account is on an internal suppression list, opt-out list or other applicable exclusion list; map a reliable false only after the suppression check has run. Blank/unrecognized values are treated as suppressed by the reference pipeline.
- Existing CRM owner/account status where relevant.
- Duplicate or previously contacted state where relevant to the campaign.

Suppression must be checked again close to activation because a record can become ineligible after enrichment.

## 8. Standardize the final table

Use the column mapping in [`../configs/clay_table_blueprint.csv`](../configs/clay_table_blueprint.csv). At minimum, each contact row sent downstream should include:

- Account: company name, website/domain, industry, employee count, country, revenue.
- Signals: technology keywords and intent signals.
- Contact: first name, last name, job title, department, seniority, work email.
- Verification: email status and verification source.
- Provenance: source name and source URL/reference.
- Controls: approved-source flag and do-not-contact flag.

A stable schema reduces mapping errors when a workflow changes or new providers are added.

## 9. Send data to the scoring pipeline

### Option A: CSV handoff

Export the final Clay table as CSV. Run:

```bash
prospect-pipeline --input clay_export.csv --output-dir output
```

Use `outbound_ready.csv` as the candidate handoff and `scored_prospects.csv` / `scored_accounts.csv` for review.

### Option B: HTTP/API handoff

Deploy the optional FastAPI service behind HTTPS, set `PIPELINE_API_KEY`, and map Clay's HTTP/API request to `POST /score`.

- Header: `Content-Type: application/json`
- Header: `X-API-Key: <configured secret>`
- Body: `{"records": [{...}, {...}]}`

The response includes `accounts`, `records` and `outbound_ready`. Map only the returned fields your Clay workflow needs. Test with synthetic records before using live data. The API currently supports batches up to 500 records per request.

## 10. CRM and outbound activation

The repository deliberately stops at a qualification output. In the live workflow, route passing records to the CRM/sequence platform only after:

1. Rechecking suppression and existing contact/account state.
2. Confirming ownership and campaign membership rules.
3. Reviewing high-value or uncertain accounts where the business requires manual approval.
4. Ensuring message personalization is based on reliable, relevant information.
5. Applying channel, jurisdiction and organization-specific outreach policies.

Do not enroll every high-scoring contact automatically. A high score is prioritization, not consent or permission to contact.

## 11. QA checklist before enabling a new campaign

- [ ] Source list and intended use are approved.
- [ ] Company matching and domain resolution are spot-checked.
- [ ] ICP fields use normalized values.
- [ ] Buyer functions, title keywords and seniority rules are reviewed by the campaign owner.
- [ ] Email waterfall provider order and fallbacks are documented.
- [ ] Verification statuses map correctly to verified/risky/invalid/unknown.
- [ ] Duplicate handling is tested on repeated contacts and changed emails.
- [ ] Suppression flags are mapped, blanks are handled conservatively, and duplicate conflicting flags are tested.
- [ ] API/CSV field mapping matches the data contract.
- [ ] A sample batch is reviewed before CRM/sequence activation.
