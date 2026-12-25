from app.services.url_service import extract_url_features


def analyze_url_features(value: str) -> dict:
    features, metadata = extract_url_features(value)
    indicators = []

    if features["https_enabled"] == 0:
        indicators.append("The URL does not use HTTPS.")
    if features["url_shortener"] == 1:
        indicators.append("The hostname is a known URL-shortening service.")
    if features["ip_address_in_hostname"] == 1:
        indicators.append("The URL uses an IP address instead of a domain name.")
    if features["private_ip_hostname"] == 1:
        indicators.append("The hostname is a private or reserved IP address.")
    if features["suspicious_keyword_count"] > 0:
        indicators.append(
            f"Suspicious or sensitive keywords appear in the URL: "
            f"{', '.join(features['suspicious_keywords'])}."
        )
    if features["subdomain_count"] >= 3:
        indicators.append("The hostname contains an unusually high number of subdomains.")
    if features["at_symbol_present"] == 1:
        indicators.append("The URL contains an @ symbol.")
    if features["percent_encoding_count"] >= 3:
        indicators.append("The URL contains several percent-encoded characters.")
    if features["port_present"] == 1:
        indicators.append("The URL explicitly specifies a network port.")

    return {
        "features": features,
        "metadata": metadata,
        "indicators": indicators,
    }
