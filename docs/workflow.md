# End-to-end workflow

## Workflow stages

| Stage | Input | Work performed | Output / decision |
|---|---|---|---|
| 1. Source intake | Approved company names, URLs, domains or list records | Import, attach source metadata, exclude records outside the agreed market/list scope. | Source account row. |
| 2. Account resolution | Company name and URL | Resolve canonical domain; normalize company identity; flag ambiguous or missing domains for review. | One account identity and domain. |
| 3. Firmographic enrichment | Canonical account | Populate industry, employee estimate, country, revenue estimate and company description where available. | Account profile. |
| 4. Technographic and intent enrichment | Account domain | Append relevant technology indicators and dated business signals from approved sources. | Enriched account profile with provenance. |
| 5. Contact discovery | Target account and buyer criteria | Find people matching target functions, title keywords and seniority. Avoid collecting unrelated contacts. | Candidate buyer contacts. |
| 6. Email waterfall | Candidate contact and known domain | Query configured work-email sources in order; stop or proceed according to configured fallback policy. | Candidate business email and source. |
| 7. Email verification | Candidate work email | Submit to configured verifier and retain raw provider result plus normalized status. | Verified / risky / invalid / unknown. |
| 8. Standardization and deduplication | Enriched contact rows | Normalize domains, email casing, lists, booleans and numeric values; dedupe exact email or fallback person/account key. | Unique, standardized prospect rows. |
| 9. Scoring | Account and contact attributes | Calculate weighted account-fit and contact-fit scores; combine them into a final score and tier. | Score and explainable breakdown. |
| 10. Eligibility | Score, verification, source and suppression state | Apply hard gates independent of score. Attach reason codes to every held record. | Outbound-ready or held. |
| 11. Activation | Outbound-ready records | Route to CRM/sequence tool after owner assignment and human review where required. | Campaign-ready prospect. |
| 12. Feedback | CRM and campaign outcomes | Capture bounce, reply, meeting, disqualification and account engagement outcomes. Use them to adjust ICP and source priorities. | Better targeting and workflow iteration. |

## Decision flow

```mermaid
flowchart TD
  A[New source account] --> B{Approved source?}
  B -->|No| X[Hold: source not approved]
  B -->|Yes| C[Enrich company and resolve domain]
  C --> D{Usable account identity?}
  D -->|No| Y[Review: missing or ambiguous account]
  D -->|Yes| E[Discover contacts by buyer criteria]
  E --> F{Relevant contact found?}
  F -->|No| Z[Keep account in account-level nurture/research queue]
  F -->|Yes| G[Find candidate work email]
  G --> H[Run configured email verification]
  H --> I[Normalize and deduplicate]
  I --> J[Calculate account and contact scores]
  J --> K{All eligibility gates pass?}
  K -->|No| L[Hold with explicit reason codes]
  K -->|Yes| M[Human review / CRM handoff]
  M --> N[Sequence enrollment under campaign rules]
  N --> O[Capture campaign outcome]
  O --> P[Refine ICP, source and scoring rules]
```

## Waterfall behavior

A waterfall is an ordered sequence of permitted enrichment sources. For each field:

1. Check whether a usable value is already present.
2. If absent, call the first configured provider.
3. Accept the result only if it passes the field's validation rule.
4. If no usable result is returned, continue to the next approved provider.
5. Save which provider supplied the value and when.
6. Stop when a usable result is found or all configured sources are exhausted.
7. Keep unresolved fields empty/unknown rather than fabricating values.

The exact providers, ordering, credits and retry policy are workspace decisions and should be documented in the live Clay table. This repository intentionally does not guess them.

## Failure and retry behavior

- **Provider timeout/rate limit:** retry according to provider guidance; cap retries and record the error. Do not create duplicate rows for a retry.
- **No enrichment result:** leave the field empty and route high-priority accounts to a controlled review queue.
- **Conflicting company matches:** do not merge automatically when domain/entity resolution is ambiguous.
- **No contact found:** retain the account at account level; do not invent a contact.
- **No email found:** keep the prospect out of outbound-ready output; optionally retry enrichment later.
- **Risky/catch-all email:** hold for manual review or apply an approved campaign-specific policy. Default reference behavior blocks it.
- **Duplicate contact:** retain one record and preserve non-empty fields from duplicate rows. Merge suppression/source-approval flags conservatively. If duplicate rows sharing an email disagree on company, domain, firmographics or role identity, set a review flag and hold the merged record before activation.
- **Suppression flag:** always blocks outbound eligibility regardless of score.

## Suggested operating cadence

Use event-driven updates when source records change, and periodically re-enrich fields that can become stale (job title, company status, email status and intent signals). The interval should be selected based on provider terms, campaign cadence and the organization's data-retention policy, not assumed by this template.
