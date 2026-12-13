from prospecting.normalize import (
    email_format_is_valid,
    extract_domain,
    normalize_email_status,
    normalize_record,
)


def test_extract_domain_from_url_and_bare_domain():
    assert extract_domain("https://www.Example.com/company") == "example.com"
    assert extract_domain("example.org") == "example.org"


def test_normalize_record_standardizes_fields():
    row = normalize_record(
        {
            "source_company_name": "  Example Co  ",
            "website": "https://www.example.com",
            "technology_keywords": "AWS; Salesforce",
            "source_is_approved": "yes",
            "do_not_contact": "false",
            "work_email": " USER@EXAMPLE.COM ",
            "email_verification_status": "deliverable",
        }
    )
    assert row["company_name"] == "Example Co"
    assert row["domain"] == "example.com"
    assert row["technology_keywords"] == ["aws", "salesforce"]
    assert row["source_is_approved"] is True
    assert row["do_not_contact"] is False
    assert row["work_email"] == "user@example.com"
    assert row["email_verification_status"] == "verified"


def test_email_format_check_is_not_a_deliverability_check():
    assert email_format_is_valid("person@example.com") is True
    assert email_format_is_valid("person@gmail") is False
    assert normalize_email_status("catch-all") == "risky"


def test_company_domain_is_not_inferred_from_personal_email():
    row = normalize_record({"work_email": "person@gmail.com"})
    assert row["domain"] == ""


def test_missing_or_unrecognized_suppression_defaults_to_blocked():
    assert normalize_record({})["do_not_contact"] is True
    assert normalize_record({"do_not_contact": "not sure"})["do_not_contact"] is True
