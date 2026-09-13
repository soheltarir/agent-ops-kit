# Repository instructions

This repository publishes opinionated, platform-neutral workflow packs for
coding agents.

## Author packs

- Start from `templates/pack/` and place the finished pack at
  `packs/<pack-name>/`.
- Keep a pack self-contained. Include only the `skills/`, `agents/`, `sops/`,
  and `mcp/` directories it uses.
- Write canonical instructions in Markdown. Put client-specific installation
  mappings in the pack's `README.md`.
- Use the open Agent Skills `SKILL.md` format for skills.
- Keep agent definitions portable. Add orchestration only when the workflow
  needs deterministic execution; use Python's standard library by default.
- Write SOPs for coding agents while keeping every step usable by a human.
- Put client-specific MCP snippets in `mcp/README.md`. Reference credentials by
  environment-variable name and keep secret values out of the repository.
- Add or remove the pack in `packs/README.md` in the same change.

## Finish changes

Keep the diff limited to the requested pack or repository contract. Run
`git diff --check`, inspect the full diff, and report honestly when a template
or pack remains incomplete.
