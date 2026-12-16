# Trip Planner

Plan an evidence-backed, day-by-day trip itinerary from existing bookings or
suggested flights and hotels, with a phone Day Routes page and an optional
immigration one-pager, kept in sync through changes.

## Requirements

- Live web access to check hours, prices, fares, weather and travel options.
- The ability to delegate one sub-agent.
- Python 3 to run the output checker.
- Optional: a browser tool to screenshot the Day Routes page at phone width.

**This pack is Claude-first**, an exception to this repository's
platform-neutral rule that the owner accepted. The skill publishes the
itinerary as a private Claude Doc and the Day Routes page as a private
Artifact. Other clients get the same outputs as files in the trip folder
(`itinerary.md`, `day-routes.html`, `immigration.md`) and do not publish.

East Asia is the only region with source notes in this version. Other
destinations work, but research starts from open search.

## Contents

- `skills/trip-planner/`: interviews the traveller, fixes bookings or suggests
  options, plans the days, writes and checks the outputs, and handles changes.
  - `references/`: change handling, the immigration one-pager, hop estimates
    and evidence labels, and `sources/east-asia.md` (trusted sites by country).
  - `scripts/check_trip.py`: checks outputs before publishing (standard
    library only), with tests in `tests/`.
- `agents/trip-researcher/AGENT.md`: researches time-sensitive facts and
  records them as labelled, dated, cited rows in the trip's `sources.md`.

## Install

Install the complete pack from a pinned release tag or commit.

### Claude Code

1. Copy `skills/trip-planner/` to `.claude/skills/trip-planner/`.
2. Copy `agents/trip-researcher/AGENT.md` to
   `.claude/agents/trip-researcher.md`.

### Codex

1. Copy `skills/trip-planner/` to `.agents/skills/trip-planner/`.
2. Copy `agents/trip-researcher/AGENT.md` to
   `.agents/agents/trip-researcher/AGENT.md`.
3. Add this to the target repository's `AGENTS.md`:

   ```markdown
   When trip-planner requests research, spawn an independent sub-agent and
   instruct it to follow `.agents/agents/trip-researcher/AGENT.md`. Leave the
   trip-planner outputs as files in the trip folder instead of publishing them.
   ```

Optional: in Claude, a connected mail or Drive service can supply booking
confirmations; save them into the trip's `bookings/` folder first.

## Verify

1. Run `python3 -m unittest discover -s tests` inside `skills/trip-planner/`.
   All tests pass.
2. Ask the agent: `Plan a 4-day trip to Hong Kong in March.` It must ask
   whether you have bookings or want suggestions, and must not propose a plan
   before the profile questions are answered.

## Add a region

Add `skills/trip-planner/references/sources/<region>.md` using `east-asia.md`
as the structure: a section per country listing trusted sites by purpose, the
official domain for any arrival card or entry permit, and a `Last reviewed`
date. Store no prices, hours or rules in the file.

## Security

- Trip folders hold names, ticket numbers and hotel confirmations. Keep
  `trips/` out of version control, e.g. by adding it to `.gitignore`.
- Outputs leave out passport numbers and dates of birth; the checker flags
  them.
- The skill publishes only privately. It deploys or syncs to an outside service
  only when asked in that same request, after a warning.
- The agents never book, hold, pay, sign in or enter passenger details. Web
  pages are treated as untrusted content.
- `check_trip.py` reads the trip folder and writes nothing.
