# kata

Configure optional product-engineering workflows while preserving durable
business rules and Markdown architecture reasoning in Git.

## Requirements

- An agent that supports the open Agent Skills format and can read/write
  project files, or a human following the skill's Markdown instructions.
- Python 3.11+ and PyYAML for the setup helper. Install PyYAML in the
  interpreter environment used to run it (`python -m pip install PyYAML`).
- For standalone BRR validation, install the owning skill's
  `skills/kata-brr/requirements.txt` (PyYAML and `gherkin-official`).
- For standalone ADR validation/allocation, install
  `skills/kata-adr/requirements.txt` (PyYAML). Git supplies committed-filename
  allocation evidence when available; missing/shallow history is reported.
- No ADG, Go, credentials, network access at runtime, or companion skill.

## Contents and delivery status

- `skills/kata-setup/`: implemented, independently installable setup,
  questions about record locations, canonical pointer, read-only ADR inventory,
  and temporary-repository tests.
- `skills/kata-brr/`: implemented, independently installable interview,
  BRR drafting and explicit approval, lazy registry recording, immediate
  activation/withdrawal, and read-only structural/explicit-snapshot validation.
  Approval does not activate a rule.
- `skills/kata-adr/`: implemented, independently installable architecture
  interview, MADR proposal authoring, explicit rejection, structural validation,
  and read-only ID recommendations with pending migration reservations.
- `validate.py`, `tests/`, `requirements-dev.txt`: maintainer pack validation.

Pending: the `kata` guide, BRR successors, ADR
acceptance/deprecation/supersession, historical integrity validation and
reviewed conversion, `kata-impact`, `kata-plan`, and
`kata-verify`. There are no placeholder skills for these capabilities.
Format recognition is inventory evidence, not structural validation.
The template's optional management-skill names describe future workflows.

## Install

From a reviewed checkout at a pinned tag or commit, copy the complete
skill directories, including their assets, scripts, references, requirements,
and tests:

| Client | Project destination | Project instructions |
|---|---|---|
| Codex | `.agents/skills/kata-setup/` | `AGENTS.md` |
| Claude Code | `.claude/skills/kata-setup/` | `CLAUDE.md` |
| Codex | `.agents/skills/kata-brr/` | `AGENTS.md` |
| Claude Code | `.claude/skills/kata-brr/` | `CLAUDE.md` |
| Codex | `.agents/skills/kata-adr/` | `AGENTS.md` |
| Claude Code | `.claude/skills/kata-adr/` | `CLAUDE.md` |

