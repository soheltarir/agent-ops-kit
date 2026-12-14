# Workflow packs

- [`custom-pc-builder`](custom-pc-builder/): produce two sourced, compatible PC
  tower builds for an Indian buyer, including independent review research.
- [`trip-planner`](trip-planner/): plan an evidence-backed day-by-day trip
  itinerary with a phone Day Routes page, kept in sync through changes
  (Claude-first).

Every future pack lives at `packs/<pack-name>/` and contains:

- `README.md` describing its purpose, requirements, contents, installation,
  verification, and security considerations.
- `skills/`, `agents/`, `sops/`, or `mcp/` only when the workflow uses them.

A consuming agent must install the complete pack from a pinned tag or commit
and follow the pack's client-specific mappings.
