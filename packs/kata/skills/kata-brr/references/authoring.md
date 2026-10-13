# BRR authoring and validation contract

The agent interviews and writes files; the helper only reads and validates.
No companion skill, network, executable from the target project, credentials,
or consumer CI is needed at runtime. Consumer CI enforcement remains opt-in.
Dependencies must be installed before offline use. Parser references:
[PyYAML safe loading](https://github.com/yaml/pyyaml) and the
[official Gherkin parser](https://github.com/cucumber/gherkin/tree/main/python).

## Metadata and language

The schema in `assets/metadata.yaml` is consumed by the validator. Fields are
`id`, `domain`, `status`, `owners` (required), and `description` (optional).
IDs are strings such as `BRR-ORD-001`; domains are lowercase hyphenated
slugs; owners are a nonempty list of nonempty strings. Duplicate YAML keys,
unknown fields, YAML object tags, and wrong types fail validation.
Only `draft`, `proposed`, and `approved` are supported in this release.
Later tickets extend governed lifecycle/relationship metadata; do not add
those fields manually or claim this release validates effective records.

Name files `<id>-<lowercase-title>.feature`. Retain the ID forever, including
in Git history. Never reassign a domain prefix or reuse a withdrawn/deleted
ID. Missing history leaves allocation evidence incomplete; ask the human to
resolve uncertainty before recording. Existing incompatible registries
require a reviewed mapping; do not overwrite them to match this template.

Extract leading `---`-delimited YAML, validate metadata first, then parse
only the remaining body. Parser errors refer to body line numbers, not
frontmatter line numbers. A Feature contains exactly one Rule; every
Scenario/Scenario Outline belongs to that Rule. Use named scenarios, useful
steps, and populated Examples for outlines. Feature tags identify the same
BRR and domain as metadata. The validator checks grammar and record shape;
the human review checks vocabulary and whether examples capture the policy.

Given describes business context; When names a trigger; Then observes the
result. Include rejection and boundary cases that apply to this rule. For
example, “the order remains confirmed” is observable; “write a SQL row”
prescribes technology. Domain events, time limits, and business data may be
named without specifying their technical representation.

## Registry

`registry.yaml` has exactly three keys: integer `version: 1`, a nonempty
`domains` mapping from domain slug to unique uppercase ID prefix, and a
nonempty `rules` mapping from stable BRR ID to repository-root-independent
path relative to the BRR root. Each domain has a `glossary.md`; each entry
points into `domains/<domain>/rules/` with the matching ID and domain.
Every `.feature` under the root must be registered. Missing files, symlinks,
path escapes, duplicate entries/paths/prefixes, and inconsistent IDs/domains
fail. Existing records and Git history reserve IDs, even when not approved.

Initialize this durable structure only after the first explicit approval.
Later proposed records may be registered in an already initialized registry.
The validator does not initialize anything, and does not establish that
human approval occurred. Do not store draft interviews in the durable root.

## Read-only checks and audit

```bash
python /installed/kata-brr/scripts/validate_brr.py /project/docs/brrs
python /installed/kata-brr/scripts/validate_brr.py /project/docs/brrs --baseline /temporary/prior-brrs
```

The baseline must be an explicitly selected prior snapshot of the same
scope, either the complete registry root or one record file with its proper
filename. Materialize a human-selected Git revision into a separate
temporary directory, preserving the root's relative paths. Use trusted Git
read commands; never replace the working tree to get a baseline. Do not
execute anything from that snapshot. An absent first-record baseline is
expected; existing approved records require a prior approved snapshot for
freeze coverage. One-record checks do not validate registry consistency.

Historical checking prevents deletion/reassignment of baseline IDs,
domain changes, approved-state reversal, and any textual change to an
approved Gherkin body. This conservatively includes whitespace/comments;
descriptive edits belong in frontmatter. Owners and description can change
without changing the body. This compares only the supplied snapshot; it
does not search all Git history or prove authorization, interview quality,
commit durability, or policy compatibility. A baseline that predates approval
cannot prove the approved body was preserved since approval.

Keep authorization and rationale in the prepared Git commit message, not
an embedded transition log or separate authority. Example:

```text
Approve BRR-ORD-001: cancellation before fulfilment

Authorization: human explicitly confirmed the reviewed rule and scenarios.
Rationale: preserve the agreed cancellation boundary and rejection outcome.
Approval only; the rule remains inactive.
```

Quote or accurately summarize actual confirmation; never invent it. Show
the proposed audit message for the normal commit workflow. Until that commit
exists, report lack of durable audit evidence. Successful parsing does not
authorize approval, activation, or commits.
