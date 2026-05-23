"""Verify feed parsers against offline fixture files.

We monkey-patch `_http_get` so the test never touches the network.
"""

import os
import unittest

from dealfinder import feeds

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


def _load(name: str) -> bytes:
    with open(os.path.join(FIXTURES, name), "rb") as f:
        return f.read()


class TestRSS(unittest.TestCase):
    def setUp(self):
        self._orig = feeds._http_get
        feeds._http_get = lambda url, accept="*/*": _load("slickdeals_sample.rss")

    def tearDown(self):
        feeds._http_get = self._orig

    def test_parses_items(self):
        items = feeds.from_rss("slickdeals/frontpage", "http://fake")
        self.assertEqual(len(items), 4)
        titles = [i.title for i in items]
        self.assertIn(
            "VEVOR Electric Standing Desk Frame Dual Motor $28.99 (reg $214.99) — Walmart Price Error",
            titles,
        )
        # pubDate parsed
        self.assertIsNotNone(items[0].posted_ts)
        # Source label propagated
        self.assertEqual(items[0].source, "slickdeals/frontpage")


class TestReddit(unittest.TestCase):
    def setUp(self):
        self._orig = feeds._http_get
        feeds._http_get = lambda url, accept="*/*": _load("reddit_sample.json")

    def tearDown(self):
        feeds._http_get = self._orig

    def test_parses_items(self):
        items = feeds.from_reddit("pricerror")
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0].source, "reddit/r/pricerror")
        self.assertTrue(items[0].url.startswith("https://www.reddit.com/r/pricerror/"))


class TestFetchAllErrorHandling(unittest.TestCase):
    def test_bad_xml_returns_empty(self):
        self._orig = feeds._http_get
        feeds._http_get = lambda url, accept="*/*": b"<not><valid"
        try:
            items = feeds.from_rss("test", "http://fake")
            self.assertEqual(items, [])
        finally:
            feeds._http_get = self._orig


if __name__ == "__main__":
    unittest.main()
