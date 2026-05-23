import unittest

from dealfinder.dedupe import dedupe
from dealfinder.score import score_item


class TestDedupe(unittest.TestCase):
    def test_keeps_higher_scoring_duplicate(self):
        a = score_item(
            source="reddit",
            title="[Walmart] Price Error VEVOR Standing Desk Frame Dual Motor $28.99",
            url="https://reddit.com/a",
            posted_ts=None,
        )
        b = score_item(
            source="slickdeals",
            title="VEVOR Standing Desk Frame Dual Motor — Walmart $28.99 price error",
            url="https://slickdeals.net/b",
            posted_ts=None,
        )
        out = dedupe([a, b])
        self.assertEqual(len(out), 1)

    def test_keeps_distinct_deals(self):
        a = score_item(
            source="reddit",
            title="[Walmart] VEVOR Standing Desk $28.99",
            url="https://reddit.com/a",
            posted_ts=None,
        )
        b = score_item(
            source="reddit",
            title="[Walmart] PS5 Ghost of Yotei Controller $26.98 YMMV",
            url="https://reddit.com/b",
            posted_ts=None,
        )
        out = dedupe([a, b])
        self.assertEqual(len(out), 2)


if __name__ == "__main__":
    unittest.main()
