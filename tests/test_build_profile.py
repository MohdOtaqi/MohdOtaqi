import os
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_profile as bp  # noqa: E402


def parses(svg):
    ET.fromstring(svg)
    return True


class BuildProfileTest(unittest.TestCase):
    def setUp(self):
        self.data = bp.load(os.path.join(ROOT, "profile.json"))

    def test_counts_come_from_the_data(self):
        self.assertEqual(bp.counts(self.data), {"live": 2, "testing": 8, "building": 8})

    def test_every_svg_parses_and_is_safe(self):
        for theme in bp.THEMES:
            for render in (bp.render_hero, bp.render_board, bp.render_zag):
                svg = render(self.data, theme)
                self.assertTrue(parses(svg))
                self.assertNotIn("<script", svg)
                self.assertNotIn("foreignObject", svg)

    def test_wrap_keeps_lines_short(self):
        lines = bp.wrap("Word Oasis · Mundass · Midad · Jabeen · Laffa", 22)
        self.assertGreater(len(lines), 1)
        for line in lines:
            self.assertLessEqual(len(line), 22)

    def test_wrap_keeps_list_entries_whole(self):
        lines = bp.wrap("Eishha · Shawarma Street · Teta's Stall · Hadaf", 22)
        self.assertEqual(lines, ["Eishha ·", "Shawarma Street ·", "Teta's Stall · Hadaf"])
        self.assertEqual(bp.wrap("Locks apps at each adhan", 12), ["Locks apps", "at each", "adhan"])

    def test_special_characters_are_escaped(self):
        data = {"name": "A & B", "tagline": "x", "zagtrader": [],
                "lanes": [{"key": "live", "label": "LIVE",
                           "items": [{"name": "Teta's & Co", "what": "<b>"}]}]}
        for theme in bp.THEMES:
            self.assertTrue(parses(bp.render_board(data, theme)))
            self.assertTrue(parses(bp.render_hero(data, theme)))

    def test_theme_accents(self):
        self.assertIn("#00F2FE", bp.render_hero(self.data, "dark"))
        self.assertIn("#0E7490", bp.render_hero(self.data, "light"))


if __name__ == "__main__":
    unittest.main()
