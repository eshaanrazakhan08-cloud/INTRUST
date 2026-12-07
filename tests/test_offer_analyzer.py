
from intelligence.text_analysis.offer_analyzer import (
    analyze_offer,
    extract_offer_details,
)


def test_payment_detection():
    message = """
    Congratulations! You have been selected.
    Pay a registration fee of Rs. 1999
    to confirm your internship.
    """

    result = analyze_offer(message)

    assert result["risk_score"] > 0
    assert any(
        finding["category"] == "ADVANCE_PAYMENT"
        for finding in result["findings"]
    )


def test_empty_offer():
    try:
        analyze_offer("")
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_normal_offer():
    message = """
    We invite you to apply for our software
    development internship. Please attend
    the technical interview next Monday.
    """

    result = analyze_offer(message)

    assert result["status"] == "completed"
    assert result["risk_score"] == 0


def test_information_extraction():
    message = """
    Company: TechNova Solutions
    Role: Python Developer Intern
    Recruiter: Rahul Sharma
    Stipend: Rs. 15000 per month
    Contact: hr@technova.example
    """

    result = analyze_offer(message)
    data = result["extracted_data"]

    assert data["company"] == "TechNova Solutions"
    assert data["role"] == "Python Developer Intern"
    assert data["recruiter"] == "Rahul Sharma"
    assert data["stipends"]


if __name__ == "__main__":
    test_payment_detection()
    test_empty_offer()
    test_normal_offer()
    test_information_extraction()

    print("All tests passed!")
