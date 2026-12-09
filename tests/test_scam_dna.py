
from intelligence.scam_dna import analyze_scam_dna


def test_scam_dna_generates_fingerprint():
    findings = [
        {
            "category": "ADVANCE_PAYMENT",
            "severity": "HIGH",
        },
        {
            "category": "URGENCY_PRESSURE",
            "severity": "MEDIUM",
        },
    ]

    result = analyze_scam_dna(findings)

    assert result["module"] == "scam_dna"
    assert result["status"] == "completed"
    assert len(result["fingerprint"]["signature"]) == 64
    assert result["fingerprint"]["indicator_count"] == 2


def test_identical_patterns_generate_same_fingerprint():
    findings_one = [
        {"category": "ADVANCE_PAYMENT", "severity": "HIGH"},
        {"category": "URGENCY_PRESSURE", "severity": "MEDIUM"},
    ]

    findings_two = [
        {"category": "URGENCY_PRESSURE", "severity": "MEDIUM"},
        {"category": "ADVANCE_PAYMENT", "severity": "HIGH"},
    ]

    result_one = analyze_scam_dna(findings_one)
    result_two = analyze_scam_dna(findings_two)

    assert (
        result_one["fingerprint"]["signature"]
        == result_two["fingerprint"]["signature"]
    )


def test_different_patterns_generate_different_fingerprints():
    findings_one = [
        {"category": "ADVANCE_PAYMENT", "severity": "HIGH"},
    ]

    findings_two = [
        {"category": "SENSITIVE_INFORMATION", "severity": "HIGH"},
    ]

    result_one = analyze_scam_dna(findings_one)
    result_two = analyze_scam_dna(findings_two)

    assert (
        result_one["fingerprint"]["signature"]
        != result_two["fingerprint"]["signature"]
    )


def test_empty_findings():
    result = analyze_scam_dna([])

    assert result["status"] == "completed"
    assert result["fingerprint"]["indicator_count"] == 0
    assert result["fingerprint"]["categories"] == []


def test_invalid_input():
    try:
        analyze_scam_dna("invalid")
        assert False, "Expected TypeError"
    except TypeError:
        pass
