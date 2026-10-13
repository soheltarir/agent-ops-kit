# agent-ops-kit

An opinionated, curated collection of portable workflow packs for coding
agents. Each pack keeps its skills, agent definitions, SOPs, and MCP setup
together.

See the [pack index](packs/README.md) for available packs and their delivery
status.

## Layout

```text
packs/       Published workflow packs and their index
templates/   Starting point for authoring a pack
AGENTS.md    Instructions for coding agents working in this repository
```

Each pack is self-contained under `packs/<pack-name>/`. It must have a
`README.md` and may include only the artifact directories it needs:
`skills/`, `agents/`, `sops/`, and `mcp/`.

## Install a pack

Give your coding agent a pinned tag or commit, then ask it to:

1. Clone this repository into a temporary directory.
2. Review `packs/<pack-name>/README.md` and the files it references.
3. Show the proposed changes and request approval before enabling MCP servers
   or running executable code.
4. Copy the complete pack into the target repository and apply its documented
   client-specific mappings. Kata also supports copying selected complete
   skill directories; consult its README for implemented capabilities.
5. Remove the temporary clone.

Use a prompt like:

```text
Install <pack-name> from github.com/soheltarir/agent-ops-kit at
<tag-or-commit>. Clone it temporarily, review the complete pack, explain the
changes, and ask before copying files, enabling MCP servers, or running code.
```

### Codex

- Install each skill directory in `.agents/skills/`.
- Reference portable agent definitions and SOPs from the target repository's
  `AGENTS.md` when they should guide Codex.
- Merge MCP settings into the trusted project's `.codex/config.toml`.

See the official [Codex skill](https://developers.openai.com/codex/skills) and
[MCP](https://developers.openai.com/codex/mcp) documentation.

### Claude Code

- Install skills in `.claude/skills/`.
- Install agent definitions in `.claude/agents/`.
- Merge MCP settings into the target repository's `.mcp.json`.
- Reference SOPs from `CLAUDE.md` when they should guide Claude Code.

See the official Claude Code documentation for
[skills](https://code.claude.com/docs/en/skills),
[subagents](https://code.claude.com/docs/en/sub-agents), and
[MCP](https://code.claude.com/docs/en/mcp).

## Feedback

[Open an issue](https://github.com/soheltarir/agent-ops-kit/issues) for a bug or
request. Pull requests are not accepted.

## License

[MIT](LICENSE)
