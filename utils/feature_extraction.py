
from urllib.parse import urlparse
import re
import ipaddress


def extract_features(url):

    url = url.strip()

    # Add scheme if missing
    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    parsed = urlparse(url)
    hostname = parsed.hostname or ""

    # Check whether hostname is an IP address
    try:
        ipaddress.ip_address(hostname)
        has_ip = 1
    except ValueError:
        has_ip = 0

    features = {
        "url_length": len(url),

        "domain_length": len(hostname),

        "has_https": int(parsed.scheme == "https"),

        "has_ip_address": has_ip,

        "has_at_symbol": int("@" in url),

        "has_dash": int("-" in hostname),

        "has_suspicious_words": int(
            any(word in url.lower() for word in [
                "login", "verify", "update",
                "secure", "account", "banking"
            ])
        ),

        "subdomain_count": max(
            0, len(hostname.split(".")) - 2
        ),

        "has_shortening_service": int(
            hostname.lower() in [
                "bit.ly", "tinyurl.com", "t.co"
            ]
        )
    }

    return features
