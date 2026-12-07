
from typing import Any


def _normalize_evidence(evidence: str) -> str:
    """Normalize evidence so duplicate findings can be identified."""
    return " ".join(str(evidence).lower().split())


def _get_risk_level(score: int) -> str:
    """Convert a numeric score into a risk level."""
    if score >= 60:
        return "HIGH"
    if score >= 25:
        return "MEDIUM"
    return "LOW"


def aggregate_assessments(
    assessments: list[dict[str, Any]]
) -> dict[str, Any]:
    """
    Combine findings from multiple intelligence modules
    into one standardized risk assessment.
    """

    if not isinstance(assessments, list):
        raise ValueError("Assessments must be provided as a list.")

    if not assessments:
        return {
            "module": "risk_aggregator",
            "status": "unknown",
            "risk_score": None,
            "risk_level": "UNKNOWN",
            "findings": [],
            "modules": [],
            "limitations": [
                "No module assessments were provided.",
                "The risk level cannot be determined."
            ],
        }

    combined_findings = {}
    module_statuses = []

    for assessment in assessments:

        if not isinstance(assessment, dict):
            raise ValueError("Each assessment must be a dictionary.")

        module_name = str(assessment.get("module", "unknown"))
        module_status = assessment.get("status", "unknown")

        module_statuses.append({
            "module": module_name,
            "status": module_status,
        })

        raw_findings = assessment.get("findings", [])

        if not isinstance(raw_findings, list):
            raise ValueError("Assessment findings must be a list.")

        for finding in raw_findings:

            if not isinstance(finding, dict):
                raise ValueError("Each finding must be a dictionary.")

            category = str(
                finding.get("category", "UNKNOWN")
            ).strip().upper()

            evidence = str(finding.get("evidence", "")).strip()
            normalized_evidence = _normalize_evidence(evidence)

            key = (category, normalized_evidence)

            try:
                score_impact = int(finding.get("score_impact", 0))
                confidence = float(finding.get("confidence", 0))
            except (TypeError, ValueError):
                raise ValueError(
                    "Finding score impact and confidence must be numeric."
                )

            score_impact = max(0, min(100, score_impact))
            confidence = max(0.0, min(1.0, confidence))

            if key in combined_findings:

                existing = combined_findings[key]

                if module_name not in existing["source_modules"]:
                    existing["source_modules"].append(module_name)

                existing["confidence"] = max(
                    existing["confidence"], confidence
                )

                existing["score_impact"] = max(
                    existing["score_impact"], score_impact
                )

            else:

                combined_findings[key] = {
                    "category": category,
                    "severity": finding.get("severity", "UNKNOWN"),
                    "status": "observed",
                    "description": finding.get("description", ""),
                    "evidence": evidence,
                    "confidence": confidence,
                    "score_impact": score_impact,
                    "source_modules": [module_name],
                }

    findings = list(combined_findings.values())

    total_score = sum(
        finding["score_impact"] for finding in findings
    )

    risk_score = min(100, total_score)

    completed_modules = [
        item for item in module_statuses
        if item["status"] == "completed"
    ]

    if not completed_modules:
        status = "unknown"
        risk_score = None
        risk_level = "UNKNOWN"
    else:
        status = "completed"
        risk_level = _get_risk_level(risk_score)

    return {
        "module": "risk_aggregator",
        "status": status,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "findings": findings,
        "modules": module_statuses,
        "limitations": [
            "Risk scores are preliminary and based on available module findings.",
            "Duplicate findings are counted only once.",
            "A low risk score does not prove that an internship offer is genuine.",
            "Missing or unavailable information must not be interpreted as safe.",
        ],
    }
