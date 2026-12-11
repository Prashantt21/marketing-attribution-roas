"""Parse and normalise UTM tags from landing-page URLs."""
import re
from urllib.parse import parse_qs, unquote, urlparse


def parse_utm(url):
    if not isinstance(url, str):
        return {}
    q = parse_qs(urlparse(url).query)
    return {k: unquote(v[0]) for k, v in q.items() if k.startswith("utm_")}


def norm_campaign(name):
    """'Serum Retargeting', 'serum_retargeting' and 'Serum%20Retargeting' -> 'serum_retargeting'."""
    if not name:
        return None
    return re.sub(r"[\s_\-]+", "_", unquote(name).strip().lower())


def channel(utm):
    src = (utm.get("utm_source") or "").lower()
    med = (utm.get("utm_medium") or "").lower()
    if src in {"facebook", "fb", "instagram", "ig", "meta"} and med in {"paid_social", "cpc", "paid"}:
        return "Meta Ads"
    if src == "google" and med == "cpc":
        return "Google Ads"
    if src:
        return "Other tagged"
    return "Direct / organic"
