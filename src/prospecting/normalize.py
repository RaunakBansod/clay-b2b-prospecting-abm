"""Normalize fields received from Clay exports or other approved sources."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlsplit

EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")

STATUS_ALIASES = {
    "valid": "verified",
    "deliverable": "verified",
    "verified": "verified",
    "invalid": "invalid",
    "undeliverable": "invalid",
    "risky": "risky",
    "catch_all": "risky",
    "catch-all": "risky",
    "unknown": "unknown",
    "unverified": "unknown",
    "": "unknown",
    "none": "unknown",
    "null": "unknown",
}


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def normalize_token(value: Any) -> str:
    return re.sub(r"\s+", " ", clean_text(value).lower())


def normalize_email(value: Any) -> str:
    return clean_text(value).lower()


def email_format_is_valid(value: Any) -> bool:
    email = normalize_email(value)
    return bool(EMAIL_RE.fullmatch(email))


def extract_domain(value: Any) -> str:
    """Return a lowercase hostname from a URL or bare domain."""
    raw = clean_text(value).lower()
    if not raw:
        return ""
    if "://" not in raw:
        raw = f"//{raw}"
    try:
        host = urlsplit(raw).hostname or ""
    except ValueError:
        return ""
    host = host.strip(".").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def parse_number(value: Any) -> float | None:
    if value is None or clean_text(value) == "":
        return None
    try:
        return float(clean_text(value).replace(",", "").replace("$", ""))
    except (TypeError, ValueError):
        return None


def parse_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    token = normalize_token(value)
    if token in {"true", "1", "yes", "y"}:
        return True
    if token in {"false", "0", "no", "n"}:
        return False
    return default


def split_multi_value(value: Any) -> list[str]:
    if isinstance(value, (list, tuple, set)):
        raw_values = list(value)
    else:
        raw_values = re.split(r"[;,|]", clean_text(value))
    return [normalize_token(item) for item in raw_values if normalize_token(item)]


def normalize_email_status(value: Any) -> str:
    token = normalize_token(value).replace(" ", "_")
    return STATUS_ALIASES.get(token, "unknown")


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    """Return a normalized copy; the input dictionary is never mutated."""
    row = {str(key).strip(): value for key, value in record.items()}

    company_name = clean_text(row.get("company_name") or row.get("source_company_name"))
    website = clean_text(row.get("website") or row.get("company_website"))
    email = normalize_email(row.get("work_email") or row.get("email"))
    domain = extract_domain(row.get("domain") or website)
    # Never infer a company domain from a person's email domain. A missing
    # company website/domain must remain unresolved for account matching.

    first_name = clean_text(row.get("first_name"))
    last_name = clean_text(row.get("last_name"))
    full_name = clean_text(row.get("full_name")) or " ".join(part for part in [first_name, last_name] if part)

    row.update(
        {
            "company_name": company_name,
            "website": website,
            "domain": domain,
            "industry": normalize_token(row.get("industry")),
            "employee_count": parse_number(row.get("employee_count")),
            "country": clean_text(row.get("country")),
            "annual_revenue_usd": parse_number(row.get("annual_revenue_usd")),
            "technology_keywords": split_multi_value(row.get("technology_keywords")),
            "intent_signals": split_multi_value(row.get("intent_signals")),
            "first_name": first_name,
            "last_name": last_name,
            "full_name": full_name,
            "job_title": clean_text(row.get("job_title")),
            "department": normalize_token(row.get("department")),
            "seniority": normalize_token(row.get("seniority")),
            "work_email": email,
            "email_verification_status": normalize_email_status(row.get("email_verification_status")),
            "source_is_approved": parse_bool(row.get("source_is_approved"), default=False),
            # Missing or unrecognized suppression data must fail closed.
            "do_not_contact": parse_bool(row.get("do_not_contact"), default=True),
            "source_name": clean_text(row.get("source_name")),
            "source_url": clean_text(row.get("source_url")),
        }
    )
    return row
