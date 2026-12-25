import ipaddress
import re
from urllib.parse import urlsplit


MAX_URL_LENGTH = 2048

URL_LABEL_RE = re.compile(
    r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)$",
)


class URLValidationError(ValueError):
    pass


def validate_url(value: str) -> tuple[str, str]:
    if not isinstance(value, str):
        raise URLValidationError("URL must be a string.")

    url = value.strip()
    if not url:
        raise URLValidationError("URL is required.")
    if len(url) > MAX_URL_LENGTH:
        raise URLValidationError(f"URL must not exceed {MAX_URL_LENGTH} characters.")
    if any(ord(character) < 32 for character in url):
        raise URLValidationError("URL contains invalid control characters.")

    try:
        parsed = urlsplit(url)
    except ValueError as error:
        raise URLValidationError("URL syntax is invalid.") from error

    if parsed.scheme.lower() not in {"http", "https"}:
        raise URLValidationError("Only HTTP and HTTPS URLs are supported.")
    if not parsed.netloc or not parsed.hostname:
        raise URLValidationError("URL must include a hostname.")
    if parsed.username or parsed.password:
        raise URLValidationError("URLs containing credentials are not allowed.")
    try:
        port = parsed.port
    except ValueError as error:
        raise URLValidationError("URL port is invalid.") from error

    if port and port not in {80, 443}:
        raise URLValidationError("Only standard HTTP ports 80 and 443 are allowed.")

    hostname = parsed.hostname.rstrip(".").lower()
    if not hostname:
        raise URLValidationError("Hostname is empty.")

    try:
        address = ipaddress.ip_address(hostname)
    except UnicodeError as error:
        raise URLValidationError("Hostname contains invalid international characters.") from error
    except ValueError:
        address = None

    try:
        ascii_hostname = hostname if address else hostname.encode("idna").decode("ascii")
    except UnicodeError as error:
        raise URLValidationError("Hostname contains invalid international characters.") from error

    if len(ascii_hostname) > 253:
        raise URLValidationError("Hostname is too long.")

    labels = ascii_hostname.split(".")
    if not address and any(not URL_LABEL_RE.fullmatch(label) for label in labels):
        raise URLValidationError("Hostname contains invalid labels.")

    normalized_host = f"[{ascii_hostname}]" if isinstance(address, ipaddress.IPv6Address) else ascii_hostname
    normalized = f"{parsed.scheme.lower()}://{normalized_host}"
    if parsed.port:
        normalized += f":{parsed.port}"
    normalized += parsed.path or "/"
    if parsed.query:
        normalized += f"?{parsed.query}"

    return url, normalized
