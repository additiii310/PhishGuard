
from urllib.parse import urlparse
import re


def extract_features(url):

    parsed = urlparse(url)

    hostname = parsed.hostname or ""

    features = {
        "url_length": len(url),

        "domain_length": len(hostname),

        "has_https": int(parsed.scheme == "https"),

        "has_ip_address": int(
            bool(re.match(r"^\d{1,3}(\.\d{1,3}){3}$", hostname))
        ),

        "has_at_symbol": int("@" in url),

        "has_dash": int("-" in hostname),

        "has_suspicious_words": int(
            any(word in url.lower() for word in [
                "login", "verify", "update",
                "secure", "account", "banking"
            ])
        ),

        "subdomain_count": max(0, len(hostname.split(".")) - 2),

        "has_shortening_service": int(
            any(domain in hostname.lower() for domain in [
                "bit.ly", "tinyurl.com", "t.co"
            ])
        )
    }

    return features
