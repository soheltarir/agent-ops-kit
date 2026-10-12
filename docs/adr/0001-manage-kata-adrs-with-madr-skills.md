---
id: "0001"
status: proposed
date: "2026-10-13"
---
# Manage kata ADRs with a kata-owned MADR template

## Context and Problem Statement

Kata needs durable architecture reasoning with explicit deprecation and
supersession in a portable workflow pack. ADG provides prebuilt binaries,
but its built-in lifecycle operations do not govern those transitions;
kata would still need additional rules around the tool.

## Decision Drivers

- Portable, independently installable skills and readable records in Git.
- Explicit human authorization and preserved historical reasoning.
- Deterministic checks for lifecycle and relationship integrity.

## Considered Options

- Require ADG and add kata-specific lifecycle governance around it.
- Maintain Markdown ADRs with a kata-owned MADR template and validator.
- Use skill instructions and human review without deterministic checks.

## Decision Outcome

The draft selects Markdown ADRs in Git, maintained through the architecture
skill using one adaptation of MADR 4.0.0. Files are the sole authority,
with structured metadata and no separate registry. A bundled Python
validator uses an established YAML parser; consuming repositories choose
whether CI enforces it.

Acceptance establishes direction for new work while implementation progress
is recorded separately. Accepted bodies are frozen; authorized metadata
changes and dated lifecycle notes remain possible. The lifecycle supports
proposed, accepted, rejected, deprecated, and superseded states, without
reopening withdrawn decisions. Supersession supports consolidation and
splitting, with complete replacement and explicit human authorization.

New repositories use lazily created `docs/adr/` with one ID sequence.
Existing material requires reviewed conversion, exact archives, and a
mapping. Unclear records become proposals with documented gaps, and new
MADR records may be created before conversion completes. Legacy withdrawal
policy is deferred at the user's request.

## Consequences

- ADR authoring no longer requires installation of ADG or Go.
- Kata owns its template, schema, lifecycle rules, and validator maintenance.
- Validation needs Python and a YAML parser. Historical checks additionally
  need an explicit Git baseline; missing coverage is reported separately.
- Human review still determines approval, reasoning adequacy, and whether
  successors completely replace a predecessor.

The [revised specification](../specs/domain-driven-sdlc-spec.md) and this ADR
remain drafts. No pack implementation, validator, or migration has been
performed. [ADR management research](../specs/kata-adr-management-research.md)
records the tooling evidence.
