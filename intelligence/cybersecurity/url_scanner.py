
import ipaddress
import re
from urllib.parse import urlsplit
from typing import Any


SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "is.gd",
    "cutt.ly",
    "shorturl.at",
}


def add_finding(
    findings: list,
    category: str,
    severity: str,
    description: str,
    evidence: str,
    score_impact: int,
) -> None:
    findings.append({
        "category": category,
        "severity": severity,
        "description": description,
        "evidence": evidence,
        "confidence": 0.90,
        "score_impact": score_impact,
    })


def analyze_url(url: str) -> dict[str, Any]:
    """
    Perform static security checks on a URL.

    No network requests are performed.
    """

    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL cannot be empty.")

    url = url.strip()

    # Reject whitespace and control characters.
    if re.search(r"[\s\x00-\x1f]", url):
        raise ValueError("URL contains whitespace or control characters.")

    try:
        parsed = urlsplit(url)

        if parsed.scheme.lower() not in {"http", "https"}:
            raise ValueError("Only HTTP and HTTPS URLs are supported.")

        hostname = parsed.hostname

        if not hostname:
            raise ValueError("URL does not contain a hostname.")

        port = parsed.port

    except ValueError as error:
        raise ValueError(f"Invalid URL: {error}") from error

    hostname = hostname.lower().rstrip(".")
    findings = []

    # Check HTTPS usage.
    if parsed.scheme.lower() != "https":
        add_finding(
            findings,
            "NO_HTTPS",
            "MEDIUM",
            "The URL does not use HTTPS.",
            parsed.scheme,
            15,
        )

    # Check embedded credentials.
    if parsed.username is not None or parsed.password is not None:
        add_finding(
            findings,
            "EMBEDDED_CREDENTIALS",
            "HIGH",
            "The URL contains embedded username or password information.",
            hostname,
            30,
        )

    # Check IP-based URLs.
    try:
        ipaddress.ip_address(hostname)

        add_finding(
            findings,
            "IP_BASED_URL",
            "HIGH",
            "The URL uses an IP address instead of a domain name.",
            hostname,
            25,
        )

    except ValueError:
        pass

    # Check Punycode domains.
    if any(label.startswith("xn--") for label in hostname.split(".")):
        add_finding(
            findings,
            "PUNYCODE_DOMAIN",
            "MEDIUM",
            "The hostname contains an encoded internationalized domain label.",
            hostname,
            20,
        )

    # Check known URL shorteners.
    if hostname in SHORTENER_DOMAINS:
        add_finding(
            findings,
            "URL_SHORTENER",
            "LOW",
            "The URL uses a known link-shortening service.",
            hostname,
            10,
        )

    # Check unusual ports.
    if port is not None and port not in {80, 443}:
        add_finding(
            findings,
            "UNUSUAL_PORT",
            "MEDIUM",
            "The URL uses a non-standard web port.",
            str(port),
            10,
        )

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
        "module": "url_scanner",
        "status": "completed",
        "input_url": url,
        "hostname": hostname,
        "scheme": parsed.scheme.lower(),
        "risk_score": risk_score,
        "risk_level": risk_level,
        "findings": findings,
        "network_access_performed": False,
        "limitations": [
            "Static URL inspection only.",
            "No network requests or redirect checks are performed.",
            "HTTPS does not guarantee website trustworthiness.",
            "Domain reputation requires external threat-intelligence services.",
        ],
    }
