import ipaddress
import math
import re
from collections import Counter
from dataclasses import asdict, dataclass
from urllib.parse import parse_qs, urlsplit

from app.utils.validators import validate_url


SUSPICIOUS_KEYWORDS = (
    "login",
    "signin",
    "verify",
    "secure",
    "account",
    "update",
    "bank",
    "wallet",
    "payment",
    "invoice",
    "password",
)

SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "rebrand.ly",
}

URL_MODEL_FEATURE_COLUMNS = (
    "url_length",
    "hostname_length",
    "dot_count",
    "subdomain_count",
    "hyphen_count",
    "underscore_count",
    "special_character_count",
    "suspicious_keyword_count",
    "hostname_suspicious_keyword_count",
    "path_suspicious_keyword_count",
    "https_enabled",
    "ip_address_in_hostname",
    "private_ip_hostname",
    "url_shortener",
    "at_symbol_present",
    "double_slash_in_path",
    "port_present",
    "query_parameter_count",
    "percent_encoding_count",
    "encoded_character_ratio",
    "path_length",
    "hostname_digit_count",
    "url_digit_count",
    "hostname_digit_ratio",
    "path_depth",
    "fragment_length",
    "has_punycode",
    "hostname_entropy",
    "max_subdomain_length",
    "host_label_count",
    "tld_length",
    "keyword_login",
    "keyword_signin",
    "keyword_verify",
    "keyword_secure",
    "keyword_account",
    "keyword_update",
    "keyword_bank",
    "keyword_wallet",
    "keyword_payment",
    "keyword_invoice",
    "keyword_password",
)


@dataclass(frozen=True)
class ExtractedURLFeatures:
    url_length: int
    hostname_length: int
    dot_count: int
    subdomain_count: int
    hyphen_count: int
    underscore_count: int
    special_character_count: int
    suspicious_keyword_count: int
    suspicious_keywords: list[str]
    hostname_suspicious_keyword_count: int
    path_suspicious_keyword_count: int
    https_enabled: int
    ip_address_in_hostname: int
    private_ip_hostname: int
    url_shortener: int
    at_symbol_present: int
    double_slash_in_path: int
    port_present: int
    query_parameter_count: int
    percent_encoding_count: int
    encoded_character_ratio: float
    path_length: int
    hostname_digit_count: int
    url_digit_count: int
    hostname_digit_ratio: float
    path_depth: int
    fragment_length: int
    has_punycode: int
    hostname_entropy: float
    max_subdomain_length: int
    host_label_count: int
    tld_length: int
    keyword_login: int
    keyword_signin: int
    keyword_verify: int
    keyword_secure: int
    keyword_account: int
    keyword_update: int
    keyword_bank: int
    keyword_wallet: int
    keyword_payment: int
    keyword_invoice: int
    keyword_password: int


def _entropy(value: str) -> float:
    if not value:
        return 0.0
    counts = Counter(value)
    length = len(value)
    return round(
        -sum((count / length) * math.log2(count / length) for count in counts.values()),
        4,
    )


def extract_url_features(value: str) -> tuple[dict, dict]:
    submitted_url, normalized_url = validate_url(value)
    parsed = urlsplit(normalized_url)
    hostname = (parsed.hostname or "").lower()
    path = parsed.path or ""
    query = parsed.query or ""
    fragment = parsed.fragment or ""

    labels = hostname.rstrip(".").split(".")
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        address = None

    matched_keywords = {
        keyword for keyword in SUSPICIOUS_KEYWORDS
        if keyword in f"{hostname}{path}".lower()
    }
    hostname_keywords = {
        keyword for keyword in SUSPICIOUS_KEYWORDS if keyword in hostname
    }
    path_keywords = {
        keyword for keyword in SUSPICIOUS_KEYWORDS if keyword in path.lower()
    }
    subdomains = labels[:-2] if address is None and len(labels) > 2 else []
    percent_encoding_count = len(re.findall(r"%[0-9A-Fa-f]{2}", submitted_url))
    digits_in_hostname = sum(character.isdigit() for character in hostname)

    feature_values = {
        "url_length": len(submitted_url),
        "hostname_length": len(hostname),
        "dot_count": hostname.count("."),
        "subdomain_count": len(subdomains),
        "hyphen_count": hostname.count("-") + path.count("-"),
        "underscore_count": hostname.count("_") + path.count("_"),
        "special_character_count": sum(
            not character.isalnum() and character not in {"/", ":", ".", "-", "_"}
            for character in submitted_url
        ),
        "suspicious_keyword_count": len(matched_keywords),
        "hostname_suspicious_keyword_count": len(hostname_keywords),
        "path_suspicious_keyword_count": len(path_keywords),
        "https_enabled": int(parsed.scheme.lower() == "https"),
        "ip_address_in_hostname": int(address is not None),
        "private_ip_hostname": int(address is not None and not address.is_global),
        "url_shortener": int(hostname in SHORTENER_DOMAINS),
        "at_symbol_present": int("@" in submitted_url),
        "double_slash_in_path": int("//" in path),
        "port_present": int(parsed.port is not None),
        "query_parameter_count": len(parse_qs(query, keep_blank_values=True)),
        "percent_encoding_count": percent_encoding_count,
        "encoded_character_ratio": round(
            percent_encoding_count / max(len(submitted_url), 1),
            4,
        ),
        "path_length": len(path),
        "hostname_digit_count": digits_in_hostname,
        "url_digit_count": sum(character.isdigit() for character in submitted_url),
        "hostname_digit_ratio": round(digits_in_hostname / max(len(hostname), 1), 4),
        "path_depth": sum(bool(segment) for segment in path.split("/")),
        "fragment_length": len(fragment),
        "has_punycode": int("xn--" in hostname),
        "hostname_entropy": _entropy(hostname),
        "max_subdomain_length": max((len(label) for label in subdomains), default=0),
        "host_label_count": len(labels),
        "tld_length": len(labels[-1]) if address is None and len(labels) > 1 else 0,
    }
    for keyword in SUSPICIOUS_KEYWORDS:
        feature_values[f"keyword_{keyword}"] = int(keyword in matched_keywords)

    features = asdict(ExtractedURLFeatures(
        **feature_values,
        suspicious_keywords=sorted(matched_keywords),
    ))
    metadata = {
        "submitted_url": submitted_url,
        "normalized_url": normalized_url,
        "hostname": hostname,
        "scheme": parsed.scheme.lower(),
        "network_access_performed": False,
    }
    return features, metadata
