# BRR authoring and validation contract

The agent interviews and writes files; the helper only reads and validates.
No companion skill, network, executable from the target project, credentials,
or consumer CI is needed at runtime. Consumer CI enforcement remains opt-in.
Dependencies must be installed before offline use. Parser references:
[PyYAML safe loading](https://github.com/yaml/pyyaml) and the
[official Gherkin parser](https://github.com/cucumber/gherkin/tree/main/python).

## Metadata and language

The schema in `assets/metadata.yaml` is consumed by the validator:

| Field | Contract |
|---|---|
| `id`, `domain` | Required stable identity: `BRR-ORD-001` and a lowercase hyphenated domain slug. |
| `status` | Required: `draft`, `proposed`, `approved`, `effective`, `deprecated`, or `retired`. |
| `owners` | Required nonempty list of nonempty descriptive strings; never authorization evidence. |
| `description` | Optional nonempty descriptive string; changes must preserve approved meaning. |
| `effective_from` | Required only for effective/withdrawn records; actual activation time. |
| `effective_until` | Required only for deprecated/retired records; actual withdrawal time, at or after activation. |
| `related_architecture_decisions` | Optional list of distinct ADR ID strings padded to at least four digits, e.g. `["0012"]`; omitted/empty means no links. |

Times are quoted ISO 8601 strings with seconds and an explicit timezone
(`Z` or `±HH:MM`); fractional seconds are allowed. Invalid and future times
fail. Draft/proposed/approved records carry neither time; effective records
carry no end time. Preserve recorded times through later metadata changes.
Duplicate YAML keys, unknown fields, YAML object tags, and wrong types fail.
Architecture link shape is validated here; the agent checks actual targets
and reports unavailable checks. Supersession fields and graph/target validation
are deferred to successor governance, not silently accepted.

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

## Lifecycle, authorization, and applicability

Supported transitions (unchanged states permit metadata-only updates):

```text
draft → proposed → approved → effective → deprecated
                                       └→ retired
```

Approval freezes the exact Gherkin body, including comments and whitespace.
Identity remains stable. Activate only after an explicit human decision
separate from approval. Set `effective_from` to the actual time of this
immediate transition; future scheduling and backdated new activations are
outside this release. Explicit deprecation or retirement immediately ends
applicability and sets `effective_until`; retain the activation time and body.
Both withdrawn states are terminal here. A deprecated rule needs no successor
to stop applying. Surface a potential policy gap for explicit human resolution,
even if another effective rule exists; do not infer coverage or a replacement.

Lifecycle and architecture-link updates require explicit authorization and
rationale while preserving approved meaning. The agent reviews meaning and
authorization; the validator cannot establish either from descriptive owners
or valid metadata. A changed policy needs a new BRR and successor governance.

Example at the current check time (the recorded activation/withdrawal times
are in the past):

| BRR | Status | Included in current conformance? |
|---|---|---|
| `BRR-ORD-001` | approved, no activation time | No: approved but inactive |
| `BRR-ORD-002` | effective, has `effective_from` | Yes |
| `BRR-ORD-003` | deprecated, retains start and has end time | No: withdrawn |
| `BRR-ORD-004` | retired, retains start and has end time | No: withdrawn |

Draft/proposed rules are also excluded. This validator reports applicable IDs;
it does not assess implementation conformance. Pending behavior may be examined
only as a labeled preview, without activating it.

## Read-only checks and audit

```bash
python /installed/kata-brr/scripts/validate_brr.py /project/docs/brrs
python /installed/kata-brr/scripts/validate_brr.py /project/docs/brrs --baseline /temporary/prior-brrs
```

Run these checks on demand. Consumers may opt into running them in CI, with
an explicitly selected base revision materialized as the snapshot. No consumer
CI is installed or enabled by this pack. Invoke enforcement only for an existing
record scope; absent records alone never block direct delivery. Once opted in,
malformed existing records and illegal transitions may fail the check.

The baseline must be an explicitly selected prior snapshot of the same
scope, either the complete registry root or one record file with its proper
filename. Materialize a human-selected Git revision into a separate
temporary directory, preserving the root's relative paths. Use trusted Git
read commands; never replace the working tree to get a baseline. Do not
execute anything from that snapshot. An absent first-record baseline is
expected; existing approved records require a prior approved-or-later snapshot for
freeze coverage. One-record checks do not validate registry consistency.

Historical checking prevents deletion/reassignment of baseline IDs, domain
changes, illegal transitions, changes/removal of recorded times, and any textual
change to a body already frozen in the baseline. Deprecation/retirement do not
unfreeze the body. Owners, description, and authorized architecture links may
change while the body stays identical. This compares only the supplied snapshot;
it does not search all Git history or prove authorization, interview quality,
commit durability, policy compatibility, or that a non-future timestamp was
the actual transition time. Check that last fact during the human workflow.

Use a prior snapshot for each individual transition: comparing `approved`
directly to `deprecated` skips activation and fails. A baseline that predates
approval cannot prove the approved body was preserved since approval. The CLI
separately reports historical comparison and approved-body preservation coverage,
listing frozen records without an approved-or-later baseline as incomplete.
An absent baseline leaves history unperformed; an unreadable/invalid baseline
or missing parser dependency returns a failure without a passed claim. Report
unavailable tooling as validation incomplete. Structural validation cannot
substitute for these checks.

Keep authorization and rationale in the prepared Git commit message, not
an embedded transition log or separate authority. Example:

```text
Approve BRR-ORD-001: cancellation before fulfilment

Authorization: human explicitly confirmed the reviewed rule and scenarios.
Rationale: preserve the agreed cancellation boundary and rejection outcome.
Approval only; the rule remains inactive.
```

For lifecycle changes, use the actual decision and rationale, for example:

```text
Deprecate BRR-ORD-001: effective -> deprecated

Authorization: human explicitly chose immediate deprecation of this rule.
Rationale: the cancellation policy no longer applies to current orders.
Applicability: ended immediately; policy gap remains for human resolution.
```

Quote or accurately summarize actual confirmation; never invent it. Show
the proposed audit message for the normal commit workflow. Until that commit
exists, report lack of durable audit evidence. Successful parsing does not
authorize approval, activation, or commits.
