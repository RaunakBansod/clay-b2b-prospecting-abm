from prospecting.accounts import aggregate_accounts


def test_account_rollup_counts_contacts_and_eligible_records():
    rows = [
        {
            "domain": "northstar.example",
            "company_name": "Northstar Cloud",
            "industry": "saas",
            "country": "United States",
            "account_score": 90,
            "account_tier": "A",
            "contact_fit_score": 100,
            "final_score": 92,
            "outbound_eligible": True,
        },
        {
            "domain": "northstar.example",
            "company_name": "Northstar Cloud",
            "industry": "saas",
            "country": "United States",
            "account_score": 90,
            "account_tier": "A",
            "contact_fit_score": 60,
            "final_score": 84,
            "outbound_eligible": False,
        },
    ]
    accounts = aggregate_accounts(rows)
    assert len(accounts) == 1
    assert accounts[0]["contact_count"] == 2
    assert accounts[0]["outbound_ready_contacts"] == 1
    assert accounts[0]["abm_status"] == "has_outbound_ready_contact"
