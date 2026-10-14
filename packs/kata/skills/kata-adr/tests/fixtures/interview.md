# Scripted standalone ADR interview and rejection

This fixture models human/agent rounds without setup, discovery, BRR tooling,
or independent review. It is not a live agent interview test.

Request: Author an ADR about storing architecture reasoning in Git.

Allocation evidence: this is a fresh repository without Git history. The
human explicitly confirms there are no prior records or allocated IDs,
resolving the helper's unavailable-history advisory before recording.

Round 1 (independent):
- Context/problem: architecture reasoning must survive delivery and rewrites.
- Drivers: offline access and reviewable history.
- Alternatives: Markdown in Git or a hosted decision service.
- Recommendation: Markdown shares the code review workflow; the hosted
  service adds operational/install burden and lacks offline access.

Round 2 (depends on the alternatives):
- Human: Select Markdown in Git for the proposal.
- Rationale: it meets offline access and shares code review.
- Consequences: portable reasoning; maintaining links becomes the team's job.
- Agent offers one focused challenge: will the team maintain links reliably?
- Human: Use the single-agent challenge; record that maintenance risk.
- Open choices: none. Interview completion is not acceptance.

Agent allocates 0001, uses the bundled template, replaces its placeholders,
and creates docs/adr/0001-git.md with status proposed. Structure passes;
historical validation and human acceptance are unverified. The record is
non-authoritative. No pointer or BRR registry is created. No commit occurs.

Human: Reject ADR 0001; maintaining links manually is unacceptable here.

Agent preserves the body and ID, sets status rejected, updates date to
2026-10-15, and appends a dated Lifecycle notes entry with that authorization
and reason. Validation passes. Rejected remains non-authoritative and is
not reopened. A revised choice would receive a new proposal and ID. The
agent prepares an audit commit message and reports absent durable audit
evidence until the normal repository workflow commits it.
