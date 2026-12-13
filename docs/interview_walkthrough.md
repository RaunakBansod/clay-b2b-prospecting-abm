# Interview walkthrough

Use this as a preparation note, not as a script to claim work that was not personally performed. Keep the explanation aligned with what you actually configured and operated in Clay.

## 60–90 second project explanation

“I think about the workflow as a sequence of data-quality and prioritization steps rather than just finding a list of emails. I start with a defined account segment and approved source data. In Clay, I structure the account table, enrich company attributes, and use those attributes to decide which accounts are worth deeper research. Then I discover contacts against the functions and seniority levels relevant to the campaign. For work emails, I use a verification result rather than treating a generated address as automatically valid. I also keep source and verification fields so the records can be reviewed.

The final dataset is structured around both the account and the contact. That makes it useful for ABM: the account can be prioritized based on company fit, while the contact can be prioritized based on role relevance. Before outbound handoff, I would apply duplicate, email-status, source-approval and suppression checks. This repository documents that design and includes a small Python reference pipeline for normalization, transparent scoring and the eligibility gates.”

## Be precise about ownership

Separate these statements in an interview:

- **What you personally did in Clay:** name the actual tables, enrichments, filters, verification integrations, providers, outputs and campaign use that you truly configured.
- **What this repository adds:** a documented reference architecture, sample Clay field contract, configurable Python scoring pipeline, account rollup, optional API endpoint and tests.
- **What is illustrative:** ICP weights, sample provider statuses, sample companies and demo counts in this repository.

Do not say the Python scoring API was deployed at Aerchain unless it actually was. Do not name enrichment providers unless you used them and can explain the workflow.

## Likely technical follow-up questions

**Why separate account score and contact score?**

A company can be a strong ICP fit while a specific employee is not part of the buying committee. Keeping the scores separate makes account prioritization and contact relevance independently explainable.

**What happens when an email is catch-all or unknown?**

It is held by default. A syntax check is not enough to classify an address as deliverable. The actual verifier's status, source and timestamp should be retained.

**How would you reduce duplicate records?**

Normalize email casing and company domains, deduplicate exact work emails first, and use a conservative company-domain/name/title fallback when email is missing. Keep unresolved company domains unresolved rather than inferring them from a person’s email. When duplicate rows conflict on suppression or source approval, merge those controls conservatively so a suppression wins and an unapproved source cannot be overridden by row order. If the same email maps to conflicting company or role details, hold the merged record for manual identity review.

**How do you decide which account to prioritize?**

Define ICP criteria with the business team, score transparent components such as industry, company size, geography, revenue, technology and intent, then compare the result with qualified pipeline and campaign outcomes to calibrate weights.

**How do you avoid sending to the wrong people?**

Use buyer-role and seniority filters, keep source provenance, require an approved source and verified email, check suppression, and include human review where campaign policy requires it. A high score is not permission to contact someone.

**How would you measure if the workflow is working?**

Operationally: enrichment coverage, duplicate rate, verification-status distribution, API failures and time spent preparing a target list. Commercially: qualified account coverage, positive reply rate, meetings and opportunities from the target segment. Use real campaign data, not the synthetic demo counts.
