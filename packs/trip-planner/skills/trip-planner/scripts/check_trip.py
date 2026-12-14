#!/usr/bin/env python3
"""Check a trip folder's outputs before they are published.

Usage: python3 check_trip.py <trip-folder>

Exits 0 when every check passes, 1 with one line per problem otherwise.
Standard library only.
"""

import re
import sys
from pathlib import Path

DAY_HEADING = re.compile(r"^##\s+Day\s+(\d+)\b", re.MULTILINE)
DAY_SECTION = re.compile(r"""<section\b[^>]*\bid\s*=\s*["']day-(\d+)["']""", re.IGNORECASE)
TIME_RANGE = re.compile(r"^\|\s*(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})\s*\|")
EXTERNAL_LOAD = re.compile(
    r"""<(?:script|link|img|iframe|source|video|audio|embed|object)\b[^>]*"""
    r"""\b(?:src|href|data)\s*=\s*["']?\s*(?:https?:)?//""",
    re.IGNORECASE,
)
EXTERNAL_CSS = re.compile(r"""(?:url\(\s*["']?|@import\s+["'])\s*(?:https?:)?//""", re.IGNORECASE)
PASSPORT = re.compile(r"\bpassport\b[^\n|]{0,20}?\b(?=[A-Z0-9]*\d)[A-Z0-9]{6,9}\b", re.IGNORECASE)
BIRTH_DATE = re.compile(r"\b(?:dob|d\.o\.b\.|date of birth|born on)\b\s*[:\-]?\s*\d", re.IGNORECASE)

OUTPUTS = ("itinerary.md", "day-routes.html", "immigration.md")


def check_external(html):
    problems = []
    if EXTERNAL_LOAD.search(html) or EXTERNAL_CSS.search(html):
        problems.append("day-routes.html: loads an external resource; inline it or remove it")
    return problems


def check_days(itinerary, html):
    plan = set(int(n) for n in DAY_HEADING.findall(itinerary))
    page = set(int(n) for n in DAY_SECTION.findall(html))
    problems = []
    if not plan:
        problems.append("itinerary.md: no '## Day N' headings found")
    for n in sorted(plan - page):
        problems.append(f"day-routes.html: no <section id=\"day-{n}\"> for itinerary Day {n}")
    for n in sorted(page - plan):
        problems.append(f"day-routes.html: section day-{n} has no matching itinerary day")
    return problems


def check_times(itinerary):
    problems = []
    parts = DAY_HEADING.split(itinerary)
    # parts: [preamble, day, body, day, body, ...]
    for i in range(1, len(parts), 2):
        day, body = parts[i], parts[i + 1]
        previous_end = None
        for line in body.splitlines():
            match = TIME_RANGE.match(line.strip())
            if not match:
                continue
            h1, m1, h2, m2 = (int(g) for g in match.groups())
            start, end = h1 * 60 + m1, h2 * 60 + m2
            label = f"{h1:02d}:{m1:02d}–{h2:02d}:{m2:02d}"
            if end <= start:
                problems.append(f"itinerary.md: Day {day} {label} ends before it starts")
            if previous_end is not None and start < previous_end:
                problems.append(f"itinerary.md: Day {day} {label} overlaps the previous stop")
            previous_end = max(end, previous_end or 0)
    return problems


def check_personal(name, text):
    problems = []
    if PASSPORT.search(text):
        problems.append(f"{name}: contains what looks like a passport number")
    if BIRTH_DATE.search(text):
        problems.append(f"{name}: contains what looks like a date of birth")
    return problems


def check_trip(folder):
    folder = Path(folder)
    itinerary_path = folder / "itinerary.md"
    routes_path = folder / "day-routes.html"
    problems = []
    for path in (itinerary_path, routes_path):
        if not path.is_file():
            problems.append(f"{path.name}: missing")
    if problems:
        return problems

    itinerary = itinerary_path.read_text(encoding="utf-8")
    html = routes_path.read_text(encoding="utf-8")
    problems += check_external(html)
    problems += check_days(itinerary, html)
    problems += check_times(itinerary)
    for name in OUTPUTS:
        path = folder / name
        if path.is_file():
            problems += check_personal(name, path.read_text(encoding="utf-8"))
    return problems


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    problems = check_trip(argv[1])
    for problem in problems:
        print(problem)
    if not problems:
        print("ok: all checks passed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
