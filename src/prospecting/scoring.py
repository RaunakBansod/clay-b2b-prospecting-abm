"""Transparent, configurable ICP and contact-fit scoring."""

from __future__ import annotations

from typing import Any

from .normalize import normalize_token, split_multi_value


def _within(value: float | None, minimum: float | None, maximum: float | None) -> bool:
    return value is not None and minimum is not None and maximum is not None and minimum <= value <= maximum


def _overlap(left: list[str], right: list[str]) -> bool:
    return bool(set(left).intersection(right))


def score_prospect(
    record: dict[str, Any],
    icp: dict[str, Any],
    scoring_config: dict[str, Any],
) -> dict[str, Any]:
    """Add account fit, contact fit, final score, tier and component breakdown."""
    row = dict(record)
    weights = scoring_config["account_component_weights"]

    industry_targets = [normalize_token(x) for x in icp.get("target_industries", [])]
    employee_min = icp.get("employee_count_min")
    employee_max = icp.get("employee_count_max")
    country_targets = {normalize_token(x) for x in icp.get("target_countries", [])}
    revenue_min = icp.get("revenue_min_usd")
    revenue_max = icp.get("revenue_max_usd")
    technology_targets = [normalize_token(x) for x in icp.get("target_technology_keywords", [])]
    intent_targets = [normalize_token(x) for x in icp.get("target_intent_signals", [])]

    industry = normalize_token(row.get("industry"))
    country = normalize_token(row.get("country"))
    technologies = split_multi_value(row.get("technology_keywords"))
    intents = split_multi_value(row.get("intent_signals"))

    industry_score = float(weights["industry"]) if industry in industry_targets else 0.0
    size_score = float(weights["company_size"]) if _within(row.get("employee_count"), employee_min, employee_max) else 0.0
    geography_score = float(weights["geography"]) if country in country_targets else 0.0
    revenue_score = float(weights["revenue"]) if _within(row.get("annual_revenue_usd"), revenue_min, revenue_max) else 0.0
    intent_score = float(weights["intent"]) if _overlap(intents, intent_targets) else 0.0
    technology_score = float(weights["technology"]) if _overlap(technologies, technology_targets) else 0.0

    # Completeness is account-level only. Contact name/email belong to the
    # contact record and must not change an account's fit score.
    completeness_fields = [
        bool(row.get("company_name")),
        bool(row.get("domain")),
        bool(row.get("industry")),
        row.get("employee_count") is not None,
        bool(row.get("country")),
        row.get("annual_revenue_usd") is not None,
    ]
    completeness_score = float(weights["completeness"]) * sum(completeness_fields) / len(completeness_fields)

    account_score = round(
        industry_score
        + size_score
        + geography_score
        + revenue_score
        + intent_score
        + technology_score
        + completeness_score
    )

    department_targets = {normalize_token(x) for x in icp.get("target_departments", [])}
    seniority_targets = {normalize_token(x) for x in icp.get("target_seniority", [])}
    title_targets = [normalize_token(x) for x in icp.get("target_title_keywords", [])]
    department = normalize_token(row.get("department"))
    seniority = normalize_token(row.get("seniority"))
    title = normalize_token(row.get("job_title"))

    department_match = department in department_targets
    title_match = any(keyword in title for keyword in title_targets)
    seniority_match = seniority in seniority_targets
    contact_fit_score = (60 if department_match or title_match else 0) + (40 if seniority_match else 0)

    combined_weights = scoring_config["combined_score_weights"]
    final_score = round(
        account_score * float(combined_weights["account_score"])
        + contact_fit_score * float(combined_weights["contact_fit_score"])
    )

    thresholds = scoring_config["tier_thresholds"]

    def tier_for(value: int) -> str:
        if value >= float(thresholds["A"]):
            return "A"
        if value >= float(thresholds["B"]):
            return "B"
        if value >= float(thresholds["C"]):
            return "C"
        return "D"

    account_tier = tier_for(account_score)
    prospect_tier = tier_for(final_score)

    row.update(
        {
            "score_industry": round(industry_score, 2),
            "score_company_size": round(size_score, 2),
            "score_geography": round(geography_score, 2),
            "score_revenue": round(revenue_score, 2),
            "score_intent": round(intent_score, 2),
            "score_technology": round(technology_score, 2),
            "score_completeness": round(completeness_score, 2),
            "account_score": account_score,
            "contact_fit_score": contact_fit_score,
            "final_score": final_score,
            "account_tier": account_tier,
            "prospect_tier": prospect_tier,
        }
    )
    return row