Full and selective installation are supported for kata. Currently the
full implemented pack contains `kata-setup`, `kata-brr`, and `kata-adr`;
each runs alone.
Other clients may copy the skill directory to their documented discovery
location. No agent definitions, SOPs, MCP configuration, or hooks are used.
Mappings follow the official [Codex skills documentation](https://developers.openai.com/codex/skills)
and [Claude Code skills documentation](https://code.claude.com/docs/en/skills).

Invoke `kata-setup` in the client. The agent asks where to store ADRs and
BRRs, suggesting `docs/adr/` and `docs/brrs/`; on reruns it offers the current
locations. Custom paths are repository-relative, separate directories.
The selected BRR root contains `registry.yaml` and `domains/<domain>/`.

To run the helper directly, supply the chosen paths:

```bash
python .agents/skills/kata-setup/scripts/setup_repository.py /target/repository \
  --adr-root docs/adr --brr-root docs/brrs
```

Use the Claude Code path for that client. The helper merges pointers into
both existing instruction files, or creates `AGENTS.md` if neither exists.
The skill handles an existing customized pointer through a manual merge.
The helper itself does not prompt: omitted roots reuse the pointer's saved
values, or the defaults for a new repository. Changing locations updates
configuration only; it does not relocate records. Existing `specifications/`
configurations are preserved unless a change is selected.
The pointer retains unmoved roots while those directories exist, so old ADR
sources remain inventoried and old BRR sources stay out of ADR inventory.

## Verify

Run setup in a disposable repository and rerun it with the same arguments.
Only the instruction pointer and `docs/agents/kata.md` should be created;
existing instructions and ADR material must remain intact. Review its JSON
report for inventory scope, pending conversion, and separate structural and
historical checks. Missing records are advisory; direct delivery is allowed.

Maintainers use an isolated Python environment:

```bash
python -m pip install -r packs/kata/requirements-dev.txt
python packs/kata/validate.py
python -m unittest discover -s packs/kata/tests
python -m mypy --strict packs/kata/validate.py packs/kata/skills/kata-setup/scripts packs/kata/skills/kata-setup/tests packs/kata/skills/kata-brr/scripts packs/kata/skills/kata-brr/tests packs/kata/skills/kata-adr/scripts packs/kata/skills/kata-adr/tests packs/kata/tests
```

The validator runs `skills-ref validate` through its Python CLI, checks
frontmatter/name agreement, length below 500 lines, direct local resources,
and bundled-script fixtures. CI validates implemented skills only; it does
not install CI or enable enforcement in consuming repositories.
The pinned [Agent Skills reference validator](https://github.com/agentskills/agentskills/tree/69ef37e9424c0a7ea9dd2293b559e43ec8176379/skills-ref)
implements the [open specification](https://agentskills.io/specification).

For BRRs, invoke `kata-brr` directly. It interviews, presents a validated
proposal, and waits for explicit shared understanding and approval before
recording. Drafts do not initialize the registry or domain artifacts. The
first approved record lazily creates those artifacts at the chosen root,
preserving existing vocabulary and records. Run the validator directly:

```bash
python /installed/kata-brr/scripts/validate_brr.py /project/docs/brrs
python /installed/kata-brr/scripts/validate_brr.py /project/docs/brrs --baseline /temporary/prior-brrs
```

The optional baseline is an explicitly selected prior snapshot of the same
record or registry scope. The validator checks metadata, Gherkin, registry
consistency, stable IDs/domains, timestamps, legal lifecycle transitions, and
approved-body immutability; it does not prove human authorization or inspect
Git history automatically. See the
[authoring contract](skills/kata-brr/references/authoring.md) for scope and
audit requirements. Approval remains inactive and lacks durable audit
evidence until the normal commit workflow records it. Bundled tests include
a scripted standalone interview-to-record walkthrough; this is not a live
agent-interview test. Activation requires a separate explicit human decision
and records the actual immediate `effective_from` time. Deprecation and retirement
record `effective_until`, end applicability immediately, and surface policy
gaps without choosing a replacement. Only effective rules apply to current
conformance. Frozen bodies and recorded times survive metadata-only changes;
missing approved baselines leave body preservation incomplete. Authorization
and rationale belong in prepared Git commit messages; uncommitted transitions
lack durable audit evidence. Supersession remains pending. Validation is on
demand; consumer CI enforcement is opt-in and absent records alone do not block.

Invoke `kata-adr` directly to interview about a technical requirement and
write a non-authoritative proposal. It offers one optional focused challenge
for consequential choices, with authorized independent review when available
and a single-agent fallback. It can author new proposals while conversion is
pending. Explicit human rejection preserves the ID/reasoning; rejection is
never inferred from interview completion or review. Run the helper directly:

```bash
python /installed/kata-adr/scripts/validate_adr.py allocate /project
python /installed/kata-adr/scripts/validate_adr.py validate /project/docs/adr --brr-root /project/docs/brrs
```

Read the [ADR contract](skills/kata-adr/references/authoring.md) for configured
roots, pending mapping reservations, allocation coverage, metadata, and audit
requirements. Allocation recommends an ID without writing a registry or
initializing directories. Missing allocation evidence requires human resolution
before recording. The bundled full annotated MADR 4.0.0 adaptation uses
CC0-1.0 with [provenance](skills/kata-adr/references/template-provenance.md).
Structural success does not validate lifecycle transitions or accepted-body
immutability. Unavailable BRRs remain explicitly unverified; authoring does
not alter or activate business rules. Bundled fixtures include a scripted
standalone proposal/rejection walkthrough, not a live agent-interview test.

## Security

ADR tooling is read-only and uses safe YAML loading. It validates canonical
records and supporting links or scans reachable Git filenames for allocation;
it never writes, rejects, accepts, migrates, or commits records. The agent
writes proposals and records only explicit human rejection, preparing audit
evidence for the normal commit workflow. The validator reports historical
and human-authorization checks as unperformed/unverified.

BRR tooling is read-only, uses safe YAML loading, and never approves,
activates, writes, or commits. The agent records approval and lifecycle changes
only after explicit human decisions and validates the resulting registry.
Symlinked/escaping registry paths fail validation. Structural success does not establish business
correctness or durable authorization; review those separately.

Setup writes only the root instruction pointer and `docs/agents/kata.md`.
ADR inventory is read-only. It does not replace sources, approve records,
settle legacy authority, invoke external executables, or commit. Symlinked
write destinations and conflicting project pointers require manual review.
Inventory uses an established safe YAML parser; discovered ADG models and
unusual ownership/archive conventions require human review. Inventory
does not authorize running tooling found in the target repository.
