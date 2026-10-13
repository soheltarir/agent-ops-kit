# Design: `kata`

**Status:** Draft  
**Decision:** Build a self-contained workflow pack of Agent Skills that guides
product engineering from requirement discovery through delivery while
preserving durable, architecture-independent Business Rule Records (BRRs)
and Markdown Architecture Decision Records (ADRs), authored through skills
using a kata-owned MADR template.

## Purpose

`kata` provides a disciplined, optional workflow for AI-assisted software delivery that retains the useful practices of pre-AI development: clarify intent, capture enduring product behavior, record significant technical trade-offs, plan work, implement, and verify outcomes.

The bundle has two durable systems of record:

\[
\text{BRR} \rightarrow \text{Architecture Decision Record} \rightarrow \text{Delivery Plan} \rightarrow \text{Implementation} \rightarrow \text{Conformance Evidence}
\]

- **BRRs** define technology-independent product behavior, policies, invariants, state transitions, and observable scenarios.
- **ADRs in Git** preserve architecture context, options, decision drivers,
  selected outcomes, rationale, consequences, and relationships. The files
  are authoritative; skills guide authoring and governed lifecycle changes.
  Kata maintains one adaptation of the [MADR 4.0.0 template](https://github.com/adr/madr/blob/4.0.0/template/adr-template.md).
- **Plans/tickets/specs** are delivery artifacts. They may be discarded after delivery and must not replace BRRs or ADRs as long-lived knowledge.

The workflow is advisory by default. A developer may start implementation directly at any time. The skills identify missing context and recommend the appropriate workflow, but do not prevent implementation because BRRs or ADRs are absent.

## Goals and non-goals

### Goals

- Support creation and iteration of applications with explicit product and architecture reasoning.
- Preserve business behavior across stack, service-boundary, data-store, protocol, and framework rewrites.
- Use Gherkin BRRs as readable, testable behavioral specifications.
- Treat BRR changes as governed, versioned decisions with explicit lifecycle and supersession.
- Make Markdown ADRs in Git the system of record for architecture decisions,
  with a kata-owned MADR template and deterministic integrity validation.
- Support full and selective skill installation.
- Follow the Agent Skills specification and progressive-disclosure model strictly. Each skill has a required `SKILL.md` with YAML frontmatter; detailed material is loaded only on demand. [learn.microsoft](https://learn.microsoft.com/en-us/agent-framework/agents/skills)

### Non-goals

- Build a BRR CLI or MCP server in the initial release.
- Build an ADR CLI or MCP server, or require ADG for ADR authoring.
- Require teams to use BDD test runners, Cucumber, or a specific programming language.
- Automatically approve BRRs, architecture decisions, or policy changes.
- Replace a team’s issue tracker, project-management tooling, or test framework.
- Force every code change through requirements or architecture interviews.

## Core concepts

| Artifact | Question answered | Authority | Lifetime |
|---|---|---|---|
| Business Rule Record | What externally observable behavior must hold? | BRR registry in Git | Durable |
| Domain glossary | What do domain terms mean? | Domain documentation in Git | Durable |
| Architecture Decision Record | Why was a significant technical option selected? | Markdown ADR files in Git | Durable |
| Delivery specification | What must this delivery accomplish across sessions? | Issue tracker or local delivery artifact | Temporary |
| Implementation plan | How will this repository implement the change now? | Working artifact | Temporary |
| Test / evidence | Does an implementation conform to BRRs? | Test suite / CI evidence | Renewable |

A Gherkin `Rule` is intended to represent a business rule, while scenarios group concrete examples that illustrate it.  BRRs therefore use Gherkin for behavioral meaning and metadata for lifecycle/governance. [cucumber](https://cucumber.io/docs/gherkin/reference/)

## Repository structure

The skill bundle lives in this repository at `packs/kata/`, authored from
`templates/pack/`. Client-specific installation mappings belong in its
README. Tests and fixtures for bundled scripts live with their owning
skill; pack validation CI lives in the repository workflow configuration:

```text
packs/kata/
├── README.md
└── skills/
    ├── kata-setup/
    ├── kata/
    ├── kata-brr/
    ├── kata-adr/
    ├── kata-impact/
    ├── kata-plan/
    └── kata-verify/
```

Each skill directory is independently installable and self-contained:

```text
skills/kata-brr/
├── SKILL.md
├── references/
│   ├── brr-lifecycle.md
│   ├── brr-metadata-schema.md
│   └── gherkin-authoring.md
├── assets/
│   └── brr.feature.template
└── scripts/
    └── validate_brr_registry.py
```

The architecture skill owns its template, lifecycle contract, provenance,
validator, and the validator's tests and fixtures:

```text
skills/kata-adr/
├── SKILL.md
├── references/
│   ├── adr-lifecycle.md
│   ├── adr-metadata-schema.md
│   └── madr-provenance.md
├── assets/
│   └── adr.md.template
└── scripts/
    └── validate_adr_records.py
```

Every `SKILL.md` contains valid YAML frontmatter. Its `name` matches the directory name and uses lowercase hyphenated naming; its description states both capability and activation conditions. The project validates each skill with `skills-ref validate`. [agentskills](https://agentskills.io/specification)

## Progressive disclosure

The skills use three layers:

1. **Metadata:** `name` and `description`; loaded at startup.
2. **Core instructions:** concise `SKILL.md`; loaded only when activated.
3. **Resources:** templates, schemas, examples, and scripts; loaded or run only when the active task needs them.

`SKILL.md` files should target 100–200 lines and remain below 500 lines. They must link directly to required local resources; a resource should not require the agent to follow another resource link to understand its task. This keeps the skill suite usable without loading BRR or ADR lifecycle rules, metadata schemas, or Gherkin examples unless they are relevant. [learn.microsoft](https://learn.microsoft.com/en-us/agent-framework/agents/skills)

## Project setup convention

The design adopts a setup-time configuration and lazy-artifact strategy.

`kata-setup` runs once per target repository and is safe to rerun. It
establishes a short project-local pointer and inventories existing ADR
material read-only. The agent asks where ADRs and BRRs should be stored,
suggesting `docs/adr/` and `docs/brrs/` for new repositories and allowing
custom repository-relative locations. On reruns, present the configured
locations and recommend keeping them; reuse choices already supplied by the
user and ask only for missing choices. Wait for the answers before writing.
Save the selected locations in the project pointer and derive the BRR
registry and domain paths from its root. Changing configuration does not
move existing records. Retain known unmoved locations in the pointer while
their directories exist; inventory old ADR sources and exclude old BRR
sources from ADR inventory on later reruns. Configure locations without eagerly creating ADR
files, BRR files, a registry, or domain folders. Preserve existing
agent instructions and merge a short pointer rather than overwriting them.

Markdown ADR authoring requires no ADG installation or Go toolchain. The
bundled ADR validator uses Python and an established YAML parser. Document
its runtime requirements and report unavailable validation tooling as an
unperformed check; do not claim that records were validated.

Existing ADR material requires the reviewed conversion described below.
Report pending conversion separately from pointer configuration and
validation coverage. New MADR records may be created before conversion
finishes, and direct implementation remains available.

```text
target-repository/
├── AGENTS.md                         # or CLAUDE.md
├── docs/
│   ├── agents/
│   │   └── kata.md                    # Canonical project pointer
│   └── adr/                          # Created with the first ADR
│       └── 0001-decision-title.md
```

### `kata.md`

The pointer is intentionally brief. This example uses the suggested defaults;
substitute the locations selected during setup:

```markdown
# Product Engineering

## Architecture decisions
System of record: Markdown ADR files in Git
Root: docs/adr/
Format: kata-owned MADR template with YAML frontmatter
Management skill: kata-adr

Read relevant decisions before proposing architecture changes.
Acceptance establishes architecture direction for new work.
Use a successor ADR to change an accepted decision.
Validate records after modifications; report historical checks separately.

## Business Rule Records
Status: configured; initialize lazily
Root: docs/brrs/
Registry: docs/brrs/registry.yaml
Domain root: docs/brrs/domains/<domain>/
Rule format: Gherkin `.feature` with embedded YAML frontmatter
Parser input: remove the leading YAML frontmatter before parsing Gherkin

## Consumer rule
When applicable, read this file and relevant domain records before proposing changes.
If records are absent, proceed and report an advisory. Do not block implementation.
```

Skills first read `AGENTS.md` or `CLAUDE.md`, then this pointer, then only the relevant domain glossary, BRRs, or ADRs.

## Business Rule Registry

The BRR registry is a Git-managed product-behavior system of record. It is created lazily when the first BRR is approved for recording.

```text
docs/brrs/                            # Default root; configurable during setup
├── registry.yaml
├── domains/
│   └── ordering/
│       ├── glossary.md
│       └── rules/
│           ├── BRR-ORD-001-order-submission.feature
│           └── BRR-ORD-014-cancellation.feature
└── traceability.yaml                  # only when required
```

### BRR content rules

A BRR may name domain concepts, actors, triggers, events, observable outcomes, policies, time, and invariants. It must not prescribe a framework, service topology, database, class, API protocol, queue, vendor, or deployment platform.

Each BRR contains exactly one Gherkin `Rule` and one or more scenarios.
Related rules have separate BRRs so they can be governed independently.

Each BRR is a single `.feature` file beginning with YAML frontmatter enclosed
by `---` delimiters. Tooling must extract and validate that metadata and pass
only the remaining body to standard Gherkin parsers. The stored file is not
direct input to a standard Gherkin parser.

Example:

```gherkin
---
id: BRR-ORD-014
domain: ordering
status: proposed
owners:
  - Product
  - Engineering
---
@brr:BRR-ORD-014
@domain:ordering
Feature: Order cancellation

  Rule: A customer may cancel an order only before fulfilment begins

    Scenario: Cancel before fulfilment
      Given a confirmed order has not entered fulfilment
      When its authorised customer requests cancellation
      Then the order becomes cancelled
      And reserved inventory is released

    Scenario: Reject cancellation after fulfilment
      Given an order has entered fulfilment
      When its authorised customer requests cancellation
      Then cancellation is rejected
      And the order state remains unchanged
```

### BRR lifecycle

```text
draft → proposed → approved → effective
                              ├─ deprecated
                              ├─ superseded
                              └─ retired
```

BRRs are approved only after the complete requirements interview finishes
and the human explicitly confirms shared understanding of the proposed
behavior, scenarios, invariants, and exceptions. Interview completion alone
does not authorize approval.

Approval freezes the behavioral body of the BRR. Explicitly authorized,
recorded changes to lifecycle and relationship metadata remain possible.
Owners are descriptive metadata; approval, activation, deprecation,
supersession, and retirement require an explicit human choice. Metadata
changes must preserve the meaning of the approved behavior.

Approval and activation are separate human decisions. An approved BRR is
not effective until the human explicitly authorizes activation. Activation
takes effect immediately and records the actual activation time in
`effective_from`; future scheduling is outside the initial release.

Deprecation immediately ends applicability. Deprecated BRRs are excluded
from current conformance checks even when no successor has been activated.
Supersession and retirement also end current applicability; the human must
resolve any resulting policy gap explicitly.

Git history is the audit trail. Commit messages record the transition,
human authorization, and rationale; frontmatter stores the current state,
without an embedded transition history. Uncommitted metadata changes have
not yet acquired durable audit evidence and must be reported as such.
Prepare an audit commit message and leave committing to the repository's
normal commit workflow; a lifecycle transition does not itself authorize
an automatic commit.

A product-policy change creates a successor record with explicit metadata
in its frontmatter:

```yaml
id: BRR-ORD-021
status: effective
effective_from: "2026-10-12T10:00:00Z"
supersedes:
  - BRR-ORD-014
related_architecture_decisions:
  - "0012"
owners:
  - Product
  - Engineering
```

The successor must state compatibility treatment for existing records and in-flight behavior: grandfather, migrate, re-evaluate, or reject. This preserves historical policy meaning even when product rules evolve.

Compatibility treatment and its observable scenarios must be resolved
before approval. Unresolved treatment keeps a successor proposed.

## Architecture decisions

Markdown ADR files in Git are the architecture-decision system of record.
`kata-adr` creates and maintains them using one bundled, kata-owned MADR
adaptation. Human editing remains supported when it follows the same format
and governance contract.

```text
BRR-ORD-021
  └── constrains → ADR 0012

ADR 0012
  └── governs → implementation plan and code
```

### Template ownership and record format

Start from the annotated full [MADR 4.0.0 template](https://github.com/adr/madr/blob/4.0.0/template/adr-template.md).
Retain context and problem statement, decision drivers, considered options,
decision outcome with rationale, and consequences. Detailed option analysis
and confirmation evidence are included when useful. These kata requirements
and the structured lifecycle schema extend upstream MADR's optional metadata;
MADR alone does not enforce them.

Bundle the template locally with its source repository, tag, source filename,
and a description of kata's changes. Use the upstream CC0-1.0 license option
and retain the license declaration and provenance. Upstream offers
[MIT OR CC0-1.0](https://github.com/adr/madr/blob/4.0.0/LICENSE).
Template updates are reviewed pack changes, not automatic upstream syncing.

New records use the configured ADR root (default `docs/adr/NNNN-title.md`),
with one repository-wide sequence.
IDs are quoted numeric strings, padded to at least four digits, matching
the filename prefix. IDs are stable and never reused. Inventory current
records and reserve planned migration IDs before allocating a new one.
There is no separately maintained ADR registry or index.

Each file starts with YAML frontmatter. Required fields are `id`, `status`,
and `date`; `date` is a quoted `YYYY-MM-DD` string for the latest governed
record update, not a claim about historical acceptance. `decision-makers` is optional descriptive
metadata. Relationship fields are optional lists, defaulting to empty:
`supersedes`, `superseded_by`, `related_adrs`, and `related_business_rules`.
ADR references use actual record IDs; BRR references use actual BRR IDs.

```yaml
---
id: "0012"
status: proposed
date: "2026-10-13"
decision-makers:
  - Engineering
related_adrs:
  - "0004"
related_business_rules:
  - BRR-ORD-021
---
```

The **decision body** is the Markdown content after frontmatter, excluding
an optional final `## Lifecycle notes` section. It contains the reasoning
and any preserved historical material. Proposed bodies may be incomplete;
acceptance requires the human to resolve the decision, rationale,
consequences, and any relevant migration gaps.

### ADR lifecycle and authorization

```text
proposed → accepted
    └────→ rejected

accepted → deprecated → superseded
    └─────────────────→ superseded
```

There is no separate draft or activation state. An explicit human choice
is required for acceptance, rejection, deprecation, and supersession.
The agent presents the context, options, drivers, outcome, rationale, and
consequences for that choice; descriptive metadata does not prove approval.

Acceptance immediately establishes architecture direction for new work.
It does not claim that existing code conforms; implementation progress and
conformance evidence belong in delivery artifacts. Proposed and rejected
records are non-authoritative.

Acceptance freezes the decision body, including after later deprecation or
supersession. Authorized metadata updates and append-only, dated lifecycle
notes remain possible. A changed decision gets a new proposal and ID.
Rejected, deprecated, and superseded records are not reopened; a deprecated
record may subsequently be superseded by an accepted successor.

Deprecation immediately withdraws authority for new work, even without a
replacement. Record the reason, any resulting decision gap, and treatment
of existing code in lifecycle notes. Deprecation alone does not migrate or
remove implementation.

### Supersession and traceability

Supersession supports one successor replacing several predecessors and
several successors jointly replacing one predecessor. It requires complete
replacement of the predecessor's decision by accepted successors. Partial
or intended replacement stays in decision text and `related_adrs`; it does
not withdraw the predecessor's remaining authority.

`supersedes` and `superseded_by` describe completed, human-authorized
supersession only. A superseded predecessor has at least one successor;
links are reciprocal and the replacement graph is acyclic. Successors must
be accepted when the replacement is authorized. Later deprecation or
supersession of a successor preserves the historical links and does not
revive the predecessor.

When the human explicitly confirms acceptance and the full replacement set
together, update successor acceptance, predecessor statuses, reciprocal
links, dates, and lifecycle notes as one reviewed change. For a split,
all participating successors must be accepted before the predecessor is
superseded. Acceptance alone never infers a replacement set.

BRR linkage is advisory when supporting records are absent. An architecture
decision neither changes business behavior nor activates a BRR. Impact
analysis reads relevant BRRs and ADRs before planning implementation.

Git is the audit trail for authorization and rationale. Prepare an audit
commit message and leave committing to the normal repository workflow.
Uncommitted lifecycle changes lack durable audit evidence and are reported
as such; lifecycle authorization does not authorize an automatic commit.

### ADR validation

The skill runs its bundled Python validator after ADR modifications.
Structural validation checks YAML metadata and types, required template
sections, unique IDs and filename agreement, statuses, relationship targets,
reciprocal supersession, status/link consistency, and graph cycles.
BRR targets are checked when their configured registry is available;
unavailable supporting records are reported as unverified, not silently
treated as valid. The validator operates on canonical ADRs, excluding
archival copies and migration reports.

With an explicit Git baseline, historical validation also checks lifecycle
transitions, preservation of previously accepted bodies, append-only
lifecycle notes, and deletion or reuse of IDs. It checks acceptance of
proposed successors and supersession of accepted or deprecated predecessors
together when they share one authorized replacement change. Without a
baseline, structural checks still run and historical validation is reported
as incomplete.

Conversion establishes a reviewed initial canonical representation; compare
later edits against that representation rather than treating a legacy
format change as an ordinary accepted-body edit. Preserve the originals
and mapping as conversion evidence, and report historical coverage honestly
until a suitable canonical Git baseline exists.

Validation cannot prove human approval, adequate reasoning, or complete
semantic replacement. Those remain review responsibilities. Consumer CI
enforcement is opt-in; pack CI tests the bundled tooling regardless.

## Skill catalog

| Skill | Primary responsibility | Behavior if supporting records are missing |
|---|---|---|
| `kata-setup` | Ask for ADR and BRR locations, configure repository pointer, inventory existing records, prepare required conversion | Report pending conversion and validation coverage |
| `kata` | Classify request and recommend the smallest useful workflow | Advisory only; direct implementation remains allowed |
| `kata-brr` | Interview about the requested behavior; create, approve, activate, deprecate, supersede, and retire BRRs | Conducts discovery independently; may initialize BRR registry lazily |
| `kata-adr` | Interview about the requested architecture decision; author MADR records; accept, reject, deprecate, supersede, link, and validate ADRs | Conducts discovery independently; may create ADR directory lazily; absent BRR linkage is advisory |
| `kata-impact` | Find BRR, ADR, glossary, test, migration, and compatibility impacts | Reports scope; does not implement |
| `kata-plan` | Produce repository-specific implementation plan; recommend `/to-spec` for multi-session delivery | Flags missing context; does not block |
| `kata-verify` | Map implementation and evidence to BRRs; report coverage and gaps | Reports “no evidence” when records are absent |

Conformance checks evaluate currently applicable effective BRRs by
default. Proposed or approved successors are assessed only in an
explicitly requested, separately labeled preview. Approval alone does not
make a rule part of the conformance baseline.

## Orchestration

`kata` is the normal entry point but is never mandatory.

```text
Request
  │
  ├─ Direct implementation
  │   └─ kata-plan
  │       └─ advisory on missing BRRs / ADRs
  │
  ├─ New or changed product behavior
  │   └─ kata-brr
  │
  ├─ Architecture or low-level design
  │   └─ kata-adr
  │
  ├─ Migration or broad change
  │   └─ kata-impact
  │       └─ kata-plan
  │
  └─ Verification / regression confidence
      └─ kata-verify
```

The guide asks only enough questions to route the request. It presents the recommended route and an explicit alternative: proceed directly.

`kata-brr` and `kata-adr` each conduct their own requirements interview from
the user's request through record creation. Neither requires a separate
discovery skill. The BRR interview resolves behavior, terms, scenarios,
invariants, and exceptions; the ADR interview resolves context, options,
decision drivers, outcome, rationale, and consequences. Each skill asks
together the questions whose prerequisites are already settled, with
recommendations and interactive controls when supported. Questions
depending on unresolved answers wait for a later round. Interview
completion does not itself authorize a governed lifecycle transition.

For consequential BRRs or architecture decisions, offer one optional,
focused challenge pass. Use an independent reviewer when delegation is
available and authorized; otherwise perform a single-agent challenge.
Unresolved product choices return to the human. Review findings never
constitute approval or activation.

Severity vocabulary:

```text
INFO      Existing BRR or ADR should be read.
ADVISORY  No relevant durable record was found; consider creating one.
BLOCKER   Configured integrity validation failed.
```

A missing BRR or ADR is never a blocker. Invalid ADR records or malformed
BRR metadata become blockers only if repository CI explicitly enables
their integrity validation.

## Existing ADR migration

During setup, inventory existing project-owned ADR directories and ADG
models read-only. Complete adoption requires conversion of all identified
ADR material into the kata format; a permanent legacy backend or future-only
cutover is not an alternative to conversion. Archived sources are excluded
from later migration inventories.

| Detected state | Setup behavior |
|---|---|
| Kata-format Markdown ADRs | Validate and configure the existing records |
| Other Markdown ADRs or ADG models | Preserve sources; prepare required reviewed conversion |
| No ADR material | Configure the selected ADR root (default `docs/adr/`); create it with the first recorded ADR |

Preserve exact archival copies before replacing active files. Stage converted
records and a source-to-target mapping for explicit human review. Preserve
known IDs where possible, original dates and statuses in the mapping,
decision reasoning, options, outcomes, relationships, and additional
historical material. Resolve ID collisions through the reviewed mapping
and update affected repository references. Report references beyond the
repository that cannot be updated.

Unclear statuses, incomplete reasoning, or relationships that cannot be
mapped safely produce proposed records automatically. Preserve uncertainties
and source material in the converted record, archive, and mapping report;
invented approval, historical dates, or rationale are prohibited. Unresolved
historical references are documented as gaps rather than fabricated valid
relationship metadata.

Adoption may complete after every identified record is converted, structural
validation passes, and the human reviews the conversion and its gaps.
Reviewed proposals with documented uncertainty are allowed to remain;
acceptance requires resolving their relevant gaps. New MADR records may be
created before conversion completes. Reserve IDs across current records
and the migration mapping, and report conversion as pending until complete.

Legacy withdrawal and interim legacy authority policy are deferred from
this draft at the user's request. Setup and conversion must not infer bulk
deprecation or automatic withdrawal from a change of format; present any
necessary authority decision explicitly during adoption. No migration,
source replacement, or commit is authorized merely by inspecting records.

```text
docs/adr/                         # Kata-format records
docs/adr-legacy/                  # Exact archival copies; created on conversion
docs/agents/adr-migration.md      # Mapping, original metadata, and conversion gaps
```

## Installation

Support both full and selective installation:

```bash
# Interactive selection or all skills
npx skills add soheltarir/agent-ops-kit

# Entry point plus setup
npx skills add soheltarir/agent-ops-kit \
  --skill kata-setup \
  --skill kata

# BRR-focused installation
npx skills add soheltarir/agent-ops-kit \
  --skill kata-brr

# Architecture-focused installation
npx skills add soheltarir/agent-ops-kit \
  --skill kata-adr \
  --skill kata-impact
```

Every skill must work when installed alone. It may recommend a missing companion skill but cannot assume the companion exists.

Standalone skills include their own required resources and a useful
fallback for absent companions. `/to-spec` is an optional recommendation;
without it, planning can produce a local delivery artifact. Update
`packs/README.md` and the repository installation wording to explicitly
allow selective installation for kata while preserving other packs'
installation requirements. Resolve exact installer commands during
implementation verification; copying skill directories from a pinned
checkout remains the portable baseline.

## Validation and quality

The repository validates:

```text
For every skill:
  ├─ skills-ref validate skills/<skill>
  ├─ Validate YAML frontmatter and directory/name match
  ├─ Check SKILL.md length and local resource references
  └─ Test bundled scripts using fixtures

For BRR tooling:
  ├─ Extract and validate YAML frontmatter before Gherkin parsing
  ├─ Validate registry and metadata schema
  ├─ Validate links, IDs, lifecycle transitions, and supersession graph
  └─ Parse Gherkin files

For ADR tooling:
  ├─ Validate YAML metadata, template sections, IDs, and statuses
  ├─ Validate references, reciprocal supersession, and graph consistency
  ├─ With an explicit Git baseline, validate transitions and frozen bodies
  └─ Report structural and historical coverage separately
```

The BRR validator initially runs on demand and in consumer CI only when
enabled. The ADR skill runs its validator after ADR modifications, with
consumer CI enforcement also opt-in. Unavailable tooling or baselines are
reported as incomplete checks.

Initial validation includes meaningful fixture checks for frontmatter
extraction, one-rule cardinality, approval/body immutability, lifecycle
transitions, immediate applicability, links, and supersession. Pack CI
validates skill format and bundled tooling; it does not enable enforcement
in consuming repositories. Use established YAML and Gherkin parsers rather
than claim full syntax support from a handwritten subset parser; document
their installation requirements.

ADR fixtures cover valid records, malformed metadata, duplicate IDs, illegal
transitions, accepted-body edits and deletion, lifecycle-note rewriting,
dangling links, cycles, consolidation, splitting, incomplete replacements,
and preservation of historical links after successor withdrawal. Include
conversion fixtures for exact archives, ID mappings, uncertainty becoming
proposals, and new ADR allocation during pending conversion. These checks
validate the documented contract, not proof of human authorization.

## Delivery sequence

1. Create `packs/kata/` from the pack template and baseline skill-validation CI.
2. Implement `kata-setup` and `kata`.
3. Implement self-contained BRR interviewing and authoring, file format, and lifecycle validation in `kata-brr`.
4. Implement self-contained architecture interviewing and authoring, and bundle the kata-owned MADR template, lifecycle/schema references, provenance, ADR validator and conversion workflow in `kata-adr`.
5. Add impact analysis, planning, and conformance skills.
6. Test in a real repository with direct implementation, feature discovery, policy change, and architecture migration cases.
7. Add the BRR CLI/MCP server only after registry patterns, lifecycle semantics, and query requirements stabilize.

## Requirements interview decisions

- Architecture authority is Markdown ADR files in Git, managed through
  skills using one kata-owned adaptation of the pinned MADR 4.0.0 template.
- Setup asks for ADR and BRR roots, suggesting `docs/adr/` and `docs/brrs/`,
  then saves the chosen locations in the project pointer without moving records.
- New ADRs use the lazily created configured root and a repository-wide ID sequence;
  each file holds its metadata, without a separate registry.
- ADR states are proposed, accepted, rejected, deprecated, and superseded;
  acceptance immediately establishes direction for new work.
- Accepted ADR bodies are frozen. Authorized metadata updates and dated,
  append-only lifecycle notes remain possible; changed decisions get new IDs.
- Rejected and withdrawn ADRs are not reopened. Deprecated ADRs may later
  be superseded; there is no separate ADR activation state.
- Supersession requires complete replacement by accepted successors and
  supports both consolidation and splitting. Intended replacements remain
  in text and related links; supersession metadata records completed changes.
- Explicit acceptance and replacement authorization may be one human
  decision covering statuses, reciprocal links, and lifecycle notes together.
- ADR deprecation immediately ends authority for new work and records
  decision gaps and existing-code treatment without migrating code itself.
- The Python ADR validator uses an established YAML parser. Structural
  checks always run; historical checks use an explicit Git baseline and
  report incomplete coverage when it is absent. Consumer CI is opt-in.
- Existing ADR material requires reviewed conversion with exact archival
  copies and a mapping. Unclear records become proposals without invented
  history; adoption may complete with reviewed, documented gaps.
- New MADR records may be created while conversion is pending. Legacy
  withdrawal policy is deferred from this draft.
- BRRs use embedded YAML frontmatter in a single `.feature` file.
- BRR behavioral content becomes immutable on approval; explicit, recorded
  lifecycle and relationship metadata updates remain allowed.
- Approval follows the completed interview and explicit human confirmation
  of shared understanding. Governed lifecycle transitions require an
  explicit human choice.
- Activation requires a separate explicit human decision after approval.
- Activation takes effect immediately; future scheduling is excluded.
- Successor compatibility treatment and scenarios are resolved before
  approval.
- Conformance defaults to effective rules; pending rules require an
  explicitly requested preview.
- Each BRR contains exactly one Gherkin `Rule` with one or more scenarios.
- BRR deprecation ends applicability immediately.
- Git history records lifecycle authorization and rationale; BRR metadata
  has no embedded transition history.
- Lifecycle changes prepare audit commit messages and remain pending until
  the normal commit workflow records them; no automatic commits.
- Setup configures the project pointer and lazy ADR location without ADG
  installation, and reports pending conversion and incomplete validation.
- The full seven-skill catalog is packaged under `packs/kata/`; the guide
  is `kata`, with `kata-*` names for the other independently installable
  skills.
- `kata-brr` and `kata-adr` independently interview the user and create
  their respective records; no separate discovery skill is required.
  Interviews use rounds of independent questions with recommendations and
  interactive controls when supported.
- Consequential BRRs and architecture decisions may receive an optional
  focused challenge pass, with a single-agent fallback.

This revision was drafted at the user's request after the requirements
interview. It remains Draft; drafting does not constitute approval to
implement the pack. Legacy withdrawal was explicitly excluded from this
revision. Template, parser, validator, and migration runtime checks remain
part of implementation validation.
