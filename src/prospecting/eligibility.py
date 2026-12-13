"""Apply explicit quality, consent/source and suppression gates."""

from __future__ import annotations

from typing import Any

from .normalize import email_format_is_valid, normalize_token


def apply_eligibility(
    record: dict[str, Any],
    icp: dict[str, Any],
    scoring_config: dict[str, Any],
) -> dict[str, Any]:
    row = dict(record)
    reasons: list[str] = []

    if float(row.get("final_score") or 0) < float(scoring_config.get("minimum_outbound_score", 65)):
        reasons.append("below_minimum_score")
    if float(row.get("contact_fit_score") or 0) < float(scoring_config.get("minimum_contact_fit_score", 40)):
        reasons.append("contact_role_not_in_target")

    email = str(row.get("work_email") or "").strip().lower()
    email_status = normalize_token(row.get("email_verification_status"))
    if not email:
        reasons.append("missing_work_email")
    elif not email_format_is_valid(email):
        reasons.append("invalid_email_format")

    if scoring_config.get("require_verified_email", True) and email_status != "verified":
        reasons.append(f"email_status_{email_status}")
    if scoring_config.get("require_approved_source", True) and not row.get("source_is_approved", False):
        reasons.append("source_not_approved")
    if row.get("do_not_contact", True):
        reasons.append("suppressed_do_not_contact")
    if row.get("dedupe_requires_review", False):
        reasons.append("duplicate_identity_conflict")

    if scoring_config.get("block_consumer_email_domains", True) and "@" in email:
        email_domain = email.rsplit("@", 1)[1]
        consumer_domains = {normalize_token(x) for x in icp.get("consumer_email_domains", [])}
        if email_domain in consumer_domains:
            reasons.append("consumer_email_domain")

    row["outbound_eligible"] = not reasons
    row["eligibility_reasons"] = reasons
    return row
