# Workflow packs

- [`custom-pc-builder`](custom-pc-builder/): produce two sourced, compatible PC
  tower builds for an Indian buyer, including independent review research.

Every future pack lives at `packs/<pack-name>/` and contains:

- `README.md` describing its purpose, requirements, contents, installation,
  verification, and security considerations.
- `skills/`, `agents/`, `sops/`, or `mcp/` only when the workflow uses them.

A consuming agent must install the complete pack from a pinned tag or commit
and follow the pack's client-specific mappings.
