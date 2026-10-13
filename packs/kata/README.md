# kata

Configure optional product-engineering workflows while preserving durable
business rules and Markdown architecture reasoning in Git.

## Requirements

- An agent that supports the open Agent Skills format and can read/write
  project files, or a human following the skill's Markdown instructions.
- Python 3.11+ and PyYAML for the setup helper. Install PyYAML in the
  interpreter environment used to run it (`python -m pip install PyYAML`).
- No ADG, Go, credentials, network access at runtime, or companion skill.

## Contents and delivery status

- `skills/kata-setup/`: implemented, independently installable setup,
  questions about record locations, canonical pointer, read-only ADR inventory,
  and temporary-repository tests.
- `validate.py`, `tests/`, `requirements-dev.txt`: maintainer pack validation.

Pending: the `kata` guide, `kata-brr`, `kata-adr` (including integrity
validation and reviewed conversion), `kata-impact`, `kata-plan`, and
`kata-verify`. There are no placeholder skills for these capabilities.
Format recognition is inventory evidence, not structural validation.
The template's optional management-skill names describe future workflows.

## Install

From a reviewed checkout at a pinned tag or commit, copy the complete
`skills/kata-setup/` directory, including assets, scripts, and tests:

| Client | Project destination | Project instructions |
|---|---|---|
| Codex | `.agents/skills/kata-setup/` | `AGENTS.md` |
| Claude Code | `.claude/skills/kata-setup/` | `CLAUDE.md` |

Full and selective installation are supported for kata. Currently the
full implemented pack contains only `kata-setup`; it can run alone.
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
python -m mypy --strict packs/kata/validate.py packs/kata/skills/kata-setup/scripts packs/kata/skills/kata-setup/tests packs/kata/tests
```

The validator runs `skills-ref validate` through its Python CLI, checks
frontmatter/name agreement, length below 500 lines, direct local resources,
and bundled-script fixtures. CI validates implemented skills only; it does
not install CI or enable enforcement in consuming repositories.
The pinned [Agent Skills reference validator](https://github.com/agentskills/agentskills/tree/69ef37e9424c0a7ea9dd2293b559e43ec8176379/skills-ref)
implements the [open specification](https://agentskills.io/specification).

## Security

Setup writes only the root instruction pointer and `docs/agents/kata.md`.
ADR inventory is read-only. It does not replace sources, approve records,
settle legacy authority, invoke external executables, or commit. Symlinked
write destinations and conflicting project pointers require manual review.
Inventory uses an established safe YAML parser; discovered ADG models and
unusual ownership/archive conventions require human review. Inventory
does not authorize running tooling found in the target repository.
