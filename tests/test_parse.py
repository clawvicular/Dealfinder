import unittest

from dealfinder.parse import detect_retailer, discount_pct, extract_prices, parse


class TestExtractPrices(unittest.TestCase):
    def test_paired_for(self):
        self.assertEqual(extract_prices("Air fryer $50 for $5"), (50.0, 5.0))

    def test_paired_arrow(self):
        self.assertEqual(extract_prices("VEVOR Desk $214.99 -> $28.99"), (214.99, 28.99))

    def test_was_now(self):
        self.assertEqual(extract_prices("Was $109.99 now $26.98"), (109.99, 26.98))

    def test_reg_sale(self):
        self.assertEqual(extract_prices("PS5 Controller (reg $109.99) deal $26.98"), (109.99, 26.98))

    def test_two_loose_prices(self):
        # Title with two prices but no connecting phrase — pick max/min.
        self.assertEqual(extract_prices("Victrola Record Player $160 retail — $0.03"), (160.0, 0.03))

    def test_single_price(self):
        self.assertEqual(extract_prices("Toblerone $0.02 YMMV"), (None, 0.02))

    def test_no_price(self):
        self.assertEqual(extract_prices("Just a freebie thread"), (None, None))

    def test_commas(self):
        # $4,500 TV mispriced to $131
        self.assertEqual(extract_prices("Samsung TV $4,500 for $131"), (4500.0, 131.0))


class TestRetailer(unittest.TestCase):
    def test_amazon(self):
        self.assertEqual(detect_retailer("Amazon mispriced Kindle"), "amazon")

    def test_walmart_in_brackets(self):
        self.assertEqual(detect_retailer("[Walmart] VEVOR desk $28.99"), "walmart")

    def test_from_source_hint(self):
        self.assertEqual(detect_retailer("VEVOR desk $28.99", "redflagdeals/walmart"), "walmart")

    def test_unknown(self):
        self.assertIsNone(detect_retailer("Random product"))


class TestDiscount(unittest.TestCase):
    def test_basic(self):
        self.assertAlmostEqual(discount_pct(100, 25), 75.0)

    def test_full(self):
        self.assertAlmostEqual(discount_pct(50, 0), 100.0)

    def test_missing(self):
        self.assertIsNone(discount_pct(None, 25))
        self.assertIsNone(discount_pct(100, None))

    def test_zero_regular(self):
        self.assertIsNone(discount_pct(0, 0))


class TestParse(unittest.TestCase):
    def test_full(self):
        sig = parse("[Walmart] Price Error? VEVOR Standing Desk $214.99 -> $28.99")
        self.assertEqual(sig.regular, 214.99)
        self.assertEqual(sig.sale, 28.99)
        self.assertEqual(sig.retailer, "walmart")
        self.assertGreater(sig.discount_pct, 85)


if __name__ == "__main__":
    unittest.main()
