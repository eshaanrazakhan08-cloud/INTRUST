
import pytest

from intelligence.risk_engine.risk_aggregator import aggregate_assessments


def test_combines_findings_from_multiple_modules():
    assessments = [
        {
            "module": "offer_analyzer",
            "status": "completed",
            "findings": [
                {
                    "category": "ADVANCE_PAYMENT",
                    "severity": "HIGH",
                    "description": "Payment requested.",
                    "evidence": "registration fee",
                    "confidence": 0.90,
                    "score_impact": 30,
                }
            ],
        },
        {
            "module": "url_scanner",
            "status": "completed",
            "findings": [
                {
                    "category": "NO_HTTPS",
                    "severity": "MEDIUM",
                    "description": "Website does not use HTTPS.",
                    "evidence": "http://example.com",
                    "confidence": 1.0,
                    "score_impact": 15,
                }
            ],
        },
    ]

    result = aggregate_assessments(assessments)

    assert result["status"] == "completed"
    assert result["risk_score"] == 45
    assert result["risk_level"] == "MODERATE"
    assert len(result["findings"]) == 2


def test_duplicate_findings_are_counted_once():
    assessments = [
        {
            "module": "offer_analyzer",
            "status": "completed",
            "findings": [
                {
                    "category": "ADVANCE_PAYMENT",
                    "severity": "HIGH",
                    "description": "Payment requested.",
                    "evidence": "registration fee",
                    "confidence": 0.90,
                    "score_impact": 30,
                }
            ],
        },
        {
            "module": "document_analyzer",
            "status": "completed",
            "findings": [
                {
                    "category": "ADVANCE_PAYMENT",
                    "severity": "HIGH",
                    "description": "Payment requested.",
                    "evidence": " Registration   Fee ",
                    "confidence": 0.95,
                    "score_impact": 30,
                }
            ],
        },
    ]

    result = aggregate_assessments(assessments)

    assert result["risk_score"] == 30
    assert len(result["findings"]) == 1
    assert len(result["findings"][0]["source_modules"]) == 2
    assert result["findings"][0]["confidence"] == 0.95


def test_empty_assessments_return_failed():
    result = aggregate_assessments([])

    assert result["status"] == "failed"
    assert result["risk_score"] is None
    assert result["risk_level"] == "UNKNOWN"


def test_completed_assessment_without_findings_returns_low():
    assessments = [
        {
            "module": "offer_analyzer",
            "status": "completed",
            "findings": [],
        }
    ]

    result = aggregate_assessments(assessments)

    assert result["status"] == "completed"
    assert result["risk_score"] == 0
    assert result["risk_level"] == "LOW"


def test_invalid_assessments_input():
    with pytest.raises(ValueError):
        aggregate_assessments("not a list")


def test_invalid_finding_input():
    assessments = [
        {
            "module": "offer_analyzer",
            "status": "completed",
            "findings": ["invalid finding"],
        }
    ]

    with pytest.raises(ValueError):
        aggregate_assessments(assessments)
