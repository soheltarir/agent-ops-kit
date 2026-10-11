# Design: `kata`

**Status:** Draft  
**Decision:** Build a self-contained workflow pack of Agent Skills that guides product engineering from requirement discovery through delivery while preserving durable, architecture-independent Business Rule Records (BRRs) and architecture decisions managed by ADG.

## Purpose

`kata` provides a disciplined, optional workflow for AI-assisted software delivery that retains the useful practices of pre-AI development: clarify intent, capture enduring product behavior, record significant technical trade-offs, plan work, implement, and verify outcomes.

The bundle has two durable systems of record:

\[
\text{BRR} \rightarrow \text{ADG Architecture Decision} \rightarrow \text{Delivery Plan} \rightarrow \text{Implementation} \rightarrow \text{Conformance Evidence}
\]

- **BRRs** define technology-independent product behavior, policies, invariants, state transitions, and observable scenarios.
- **ADG** is the authoritative store for architecture decisions: question, options, criteria, selected outcome, rationale, and linked decisions. ADG supports model initialization, decision creation, revision, linking, deciding, and validation. [github](https://github.com/adr/ad-guidance-tool)
- **Plans/tickets/specs** are delivery artifacts. They may be discarded after delivery and must not replace BRRs or ADRs as long-lived knowledge.

The workflow is advisory by default. A developer may start implementation directly at any time. The skills identify missing context and recommend the appropriate workflow, but do not prevent implementation because BRRs or ADRs are absent.

## Goals and non-goals

### Goals

- Support creation and iteration of applications with explicit product and architecture reasoning.
- Preserve business behavior across stack, service-boundary, data-store, protocol, and framework rewrites.
- Use Gherkin BRRs as readable, testable behavioral specifications.
- Treat BRR changes as governed, versioned decisions with explicit lifecycle and supersession.
- Make ADG the system of record for architecture decisions.
- Support full and selective skill installation.
- Follow the Agent Skills specification and progressive-disclosure model strictly. Each skill has a required `SKILL.md` with YAML frontmatter; detailed material is loaded only on demand. [learn.microsoft](https://learn.microsoft.com/en-us/agent-framework/agents/skills)

### Non-goals

- Build a BRR CLI or MCP server in the initial release.
- Require teams to use BDD test runners, Cucumber, or a specific programming language.
- Automatically approve BRRs, architecture decisions, or policy changes.
- Replace a team’s issue tracker, project-management tooling, or test framework.
- Force every code change through requirements or architecture interviews.

## Core concepts

| Artifact | Question answered | Authority | Lifetime |
|---|---|---|---|
| Business Rule Record | What externally observable behavior must hold? | BRR registry in Git | Durable |
| Domain glossary | What do domain terms mean? | Domain documentation in Git | Durable |
| Architecture Decision Record | Why was a significant technical option selected? | ADG model in Git | Durable |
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
    ├── kata-discover-business-rules/
    ├── kata-manage-business-rules/
    ├── kata-manage-architecture-decisions/
    ├── kata-assess-change-impact/
    ├── kata-prepare-implementation/
    └── kata-verify-conformance/
```

Each skill directory is independently installable and self-contained:

```text
skills/kata-manage-business-rules/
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

Every `SKILL.md` contains valid YAML frontmatter. Its `name` matches the directory name and uses lowercase hyphenated naming; its description states both capability and activation conditions. The project validates each skill with `skills-ref validate`. [agentskills](https://agentskills.io/specification)

## Progressive disclosure

The skills use three layers:

1. **Metadata:** `name` and `description`; loaded at startup.
2. **Core instructions:** concise `SKILL.md`; loaded only when activated.
3. **Resources:** templates, schemas, examples, and scripts; loaded or run only when the active task needs them.

`SKILL.md` files should target 100–200 lines and remain below 500 lines. They must link directly to required local resources; a resource should not require the agent to follow another resource link to understand its task. This keeps the skill suite usable without loading BRR lifecycle rules, ADG command mappings, or Gherkin examples unless they are relevant. [learn.microsoft](https://learn.microsoft.com/en-us/agent-framework/agents/skills)

## Project setup convention

The design adopts a setup-time configuration and lazy-artifact strategy.

`kata-setup` runs once per target repository and is safe to rerun. It
establishes a short project-local pointer, verifies ADG, and initializes
the ADG model once the tool is available. It does **not** eagerly create
BRR files or domain folders. Preserve existing agent instructions and
merge a short pointer rather than overwriting them.

When ADG is absent, offer a pinned release binary for the detected platform
in a user-owned executable directory. Verify its checksum and obtain any
authorization required for installation. If installation cannot proceed,
report setup as incomplete and provide the remaining steps. The reviewed
CLI baseline is ADG v1.2.0. Use explicit `--model` arguments and avoid
changing global ADG configuration.

```text
target-repository/
├── AGENTS.md                         # or CLAUDE.md
├── docs/
│   └── agents/
│       └── kata.md     # Canonical project pointer
└── decisions/
    └── architecture/                  # ADG model; created at setup
```

Example command:

```bash
adg init decisions/architecture
adg validate --model decisions/architecture
```

ADG initializes a decision model and maintains its index as decisions are created or modified; validation checks model consistency. [ozimmer](https://ozimmer.ch/practices/2025/07/17/ArchitectureDecisionGuidanceTool.html)

### `kata.md`

The pointer is intentionally brief:

```markdown
# Product Engineering

## Architecture decisions
System of record: ADG
Model: decisions/architecture

Read relevant decisions before proposing architecture changes.
Use ADG for all new or revised architecture decisions.
Validate the model after modifications.

## Business Rule Records
Status: configured; initialize lazily
Root: specifications/
Registry: specifications/registry.yaml
Domain root: specifications/domains/<domain>/
Rule format: Gherkin `.feature` with embedded YAML frontmatter
Parser input: remove the leading YAML frontmatter before parsing Gherkin

## Consumer rule
When applicable, read this file and relevant domain records before proposing changes.
If records are absent, proceed and report an advisory. Do not block implementation.
```

Skills first read `AGENTS.md` or `CLAUDE.md`, then this pointer, then only the relevant domain glossary, BRRs, or ADG decisions.

## Business Rule Registry

The BRR registry is a Git-managed product-behavior system of record. It is created lazily when the first BRR is approved for recording.

```text
specifications/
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

ADG is the architecture-decision system of record. New decisions are created and managed only through ADG after setup.

```text
BRR-ORD-021
  └── constrains → ADG decision 0012

ADG decision 0012
  └── governs → implementation plan and code
```

The architecture skill should use the relevant ADG operations:

```bash
adg add --model decisions/architecture --title "<decision-title>"
adg edit --model decisions/architecture --id <id> --question "<question>" --option "<option-a>" --option "<option-b>" --criteria "<criteria>"
adg decide --model decisions/architecture --id <id> --option <option> --rationale "<rationale>"
adg revise --model decisions/architecture --id <id>
adg link --model decisions/architecture --from <source> --to <target>
adg validate --model decisions/architecture
```

The agent may propose decision options and criteria, but it must obtain an explicit human choice before invoking `adg decide`. ADG supports decision options, criteria, outcomes, revision, decision links, and validation. [github](https://github.com/adr/ad-guidance-tool)

ADG decision IDs are numeric strings such as `0001`; references must use
the model's actual IDs. `edit` appends question, option, and criteria
content, so inspect current content before issuing edits. `revise` creates
a linked new decision and also updates the original's links; it does not
automatically mark the original superseded. Default `link` creates
precedence relationships, not arbitrary BRR traceability.

ADG validation checks structural model consistency and required section
anchors; it does not prove complete governance, adequate rationale, or
human approval. See the [ADG v1.2.0 implementation](https://github.com/adr/ad-guidance-tool/tree/v1.2.0).

## Skill catalog

| Skill | Primary responsibility | Behavior if supporting records are missing |
|---|---|---|
| `kata-setup` | Configure repository pointer, install/verify ADG, initialize ADG model, detect legacy ADRs | Offer setup/migration choices |
| `kata` | Classify request and recommend the smallest useful workflow | Advisory only; direct implementation remains allowed |
| `kata-discover-business-rules` | Interview in rounds of independent questions to clarify behavior, terms, scenarios, invariants, and exceptions | May produce draft discovery output only |
| `kata-manage-business-rules` | Create, approve, deprecate, supersede, and retire BRRs | May initialize BRR registry lazily |
| `kata-manage-architecture-decisions` | Create, revise, link, and decide ADG records | Notes absent BRR linkage as advisory |
| `kata-assess-change-impact` | Find BRR, ADR, glossary, test, migration, and compatibility impacts | Reports scope; does not implement |
| `kata-prepare-implementation` | Produce repository-specific implementation plan; recommend `/to-spec` for multi-session delivery | Flags missing context; does not block |
| `kata-verify-conformance` | Map implementation and evidence to BRRs; report coverage and gaps | Reports “no evidence” when records are absent |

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
  │   └─ kata-prepare-implementation
  │       └─ advisory on missing BRRs / ADRs
  │
  ├─ New or changed product behavior
  │   └─ kata-discover-business-rules
  │       └─ kata-manage-business-rules
  │
  ├─ Architecture or low-level design
  │   └─ kata-manage-architecture-decisions
  │
  ├─ Migration or broad change
  │   └─ kata-assess-change-impact
  │       └─ kata-prepare-implementation
  │
  └─ Verification / regression confidence
      └─ kata-verify-conformance
```

The guide asks only enough questions to route the request. It presents the recommended route and an explicit alternative: proceed directly.

Discovery asks together the questions whose prerequisites are already
settled, with recommendations and interactive controls when supported.
Questions depending on unresolved answers wait for a later round.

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

A missing BRR is never a blocker. An invalid ADG model or malformed BRR metadata becomes a blocker only if repository CI explicitly enables that validation.

## Existing ADR migration

During setup, existing ADR directories are assessed read-only.

| Detected state | Setup behavior |
|---|---|
| Valid ADG model | Configure as authoritative and validate |
| Legacy Markdown ADRs | Preserve untouched; offer explicit migration or documented cutover |
| No ADR material | Initialize `decisions/architecture` immediately |

Migration requires explicit approval. It produces an ADG model, preserves originals under `docs/adr-legacy/`, and writes a mapping manifest. If migration is declined, the repository keeps legacy ADRs for historical context while all future decisions are created in ADG after a documented cutover date.

ADG `import` accepts ADG models, not arbitrary legacy Markdown. Migration
therefore requires reviewed conversion of IDs, statuses, options, outcomes,
and relationships. Preserve originals in place and retain any archival
copy; report unmapped historical material rather than silently dropping it.

```text
docs/adr/                         # Historical source; read-only
decisions/architecture/           # ADG authority from cutover onward
docs/agents/adg-migration.md      # Mapping and conversion exceptions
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
  --skill kata-discover-business-rules \
  --skill kata-manage-business-rules

# Architecture-focused installation
npx skills add soheltarir/agent-ops-kit \
  --skill kata-manage-architecture-decisions \
  --skill kata-assess-change-impact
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

For ADG:
  └─ adg validate --model decisions/architecture
```

The BRR validator initially runs on demand and in repository CI only when enabled. This avoids turning an optional product-engineering workflow into an obstacle for ordinary code changes.

Initial validation includes meaningful fixture checks for frontmatter
extraction, one-rule cardinality, approval/body immutability, lifecycle
transitions, immediate applicability, links, and supersession. Pack CI
validates skill format and bundled tooling; it does not enable enforcement
in consuming repositories. Use established YAML and Gherkin parsers rather
than claim full syntax support from a handwritten subset parser; document
their installation requirements.

## Delivery sequence

1. Create `packs/kata/` from the pack template and baseline skill-validation CI.
2. Implement `kata-setup` and `kata`.
3. Implement BRR file format, lifecycle validation, `kata-discover-business-rules`, and `kata-manage-business-rules`.
4. Implement ADG integration in `kata-manage-architecture-decisions`.
5. Add impact analysis, planning, and conformance skills.
6. Test in a real repository with direct implementation, feature discovery, policy change, and architecture migration cases.
7. Add the BRR CLI/MCP server only after registry patterns, lifecycle semantics, and query requirements stabilize.

## Requirements interview decisions

- Architecture authority remains ADG.
- BRRs use embedded YAML frontmatter in a single `.feature` file.
- Behavioral content becomes immutable on approval; explicit, recorded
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
- Deprecation ends applicability immediately.
- Git history records lifecycle authorization and rationale; BRR metadata
  has no embedded transition history.
- Lifecycle changes prepare audit commit messages and remain pending until
  the normal commit workflow records them; no automatic commits.
- Setup offers authorized, pinned, checksum-verified local ADG installation
  when needed and reports incomplete setup honestly.
- The full eight-skill catalog is packaged under `packs/kata/`; the guide
  is `kata`, with `kata-*` names for the other independently installable
  skills.
- Discovery uses rounds of independent questions with recommendations and
  interactive controls when supported.
- Consequential BRRs and architecture decisions may receive an optional
  focused challenge pass, with a single-agent fallback.

The overall design remains draft until the human confirms shared
understanding of this refined specification. Tool runtime checks remain
part of implementation validation.
