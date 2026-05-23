"""Score a deal for likelihood-of-being-a-genuine-pricing-error."""

from __future__ import annotations

import re
import time
from dataclasses import dataclass

from .parse import PriceSignal, parse

# Strong positive signals — the community has explicitly tagged this as a mistake.
_ERROR_WORDS = re.compile(
    r"\b(price\s*error|pricing\s*error|price\s*mistake|"
    r"price\s*glitch|glitch|mispriced|misprice|"
    r"ymmv\b|b&m\b|brick\s*and\s*mortar|"
    r"clearance\s*glitch|scanner\s*glitch|"
    r"system\s*glitch|catalog\s*error)\b",
    re.I,
)

# Things that scream "ordinary promotion" rather than mistake.
_PROMO_WORDS = re.compile(
    r"\b(coupon|promo\s*code|after\s*(?:mir|rebate)|"
    r"\bmir\b|mail[\s-]in\s*rebate|rakuten|cashback|cash\s*back|"
    r"newsletter|sign[\s-]?up|first\s*order|trade[\s-]in|"
    r"gift\s*card|with\s*subscription|subscribe\s*&?\s*save)\b",
    re.I,
)

# "free", "$0", or pennies — these are typical of glitches.
# Excludes "free shipping/returns/trial/etc." which are normal promo language.
_PENNY = re.compile(
    r"\$\s*0(?:\.\d{1,2})?\b|"
    r"\bfree\b(?!\s+(?:shipping|return|returns|delivery|pickup|trial|gift|sample))",
    re.I,
)


@dataclass(frozen=True)
class ScoredDeal:
    source: str
    title: str
    url: str
    posted_ts: float | None  # epoch seconds
    signal: PriceSignal
    score: float
    reasons: tuple[str, ...]


def score_title(title: str, source_hint: str | None = None) -> tuple[float, tuple[str, ...], PriceSignal]:
    sig = parse(title, source_hint)
    score = 0.0
    reasons: list[str] = []

    if _ERROR_WORDS.search(title):
        score += 4.0
        reasons.append("error-keyword")

    if _PENNY.search(title):
        score += 2.0
        reasons.append("penny-or-free")

    if sig.discount_pct is not None:
        if sig.discount_pct >= 90:
            score += 4.0
            reasons.append(f"discount-{sig.discount_pct:.0f}%")
        elif sig.discount_pct >= 80:
            score += 2.5
            reasons.append(f"discount-{sig.discount_pct:.0f}%")
        elif sig.discount_pct >= 60:
            score += 1.0
            reasons.append(f"discount-{sig.discount_pct:.0f}%")

    if sig.retailer:
        score += 0.5
        reasons.append(f"retailer:{sig.retailer}")

    if _PROMO_WORDS.search(title):
        score -= 5.0
        reasons.append("promo-language")

    return score, tuple(reasons), sig


def score_item(
    *,
    source: str,
    title: str,
    url: str,
    posted_ts: float | None,
    now: float | None = None,
) -> ScoredDeal:
    now = now if now is not None else time.time()
    s, reasons, sig = score_title(title, source_hint=source)

    if posted_ts is not None:
        age_hours = max(0.0, (now - posted_ts) / 3600.0)
        if age_hours < 6:
            s += 1.5
            reasons = (*reasons, "fresh<6h")
        elif age_hours < 24:
            s += 0.75
            reasons = (*reasons, "fresh<24h")
        elif age_hours > 24 * 7:
            s -= 1.0
            reasons = (*reasons, "stale>7d")

    return ScoredDeal(
        source=source,
        title=title,
        url=url,
        posted_ts=posted_ts,
        signal=sig,
        score=s,
        reasons=reasons,
    )
