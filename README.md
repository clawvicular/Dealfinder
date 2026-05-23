# Dealfinder

Surface likely **pricing errors** (a $50 air fryer accidentally listed for
$5) from community deal feeds — not regular sales or discounts.

## Why a community feed instead of scraping Amazon/Walmart directly?

Genuine pricing errors live on the public retailer site for *minutes* to
a few hours before the retailer's repricing tools or staff catch them.
By the time an automated scraper finds one, it's almost always dead. The
fastest signal is the deal-hunting community itself — Slickdeals,
RedFlagDeals, r/PriceErrors — where humans post screenshots, retail-price
comparisons, and confirmation reports the moment a glitch goes live. So
Dealfinder watches the community, not the retailer.

## Install

Python 3.10+. No dependencies — uses only the standard library.

```bash
git clone <this repo>
cd Dealfinder
```

## Run

```bash
python -m dealfinder              # ranked table
python -m dealfinder --json       # JSON for piping into something else
python -m dealfinder --min-score 4  # only the strongest signals
python -m dealfinder -v           # show fetch logs
```

Sample output:

```
SCORE   AGE  RETAILER     DISCOUNT  TITLE
----------------------------------------------------------------------
  9.5   2h   walmart           87%  [Walmart] Price Error? VEVOR Standing Desk $28.99 (reg $214.99)
       └─ https://forums.redflagdeals.com/walmart-deal-dead-...
  7.0   4h   walmart           75%  [Walmart] PS5 DualSense Ghost of Yotei Controller $26.98 YMMV
       └─ https://forums.redflagdeals.com/walmart-...
```

## Sources

Public, no-auth feeds polled on every run:

| Source | URL |
|---|---|
| Slickdeals frontpage | `slickdeals.net/newsearch.php?...rss=1` |
| RedFlagDeals Hot Deals | `forums.redflagdeals.com/external.php?type=RSS2&forumids=9` |
| Reddit `r/pricerror` | `reddit.com/r/pricerror/new.json` |
| Reddit `r/PriceErrors` | `reddit.com/r/PriceErrors/new.json` |
| Reddit `r/GlitchDeals` | `reddit.com/r/GlitchDeals/new.json` |
| Reddit `r/deals` | `reddit.com/r/deals/new.json` |

## How scoring works

See `dealfinder/score.py` for the live ruleset, but in short:

| Signal | Δ score |
|---|---|
| Title contains `price error`, `glitch`, `mistake`, `YMMV`, ... | **+4** |
| Title contains `$0.XX` or "free" | +2 |
| Discount ≥ 90% | +4 |
| Discount ≥ 80% | +2.5 |
| Discount ≥ 60% | +1 |
| Posted < 6h ago | +1.5 |
| Posted < 24h ago | +0.75 |
| Posted > 7d ago | −1 |
| Title contains `coupon`, `MIR`, `promo code`, `cashback`, ... | **−5** |

Default threshold is **2.0**. Pricing errors that get community-tagged
typically land between 6 and 10.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests run on offline fixtures — no network needed.

## Notes on access

Some sandboxed environments (CI, container hosts) block outbound HTTPS
to `slickdeals.net` and `reddit.com`. Run on a normal workstation, or
proxy through one. Dealfinder does not attempt to evade rate limits or
authentication; if a source returns an error, it logs and skips.

## Running without a local machine (iPad / phone)

`.github/workflows/scan.yml` runs Dealfinder on GitHub-hosted runners
every 2 hours and posts the top results as a GitHub Issue. Open the
repo's Issues tab on your phone/iPad to read it.

To trigger immediately: GitHub → Actions → "Scan for pricing errors" →
Run workflow. The cron also runs automatically once the workflow is
merged into the default branch.

## Limits

- Dealfinder **surfaces** mispricings; it does not buy them. Errors die
  fast — the workflow is "alert → human verifies → human checks out
  within minutes."
- Retailers (Amazon, Walmart) reserve the right to cancel any order
  placed on a mispriced item and routinely do, especially on big-ticket
  items. Treat every glitch order as "might get cancelled."
