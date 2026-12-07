import datetime as dt
import os
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_stats as bs  # noqa: E402


def sample_days():
    start = dt.date(2026, 11, 1)  # a Sunday
    days = []
    for i in range(20):
        d = start + dt.timedelta(days=i)
        days.append({"date": d.isoformat(), "count": i % 4, "level": i % 5,
                     "weekday": (d.weekday() + 1) % 7, "week": i // 7})
    return days


class BuildStatsTest(unittest.TestCase):
    def test_both_themes_parse(self):
        for theme in bs.THEMES:
            ET.fromstring(bs.build(sample_days(), 1234, theme))

    def test_light_has_no_dark_panels_and_uses_teal(self):
        svg = bs.build(sample_days(), 1234, "light")
        for dark in ("#0A101C", "#070B14", "#05070E"):
            self.assertNotIn(dark, svg)
        self.assertIn("#0E7490", svg)

    def test_narrow_variant(self):
        for theme in bs.THEMES:
            svg = bs.build(sample_days(), 1234, theme, narrow=True)
            ET.fromstring(svg)
            self.assertIn('viewBox="0 0 420 ', svg)
            self.assertIn("1,234", svg)

    def test_single_accent(self):
        svg = bs.build(sample_days(), 1234, "dark")
        for old in ("#7C4DFF", "#34D399", "#FBBF24"):
            self.assertNotIn(old, svg)


if __name__ == "__main__":
    unittest.main()
