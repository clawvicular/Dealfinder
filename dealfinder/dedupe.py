"""Deduplicate deals across sources using a normalized title signature."""

from __future__ import annotations

import re
from collections.abc import Iterable

from .score import ScoredDeal

_WORD = re.compile(r"[a-z0-9]+")


def _signature(title: str) -> frozenset[str]:
    # bag-of-words (lowercased, stripped of currency/punct), ignoring tiny words.
    tokens = {w for w in _WORD.findall(title.lower()) if len(w) >= 3}
    # drop obvious noise that would over-cluster.
    tokens.discard("the")
    tokens.discard("and")
    tokens.discard("for")
    tokens.discard("with")
    return frozenset(tokens)


def _jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def dedupe(deals: Iterable[ScoredDeal], *, threshold: float = 0.6) -> list[ScoredDeal]:
    """Keep the highest-scoring deal in each near-duplicate cluster."""
    bySig: list[tuple[frozenset[str], ScoredDeal]] = []
    for d in sorted(deals, key=lambda x: x.score, reverse=True):
        sig = _signature(d.title)
        if any(_jaccard(sig, s) >= threshold for s, _ in bySig):
            continue
        bySig.append((sig, d))
    return [d for _, d in bySig]
