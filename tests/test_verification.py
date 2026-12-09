
from intelligence.verification import (
    verify_company,
    verify_recruiter,
)


def test_company_verification_basic():
    result = verify_company(
        company_name="Google",
        website_url="https://google.com",
        offer_text="Google is offering a software engineering internship."
    )

    assert result["module"] == "company_verifier"
    assert result["status"] == "completed"
    assert isinstance(result["findings"], list)


def test_company_name_missing():
    result = verify_company(
        company_name="",
        website_url=""
    )

    assert result["status"] == "partial"


def test_company_name_not_in_offer():
    result = verify_company(
        company_name="Google",
        offer_text="Congratulations! You have been selected."
    )

    assert any(
        finding["category"] == "COMPANY_NAME_NOT_FOUND"
        for finding in result["findings"]
    )


def test_recruiter_with_company_email():
    result = verify_recruiter(
        recruiter_name="John",
        recruiter_email="john@google.com",
        company_domain="google.com"
    )

    assert result["module"] == "recruiter_verifier"
    assert result["status"] == "completed"
    assert result["findings"] == []


def test_recruiter_with_personal_email():
    result = verify_recruiter(
        recruiter_name="John",
        recruiter_email="john@gmail.com",
        company_domain="google.com"
    )

    assert any(
        finding["category"] == "PERSONAL_RECRUITER_EMAIL"
        for finding in result["findings"]
    )


def test_recruiter_domain_mismatch():
    result = verify_recruiter(
        recruiter_name="John",
        recruiter_email="john@fakecompany.com",
        company_domain="google.com"
    )

    assert any(
        finding["category"] == "RECRUITER_DOMAIN_MISMATCH"
        for finding in result["findings"]
    )


def test_missing_recruiter_details():
    result = verify_recruiter()

    categories = {
        finding["category"]
        for finding in result["findings"]
    }

    assert "MISSING_RECRUITER_NAME" in categories
    assert "MISSING_RECRUITER_EMAIL" in categories
