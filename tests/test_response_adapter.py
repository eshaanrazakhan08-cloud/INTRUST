
import pytest

from intelligence.response_adapter import build_api_response


def sample_assessment():
    return {
        "module": "risk_aggregator",
        "status": "completed",
        "risk_score": 30,
        "risk_level": "MODERATE",
        "findings": [
            {
                "category": "ADVANCE_PAYMENT",
                "severity": "HIGH",
                "description": "An upfront registration fee is requested.",
                "evidence": "Pay a registration fee of Rs. 1500.",
                "confidence": 0.95,
                "score_impact": 30,
                "source_modules": ["offer_analyzer"],
            }
        ],
        "limitations": [
            "This is a preliminary automated assessment."
        ],
    }


def test_builds_standard_api_response():
    result = build_api_response(
        sample_assessment(),
        "test-investigation-001"
    )

    assert result["investigation_id"] == "test-investigation-001"
    assert result["status"] == "completed"
    assert result["risk_score"] == 30
    assert result["risk_level"] == "MODERATE"


def test_standardizes_finding_structure():
    result = build_api_response(
        sample_assessment(),
        "test-investigation-002"
    )

    finding = result["findings"][0]

    assert finding["finding_id"] == "finding_001"
    assert finding["title"] == "Advance Payment Request"
    assert finding["category"] == "ADVANCE_PAYMENT"
    assert finding["confidence"] == 0.95

    assert finding["evidence"]["type"] == "text"
    assert finding["evidence"]["value"] == (
        "Pay a registration fee of Rs. 1500."
    )

    assert finding["source"]["module"] == "offer_analyzer"
    assert finding["score_impact"] == 30


def test_generates_payment_recommendation():
    result = build_api_response(
        sample_assessment(),
        "test-investigation-003"
    )

    assert any(
        "Do not pay" in recommendation
        for recommendation in result["recommendations"]
    )


def test_url_findings_use_url_evidence_type():
    assessment = {
        "status": "completed",
        "risk_score": 15,
        "risk_level": "LOW",
        "findings": [
            {
                "category": "NO_HTTPS",
                "severity": "MEDIUM",
                "description": "The URL uses HTTP.",
                "evidence": "http://example.com",
                "confidence": 1.0,
                "score_impact": 15,
                "source_modules": ["url_scanner"],
            }
        ],
    }

    result = build_api_response(
        assessment,
        "test-investigation-004"
    )

    assert result["findings"][0]["evidence"]["type"] == "url"


def test_failed_assessment_returns_unknown_risk():
    assessment = {
        "status": "failed",
        "risk_score": None,
        "risk_level": "UNKNOWN",
        "findings": [],
    }

    result = build_api_response(
        assessment,
        "test-investigation-005"
    )

    assert result["status"] == "failed"
    assert result["risk_score"] is None
    assert result["risk_level"] == "UNKNOWN"


def test_processing_assessment_returns_unknown_risk():
    assessment = {
        "status": "processing",
        "risk_score": 40,
        "risk_level": "MODERATE",
        "findings": [],
    }

    result = build_api_response(
        assessment,
        "test-investigation-008"
    )

    assert result["status"] == "processing"
    assert result["risk_score"] is None
    assert result["risk_level"] == "UNKNOWN"


def test_structured_evidence_is_preserved():
    assessment = {
        "status": "completed",
        "risk_score": 30,
        "risk_level": "MODERATE",
        "findings": [
            {
                "category": "ADVANCE_PAYMENT",
                "severity": "HIGH",
                "description": "An upfront fee is requested.",
                "evidence": {
                    "type": "text",
                    "value": "Pay registration fee.",
                    "location": "Page 1",
                },
                "confidence": 0.9,
                "score_impact": 30,
                "source_modules": ["document_analyzer"],
            }
        ],
    }

    result = build_api_response(
        assessment,
        "test-investigation-009"
    )

    evidence = result["findings"][0]["evidence"]

    assert evidence["type"] == "text"
    assert evidence["value"] == "Pay registration fee."
    assert evidence["location"] == "Page 1"


def test_rejects_invalid_investigation_id():
    with pytest.raises(ValueError):
        build_api_response(
            sample_assessment(),
            ""
        )


def test_rejects_invalid_risk_score():
    assessment = sample_assessment()
    assessment["risk_score"] = 150

    with pytest.raises(ValueError):
        build_api_response(
            assessment,
            "test-investigation-006"
        )


def test_rejects_invalid_risk_level():
    assessment = sample_assessment()
    assessment["risk_level"] = "SAFE"

    with pytest.raises(ValueError):
        build_api_response(
            assessment,
            "test-investigation-007"
        )


def test_rejects_invalid_confidence():
    assessment = sample_assessment()
    assessment["findings"][0]["confidence"] = 1.5

    with pytest.raises(ValueError):
        build_api_response(
            assessment,
            "test-investigation-010"
        )


def test_rejects_invalid_score_impact():
    assessment = sample_assessment()
    assessment["findings"][0]["score_impact"] = -5

    with pytest.raises(ValueError):
        build_api_response(
            assessment,
            "test-investigation-011"
        )
