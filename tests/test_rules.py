"""
Unit tests for MetrIQ Rules Engine.
"""

import unittest
from rules.rules_engine import RulesEngine
from demo_data import SAMPLE_COMPLIANT_TEXT, SAMPLE_NON_COMPLIANT_TEXT


class TestRulesEngine(unittest.TestCase):
    def test_compliant_sample_evaluates_pass(self):
        engine = RulesEngine("v1.0")
        result = engine.evaluate({"category": "General Packaged Commodity", "cv_font_height_mm": 2.5}, raw_text=SAMPLE_COMPLIANT_TEXT)

        self.assertEqual(result["status"], "COMPLIANT")
        self.assertEqual(result["score"], 100)
        self.assertEqual(len(result["violations"]), 0)
        self.assertGreaterEqual(result["checked_count"], 6)

    def test_non_compliant_sample_evaluates_fail(self):
        engine = RulesEngine("v1.0")
        result = engine.evaluate({"category": "General Packaged Commodity"}, raw_text=SAMPLE_NON_COMPLIANT_TEXT)

        self.assertEqual(result["status"], "NON-COMPLIANT")
        self.assertLess(result["score"], 100)
        self.assertGreaterEqual(len(result["violations"]), 3)

    def test_empty_text_returns_review(self):
        engine = RulesEngine("v1.0")
        result = engine.evaluate({"category": "General Packaged Commodity"}, raw_text="")

        self.assertEqual(result["status"], "REVIEW")
        self.assertEqual(result["score"], 0)


if __name__ == "__main__":
    unittest.main()
