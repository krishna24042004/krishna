import pytest

from app import create_app
from app.services.feature_service import analyze_url_features
from app.services.url_service import extract_url_features
from app.utils.validators import URLValidationError, validate_url


@pytest.mark.parametrize(
    "url",
    [
        "",
        "example.com",
        "ftp://example.com/file",
        "https://user:password@example.com/login",
    ],
)
def test_invalid_urls_are_rejected(url):
    with pytest.raises(URLValidationError):
        validate_url(url)


def test_https_url_feature_extraction_is_deterministic():
    features, metadata = extract_url_features(
        "https://login.secure.example.com/update-account?next=verify"
    )

    assert features["https_enabled"] == 1
    assert features["suspicious_keyword_count"] >= 3
    assert features["subdomain_count"] >= 1
    assert features["query_parameter_count"] == 1
    assert metadata["scheme"] == "https"
    assert metadata["network_access_performed"] is False


def test_shortener_and_http_indicators_are_reported():
    result = analyze_url_features("http://bit.ly/verify-account")

    assert result["features"]["url_shortener"] == 1
    assert result["features"]["https_enabled"] == 0
    assert any("HTTPS" in indicator for indicator in result["indicators"])
    assert any("URL-shortening" in indicator for indicator in result["indicators"])


@pytest.mark.parametrize(
    "url,expected_ip",
    [
        ("http://127.0.0.1/login", 1),
        ("http://localhost/login", 0),
        ("https://[2001:db8::1]/verify", 1),
    ],
)
def test_ip_and_local_hosts_can_be_analysed_without_network_access(url, expected_ip):
    features, metadata = extract_url_features(url)

    assert features["ip_address_in_hostname"] == expected_ip
    assert metadata["network_access_performed"] is False


def test_feature_extraction_api_endpoint():
    app = create_app("config.TestConfig")
    client = app.test_client()

    valid_response = client.post(
        "/api/features/extract",
        json={"url": "https://example.com/login"},
    )
    assert valid_response.status_code == 200
    assert "features" in valid_response.get_json()

    invalid_response = client.post(
        "/api/features/extract",
        json={"url": "ftp://example.com"},
    )
    assert invalid_response.status_code == 400
