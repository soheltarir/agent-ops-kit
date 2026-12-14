"""Tests for check_trip.py. Run: python3 -m unittest discover -s tests"""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import check_trip  # noqa: E402

FIXTURE = HERE / "fixtures" / "sample-trip"


class CheckTripTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.trip = self.tmp / "trip"
        shutil.copytree(FIXTURE, self.trip)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, name, old, new):
        path = self.trip / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def problems(self):
        return check_trip.check_trip(self.trip)

    def test_sample_trip_passes(self):
        self.assertEqual(self.problems(), [])

    def test_missing_output(self):
        (self.trip / "day-routes.html").unlink()
        self.assertEqual(self.problems(), ["day-routes.html: missing"])

    def test_external_script(self):
        self.edit("day-routes.html", "</head>",
                  '<script src="https://cdn.example.com/x.js"></script></head>')
        self.assertIn("external resource", " ".join(self.problems()))

    def test_external_css_url(self):
        self.edit("day-routes.html", "margin: 0 16px;",
                  "background: url(https://example.com/bg.png);")
        self.assertIn("external resource", " ".join(self.problems()))

    def test_navigation_link_is_allowed(self):
        # The fixture's maps search link must not count as a load.
        self.assertEqual(check_trip.check_external(
            (self.trip / "day-routes.html").read_text(encoding="utf-8")), [])

    def test_day_without_section(self):
        self.edit("day-routes.html", 'id="day-2"', 'id="day-x"')
        self.assertIn('no <section id="day-2">', " ".join(self.problems()))

    def test_section_without_day(self):
        self.edit("day-routes.html", "</body>", '<section id="day-3"></section></body>')
        self.assertIn("day-3 has no matching itinerary day", " ".join(self.problems()))

    def test_overlapping_stops(self):
        self.edit("itinerary.md", "| 11:30–12:15 |", "| 11:00–12:15 |")
        self.assertIn("Day 1 11:00–12:15 overlaps", " ".join(self.problems()))

    def test_reversed_times(self):
        self.edit("itinerary.md", "| 15:00–17:00 |", "| 17:00-15:00 |")
        self.assertIn("ends before it starts", " ".join(self.problems()))

    def test_overlap_does_not_cross_days(self):
        # Day 2 starts at 09:00, earlier than Day 1's last stop ends: fine.
        self.assertEqual(check_trip.check_times(
            (self.trip / "itinerary.md").read_text(encoding="utf-8")), [])

    def test_passport_number(self):
        (self.trip / "immigration.md").write_text(
            "Lead traveller: A. Example, passport no. K1234567\n", encoding="utf-8")
        self.assertIn("immigration.md: contains what looks like a passport number",
                      self.problems())

    def test_passport_word_alone_is_allowed(self):
        (self.trip / "immigration.md").write_text(
            "Carry every passport and the hotel confirmation.\n", encoding="utf-8")
        self.assertEqual(self.problems(), [])

    def test_date_of_birth(self):
        self.edit("itinerary.md", "Stroller friendly", "Child DOB: 2023-04-01")
        self.assertIn("itinerary.md: contains what looks like a date of birth",
                      self.problems())


if __name__ == "__main__":
    unittest.main()
