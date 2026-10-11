# Design: `product-engineering-skills`

**Status:** Draft  
**Decision:** Build a monorepo of Agent Skills that guides product engineering from requirement discovery through delivery while preserving durable, architecture-independent Business Rule Records (BRRs) and architecture decisions managed by ADG.

## Purpose

`product-engineering-skills` provides a disciplined, optional workflow for AI-assisted software delivery that retains the useful practices of pre-AI development: clarify intent, capture enduring product behavior, record significant technical trade-offs, plan work, implement, and verify outcomes.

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

The skill bundle itself is a single monorepo:

```text
product-engineering-skills/
├── skills/
│   ├── setup-product-engineering/
│   ├── engineering-guide/
│   ├── discover-business-rules/
│   ├── manage-business-rules/
│   ├── manage-architecture-decisions/
│   ├── assess-change-impact/
│   ├── prepare-implementation/
│   └── verify-conformance/
├── tests/
│   ├── fixtures/
│   └── unit/
├── docs/
│   ├── design.md
│   └── installation.md
├── README.md
└── LICENSE
```

Each skill directory is independently installable and self-contained:

```text
skills/manage-business-rules/
├── SKILL.md
├── references/
│   ├── brr-lifecycle.md
│   ├── brr-metadata-schema.md
│   └── gherkin-authoring.md
├── assets/
│   ├── brr.feature.template
│   └── brr.meta.yaml.template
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

`setup-product-engineering` runs once per target repository. It establishes a short project-local pointer, installs/configures ADG, and initializes the ADG model immediately. It does **not** eagerly create BRR files or domain folders.

```text
target-repository/
├── AGENTS.md                         # or CLAUDE.md
├── docs/
│   └── agents/
│       └── product-engineering.md     # Canonical project pointer
└── decisions/
    └── architecture/                  # ADG model; created at setup
```

Example command:

```bash
adg init decisions/architecture
adg validate --model decisions/architecture
```

ADG initializes a decision model and maintains its index as decisions are created or modified; validation checks model consistency. [ozimmer](https://ozimmer.ch/practices/2025/07/17/ArchitectureDecisionGuidanceTool.html)

### `product-engineering.md`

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
Rule format: Gherkin `.feature` and metadata sidecar `.meta.yaml`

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
│           ├── BRR-ORD-001-order-submission.meta.yaml
│           ├── BRR-ORD-014-cancellation.feature
│           └── BRR-ORD-014-cancellation.meta.yaml
└── traceability.yaml                  # only when required
```

### BRR content rules

A BRR may name domain concepts, actors, triggers, events, observable outcomes, policies, time, and invariants. It must not prescribe a framework, service topology, database, class, API protocol, queue, vendor, or deployment platform.

Example:

```gherkin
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

Approved or effective BRRs are immutable. A product-policy change creates a successor record with explicit metadata:

```yaml
id: BRR-ORD-021
status: effective
effective_from: 2027-01-01
supersedes:
  - BRR-ORD-014
related_architecture_decisions:
  - ADR-0012
owners:
  - Product
  - Engineering
```

The successor must state compatibility treatment for existing records and in-flight behavior: grandfather, migrate, re-evaluate, or reject. This preserves historical policy meaning even when product rules evolve.

## Architecture decisions

ADG is the architecture-decision system of record. New decisions are created and managed only through ADG after setup.

```text
BRR-ORD-021
  └── constrains → ADR-0012

ADR-0012
  └── governs → implementation plan and code
