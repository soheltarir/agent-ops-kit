# Kata ADR management research

Sources inspected on 2026-10-13. This is advisory research for
`domain-driven-sdlc-spec.md`; it does not change the draft specification.
ADG findings use the pinned v1.2.0 implementation.

## Findings

- **Go is optional for users.** ADG publishes precompiled executables for
  Windows, Linux and macOS. Go is needed for `go install` or building from
  source, rather than running a downloaded release. The existing kata setup
  proposal already offers pinned binaries.
  [Installation documentation](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/README.md#getting-started),
  [release](https://github.com/adr/ad-guidance-tool/releases/tag/v1.2.0).
- **Revision is supported, but revision does not establish supersession.**
  `revise` creates a new `open` decision, copies the question, options and
  criteria, clears the copied outcome and comments, and adds reciprocal
  `revised by` / `revises` links. The original status stays unchanged.
  [Decision service](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/domain/decision/service.go),
  [revision interactor](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/application/interactor/decision/revise.go).
- **Custom relationships can express supersession labels.** `link` accepts
  custom forward and reverse tags, so `supersedes` and `superseded by` can
  be represented. This records a relationship; it does not change either
  decision's status or enforce successor acceptance. Cycle protection in
  the linking service applies to default precedence links, not custom
  relationships.
  [Link command](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/adapter/command/decision/link.go),
  [linking service](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/domain/decision/service.go).
- **ADG's built-in status operations are limited.** Creation and revision
  write `open`; deciding writes `decided`. The registered decision commands
  provide no dedicated deprecation or supersession transition. Status is
  a plain string, so it would be incorrect to claim ADG's schema prohibits
  other status values. `decide` guards against an already `decided` record,
  rather than enforcing a complete lifecycle.
  [Decision type](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/domain/decision/decision.go),
  [command registration](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/cmd/decision.go),
  [decision service](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/domain/decision/service.go),
  [deciding interactor](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/application/interactor/decision/decide.go).
- **Validation does not provide lifecycle governance.** ADG checks duplicate
  IDs, agreement between file metadata and the model index, and required
  question/options/criteria anchors. These checks do not enforce an allowed
  status set, human approval, complete rationale, or supersession semantics.
  [Model validation](https://github.com/adr/ad-guidance-tool/blob/v1.2.0/internal/domain/model/service.go).

Markdown ADRs have established lifecycle conventions. MADR 4.0.0 includes
proposed, rejected, accepted, deprecated and superseded status examples.
Nygard's original ADR guidance keeps reversed decisions and marks them as
superseded, preserving their historical reasoning.
[MADR template](https://github.com/adr/madr/blob/4.0.0/template/adr-template.md),
[Nygard's ADR guidance](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions).

## Recommendation for kata

Use Markdown ADR files in Git as the architecture authority and let
`kata-manage-architecture-decisions` guide their authoring and lifecycle.
This fits the pack's platform-neutral, independently installable skills
and avoids mandatory binary installation. The lifecycle gap is the stronger
reason to change the design; a required Go toolchain is not an ADG runtime
constraint.

The minimum proposed contract is:

- One ADR per file, with a stable ID, explicit status, date, context,
  options, decision, rationale and consequences. Use structured relationship
  metadata rather than hiding replacement IDs in status prose.
- Human approval for acceptance, rejection, deprecation and supersession.
  Preserve accepted reasoning; a changed decision gets a new ADR.
- A proposed replacement does not supersede the accepted original.
  Supersession requires an accepted successor and reciprocal links.
- Define deprecation explicitly: the ADR no longer guides new work;
  deprecation alone neither migrates nor removes existing implementation.
  Record the treatment of existing code and any resulting decision gap.
- Git remains the audit trail. Prepare transition rationale for the normal
  commit workflow; an ADR lifecycle instruction does not authorize an
  automatic commit.
- Bundle a small deterministic validator for metadata, unique IDs,
  relationship targets, supersession cycles and status/link consistency.
  Skill instructions and human review govern authorization and reasoning;
  metadata validity alone cannot prove approval. Changes requiring
  historical comparison need a defined Git baseline. Validation is proposed
  here, not implemented.

Keep one authority. A separate ADG model plus a Markdown registry would
create synchronization work and conflicting lifecycle state. Existing ADG
repositories need an explicit, reviewed cutover that preserves historical
content and references. This is a recommended design change, not approval
to migrate any repository.

If adopted, update the specification's decision, authority table, setup,
project pointer, architecture operations, skill catalog, migration,
validation, delivery sequence and interview decisions together. No BRR
behavior changes are needed merely to replace ADR tooling.

## Verification limits

No ADG binary was installed or executed. Findings concern v1.2.0 source;
mutable `main`, platform installation and runtime behavior were not tested.
No template was copied and no validator or migration was implemented.
