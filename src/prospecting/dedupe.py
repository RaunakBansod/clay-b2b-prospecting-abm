"""Deduplicate contacts while preserving controls and flagging identity conflicts."""

from __future__ import annotations

from typing import Any

from .normalize import normalize_email_status


def contact_key(record: dict[str, Any]) -> str:
    email = str(record.get("work_email") or "").strip().lower()
    if email:
        return f"email:{email}"

    domain = str(record.get("domain") or "").strip().lower()
    name = str(record.get("full_name") or "").strip().lower()
    title = str(record.get("job_title") or "").strip().lower()
    if domain and name:
        return f"person:{domain}:{name}:{title}"
    return ""


def deduplicate_records(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    """Keep the first record, merge safe fields and fail closed on conflicts."""
    unique: list[dict[str, Any]] = []
    by_key: dict[str, dict[str, Any]] = {}
    duplicate_count = 0

    conflict_fields = {
        "company_name",
        "domain",
        "industry",
        "employee_count",
        "country",
        "annual_revenue_usd",
        "full_name",
        "job_title",
        "department",
        "seniority",
    }
    verification_priority = {
        "verified": 0,
        "unknown": 1,
        "risky": 2,
        "invalid": 3,
    }

    for original in records:
        row = dict(original)
        row.setdefault("dedupe_conflicts", [])
        row.setdefault("dedupe_conflict_values", {})
        row.setdefault("dedupe_requires_review", False)
        key = contact_key(row)
        if not key:
            unique.append(row)
            continue
        existing = by_key.get(key)
        if existing is None:
            by_key[key] = row
            unique.append(row)
            continue
        duplicate_count += 1

        # A repeated email can reflect a stale employer or conflicting source
        # identity. Hold it for review rather than silently assigning the
        # person to whichever company appeared first.
        conflicts = set(existing.get("dedupe_conflicts") or [])
        conflict_values = dict(existing.get("dedupe_conflict_values") or {})
        for field in conflict_fields:
            left = existing.get(field)
            right = row.get(field)
            if left not in (None, "", [], {}) and right not in (None, "", [], {}):
                if str(left).strip().casefold() != str(right).strip().casefold():
                    conflicts.add(field)
                    values = list(conflict_values.get(field, []))
                    for candidate in (left, right):
                        if candidate not in values:
                            values.append(candidate)
                    conflict_values[field] = values
        existing["dedupe_conflicts"] = sorted(conflicts)
        existing["dedupe_conflict_values"] = conflict_values
        existing["dedupe_requires_review"] = bool(conflicts)

        # Preserve the most restrictive email-verification result across
        # duplicate rows. A verified row must never mask a risky/invalid/
        # unknown result simply because it appeared first.
        status_values = {
            normalize_email_status(existing.get("email_verification_status")),
            normalize_email_status(row.get("email_verification_status")),
        }
        worst_status = max(status_values, key=lambda status: verification_priority[status])
        existing["email_verification_status"] = worst_status
        if len(status_values) > 1:
            existing["dedupe_email_verification_statuses"] = sorted(status_values)

        # Merge safety controls conservatively: any positive suppression flag
        # blocks the contact, and any unapproved source keeps it unapproved.
        existing["do_not_contact"] = bool(existing.get("do_not_contact", True)) or bool(
            row.get("do_not_contact", True)
        )
        existing["source_is_approved"] = bool(existing.get("source_is_approved", False)) and bool(
            row.get("source_is_approved", False)
        )

        for field, value in row.items():
            if field in {
                "do_not_contact",
                "source_is_approved",
                "email_verification_status",
                "dedupe_email_verification_statuses",
            }:
                continue
            if existing.get(field) in (None, "", [], {}) and value not in (None, "", [], {}):
                existing[field] = value

    return unique, duplicate_count