```

The architecture skill should use the relevant ADG operations:

```bash
adg add --model decisions/architecture --title "<decision-title>"
adg edit --model decisions/architecture --id <id>
adg decide --model decisions/architecture --id <id> --option <option>
adg revise --model decisions/architecture --id <id>
adg link --model decisions/architecture --from <source> --to <target>
adg validate --model decisions/architecture
```

The agent may propose decision options and criteria, but it must obtain an explicit human choice before invoking `adg decide`. ADG supports decision options, criteria, outcomes, revision, decision links, and validation. [github](https://github.com/adr/ad-guidance-tool)

## Skill catalog

| Skill | Primary responsibility | Behavior if supporting records are missing |
|---|---|---|
| `setup-product-engineering` | Configure repository pointer, install/verify ADG, initialize ADG model, detect legacy ADRs | Offer setup/migration choices |
| `engineering-guide` | Classify request and recommend the smallest useful workflow | Advisory only; direct implementation remains allowed |
| `discover-business-rules` | Interview one question at a time to clarify behavior, terms, scenarios, invariants, and exceptions | May produce draft discovery output only |
| `manage-business-rules` | Create, approve, deprecate, supersede, and retire BRRs | May initialize BRR registry lazily |
| `manage-architecture-decisions` | Create, revise, link, and decide ADG records | Notes absent BRR linkage as advisory |
| `assess-change-impact` | Find BRR, ADR, glossary, test, migration, and compatibility impacts | Reports scope; does not implement |
| `prepare-implementation` | Produce repository-specific implementation plan; recommend `/to-spec` for multi-session delivery | Flags missing context; does not block |
| `verify-conformance` | Map implementation and evidence to BRRs; report coverage and gaps | Reports “no evidence” when records are absent |

## Orchestration

`engineering-guide` is the normal entry point but is never mandatory.

```text
Request
  │
  ├─ Direct implementation
  │   └─ prepare-implementation
  │       └─ advisory on missing BRRs / ADRs
  │
  ├─ New or changed product behavior
  │   └─ discover-business-rules
  │       └─ manage-business-rules
  │
  ├─ Architecture or low-level design
  │   └─ manage-architecture-decisions
  │
  ├─ Migration or broad change
  │   └─ assess-change-impact
  │       └─ prepare-implementation
  │
  └─ Verification / regression confidence
      └─ verify-conformance
```

The guide asks only enough questions to route the request. It presents the recommended route and an explicit alternative: proceed directly.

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

```text
docs/adr/                         # Historical source; read-only
decisions/architecture/           # ADG authority from cutover onward
docs/agents/adg-migration.md      # Mapping and conversion exceptions
```

## Installation

Support both full and selective installation:

```bash
# Interactive selection or all skills
npx skills add <org>/product-engineering-skills

# Entry point plus setup
npx skills add <org>/product-engineering-skills \
  --skill setup-product-engineering \
  --skill engineering-guide

# BRR-focused installation
npx skills add <org>/product-engineering-skills \
  --skill discover-business-rules \
  --skill manage-business-rules

# Architecture-focused installation
npx skills add <org>/product-engineering-skills \
  --skill manage-architecture-decisions \
  --skill assess-change-impact
```

Every skill must work when installed alone. It may recommend a missing companion skill but cannot assume the companion exists.

## Validation and quality

The repository validates:

```text
For every skill:
  ├─ skills-ref validate skills/<skill>
  ├─ Validate YAML frontmatter and directory/name match
  ├─ Check SKILL.md length and local resource references
  └─ Test bundled scripts using fixtures

For BRR tooling:
  ├─ Validate registry and metadata schema
  ├─ Validate links, IDs, lifecycle transitions, and supersession graph
  └─ Parse Gherkin files

For ADG:
  └─ adg validate --model decisions/architecture
```

The BRR validator initially runs on demand and in repository CI only when enabled. This avoids turning an optional product-engineering workflow into an obstacle for ordinary code changes.

## Delivery sequence

1. Create the monorepo and baseline CI.
2. Implement `setup-product-engineering` and `engineering-guide`.
3. Implement BRR file format, lifecycle validation, `discover-business-rules`, and `manage-business-rules`.
4. Implement ADG integration in `manage-architecture-decisions`.
5. Add impact analysis, planning, and conformance skills.
6. Test in a real repository with direct implementation, feature discovery, policy change, and architecture migration cases.
7. Add the BRR CLI/MCP server only after registry patterns, lifecycle semantics, and query requirements stabilize.

The next design choice is whether BRR metadata should live in a **sidecar YAML file** as proposed, or in **YAML frontmatter inside the `.feature` file**—which keeps a BRR as one file but may require custom handling before standard Gherkin parsers consume it.
