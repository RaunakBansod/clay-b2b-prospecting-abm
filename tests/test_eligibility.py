from prospecting.config import load_default_configs
from prospecting.eligibility import apply_eligibility


def base_record():
    return {
        "final_score": 90,
        "contact_fit_score": 100,
        "work_email": "person@company.example",
        "email_verification_status": "verified",
        "source_is_approved": True,
        "do_not_contact": False,
    }


def test_eligible_record_passes_all_gates():
    icp, scoring = load_default_configs()
    result = apply_eligibility(base_record(), icp, scoring)
    assert result["outbound_eligible"] is True
    assert result["eligibility_reasons"] == []


def test_unverified_suppressed_and_unapproved_record_is_held():
    icp, scoring = load_default_configs()
    record = base_record()
    record.update(
        {
            "email_verification_status": "unknown",
            "source_is_approved": False,
            "do_not_contact": True,
        }
    )
    result = apply_eligibility(record, icp, scoring)
    assert result["outbound_eligible"] is False
    assert "email_status_unknown" in result["eligibility_reasons"]
    assert "source_not_approved" in result["eligibility_reasons"]
    assert "suppressed_do_not_contact" in result["eligibility_reasons"]


def test_consumer_email_domain_is_blocked():
    icp, scoring = load_default_configs()
    record = base_record()
    record["work_email"] = "person@gmail.com"
    result = apply_eligibility(record, icp, scoring)
    assert result["outbound_eligible"] is False
    assert "consumer_email_domain" in result["eligibility_reasons"]
