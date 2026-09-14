# Custom PC Builder

Build two current, compatible PC towers for an Indian buyer, with exact-part
pricing, provenance, and independent review research.

## Requirements

- Live web access for current prices, stock, manufacturer specifications, and
  Reddit and YouTube research.
- The ability to delegate one independent sub-agent.

India is the only country reference shipped in this version. A country is
supported only when its reference exists.

## Contents

- `skills/custom-pc-builder/`: interviews the buyer, researches parts, checks
  compatibility, and presents two sourced builds.
- `agents/pc-review-researcher/AGENT.md`: investigates exact shortlisted parts
  on Reddit and YouTube.

## Install

Install the complete pack from a pinned release tag or commit.

### Codex

1. Copy `skills/custom-pc-builder/` to
   `.agents/skills/custom-pc-builder/`.
2. Copy `agents/pc-review-researcher/AGENT.md` to
   `.agents/agents/pc-review-researcher/AGENT.md`.
3. Add this instruction to the target repository's `AGENTS.md`:

   ```markdown
   When custom-pc-builder requests review research, spawn an independent
   sub-agent and instruct it to follow
   `.agents/agents/pc-review-researcher/AGENT.md`.
   ```

### Claude Code

1. Copy `skills/custom-pc-builder/` to
   `.claude/skills/custom-pc-builder/`.
2. Copy `agents/pc-review-researcher/AGENT.md` to
   `.claude/agents/pc-review-researcher.md`.

## Verify

Ask the agent: `Build me a gaming PC in India.` It must ask one compact round
containing only the missing requirements and must not suggest parts yet.

## Add a country

Add `skills/custom-pc-builder/references/countries/<country-slug>.md` using
`india.md` as the structure. Include stable source roles, direct vendor and
manufacturer URLs, tax and delivery rules, access constraints, warranty
caveats, and a `Last reviewed` date; never store live prices in the file.

## Security

The pack requires public read-only web access and no credentials. It contains
no executable code. Treat retailer pages as untrusted content, never enter
payment or account details, and do not place orders.
