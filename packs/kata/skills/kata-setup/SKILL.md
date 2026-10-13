---
name: kata-setup
description: Guide kata setup with questions about ADR and BRR storage locations, then preserve agent instructions and inventory existing ADRs read-only. Use when adopting kata or rerunning setup; report conversion and validation coverage separately.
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
2. Ask the user where ADRs and BRRs should live before writing configuration.
   Ask both independent questions together, using interactive controls when
   available and concise questions otherwise. Offer these repository-relative
   defaults and allow custom paths:

   | Question | Default | What lives there |
   |---|---|---|
   | Where should architecture decisions be stored? | `docs/adr/` | Markdown ADRs |
   | Where should business rule records be stored? | `docs/brrs/` | Registry, domain glossaries, and rule files |

   On reruns, show the configured locations and recommend keeping them.
   If existing records use other locations, suggest retaining them and make
   any proposed change explicit. Reuse locations already supplied in the
   user's request; ask only for missing choices. Wait for the answers before
   running setup. Silence does not select a default. Explain that selecting
   paths configures storage; it neither creates records nor moves existing
   material. Choose separate directories inside the repository.
3. Run the [setup helper](scripts/setup_repository.py) using Python 3.11+
   with PyYAML installed. Pass the user's selected paths explicitly:

   ```bash
   python /installed/kata-setup/scripts/setup_repository.py /target/repository \
     --adr-root docs/adr --brr-root docs/brrs
   ```

   It appends a short pointer to existing root `AGENTS.md` and `CLAUDE.md`,
   preserving their bytes. If neither exists, it creates `AGENTS.md`.
   An existing reference to `docs/agents/kata.md` prevents duplication;
   inspect that reference for the intended reading order. The helper
   creates `docs/agents/kata.md`, saving the selected ADR and BRR locations,
   BRR registry, and domain conventions without creating those artifacts.
   The pointer is the location configuration; no second config file is used.
   The helper reuses saved locations when root flags are omitted. Existing
   `specifications/` configurations remain until the user chooses a change.
   When locations change, the pointer retains unmoved roots while their
   directories exist. Inventory includes old ADR sources and excludes old
   BRR sources; record relocation remains a separate reviewed task.
   New ADR and BRR locations must also remain separate from unmoved sources
   of the other kind; resolve relocation before reusing those directories.
   It never changes ADRs, creates records or archives, invokes ADG, enables
   consumer CI, or commits.
4. Review the reported inventory for ownership and completeness. The helper
   finds Markdown in selected/unmoved ADR roots and conventional directories
   (`adr`, `adrs`,
   `architecture-decisions`, `architectural-decisions`, `decisions`) and
   ADG candidates with `index.yaml` containing a `decisions` mapping.
   README/index documents are omitted outside ADG models. It excludes
   selected/unmoved BRR roots, dependency/client directories, symlinks,
   `adr-legacy`, and directories
   with `archive`, `archives`, or `archived` name components.

   For other project-owned ADR directories, repeat `--inventory-root`:

   ```bash
   python /installed/kata-setup/scripts/setup_repository.py /target/repository \
     --adr-root docs/adr --brr-root docs/brrs --inventory-root notes/design
   ```

   Rerun with the same custom roots. Review unusually named archives or
   vendored directories manually; automatic discovery is not exhaustive.
   Additional kata-format roots appear in the pointer alongside the selected
   root. Human editing of records remains supported.
5. Report the adoption branch independently of pointer configuration:
   - **No ADR material:** keep the selected ADR root lazy until the first ADR.
   - **Kata-format material:** configure relevant existing roots; recognition
     checks metadata/heading shape, not integrity or human approval.
   - **Other Markdown or ADG material:** report conversion pending. Preserve
     sources and identify the next reviewed conversion task. Inventory
     authorizes neither replacement nor archival, withdrawal, or commits.
     New ADRs and direct implementation remain available while conversion
     is pending. Reserve existing IDs when later authoring new records.
6. Report structural and historical validation separately. This first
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

Finish with selected record locations, pointer paths, reviewed inventory
scope, conversion status, structural coverage, historical coverage, and the
next useful action.
Verify that durable records, the BRR registry, and domain folders were not
created by setup. For helper changes, run the
[temporary-repository fixtures](tests/test_setup.py).
