import argparse
import re
from urllib.parse import urlparse


def expire_after_type(value):
    if not re.fullmatch(r"\d+h", value):
        raise argparse.ArgumentTypeError(
            f"invalid format: '{value}'. must be like '12h'."
        )
    return value


def normalize_base_url(base_url):
    if not base_url:
        raise ValueError(
            "No base URL configured. "
            + "Specify one with --base-url or in the configuration file."
        )
    if "://" not in base_url:
        base_url = f"https://{base_url}"
    parsed = urlparse(base_url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Invalid base URL. URL must use http:// or https://.")
    if not parsed.netloc:
        raise ValueError("Invalid base URL. URL must contain a hostname.")
    return base_url.rstrip("/")
