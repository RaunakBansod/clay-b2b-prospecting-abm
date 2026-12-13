"""Deduplicate contacts while preserving controls and flagging identity conflicts."""

from __future__ import annotations

from typing import Any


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
    """Keep the first record and fill its blank fields from later duplicates."""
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
        # identity. Keep one row for processing, but hold it for review rather
        # than silently assigning the person to whichever company came first.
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

        # Merge safety controls conservatively across duplicates: one positive
        # suppression signal blocks the contact, and one unapproved source
        # keeps the combined record unapproved. Never let row order weaken a gate.
        existing["do_not_contact"] = bool(existing.get("do_not_contact", True)) or bool(
            row.get("do_not_contact", True)
        )
        existing["source_is_approved"] = bool(existing.get("source_is_approved", False)) and bool(
            row.get("source_is_approved", False)
        )

        for field, value in row.items():
            if field in {"do_not_contact", "source_is_approved"}:
                continue
            if existing.get(field) in (None, "", [], {}) and value not in (None, "", [], {}):
                existing[field] = value

    return unique, duplicate_count
