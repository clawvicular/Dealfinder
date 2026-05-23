"""Extract structured price signals from free-form deal titles."""

from __future__ import annotations

import re
from dataclasses import dataclass

_MONEY = r"\$\s?(\d{1,5}(?:,\d{3})*(?:\.\d{1,2})?)"
_MONEY_RE = re.compile(_MONEY)

# "$214.99 for $28.99", "$50 air fryer for $5", "$160 ... $0.03"
_PAIR_PATTERNS = [
    re.compile(rf"{_MONEY}\s*(?:->|→|to|for|now|down to|sells? at|priced at)\s*{_MONEY}", re.I),
    re.compile(rf"reg(?:ular)?\.?\s*{_MONEY}.*?(?:sale|now|deal)\s*{_MONEY}", re.I),
    re.compile(rf"was\s*{_MONEY}.*?now\s*{_MONEY}", re.I),
]

_RETAILERS = {
    "amazon": ["amazon", "amzn"],
    "walmart": ["walmart", "wal-mart", "wmt"],
    "target": ["target"],
    "bestbuy": ["best buy", "bestbuy"],
    "costco": ["costco"],
    "homedepot": ["home depot", "homedepot"],
    "lowes": ["lowes", "lowe's"],
    "newegg": ["newegg"],
    "ebay": ["ebay"],
}


@dataclass(frozen=True)
class PriceSignal:
    regular: float | None
    sale: float | None
    discount_pct: float | None  # 0..100
    retailer: str | None

    @property
    def has_pair(self) -> bool:
        return self.regular is not None and self.sale is not None


def _to_float(s: str) -> float:
    return float(s.replace(",", ""))


def extract_prices(title: str) -> tuple[float | None, float | None]:
    """Return (regular, sale) if a paired price is detected, else (None|single, None)."""
    for pat in _PAIR_PATTERNS:
        m = pat.search(title)
        if m:
            a, b = _to_float(m.group(1)), _to_float(m.group(2))
            # paired form is almost always high -> low
            hi, lo = (a, b) if a >= b else (b, a)
            return hi, lo
    # No pair: return the largest dollar value as a hint of "context price",
    # and the smallest as candidate sale. Many titles say "Air Fryer $5 (reg $50)".
    prices = [_to_float(x) for x in _MONEY_RE.findall(title)]
    if len(prices) >= 2:
        return max(prices), min(prices)
    if len(prices) == 1:
        return None, prices[0]
    return None, None


def detect_retailer(title: str, source_hint: str | None = None) -> str | None:
    hay = f"{title} {source_hint or ''}".lower()
    for name, aliases in _RETAILERS.items():
        if any(a in hay for a in aliases):
            return name
    return None


def discount_pct(regular: float | None, sale: float | None) -> float | None:
    if regular is None or sale is None or regular <= 0:
        return None
    pct = (regular - sale) / regular * 100
    return max(0.0, min(100.0, pct))


def parse(title: str, source_hint: str | None = None) -> PriceSignal:
    reg, sale = extract_prices(title)
    return PriceSignal(
        regular=reg,
        sale=sale,
        discount_pct=discount_pct(reg, sale),
        retailer=detect_retailer(title, source_hint),
    )
