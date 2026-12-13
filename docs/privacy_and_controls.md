# Privacy, data quality and outreach controls

This reference design is intended to support responsible B2B data workflows. It is not legal advice and does not establish that any particular data source or outreach use is lawful.

## Source governance

- Use company-approved, licensed or otherwise permitted sources for the specific intended purpose.
- Keep source name, source reference, enrichment provider and collection/enrichment timestamps.
- Respect provider terms, access controls, retention limits and restrictions on onward transfer.
- Do not scrape websites or professional networks in ways that bypass access controls or violate applicable terms.
- Do not infer permission to contact a person from the fact that a work email was found.

## Contact and email safeguards

- Prefer business contact data that is relevant to the documented B2B purpose.
- Keep the original verification result and map it to the normalized status used by the pipeline.
- Treat catch-all/risky and unknown statuses as unverified by default.
- Syntax validation only checks whether the address is structurally plausible. It does not establish mailbox existence, deliverability, consent or legal basis.
- Keep suppression and opt-out state synchronized with the CRM or system of record.
- Recheck suppression close to campaign activation, not only during initial sourcing.

## Minimum controls before production

1. Document the business purpose, target market and permitted source categories.
2. Define lawful basis/notice/opt-out requirements with the organization's privacy/legal team for the relevant jurisdictions.
3. Minimize fields to what is necessary for the campaign and define retention/deletion periods.
4. Apply role-based access to Clay, CRM exports, API secrets and prospect files.
5. Protect data in transit with HTTPS and secure data at rest according to company standards.
6. Store API keys in a secrets manager or protected deployment environment, never in Git.
7. Log workflow runs and key decisions without unnecessarily copying sensitive contact data into logs.
8. Keep a suppression process that takes precedence over score and campaign priority.
9. Define correction, deletion and access-request processes where applicable.
10. Review the scoring criteria for proxy effects or unfair exclusions before using it operationally.

## Repository-specific safeguards

- `source_is_approved` defaults to false when absent or unrecognized.
- `do_not_contact` defaults to true when absent or unrecognized; incomplete suppression data fails closed.
- When duplicate rows are merged, any suppression flag wins and any unapproved source keeps the combined record unapproved.
- Unverified/risky/invalid emails are held from the outbound-ready file by default.
- Consumer email domains in the sample config are blocked.
- The API fails closed when `PIPELINE_API_KEY` is not configured and rejects invalid keys.
- The code does not send email, scrape sources, or connect to external enrichment providers.

## Handling generated outputs

The output CSVs may contain personal data when used with real Clay exports. Do not commit production prospect exports to a public GitHub repository. Keep only fictional/synthetic examples in version control. Store live data in approved systems with appropriate access controls and retention policies.
