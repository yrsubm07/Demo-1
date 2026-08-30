"""
Unit tests for Structured Product Information Extraction.
"""

import unittest
from extraction_engine import parse_structured_product
from demo_data import SAMPLE_COMPLIANT_TEXT


class TestExtraction(unittest.TestCase):
    def test_parse_structured_product_compliant(self):
        extracted = parse_structured_product(SAMPLE_COMPLIANT_TEXT)

        self.assertEqual(extracted["product_name"], "BHARAT NATURAL FOODS")
        self.assertIn("Bharat Foods Pvt. Ltd.", extracted["manufacturer"])
        self.assertEqual(extracted["net_quantity"], "100 g")
        self.assertEqual(extracted["mrp_value"], 50.0)
        self.assertTrue(extracted["mrp_tax_inclusive"])
        self.assertEqual(extracted["consumer_care_phone"], "1800-123-4567")
        self.assertEqual(extracted["country_of_origin"], "India")


if __name__ == "__main__":
    unittest.main()
