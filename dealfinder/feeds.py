"""Pull deal listings from public community feeds.

All sources here are public RSS or JSON endpoints that do not require
authentication. They WILL be reachable on a normal user machine; some
hosting/CI environments block them.
"""

from __future__ import annotations

import email.utils
import json
import logging
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Iterable

log = logging.getLogger(__name__)

_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
_TIMEOUT = 15


@dataclass(frozen=True)
class RawDeal:
    source: str
    title: str
    url: str
    posted_ts: float | None


def _http_get(url: str, *, accept: str = "*/*") -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": _UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=_TIMEOUT) as r:
        return r.read()


def _parse_rfc822(s: str) -> float | None:
    try:
        return email.utils.parsedate_to_datetime(s).timestamp()
    except (TypeError, ValueError):
        return None


def from_rss(source: str, url: str) -> list[RawDeal]:
    """Generic RSS 2.0 reader — works for Slickdeals frontpage RSS, RedFlagDeals."""
    try:
        body = _http_get(url, accept="application/rss+xml, application/xml, text/xml")
    except (urllib.error.URLError, TimeoutError) as e:
        log.warning("rss fetch failed: %s: %s", source, e)
        return []

    try:
        root = ET.fromstring(body)
    except ET.ParseError as e:
        log.warning("rss parse failed: %s: %s", source, e)
        return []

    out: list[RawDeal] = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pubdate = (item.findtext("pubDate") or "").strip()
        if not title or not link:
            continue
        out.append(RawDeal(source=source, title=title, url=link, posted_ts=_parse_rfc822(pubdate)))
    return out


def from_reddit(subreddit: str, *, limit: int = 50) -> list[RawDeal]:
    """Reddit's `.json` endpoint is officially supported for read-only access."""
    url = f"https://www.reddit.com/r/{subreddit}/new.json?limit={limit}"
    try:
        body = _http_get(url, accept="application/json")
    except (urllib.error.URLError, TimeoutError) as e:
        log.warning("reddit fetch failed: %s: %s", subreddit, e)
        return []

    try:
        data = json.loads(body)
    except json.JSONDecodeError as e:
        log.warning("reddit parse failed: %s: %s", subreddit, e)
        return []

    out: list[RawDeal] = []
    for child in data.get("data", {}).get("children", []):
        d = child.get("data", {})
        title = d.get("title")
        permalink = d.get("permalink")
        created = d.get("created_utc")
        if not title or not permalink:
            continue
        out.append(
            RawDeal(
                source=f"reddit/r/{subreddit}",
                title=title,
                url=f"https://www.reddit.com{permalink}",
                posted_ts=float(created) if created else None,
            )
        )
    return out


# Default set of sources. Order matters only for logging.
DEFAULT_SOURCES = (
    (
        "slickdeals/frontpage",
        "https://slickdeals.net/newsearch.php?mode=frontpage&searcharea=deals&searchin=first&rss=1",
        "rss",
    ),
    (
        "redflagdeals/hot",
        "https://forums.redflagdeals.com/external.php?type=RSS2&forumids=9",
        "rss",
    ),
    ("reddit/r/pricerror", "pricerror", "reddit"),
    ("reddit/r/PriceErrors", "PriceErrors", "reddit"),
    ("reddit/r/GlitchDeals", "GlitchDeals", "reddit"),
    ("reddit/r/deals", "deals", "reddit"),
)


def fetch_all(sources: Iterable[tuple[str, str, str]] = DEFAULT_SOURCES) -> list[RawDeal]:
    out: list[RawDeal] = []
    for name, target, kind in sources:
        t0 = time.time()
        if kind == "rss":
            items = from_rss(name, target)
        elif kind == "reddit":
            items = from_reddit(target)
        else:
            log.warning("unknown source kind: %s", kind)
            continue
        log.info("fetched %d from %s in %.1fs", len(items), name, time.time() - t0)
        out.extend(items)
    return out
