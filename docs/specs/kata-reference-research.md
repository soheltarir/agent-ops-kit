# Kata reference research

Sources were inspected on 2026-10-12. These are design ideas and verified
integration constraints, not copied upstream implementation.

The specification was revised on 2026-10-13 to use a kata-owned MADR
template and skill-managed Markdown ADRs. The ADG findings below remain
research for the earlier design, not a current installation requirement.
See [ADR management research](kata-adr-management-research.md).

## Intent-driven template

- Author scenarios around concrete state, one meaningful event, and
  observable results. Use domain language and keep infrastructure choices
  in architecture decisions. [Gherkin authoring](https://github.com/intent-driven-dev/intent-driven-template/blob/main/.agents/skills/gherkin-authoring/SKILL.md).
- Prefer canonical glossary terms, with usage guidance and misleading
  synonyms where useful. Avoid mandatory companion files for every
  delivery artifact. [Glossary](https://github.com/intent-driven-dev/intent-driven-template/blob/main/.agents/skills/glossary/SKILL.md).
- Offer one focused challenge pass for consequential authoring; preserve
  unresolved choices for the human. Kata retains a single-agent fallback.
  [Adversarial authoring](https://github.com/intent-driven-dev/intent-driven-template/blob/main/.opencode/skills/adversarial-authoring/SKILL.md).
- A significant architecture decision has enduring consequences and is
  not already covered by existing records. Impact review can conclude that
  no new decision is necessary. [Workflow schema](https://github.com/intent-driven-dev/intent-driven-template/blob/main/openspec/schemas/intent-driven/schema.yaml).
- Conformance evidence names the behavior assessed and exclusions. Kata
  selects applicable effective BRRs, with pending successors only in an
  explicitly requested preview. [Acceptance authoring](https://github.com/intent-driven-dev/intent-driven-template/blob/main/.agents/skills/acceptance-test-authoring/SKILL.md).

Kata preserves its advisory workflow, durable ADR reasoning, lazy artifacts, and
standalone installation. The reference template's mandatory sequencing,
named companion agents, OpenSpec authority, and repository-wide TDD policy
are not adopted. [Configuration](https://github.com/intent-driven-dev/intent-driven-template/blob/main/openspec/config.yaml),
[spec-as-source](https://github.com/intent-driven-dev/intent-driven-template/blob/main/.agents/skills/spec-as-source/SKILL.md).

The reference is [MIT licensed](https://github.com/intent-driven-dev/intent-driven-template/blob/main/LICENSE.md).
Any later copying or substantial adaptation must preserve applicable
upstream notices; this research does not authorize wholesale reuse.

## ADG

The researched baseline is [v1.2.0](https://github.com/adr/ad-guidance-tool/releases/tag/v1.2.0).
Release binaries and checksums support a pinned installation without a Go
toolchain. Local fact-finding found no ADG executable on PATH; no tool was
installed or executed.

- Content flags are required for `edit`; editing appends content.
  [Command](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/adapter/command/decision/edit.go),
  [semantics](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/domain/decision/service.go).
- `revise` creates a new open decision and updates reciprocal links on
  both records. [Revision](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/application/interactor/decision/revise.go).
- Validation covers structural consistency and section anchors rather
  than full governance. [Model service](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/domain/model/service.go).
- `import` consumes ADG models. Legacy Markdown requires reviewed
  conversion and preservation of extra historical material.
  [Import](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/application/interactor/model/import.go).
- Custom configuration still writes a redirect into the home-directory
  config. Prefer explicit model arguments.
  [Configuration](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/infrastructure/config/service.go).

## Agent Skills format

Context7 did not return the official standard or relevant ADG documentation;
the primary specification and ADG sources were used directly. Skills will
use supported frontmatter fields, matching directory/name pairs, relative
resource links, progressive disclosure, and `skills-ref validate`.
[Agent Skills specification](https://agentskills.io/specification).

No upstream template execution, transitive license audit, or ADG runtime
validation was performed. Template links follow mutable `main`; ADG
integration links are pinned to the researched release.
