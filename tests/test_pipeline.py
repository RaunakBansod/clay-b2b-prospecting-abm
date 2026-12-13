from prospecting.config import load_default_configs
from prospecting.pipeline import run_pipeline


def test_pipeline_deduplicates_and_applies_gates():
    icp, scoring = load_default_configs()
    row = {
        "company_name": "Northstar Cloud",
        "website": "https://northstar.example",
        "industry": "SaaS",
        "employee_count": "250",
        "country": "United States",
        "annual_revenue_usd": "80000000",
        "technology_keywords": "AWS;Salesforce;Snowflake",
        "intent_signals": "hiring;digital_transformation",
        "first_name": "Maya",
        "last_name": "Shah",
        "job_title": "VP of Marketing",
        "department": "Marketing",
        "seniority": "VP",
        "work_email": "maya@northstar.example",
        "email_verification_status": "verified",
        "source_is_approved": "true",
        "do_not_contact": "false",
    }
    rows, duplicates = run_pipeline([row, dict(row)], icp, scoring)
    assert duplicates == 1
    assert len(rows) == 1
    assert rows[0]["outbound_eligible"] is True


def test_duplicate_email_with_conflicting_company_is_not_outbound_eligible():
    icp, scoring = load_default_configs()
    base = {
        "industry": "SaaS",
        "employee_count": "250",
        "country": "United States",
        "annual_revenue_usd": "80000000",
        "technology_keywords": "AWS;Salesforce",
        "intent_signals": "hiring",
        "first_name": "Maya",
        "last_name": "Shah",
        "job_title": "VP of Marketing",
        "department": "Marketing",
        "seniority": "VP",
        "work_email": "maya@northstar.example",
        "email_verification_status": "verified",
        "source_is_approved": "true",
        "do_not_contact": "false",
    }
    first = {**base, "company_name": "Northstar Cloud", "website": "https://northstar.example"}
    second = {**base, "company_name": "Different Company", "website": "https://different.example"}

    rows, duplicates = run_pipeline([first, second], icp, scoring)

    assert duplicates == 1
    assert len(rows) == 1
    assert rows[0]["outbound_eligible"] is False
    assert "duplicate_identity_conflict" in rows[0]["eligibility_reasons"]
