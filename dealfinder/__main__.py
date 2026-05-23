"""CLI entry point: `python -m dealfinder`."""

from __future__ import annotations

import argparse
import logging
import sys

from .dedupe import dedupe
from .feeds import fetch_all
from .render import as_json, as_table
from .score import score_item


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="dealfinder",
        description="Surface likely pricing errors from community deal feeds.",
    )
    p.add_argument("--min-score", type=float, default=2.0, help="Hide deals below this score (default 2.0)")
    p.add_argument("--limit", type=int, default=25, help="Max deals to print (default 25)")
    p.add_argument("--json", action="store_true", help="Emit JSON instead of a table")
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )

    raw = fetch_all()
    scored = [
        score_item(source=r.source, title=r.title, url=r.url, posted_ts=r.posted_ts)
        for r in raw
    ]
    scored = [d for d in scored if d.score >= args.min_score]
    scored = dedupe(scored)
    scored.sort(key=lambda d: d.score, reverse=True)
    scored = scored[: args.limit]

    out = as_json(scored) if args.json else as_table(scored)
    print(out)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
