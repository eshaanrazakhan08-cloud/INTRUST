
from urllib.parse import urlparse


def verify_company(
    company_name: str,
    website_url: str = "",
    offer_text: str = "",
) -> dict:
    """Perform basic consistency checks on company information."""

    findings = []
    limitations = [
        "No external company registry or live website verification was performed.",
        "A consistent company name or domain does not prove legitimacy.",
    ]

    if not company_name or not company_name.strip():
        return {
            "module": "company_verifier",
            "status": "partial",
            "findings": [],
            "limitations": limitations + [
                "Company name was not provided."
            ],
        }

    company_name = company_name.strip()

    if website_url:
        parsed = urlparse(
            website_url if "://" in website_url
            else f"https://{website_url}"
        )
        domain = parsed.hostname

        if not domain:
            findings.append({
                "category": "INVALID_COMPANY_WEBSITE",
                "severity": "MEDIUM",
                "description": "The supplied company website URL is invalid.",
                "evidence": website_url,
                "confidence": 0.95,
                "score_impact": 15,
                "source_modules": ["company_verifier"],
            })
        elif domain.replace("www.", "") in {
            "gmail.com", "yahoo.com", "outlook.com", "hotmail.com"
        }:
            findings.append({
                "category": "PERSONAL_EMAIL_AS_COMPANY_WEBSITE",
                "severity": "MEDIUM",
                "description": "A personal email provider was supplied instead of a company website.",
                "evidence": domain,
                "confidence": 0.9,
                "score_impact": 15,
                "source_modules": ["company_verifier"],
            })

    if offer_text and company_name.lower() not in offer_text.lower():
        findings.append({
            "category": "COMPANY_NAME_NOT_FOUND",
            "severity": "LOW",
            "description": "The supplied company name was not found in the offer text.",
            "evidence": company_name,
            "confidence": 0.8,
            "score_impact": 10,
            "source_modules": ["company_verifier"],
        })

    return {
        "module": "company_verifier",
        "status": "completed",
        "findings": findings,
        "limitations": limitations,
    }
