---
name: kata-adr
description: Interview about a technical requirement, author proposed Markdown architecture decisions, explicitly reject proposals, and validate ADR structure or recommend unused IDs. Runs independently of setup or discovery; acceptance, deprecation, supersession, and legacy conversion need later workflows.
---

# Architecture decisions

Markdown ADRs in Git are the sole architecture authority. Use this skill
directly, with the repository's instructions and relevant technical evidence.
Setup, discovery, BRRs, ADG, Go, and a network connection are unnecessary.
Install [runtime requirements](requirements.txt) before offline use.

1. Read the [authoring and validation contract](references/authoring.md).
   Establish the configured ADR root from project instructions or
   `docs/agents/kata.md`; otherwise use `docs/adr/`. Keep the directory lazy
   until writing the first proposal. Identify custom/unmoved record roots,
   existing architecture authority, and pending migration mappings. Run the
   [read-only helper](scripts/validate_adr.py) in allocation mode, passing
   those roots and mappings. Resolve unavailable allocation evidence with
   the human before recording; never reuse IDs or invent migration approval.
2. Interview in rounds about context/problem, decision drivers and constraints,
   credible alternatives, selected outcome, rationale, and consequences.
   Group independent questions, recommend options with tradeoffs, and use
   interactive controls when supported; otherwise ask concise text questions.
   Defer questions whose answers depend on unresolved choices. Read relevant
   ADRs and available BRRs; identify conflicts and explicitly unverified links.
   Keep an open-question list. A partial interview may produce a proposal
   with named gaps; never fill missing rationale with invented agreement.
3. For a consequential decision, offer one optional focused challenge of the
   highest-impact assumption or tradeoff. If the human requests independent
   review and delegation is available and authorized, give a reviewer the
   requirement, constraints, options, and draft; ask for objections and
   evidence. Otherwise conduct the same challenge yourself and label it
   single-agent. Resolve or retain findings explicitly. Neither interview
   completion nor a favorable review constitutes acceptance.
4. Draft using the [annotated full MADR adaptation](assets/adr.md); its
   [provenance and CC0 declaration](references/template-provenance.md) identify
   the pinned source and kata changes. Replace ID/date/title placeholders,
   retain required reasoning headings, and remove optional sections/lists
   when unnecessary. Record unresolved outcome or reasoning as such. An
   empty heading passes structure but does not establish adequate reasoning.
   Present the proposal, recommendation, alternatives, consequences, gaps,
   and non-authoritative status for shared understanding.
5. When authoring is requested, recheck allocation and create
   `<ADR-root>/<ID>-<lowercase-title>.md` as `proposed`, without
   overwriting an existing file. Standalone authoring can continue while
   conversion is pending, respecting reserved migration IDs. Validate the
   complete canonical root after changes, supplying other existing canonical
   roots and a BRR root when available. If metadata-bearing legacy files share
   that directory, explicitly select known originals with `--legacy-source`
   and report them unverified, as the contract describes. An architecture
   proposal neither alters business rules nor activates a BRR.
6. Rejection requires the human's explicit choice about the reviewed proposal.
   Only change `proposed` to `rejected`; update the governed date and append
   a dated reason/authorization summary in final `## Lifecycle notes`.
   Preserve the reasoning and ID. Rejected records remain non-authoritative
   and are never reopened; a renewed decision gets a new proposal and ID.
   Prepare the actual authorization and rationale in an audit commit message
   for the repository's normal workflow. This skill does not auto-commit.
7. Finish with paths, proposal/rejection status, open choices, allocation
   scope, structural results, unverified links, and unperformed checks.
   Acceptance, deprecation, supersession enforcement, frozen-body checks,
   and reviewed conversion are not implemented in this release. Report
   uncommitted records as lacking durable Git audit evidence. Descriptive
   decision-makers and parser success do not prove human authorization.

Run [tooling tests](tests/test_adr.py) when changing this skill. The
[scripted interview fixture](tests/fixtures/interview.md) covers standalone
proposal creation and explicit rejection; it is not a live agent evaluation.
