
import hashlib
import json
from typing import Any


def analyze_scam_dna(findings: list[dict[str, Any]]) -> dict:
    """
    Generate a deterministic pattern fingerprint from investigation findings.
    This does not identify or confirm a known scam campaign.
    """

    if not isinstance(findings, list):
        raise TypeError("findings must be a list")

    categories = sorted({
        str(finding["category"]).strip().upper()
        for finding in findings
        if isinstance(finding, dict)
        and finding.get("category")
    })

    severity_counts = {
        "LOW": 0,
        "MEDIUM": 0,
        "HIGH": 0,
        "CRITICAL": 0,
    }

    for finding in findings:
        if not isinstance(finding, dict):
            continue

        severity = str(
            finding.get("severity", "")
        ).upper()

        if severity in severity_counts:
            severity_counts[severity] += 1

    fingerprint_data = {
        "categories": categories,
        "severity_counts": severity_counts,
    }

    canonical_data = json.dumps(
        fingerprint_data,
        sort_keys=True,
        separators=(",", ":"),
    )

    signature = hashlib.sha256(
        canonical_data.encode("utf-8")
    ).hexdigest()

    return {
        "module": "scam_dna",
        "status": "completed",
        "fingerprint": {
            "signature": signature,
            "categories": categories,
            "severity_counts": severity_counts,
            "indicator_count": len(categories),
        },
        "limitations": [
            "Fingerprint represents observed indicators only.",
            "Matching fingerprints do not prove the same scam campaign.",
            "No external scam-pattern database was queried.",
        ],
    }
