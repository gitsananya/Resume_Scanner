from urllib.parse import urlsplit, urlunsplit

def validate_link(raw_str: str) -> tuple[bool, str, str]:
    """Validate a raw URL string and return (is_valid, category, reason)."""
    if not raw_str or not isinstance(raw_str, str):
        return False, "invalid", "empty or non-string URL"

    cleaned_str = raw_str.strip()
    if not cleaned_str:
        return False, "invalid", "empty or whitespace-only URL"

    if any(ch.isspace() for ch in cleaned_str):
        return False, "invalid", "URL contains whitespace"

    try:
        parsed = urlsplit(cleaned_str)
        _ = parsed.port
    except ValueError as err:
        return False, "invalid", f"malformed URL: {err}"

    scheme = parsed.scheme.lower()

    if scheme == "mailto":
        if parsed.path.count("@") != 1:
            return False, "invalid", "invalid email address in mailto link"

        loc, _, domain = parsed.path.partition("@")
        domain_parts = domain.split(".")
        if not loc or len(domain_parts) < 2 or not all(domain_parts):
            return False, "invalid", "invalid email address in mailto link"
        return True, "mail", "valid mailto link"

    if scheme in ("http", "https"):
        if "@" in parsed.netloc:
            return False, "invalid", "embedded credentials are not allowed"

        hostname = parsed.hostname
        if not hostname:
            return False, "invalid", "missing hostname"

        host_parts = hostname.split(".")
        if len(host_parts) < 2 or not all(host_parts):
            return False, "invalid", "invalid http/https hostname"

        return True, "http", "valid http/https link"

    if not scheme:
        return False, "invalid", "missing URL scheme"

    return False, "invalid", f"unsupported scheme: {scheme}"


def normalize_link(raw_url: str) -> str:
    """Normalize scheme, hostname, default ports, and fragments."""
    parsed = urlsplit(raw_url.strip())
    scheme = parsed.scheme.lower()
    hostname = parsed.hostname.lower() if parsed.hostname else ""
    port = parsed.port

    # Strip default ports (:80 for http, :443 for https)
    if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        netloc = hostname
    elif port is not None:
        netloc = f"{hostname}:{port}"
    else:
        netloc = hostname

    if parsed.username:
        creds = parsed.username
        if parsed.password:
            creds += f":{parsed.password}"
        netloc = f"{creds}@{netloc}"

    return urlunsplit((scheme, netloc, parsed.path, parsed.query, ""))
 

def process_extracted_links(records: list[dict]) -> dict:
    """Validate, normalize, and deduplicate records from extractor.py."""
    http_targets: dict[str, list[dict]] = {}
    non_http: list[dict] = []
    invalid: list[dict] = []

    for record in records:
        raw_url = record.get("url", "")
        is_valid, category, reason = validate_link(raw_url)

        if not is_valid:
            invalid.append({**record, "reason": reason})
        elif category == "mail":
            non_http.append(record)
        else:
            norm_url = normalize_link(raw_url)
            http_targets.setdefault(norm_url, []).append(record)

    return {
        "http_targets": http_targets,
        "non_http": non_http,
        "invalid": invalid,
    }


print(validate_link("https://@example.com"))