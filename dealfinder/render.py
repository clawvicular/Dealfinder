"""Render scored deals to stdout (table) or JSON."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Iterable

from .score import ScoredDeal


def _age(ts: float | None) -> str:
    if ts is None:
        return "?"
    delta = datetime.now(timezone.utc).timestamp() - ts
    if delta < 3600:
        return f"{int(delta // 60)}m"
    if delta < 86400:
        return f"{int(delta // 3600)}h"
    return f"{int(delta // 86400)}d"


def _trim(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def as_table(deals: Iterable[ScoredDeal]) -> str:
    rows = list(deals)
    if not rows:
        return "(no deals found — try `python -m dealfinder --verbose` to debug fetching)"

    header = f"{'SCORE':>5}  {'AGE':>4}  {'RETAILER':<10}  {'DISCOUNT':>8}  TITLE"
    lines = [header, "-" * len(header)]
    for d in rows:
        disc = f"{d.signal.discount_pct:.0f}%" if d.signal.discount_pct is not None else "—"
        retailer = d.signal.retailer or "?"
        lines.append(
            f"{d.score:>5.1f}  {_age(d.posted_ts):>4}  {retailer:<10}  {disc:>8}  {_trim(d.title, 80)}"
        )
        lines.append(f"       └─ {d.url}")
    return "\n".join(lines)


def as_json(deals: Iterable[ScoredDeal]) -> str:
    out = []
    for d in deals:
        out.append(
            {
                "score": round(d.score, 2),
                "source": d.source,
                "title": d.title,
                "url": d.url,
                "posted_ts": d.posted_ts,
                "regular": d.signal.regular,
                "sale": d.signal.sale,
                "discount_pct": d.signal.discount_pct,
                "retailer": d.signal.retailer,
                "reasons": list(d.reasons),
            }
        )
    return json.dumps(out, indent=2)
