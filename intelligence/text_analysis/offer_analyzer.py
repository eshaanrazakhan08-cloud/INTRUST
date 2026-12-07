
import re
from typing import Any


def extract_field(text: str, patterns: list[str]) -> str | None:
    """Extract a field when it is explicitly labelled."""
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)

        if match:
            value = match.group(1).strip()
            value = re.split(r"[\n\r]", value)[0]
            value = value.strip(" \t,.;")

            if value:
                return value

    return None


def extract_offer_details(text: str) -> dict[str, Any]:
    """Extract basic internship details from invitation text."""

    company = extract_field(text, [
        r"(?:company|organization|organisation)\s*[:\-]\s*([^\n]+)",
        r"(?:at|from)\s+([A-Z][A-Za-z0-9&., ]{1,50})(?=\s+(?:is|are|for|as)\b)",
    ])

    role = extract_field(text, [
        r"(?:role|position|job title|internship role)\s*[:\-]\s*([^\n]+)",
        r"(?:hiring for|position of|internship for)\s+([^\n,.]+)",
    ])

    recruiter = extract_field(text, [
        r"(?:recruiter|contact person|hiring manager|HR name)\s*[:\-]\s*([^\n]+)",
        r"(?:regards|sincerely),?\s*\n\s*([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){0,3})",
    ])

    stipend_pattern = (
        r"(?:₹|rs\.?|inr)\s?[\d,]+"
        r"(?:\s*(?:per month|/month|monthly|per annum|/year))?"
    )

    stipends = re.findall(
        stipend_pattern, text, re.IGNORECASE
    )

    emails = re.findall(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    urls = re.findall(
        r"https?://[^\s<>]+",
        text,
        re.IGNORECASE
    )

    return {
        "company": company,
        "role": role,
        "recruiter": recruiter,
        "stipends": stipends,
        "emails": emails,
        "urls": urls,
    }


def analyze_offer(text: str) -> dict[str, Any]:
    """
    Analyze internship offer text for suspicious indicators.

    Rule-based baseline. Not a definitive fraud detector.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Offer text cannot be empty.")

    findings = []

    rules = [
        {
            "category": "ADVANCE_PAYMENT",
            "patterns": [
                r"registration fee",
                r"pay.*(?:fee|amount|money)",
                r"training fee",
                r"security deposit",
                r"processing fee",
                r"payment.*(?:required|mandatory)",
            ],
            "severity": "HIGH",
            "description": "The offer requests an upfront payment.",
            "confidence": 0.90,
            "score_impact": 30,
        },
        {
            "category": "URGENCY_PRESSURE",
            "patterns": [
                r"limited seats",
                r"immediately",
                r"within \d+ hours",
                r"act now",
                r"last chance",
                r"urgent response",
            ],
            "severity": "MEDIUM",
            "description": "The message uses urgency or pressure tactics.",
            "confidence": 0.85,
            "score_impact": 15,
        },
        {
            "category": "GUARANTEED_SELECTION",
            "patterns": [
                r"guaranteed placement",
                r"guaranteed job",
                r"100% job guarantee",
                r"direct selection without interview",
            ],
            "severity": "MEDIUM",
            "description": "The message makes unusually strong selection promises.",
            "confidence": 0.85,
            "score_impact": 15,
        },
        {
            "category": "SENSITIVE_INFORMATION",
            "patterns": [
                r"share your otp",
                r"send your password",
                r"banking password",
                r"upi pin",
            ],
            "severity": "HIGH",
            "description": "The message requests highly sensitive credentials.",
            "confidence": 0.95,
            "score_impact": 35,
        },
    ]

    normalized_text = text.lower()

    for rule in rules:
        for pattern in rule["patterns"]:
            match = re.search(pattern, normalized_text)

            if match:
                findings.append({
                    "category": rule["category"],
                    "severity": rule["severity"],
                    "description": rule["description"],
                    "evidence": text[match.start():match.end()],
                    "confidence": rule["confidence"],
                    "score_impact": rule["score_impact"],
                })
                break

    details = extract_offer_details(text)

    risk_score = min(
        100,
        sum(item["score_impact"] for item in findings)
    )

    if risk_score >= 60:
        risk_level = "HIGH"
    elif risk_score >= 25:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "module": "offer_analysis",
        "status": "completed",
        "risk_score": risk_score,
        "risk_level": risk_level,
        "findings": findings,
        "extracted_data": details,
        "limitations": [
            "This is a preliminary rule-based assessment.",
            "Missing information does not establish that an offer is genuine.",
            "Company and recruiter identities require independent verification.",
        ],
    }
