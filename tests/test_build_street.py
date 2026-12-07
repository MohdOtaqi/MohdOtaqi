import os
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_profile as bp  # noqa: E402
import build_street as bs  # noqa: E402

VARIANTS = [(theme, narrow) for theme in bs.PALETTES for narrow in (False, True)]


class BuildStreetTest(unittest.TestCase):
    def setUp(self):
        self.data = bp.load(os.path.join(ROOT, "profile.json"))

    def test_every_variant_parses_and_is_safe_for_github_img(self):
        for theme, narrow in VARIANTS:
            svg = bs.render_street(self.data, theme, narrow)
            ET.fromstring(svg)
            self.assertNotIn("<script", svg)
            self.assertNotIn("foreignObject", svg)
            self.assertIn("prefers-reduced-motion", svg)

    def test_every_app_gets_a_shop_sign(self):
        self.assertEqual(len(bs.shops(self.data)), 11)
        self.assertIn(("5 games", "testing"), bs.shops(self.data))
        self.assertIn(("4 games", "building"), bs.shops(self.data))
        for theme, narrow in VARIANTS:
            svg = bs.render_street(self.data, theme, narrow)
            for name, _ in bs.shops(self.data):
                self.assertIn(f">{bp.esc(name)}</text>", svg)

    def test_legend_counts_come_from_the_data(self):
        svg = bs.render_street(self.data, "light")
        self.assertIn(">2 open</tspan>", svg)
        self.assertIn(">8 soft-opening</tspan>", svg)
        self.assertIn(">8 under construction</tspan>", svg)

    def test_widths_and_day_night(self):
        self.assertIn('viewBox="0 0 836 480"', bs.render_street(self.data, "light"))
        self.assertIn('viewBox="0 0 420 ', bs.render_street(self.data, "dark", narrow=True))
        self.assertIn('class="rays"', bs.render_street(self.data, "light"))  # sun by day
        self.assertNotIn('class="rays"', bs.render_street(self.data, "dark"))
        self.assertIn('class="tw"', bs.render_street(self.data, "dark"))  # stars at night

    def test_output_is_deterministic(self):
        self.assertEqual(bs.render_street(self.data, "dark"), bs.render_street(self.data, "dark"))

    def test_special_characters_are_escaped(self):
        data = {"name": "A & B", "tagline": "x <y>", "zagtrader": [],
                "lanes": [{"key": "live", "label": "LIVE", "items": [{"name": "Teta's & Co", "what": "<b>"}]},
                          {"key": "building", "label": "BUILDING", "items": [{"name": "<x>", "what": ""}]}]}
        for theme, narrow in VARIANTS:
            ET.fromstring(bs.render_street(data, theme, narrow))


if __name__ == "__main__":
    unittest.main()
