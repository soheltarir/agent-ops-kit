# Product Engineering

## Architecture decisions

System of record: Markdown ADR files in Git
Root: docs/adr/ (created with the first ADR)
Format: kata-owned MADR template with YAML frontmatter
Management skill: kata-adr (when installed)

Read relevant decisions before proposing architecture changes. Acceptance
establishes direction for new work; use a successor to change an accepted
decision. Validate modifications and report historical coverage separately.
Existing non-kata ADRs and ADG models require reviewed conversion; setup
preserves their sources and does not settle interim legacy authority.

## Business Rule Records

System of record: BRR registry in Git
Status: configured; initialize lazily with the first recorded BRR
Root: specifications/
Registry: specifications/registry.yaml
Domain root: specifications/domains/<domain>/
Glossary: specifications/domains/<domain>/glossary.md
Rules: specifications/domains/<domain>/rules/*.feature
Rule format: Gherkin with embedded YAML frontmatter

Extract and validate the leading YAML frontmatter before passing only the
remaining body to a standard Gherkin parser. The stored file is not direct
parser input. Each BRR contains exactly one Rule and at least one scenario.

## Consumer rule

Read repository agent instructions first, then this pointer when applicable,
then only relevant domain glossaries, BRRs, and ADRs. Missing records are
advisory: direct implementation remains available. Supporting skills are
optional. Integrity enforcement in consumer CI is opt-in.
