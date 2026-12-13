"""Roll up contact-level results into account-level ABM summaries."""

from __future__ import annotations

from collections import defaultdict
from typing import Any


def aggregate_accounts(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in records:
        key = str(row.get("domain") or "").strip().lower()
        if not key:
            key = str(row.get("company_name") or "").strip().lower()
        if not key:
            key = f"unresolved-{len(groups) + 1}"
        groups[key].append(row)

    accounts: list[dict[str, Any]] = []
    for key, contacts in groups.items():
        first = contacts[0]
        eligible_count = sum(1 for row in contacts if row.get("outbound_eligible"))
        best_contact = max(contacts, key=lambda row: int(row.get("final_score") or 0))
        accounts.append(
            {
                "account_key": key,
                "domain": first.get("domain", ""),
                "company_name": first.get("company_name", ""),
                "industry": first.get("industry", ""),
                "country": first.get("country", ""),
                "employee_count": first.get("employee_count", ""),
                "annual_revenue_usd": first.get("annual_revenue_usd", ""),
                "account_score": first.get("account_score", 0),
                "account_tier": first.get("account_tier", "D"),
                "contact_count": len(contacts),
                "outbound_ready_contacts": eligible_count,
                "best_contact_fit_score": best_contact.get("contact_fit_score", 0),
                "best_prospect_score": best_contact.get("final_score", 0),
                "abm_status": "has_outbound_ready_contact" if eligible_count else "account_or_contact_review",
            }
        )
    return sorted(accounts, key=lambda row: (-int(row["account_score"] or 0), str(row["company_name"])))
