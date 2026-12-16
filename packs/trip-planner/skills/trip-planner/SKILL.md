---
name: trip-planner
description: Plan, change or re-check a trip itinerary, from existing bookings or from suggested flights and hotels. Produces a day-by-day itinerary, a phone Day Routes page and, on request, an immigration one-pager. Use when the person asks to plan a trip, change a planned day, or prepare travel or immigration papers.
---

# Outcome

A trip folder holding an evidence-backed itinerary and a matching Day Routes
page, published to the person privately and kept in sync through every change.
Every time, price and opening hour traces to a dated row in `sources.md`.

This skill is Claude-first. In Claude it publishes the itinerary as a private
Claude Doc and the Day Routes page as a private Artifact. In any other client it
leaves the same files in the trip folder and gives their paths.

## The trip folder

Use `./trips/<trip-slug>/` in the working directory unless the person names
another path. The slug is the destination plus the start month, e.g.
`hong-kong-2027-03`. Never create it inside the agent-ops-kit repository.

| File | Holds |
| --- | --- |
| `bookings/` | Tickets and confirmations the person drops in or pastes |
| `profile.md` | Party, constraints, interests, food, transport, budget, pace, home currency |
| `sources.md` | The researcher's evidence rows (see the trip-researcher agent) |
| `itinerary.md` | The canonical itinerary, the source the Doc is published from |
| `day-routes.html` | The canonical Day Routes page |
| `immigration.md` | Only when asked: see [references/immigration.md](references/immigration.md) |
| `changelog.md` | One entry per change, newest first |
| `published.md` | URLs of the published Doc and Artifacts |

If the folder exists, read all of it before anything else; a change request
goes to [references/changes.md](references/changes.md).

## 1. Fix the checkpoints

Ask which mode the person wants, unless their message already says:

- **Bookings**: read every file in `bookings/` and any pasted text. Record each
  flight (times, terminals, booking ref, ticket number, passenger names and
  titles), each stay (address, phone, dates, check-in and check-out times,
  confirmation number, deposit, balance, inclusions) and each timed ticket.
- **Suggest**: for every flight leg and stay that has no booking, have the
  researcher find 2–3 options, each with price, date checked, source link and
  trade-offs. Present them and plan around the person's pick, marked
  `UNCONFIRMED` everywhere it appears until the real confirmation arrives.
  Suggest only: never book, hold, pay or enter passenger details.

Completion: every night of the trip has a stay, every travel day has its
flights, and each is either confirmed from a document or marked `UNCONFIRMED`.

## 2. Fill the profile

Ask, in one batch with options, only what `profile.md` does not answer:

- party: ages of children, stroller, nap window, mobility limits
- interests (multi-select)
- food needs (halal, vegetarian, etc.) or "no meals in the plan"
- transport: public only, public plus taxis, or taxis
- budget level, and pace: relaxed, balanced or packed
- home currency

Write the answers to `profile.md`. Completion: every bullet has a value.

## 3. Research

Delegate to the trip-researcher agent with the destination, dates, profile
and the candidate stops. It appends rows to `sources.md`. Plan only from those
rows; a fact with no row is researched first or left out.

Completion: every stop, hop, price and hour in the draft plan has a row.

## 4. Plan

- One area per morning; group stops geographically.
- Crowd-heavy sights go on weekday mornings at opening time. When the person
  picks a weekend, late afternoon or sunset slot, say it is the busiest time.
- Arrival, departure and hotel-move days stay light, with luggage logistics
  spelled out: bag drop, early check-in, late check-out.
- Every timed booking fits around check-in, check-out and travel time.
- Where weather matters, give a rain or cloud backup.
- Meals and restaurants appear only if the profile wants them.
- **With young children**: back at the base before the nap, only light outings
  after it, and stroller walking speed (see
  [references/estimates.md](references/estimates.md)).

Completion: every rule above holds on every day.

## 5. Write the outputs

`itinerary.md` sections:

1. Summary table: date, base, plan, fixed point.
2. One `## Day N — <date> — <area>` section per day, with a table
   `| Time | Plan | Transport | Cost | Notes |`. Write times as `09:00–10:30`.
3. Budget in local currency and home currency, from a cited, dated rate.
4. Practical notes, and what to book or email before flying.
5. Open questions, and a pointer to `sources.md` with the verification date.

`day-routes.html`: one self-contained file for phones.

- A day picker with a `<section id="day-N">` per itinerary day, opening on
  today's day during the trip and honouring `#day-N` links.
- An inline SVG sketch map per day plotted from the `sources.md` lat/long:
  directions roughly right, clustered stops nudged apart, hotel marked `H`,
  line style per transport mode. Each stop links to a maps search.
- Each hop with time and distance from
  [references/estimates.md](references/estimates.md); totals per day.
- No external scripts, styles, fonts or images.

## 6. Check and publish

1. Run `python3 <this-skill-dir>/scripts/check_trip.py <trip-folder>`. Fix
   every problem it reports and run it again until it passes.
2. If a browser tool is available, screenshot `day-routes.html` at 390 px wide
   and fix anything clipped or overlapping. If none is, say the page was not
   visually checked.
3. Publish privately: the itinerary as a Claude Doc, the routes page as an
   Artifact. Record the URLs in `published.md`; later changes reuse them.

Publish nowhere else. Deploying or syncing to Vercel, trip apps or any other
outside service happens only when the person asks in that same request, and
only after warning them that a public page exposes names, bookings and hotels.

Completion: the checker passes, both outputs are published at the URLs in
`published.md`, and the reply lists anything still `UNCONFIRMED`, to book, or
open.
