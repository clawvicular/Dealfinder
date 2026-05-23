import time
import unittest

from dealfinder.score import score_item, score_title


class TestScoreTitle(unittest.TestCase):
    def test_high_score_for_error_word_plus_big_discount(self):
        s, reasons, sig = score_title("[Walmart] Price Error - VEVOR Standing Desk $214.99 -> $28.99")
        # error-keyword (+4) + discount ~87% (+2.5) + retailer (+0.5) ≈ 7
        self.assertGreater(s, 6.0)
        self.assertIn("error-keyword", reasons)

    def test_penny_glitch(self):
        s, reasons, _ = score_title("[Walmart] Toblerone $0.02 YMMV in-store")
        # error-keyword(YMMV) +4, penny +2, retailer +0.5 = 6.5
        self.assertGreater(s, 5.0)
        self.assertIn("penny-or-free", reasons)
        self.assertIn("error-keyword", reasons)

    def test_promo_words_kill_score(self):
        s, reasons, _ = score_title("Amazon Kindle $20 after $30 promo code SAVE30")
        self.assertLess(s, 0)
        self.assertIn("promo-language", reasons)

    def test_modest_discount_not_an_error(self):
        s, reasons, _ = score_title("Switch 2 Bundle $649 reg $699")
        # ~7% off, no error keywords — should be near zero.
        self.assertLess(s, 2.0)

    def test_giant_discount_no_keyword(self):
        # Big discount alone should still register, even without "error" in title.
        s, _, _ = score_title("Samsung TV $4,500 for $131")
        self.assertGreater(s, 3.0)


class TestScoreItem(unittest.TestCase):
    def test_freshness_bonus(self):
        now = 1_700_000_000.0
        fresh = score_item(
            source="test",
            title="[Walmart] Price Error VEVOR $214.99 -> $28.99",
            url="http://x",
            posted_ts=now - 3600,  # 1 hour ago
            now=now,
        )
        stale = score_item(
            source="test",
            title="[Walmart] Price Error VEVOR $214.99 -> $28.99",
            url="http://x",
            posted_ts=now - 60 * 86400,  # 60 days ago
            now=now,
        )
        self.assertGreater(fresh.score, stale.score + 2.0)
        self.assertIn("fresh<6h", fresh.reasons)
        self.assertIn("stale>7d", stale.reasons)


if __name__ == "__main__":
    unittest.main()
