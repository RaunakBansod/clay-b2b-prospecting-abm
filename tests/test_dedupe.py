from prospecting.dedupe import deduplicate_records
from prospecting.normalize import normalize_record


def test_duplicate_merge_keeps_suppression_and_unapproved_source_controls():
    first = normalize_record({
        "work_email": "person@company.example",
        "source_is_approved": "true",
        "do_not_contact": "false",
    })
    second = normalize_record({
        "work_email": "person@company.example",
        "source_is_approved": "false",
        "do_not_contact": "true",
    })

    rows, duplicate_count = deduplicate_records([first, second])

    assert duplicate_count == 1
    assert len(rows) == 1
    assert rows[0]["source_is_approved"] is False
    assert rows[0]["do_not_contact"] is True


def test_duplicate_email_with_conflicting_company_is_flagged_for_review():
    first = normalize_record({
        "company_name": "Northstar Cloud",
        "website": "https://northstar.example",
        "full_name": "Maya Shah",
        "job_title": "VP of Marketing",
        "work_email": "maya@northstar.example",
        "source_is_approved": "true",
        "do_not_contact": "false",
    })
    second = normalize_record({
        "company_name": "Different Company",
        "website": "https://different.example",
        "full_name": "Maya Shah",
        "job_title": "VP of Marketing",
        "work_email": "maya@northstar.example",
        "source_is_approved": "true",
        "do_not_contact": "false",
    })

    rows, duplicate_count = deduplicate_records([first, second])

    assert duplicate_count == 1
    assert rows[0]["dedupe_requires_review"] is True
    assert "company_name" in rows[0]["dedupe_conflicts"]
    assert "domain" in rows[0]["dedupe_conflicts"]
    assert set(rows[0]["dedupe_conflict_values"]["company_name"]) == {"Northstar Cloud", "Different Company"}


def test_duplicate_email_keeps_most_restrictive_verification_status():
    verified = normalize_record({
        "work_email": "person@company.example",
        "email_verification_status": "verified",
        "source_is_approved": "true",
        "do_not_contact": "false",
    })
    risky = normalize_record({
        "work_email": "person@company.example",
        "email_verification_status": "risky",
        "source_is_approved": "true",
        "do_not_contact": "false",
    })

    rows, duplicate_count = deduplicate_records([verified, risky])

    assert duplicate_count == 1
    assert rows[0]["email_verification_status"] == "risky"
    assert rows[0]["dedupe_email_verification_statuses"] == ["risky", "verified"]
