"""
Unit tests for Computer Vision quality assessment.
"""

import unittest
from cv_engine import assess_image_quality
from demo_data import create_compliant_demo_label


class TestCVEngine(unittest.TestCase):
    def test_assess_image_quality(self):
        img = create_compliant_demo_label()
        quality = assess_image_quality(img)

        self.assertIn("overall_score", quality)
        self.assertGreaterEqual(quality["overall_score"], 50)
        self.assertIn(quality["verdict"], ["EXCELLENT", "GOOD", "ACCEPTABLE"])


if __name__ == "__main__":
    unittest.main()
