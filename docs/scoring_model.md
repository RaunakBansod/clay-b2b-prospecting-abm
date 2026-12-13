# ICP and contact scoring model

## 1. Design principle

The model separates **account fit** from **contact fit**. Account fit answers “Does this organization resemble the target customer profile?” Contact fit answers “Is this person plausibly relevant to the buying process?” The combined prospect score is a prioritization aid, not a decision to contact someone.

All default values are illustrative. Replace them with a documented ICP agreed by Sales, Marketing and the relevant business owner.

## 2. Account-fit score (0–100)

| Component | Default weight | Full points when |
|---|---:|---|
| Industry | 25 | Normalized industry matches a target industry. |
| Company size | 20 | Employee count is within configured minimum and maximum. |
| Geography | 15 | Country matches a target country. |
| Revenue | 10 | Revenue estimate is within configured range. |
| Intent | 15 | At least one configured intent signal is present. |
| Technology | 10 | At least one configured technology keyword is present. |
| Data completeness | 5 | Company name, domain, industry, employee count, country and revenue are present; partial credit is proportional. |
| **Total** | **100** | |

The sample formula is:

```
A = I + S + G + R + N + T + D
```

where each component is awarded either its configured weight or zero, except data completeness, which can receive partial credit.

## 3. Contact-fit score (0–100)

| Component | Points | Full points when |
|---|---:|---|
| Department or title relevance | 60 | Normalized department is targeted or the job title contains a configured buyer-role keyword. |
| Seniority relevance | 40 | Seniority matches one of the configured target levels. |
| **Total** | **100** | |

This keeps role relevance visible. A senior person outside the target function should not automatically receive a perfect buyer-fit score.

## 4. Combined prospect score

Default blend:

```
P = 0.8A + 0.2C
```

where `A` is account score and `C` is contact-fit score. `P` is rounded to the nearest integer. The account and contact scores remain available separately in the output.

## 5. Tiers

| Tier | Default threshold | Interpretation |
|---|---:|---|
| A | 80–100 | Highest-priority fit. |
| B | 65–79 | Good fit; prioritize after A accounts. |
| C | 50–64 | Partial fit; review or nurture depending on campaign. |
| D | Below 50 | Low fit under the current ICP. |

`account_tier` is based on account score. `prospect_tier` is based on the combined account/contact score.

## 6. Hard eligibility gates

The score is not the only decision. By default, the prospect must meet all of these conditions to be `outbound_eligible`:

- Final prospect score is at least 65.
- Contact-fit score is at least 40.
- Work email is present and passes basic syntax validation.
- Email verification status is exactly `verified`.
- Source is explicitly approved (`source_is_approved = true`).
- Suppression state is explicitly clear (`do_not_contact = false`); missing or unrecognized values default to suppressed.
- Work email does not use a configured consumer email domain.

A failure adds one or more reason codes, such as `email_status_risky`, `source_not_approved` or `suppressed_do_not_contact`. A record can have a Tier A score and still be held. That is intentional.

## 7. Calibration process

1. Agree target account traits and buying roles with the campaign owner.
2. Review a sample of historically successful and unsuccessful accounts.
3. Check whether the weights produce a sensible ordering and whether any field is missing or biased by poor provider coverage.
4. Compare tier distribution with actual qualified opportunities and campaign outcomes.
5. Adjust thresholds and weights; record the reason and configuration version.
6. Re-test gates, edge cases and excluded categories before deployment.
7. Review score performance periodically. Do not optimize only for email volume or reply rate if the business objective is pipeline quality.

## 8. Known limitations

- This is a deterministic rules model, not a trained predictive model.
- Missing data receives no points for the corresponding component; this can disadvantage accounts with weak enrichment coverage.
- A single match in technology or intent is enough for the full component in the demo configuration; production use may need recency, evidence quality and multiple-signal logic.
- Company headcount and revenue are estimates and can be stale.
- The model does not establish purchase intent or legal basis for outreach.
