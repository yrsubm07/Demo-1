"""
Unit tests for E-Commerce Listing Scanner mismatch detector.
"""

import unittest
from ecommerce_engine import compare_listing_vs_package
from demo_data import SAMPLE_ECOMMERCE_LISTING


class TestEcommerce(unittest.TestCase):
    def test_compare_listing_vs_package_mismatch(self):
        pkg_data = {
            "mrp_value": 449.0,
            "net_quantity": "900 g",
            "country_of_origin": "India",
            "manufacturer": "Bharat Foods"
        }

        result = compare_listing_vs_package(SAMPLE_ECOMMERCE_LISTING, pkg_data)

        self.assertTrue(result["has_mismatch"])
        self.assertGreaterEqual(result["mismatch_count"], 2)
        fields = [m["field"] for m in result["mismatches"]]
        self.assertIn("Maximum Retail Price (MRP)", fields)
        self.assertIn("Net Quantity", fields)


if __name__ == "__main__":
    unittest.main()
