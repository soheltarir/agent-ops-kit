# Estimates and evidence labels

## Hop estimates

- **Walking**: straight-line distance × 1.3, at 4.5 km/h, or 3.5 km/h with a
  stroller or small children walking. Round up to the next 5 minutes.
- **Transit**: the operator's journey planner time, plus 5 minutes to reach the
  platform and 5 minutes of average wait. Label it `Estimated` unless taken
  from the operator's planner for that exact trip.
- **Taxi**: a maps route time at the planned hour; add 50% on weekday rush
  hours (07:30–09:30, 17:00–19:30 local).

Show each hop as `12 min · 0.9 km` and each day's walking total in km.

## Evidence labels

Every row in `sources.md` carries exactly one label:

| Label | Meaning |
| --- | --- |
| `Verified` | Read on the official source (operator, venue, government) on the date checked |
| `Corroborated` | Two independent reputable non-official sources agree |
| `Estimated` | Derived by a stated method, e.g. the formulas above |
| `Unverified` | One non-official source, or the official page was unreachable |

An `Unverified` fact that changes the plan (an opening day, a booking
requirement) goes in the itinerary's open questions.
