# Workflow packs

- [`custom-pc-builder`](custom-pc-builder/): produce two sourced, compatible PC
  tower builds for an Indian buyer, including independent review research.
- [`kata`](kata/): safely configure optional product-engineering workflows.
  Implements standalone `kata-setup`, `kata-brr` interview/approval and immediate
  activation/withdrawal, and `kata-adr` proposal/rejection and structural
  validation; BRR successors, ADR acceptance/withdrawal/conversion, and
  remaining workflows are pending.

Every future pack lives at `packs/<pack-name>/` and contains:

- `README.md` describing its purpose, requirements, contents, installation,
  verification, and security considerations.
- `skills/`, `agents/`, `sops/`, or `mcp/` only when the workflow uses them.

A consuming agent must follow the pack's client-specific mappings from a
pinned tag or commit. Kata supports full or selective skill installation;
other packs require installation of the complete pack.
