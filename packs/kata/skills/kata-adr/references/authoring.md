# ADR authoring and validation contract

## Canonical records

Use the configured ADR root, default `docs/adr/`. Each canonical record sits
directly in that directory, named `NNNN-lowercase-title.md`. Multiple existing
roots share one repository-wide sequence; supply all custom/unmoved roots
to allocation. Human editing follows the same contract. There is no ADR
registry. Archive copies and migration reports are evidence, outside the
canonical set; validation reads immediate `.md` children and excludes
`README.md`, `index.md`, and `adr-migration.md`. Files without frontmatter
are legacy sources, explicitly reported unverified with conversion pending.
Metadata-bearing files require all canonical fields by default, including
`id`. When known legacy originals with metadata share the canonical root,
select their exact paths using repeated `--legacy-source` arguments, based
on the source inventory/migration mapping. Those exclusions are reported
unverified; parser success never claims conversion. A direct single-file
target cannot be excluded as legacy. Source material remains untouched.

Leading YAML frontmatter requires:

| Field | Contract |
|---|---|
| `id` | Quoted numeric string, at least four digits, matching the filename. Numeric identity is unique even with different zero padding. Retain forever. |
| `status` | `proposed`, `rejected`, `accepted`, `deprecated`, or `superseded`. Only proposing/rejecting is delivered here. Recognizing a status does not validate its transition. |
| `date` | Quoted, valid `YYYY-MM-DD`, latest governed record update. It makes no claim about historical acceptance. |
| `decision-makers` | Optional list of nonempty descriptive strings; not approval evidence. |
| `supersedes`, `superseded_by`, `related_adrs` | Optional lists of actual numeric ADR ID strings; omitted means empty. Completed supersession only belongs in the first two lists. Intended/partial replacement stays in reasoning and `related_adrs`. |
| `related_business_rules` | Optional list of actual `BRR-<PREFIX>-<number>` strings. Omitted means empty. |

Duplicate YAML keys, unknown fields, unsafe object tags, malformed values,
duplicate list entries, and symlinked records fail. Required reasoning
headings are Context and Problem Statement, Decision Drivers, Considered
Options, Decision Outcome (including rationale), and Consequences. Use the
MADR heading levels in the bundled template. Headings in code fences do not
count; neither do headings after final Lifecycle notes. Proposed reasoning
may be incomplete: document the unknowns, keep
the headings, and label the record non-authoritative. Detailed option
analysis and Confirmation evidence are optional when useful. Structural
validation does not judge the quality/completeness of the reasoning.

## Read-only commands

Install `requirements.txt` in the Python 3.11+ interpreter used for the
commands. The established parser is [PyYAML](https://github.com/yaml/pyyaml);
the helper uses safe loading with duplicate-key rejection. A missing parser
reports checks unavailable. Run the helper from its installed skill path:

```bash
python /installed/kata-adr/scripts/validate_adr.py allocate /project
python /installed/kata-adr/scripts/validate_adr.py allocate /project \
  --adr-root architecture --source-root old-decisions \
  --brr-root business/rules --migration-map docs/agents/adr-migration.md
python /installed/kata-adr/scripts/validate_adr.py validate /project/docs/adr \
  --source-root /project/old-decisions --brr-root /project/docs/brrs
python /installed/kata-adr/scripts/validate_adr.py validate /drafts/0001-title.md
```

The helper writes nothing, executes no tooling from the target project,
and needs no companion skill, credentials, or network at runtime. Allocation
uses trusted installed Git if a `.git` directory/file exists. Validation
does not need Git. Dependencies must be installed before offline use.
Supply resolved paths when the operating system exposes aliases such as
`/tmp` or `/var`; symlinked ancestors are refused by validation.

Validation checks types, sections, unique numeric IDs, filenames, statuses,
and ADR relationship targets in the canonical root and explicitly supplied
existing canonical `--source-root` directories. IDs must be unique across
these roots. For a single-file check,
immediate sibling ADRs supply targets and are structurally checked too.
Missing ADR targets fail. When `--brr-root` supplies an available registry,
the helper checks each referenced registered file's existence and frontmatter
ID, refusing symlinks and escaping paths. Absent BRR registries are advisory:
every BRR link is reported unverified. This checks targets, not BRR validity,
approval, or activation. Use the BRR workflow separately for those checks.

Lifecycle transitions, rejected-record reopening, frozen bodies, append-only
notes, supersession reciprocity/status/graph consistency, historical deletion
and ID reuse are unperformed by this structural validator. They require the
following tickets and an explicit baseline. No success here proves human
authorization, implementation conformance, or Git commit durability. Consumer
CI enforcement is opt-in; maintainer CI runs the owning-skill fixtures.

## Allocation and conversion reservations

Inventory current canonical and legacy records before allocation. The helper
scans conventional ADR directories (`adr`, `adrs`, `architecture-decisions`,
`architectural-decisions`, `decisions`), explicitly supplied roots, and ADG
`index.yaml` models. It reserves numeric filename prefixes, numeric metadata
IDs, and numeric ADG decision keys. Client/dependency directories, archives,
`adr-legacy`, symlink directories, and the selected BRR root are excluded.
Ownership/custom conventions and excluded sources need human inventory;
the recommendation is not permission to convert or replace legacy sources.
Unrelated YAML indexes are tolerated. Malformed indexes outside ADR/model
scope are listed as unverified for ownership review; malformed candidate ADG
indexes block allocation rather than losing potentially reserved IDs.

Pending migration targets also reserve IDs. By default the helper reads
`docs/agents/adr-migration.md` if present. A Markdown mapping contains one
fenced `yaml` block with this `mappings` list; an explicitly supplied `.yaml`
file uses the same document without fences:

```yaml
mappings:
  - source: decisions/7-existing-choice.md
    target: docs/adr/0012-existing-choice.md
```

Additional entry metadata can preserve original dates/statuses/gaps. This
ticket defines the reservation interface only; conversion and mapping
creation remain later work. Target paths must be repository-relative canonical
filenames. Duplicate numeric targets and collisions with current records
other than that entry's source/target fail. A malformed/missing explicitly
selected map blocks allocation. Never treat a pending conversion as adoption.

The next recommendation is one above the highest reserved numeric ID, padded
to at least four digits. Existing, rejected, deleted, or reserved IDs remain
unavailable. The helper scans reachable Git history for numbered ADR paths
in the inventoried roots, so deleting a committed ADR does not release its
ID. This filename scan is allocation evidence, not historical record-integrity
validation. Missing Git, shallow history, nonstandard historical names,
unreachable commits, or external allocation evidence require human resolution
before recording; do not claim complete history coverage. Retain every
allocated proposal in Git. Recheck immediately before writing and use
exclusive creation to handle concurrent authors. A recommendation alone
does not durably reserve an ID, and there is no separate reservation registry.

## Rejection and audit

Writing a proposal is authorized by an authoring request; it requires no
acceptance. An explicit human rejection of that particular proposal changes
only its status/date and appends a dated reason in final Lifecycle notes.
Interview completion, a recommendation, or a review is not rejection or
acceptance. Rejected proposals remain non-authoritative and are not reopened.
Preserve their IDs and reasoning; a renewed decision gets a new proposal.

Prepare an audit commit message using actual authorization, for example:

```text
Reject ADR 0001: hosted decision service

Authorization: human explicitly rejected the reviewed proposal.
Rationale: offline access is a required decision driver.
The record remains non-authoritative; no business rule was changed.
```

Leave committing to the repository's normal workflow. Report missing durable
audit evidence until that commit exists. Acceptance and withdrawal workflows
remain deferred, with no inferred legacy-authority decision.
