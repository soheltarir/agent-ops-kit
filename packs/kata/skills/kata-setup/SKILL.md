---
name: kata-setup
description: Configure a repository for kata while preserving agent instructions and inventorying existing ADRs read-only. Use when adopting kata or safely rerunning repository setup; report pending conversion and unperformed validation separately.
---

# Configure a repository safely

Establish a project pointer and report architecture-record adoption state.
Setup is advisory: missing BRRs or ADRs never prevent direct implementation.
This skill works independently; recommendations to use another skill do
not imply that it is installed.

## Instructions

1. Read the repository's `AGENTS.md` and/or `CLAUDE.md` first. Identify
   project-owned ADR locations, ADG models, archives, and any existing kata
   pointer. Respect repository-specific authority and tooling instructions.
   Review the [canonical pointer](assets/kata.md) before configuring it.
2. Run the [setup helper](scripts/setup_repository.py) against the target
   repository, using Python 3.11+ with PyYAML installed:

   ```bash
   python /installed/kata-setup/scripts/setup_repository.py /target/repository
   ```

   It appends a short pointer to existing root `AGENTS.md` and `CLAUDE.md`,
   preserving their bytes. If neither exists, it creates `AGENTS.md`.
   An existing reference to `docs/agents/kata.md` prevents duplication;
   inspect that reference for the intended reading order. The helper
   creates `docs/agents/kata.md`, configuring `docs/adr/`, `specifications/`,
   its registry, and domain conventions without creating those artifacts.
   It never changes ADRs, creates records or archives, invokes ADG, enables
   consumer CI, or commits.
3. Review the reported inventory for ownership and completeness. The helper
   finds Markdown in conventional ADR directories (`adr`, `adrs`,
   `architecture-decisions`, `architectural-decisions`, `decisions`) and
   ADG candidates with `index.yaml` containing a `decisions` mapping.
   README/index documents are omitted outside ADG models. It excludes
   dependency/client directories, symlinks, `adr-legacy`, and directories
   with `archive`, `archives`, or `archived` name components.

   For other project-owned ADR directories, repeat `--inventory-root`:

   ```bash
   python /installed/kata-setup/scripts/setup_repository.py /target/repository \
     --inventory-root notes/design
   ```

   Rerun with the same custom roots. Review unusually named archives or
   vendored directories manually; automatic discovery is not exhaustive.
   Additional kata-format roots appear in the pointer alongside the default
   root. Human editing of records remains supported.
4. Report the adoption branch independently of pointer configuration:
   - **No ADR material:** keep `docs/adr/` lazy until the first ADR.
   - **Kata-format material:** configure relevant existing roots; recognition
     checks metadata/heading shape, not integrity or human approval.
   - **Other Markdown or ADG material:** report conversion pending. Preserve
     sources and identify the next reviewed conversion task. Inventory
     authorizes neither replacement nor archival, withdrawal, or commits.
     New ADRs and direct implementation remain available while conversion
     is pending. Reserve existing IDs when later authoring new records.
5. Report structural and historical validation separately. This first
   release does not bundle the ADR integrity validator. If a trusted,
   repository-configured validator is available, follow its documented
   read-only invocation and report its actual result and scope. Historical
   checks additionally require an explicit Git baseline. Otherwise report
   each check as **unperformed**, stating missing tooling or baseline.
   Inventory and YAML parsing alone do not establish validation coverage.

## Conflicts and completion

The helper preflights destination types and refuses symlinked destinations.
It preserves a differing existing project pointer and stops before writes.
Review and merge the [canonical conventions](assets/kata.md) manually into
that pointer and agent instructions, preserving local content and paths;
do not replace project-owned instructions to make the helper pass.
Report manual configuration separately from a completed helper run.

Finish with pointer paths, reviewed inventory scope, conversion status,
structural coverage, historical coverage, and the next useful action.
Verify that durable records, the BRR registry, and domain folders were not
created by setup. For helper changes, run the
[temporary-repository fixtures](tests/test_setup.py).
