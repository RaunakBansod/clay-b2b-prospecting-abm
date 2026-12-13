# Data dictionary

The Clay-to-pipeline contract is defined by [`configs/clay_table_blueprint.csv`](../configs/clay_table_blueprint.csv). This document explains the fields and expected semantics.

| Field | Entity | Type | Required for scoring/handoff | Notes |
|---|---|---|---|---|
| `company_name` | Account | String | Strongly recommended | Legal/trading name as returned by the source. |
| `website` | Account | URL/string | Recommended | Company website; may be used to derive domain. |
| `domain` | Account | String | Recommended | Canonical lowercase company domain without scheme, path or `www`; never infer it from a contact email domain. |
| `industry` | Account | String | Recommended | Normalize against a controlled category list. |
| `employee_count` | Account | Number | Recommended | Estimated count; avoid mixing count and employee-range labels. |
| `country` | Account | String | Recommended | Normalize country names consistently. |
| `annual_revenue_usd` | Account | Number | Optional | Numeric USD estimate; document currency conversion if source is not USD. |
| `technology_keywords` | Account | List/string | Optional | Semicolon-delimited or list of technologies. |
| `intent_signals` | Account | List/string | Optional | Semicolon-delimited/list; keep signal date/source where possible. |
| `first_name` | Contact | String | Recommended | Contact first name. |
| `last_name` | Contact | String | Recommended | Contact last name. |
| `full_name` | Contact | String | Optional | If absent, derived from first and last name. |
| `job_title` | Contact | String | Recommended | Preserve original title; do not replace with normalized department. |
| `department` | Contact | String | Recommended | Normalized function used by role scoring. |
| `seniority` | Contact | String | Recommended | Normalized level used by role scoring. |
| `work_email` | Contact | String | Required for outbound | Business email candidate; syntax is checked, mailbox deliverability is not. |
| `email_verification_status` | Contact | Enum | Required for outbound | `verified`, `risky`, `invalid` or `unknown`. |
| `email_verification_source` | Provenance | String | Recommended | Verifier/provider name. |
| `source_name` | Provenance | String | Recommended | Source list or data provider label. |
| `source_url` | Provenance | URL/string | Recommended | Original record reference or source URL. |
| `source_is_approved` | Control | Boolean | Required for outbound | Must be explicitly true. Missing/unknown is treated as false. |
| `do_not_contact` | Control | Boolean | Required for outbound | True always blocks the prospect. Missing or unrecognized values default to true (suppressed) so incomplete suppression data fails closed. |
| `record_last_enriched_at` | Provenance | Timestamp | Recommended | Timestamp for freshness checks and re-enrichment. |

## Derived output fields

| Field | Meaning |
|---|---|
| `score_industry` ... `score_completeness` | Individual account score components; completeness uses account fields only. |
| `account_score` | Sum of the weighted account-fit components, from 0 to 100; independent of contact name, title and email. |
| `account_tier` | Tier based on account score only. |
| `contact_fit_score` | Buyer-role fit score, from 0 to 100. |
| `final_score` | Configured blend of account score and contact fit. |
| `prospect_tier` | Tier based on the final combined score. |
| `dedupe_conflicts` / `dedupe_conflict_values` / `dedupe_requires_review` | Conflicting identity/account fields and their observed values across duplicate rows; any conflict requires manual review. |
| `dedupe_email_verification_statuses` | Different verification states observed for the same email across duplicate rows; the most restrictive state is retained and the alternatives are recorded for audit. |
| `outbound_eligible` | True only when all configured score, email, source, suppression and duplicate-identity gates pass. |
| `eligibility_reasons` | List of reason codes explaining why a record is held. |
| `abm_status` | Account-level rollup: has an outbound-ready contact or needs review. |

## Expected input formats

- Boolean values may be `true/false`, `yes/no`, `1/0` or actual booleans.
- Multi-value fields can be semicolon, comma or pipe delimited, or JSON arrays.
- Email addresses are normalized to lowercase.
- Website values can include a scheme and path; the domain is extracted.
- Employee count and revenue can include commas and a leading dollar sign. Revenue must be numeric USD after normalization.
