# Dealfinder — Plan

Goal: Find current pricing errors / glitch deals on Amazon, Walmart, and
similar. Output a ranked list of likely mispricings (not regular discounts).

## Approach

Pricing errors are surfaced fastest by community deal-hunters
(Slickdeals, RedFlagDeals, r/PriceErrors). Direct retailer scraping is
both blocked and the wrong source — errors disappear in minutes, but the
community thread persists with screenshots, retail-price comparisons,
and confirmation reports. So Dealfinder aggregates the *community
signal* rather than the retailer.

## Build

- [x] Capture lesson from user correction
- [x] Write plan
- [ ] `dealfinder/feeds.py` — pull from these sources (all public, no auth):
  - Slickdeals frontpage RSS:
    `https://slickdeals.net/newsearch.php?mode=frontpage&searcharea=deals&searchin=first&rss=1`
  - Reddit JSON: `r/pricerror`, `r/PriceErrors`, `r/deals`,
    `r/GlitchDeals` (`/new.json?limit=50`)
  - RedFlagDeals `Hot Deals` RSS:
    `https://forums.redflagdeals.com/external.php?type=RSS2&forumids=9`
  - Spoofee front page (HTML scrape, simple)
- [ ] `dealfinder/score.py` — score each item for "likely price error":
  - +3 if title contains: "price error", "glitch", "mistake", "YMMV", "$0."
  - +2 if discount > 80% (extracted via regex from title)
  - +1 if posted < 24h ago
  - −5 if title contains: "coupon", "promo code", "rebate", "after MIR"
- [ ] `dealfinder/__main__.py` — CLI: pull, score, dedupe, print top N
- [ ] `requirements.txt` — `feedparser`, `requests`, `beautifulsoup4`
- [ ] `README.md` — how to run
- [ ] Smoke test logic with offline fixtures (live run blocked by sandbox)

## Live search in parallel (this session)

- [ ] WebFetch targeted RedFlagDeals threads found earlier
- [ ] WebSearch narrowed by specific product categories
- [ ] Aggregate findings into a concrete deal list at end of turn

## Review

- Built `dealfinder` package: feeds (Slickdeals/RedFlagDeals RSS +
  Reddit JSON), parse (regex price + retailer extraction), score
  (error-keyword/discount/freshness/promo-penalty), dedupe (Jaccard
  on title tokens), render (table + JSON), CLI.
- 28 unit tests, all passing offline via fixture-driven monkey-patching
  of `_http_get`. End-to-end pipeline demoed against fixtures.
- Sandbox blocks live aggregator endpoints. Added
  `.github/workflows/scan.yml` so Dealfinder can run on GitHub-hosted
  runners (no sandbox restrictions) and post results as a GitHub
  Issue, readable from any phone/tablet.
- Lesson captured: don't ship local CLIs to users who can't run them.

Limitations to flag:
- `score.py`'s "free" exclusion is heuristic — would benefit from a
  proper title tokenizer later.
- No retailer-side price verification — relies entirely on the
  community-reported numbers in the thread title.
- Reddit JSON endpoint may rate-limit aggressive polling; current
  2-hour cron is safe but tightening it would need a User-Agent that
  identifies the bot per Reddit's API rules.
