
from urllib.parse import urlparse


FREE_EMAIL_PROVIDERS = {
    "gmail.com",
    "yahoo.com",
    "outlook.com",
    "hotmail.com",
    "rediffmail.com",
    "icloud.com",
}


def verify_recruiter(
    recruiter_name: str = "",
    recruiter_email: str = "",
    company_domain: str = "",
) -> dict:
    """Check recruiter contact details for basic inconsistencies."""

    findings = []
    limitations = [
        "Recruiter identity and employment were not independently verified.",
        "A company-domain email address can still be misused or compromised.",
    ]

    email = recruiter_email.strip().lower()
    domain = company_domain.strip().lower()

    if domain.startswith("https://"):
        domain = urlparse(domain).hostname or ""

    elif domain.startswith("http://"):
        domain = urlparse(domain).hostname or ""

    domain = domain.removeprefix("www.")

    if not recruiter_name.strip():
        findings.append({
            "category": "MISSING_RECRUITER_NAME",
            "severity": "LOW",
            "description": "The recruiter name was not provided.",
            "evidence": "Recruiter name missing",
            "confidence": 1.0,
            "score_impact": 5,
            "source_modules": ["recruiter_verifier"],
        })

    if not email:
        findings.append({
            "category": "MISSING_RECRUITER_EMAIL",
            "severity": "MEDIUM",
            "description": "No recruiter email address was provided.",
            "evidence": "Recruiter email missing",
            "confidence": 1.0,
            "score_impact": 10,
            "source_modules": ["recruiter_verifier"],
        })

    elif "@" not in email or email.count("@") != 1:
        findings.append({
            "category": "INVALID_RECRUITER_EMAIL",
            "severity": "MEDIUM",
            "description": "The recruiter email address is malformed.",
            "evidence": email,
            "confidence": 1.0,
            "score_impact": 15,
            "source_modules": ["recruiter_verifier"],
        })

    else:
        email_domain = email.rsplit("@", 1)[1]

        if email_domain in FREE_EMAIL_PROVIDERS:
            findings.append({
                "category": "PERSONAL_RECRUITER_EMAIL",
                "severity": "MEDIUM",
                "description": "The recruiter uses a personal email provider instead of a company-domain email.",
                "evidence": email,
                "confidence": 0.95,
                "score_impact": 15,
                "source_modules": ["recruiter_verifier"],
            })

        elif domain and email_domain != domain:
            findings.append({
                "category": "RECRUITER_DOMAIN_MISMATCH",
                "severity": "HIGH",
                "description": "The recruiter email domain does not match the supplied company domain.",
                "evidence": f"Recruiter: {email_domain}; Company: {domain}",
                "confidence": 0.9,
                "score_impact": 20,
                "source_modules": ["recruiter_verifier"],
            })

    return {
        "module": "recruiter_verifier",
        "status": "completed",
        "findings": findings,
        "limitations": limitations,
    }
