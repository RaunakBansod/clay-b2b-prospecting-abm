from prospecting.config import load_default_configs
from prospecting.normalize import normalize_record
from prospecting.scoring import score_prospect


def test_perfect_fit_scores_full_marks():
    icp, scoring = load_default_configs()
    row = normalize_record(
        {
            "company_name": "Northstar Cloud",
            "website": "northstar.example",
            "industry": "SaaS",
            "employee_count": "250",
            "country": "United States",
            "annual_revenue_usd": "80000000",
            "technology_keywords": "AWS;Salesforce",
            "intent_signals": "hiring;funding",
            "first_name": "Maya",
            "last_name": "Shah",
            "job_title": "VP of Marketing",
            "department": "Marketing",
            "seniority": "VP",
            "work_email": "maya@northstar.example",
        }
    )
    result = score_prospect(row, icp, scoring)
    assert result["account_score"] == 100
    assert result["contact_fit_score"] == 100
    assert result["final_score"] == 100
    assert result["account_tier"] == "A"


def test_account_score_does_not_depend_on_contact_details():
    icp, scoring = load_default_configs()
    company = {
        "company_name": "Northstar Cloud",
        "website": "https://northstar.example",
        "industry": "SaaS",
        "employee_count": "250",
        "country": "United States",
        "annual_revenue_usd": "80000000",
        "technology_keywords": "AWS;Salesforce",
        "intent_signals": "hiring",
    }
    first = normalize_record({**company, "full_name": "Maya Shah", "work_email": "maya@northstar.example"})
    second = normalize_record({**company, "full_name": "Sam Lee", "work_email": ""})
    assert score_prospect(first, icp, scoring)["account_score"] == score_prospect(second, icp, scoring)["account_score"]
