
from intelligence.cybersecurity.url_scanner import analyze_url


def test_https_url():
    result = analyze_url("https://example.com")

    assert result["status"] == "completed"
    assert result["hostname"] == "example.com"
    assert result["risk_score"] == 0


def test_http_url():
    result = analyze_url("http://example.com")

    assert any(
        f["category"] == "NO_HTTPS"
        for f in result["findings"]
    )


def test_ip_based_url():
    result = analyze_url("http://192.168.1.10/login")

    assert any(
        f["category"] == "IP_BASED_URL"
        for f in result["findings"]
    )


def test_url_shortener():
    result = analyze_url("https://bit.ly/example")

    assert any(
        f["category"] == "URL_SHORTENER"
        for f in result["findings"]
    )


def test_embedded_credentials():
    result = analyze_url(
        "https://user:password@example.com"
    )

    assert any(
        f["category"] == "EMBEDDED_CREDENTIALS"
        for f in result["findings"]
    )


def test_punycode_domain():
    result = analyze_url("https://xn--e1afmkfd.example")

    assert any(
        f["category"] == "PUNYCODE_DOMAIN"
        for f in result["findings"]
    )


def test_unusual_port():
    result = analyze_url("https://example.com:8080")

    assert any(
        f["category"] == "UNUSUAL_PORT"
        for f in result["findings"]
    )


def test_empty_url():
    try:
        analyze_url("")
        assert False, "Expected ValueError"
    except ValueError:
        pass


if __name__ == "__main__":
    test_https_url()
    test_http_url()
    test_ip_based_url()
    test_url_shortener()
    test_embedded_credentials()
    test_punycode_domain()
    test_unusual_port()
    test_empty_url()

    print("All URL scanner tests passed!")
