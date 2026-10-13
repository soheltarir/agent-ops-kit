---
name: kata-brr
description: Interview about business behavior, write a technology-independent Business Rule Record, and record explicit human approval. Use when creating a BRR or clarifying a product rule; works without setup or companion skills.
---

# Interview, create, and approve a business rule

Preserve one business rule and its observable examples. Approval freezes
behavior; it does not activate the rule or authorize a commit. Missing
records remain advisory for direct implementation.

## Interview

1. Read repository instructions, then an existing kata project pointer when
   available, then only relevant glossaries and BRRs. Reuse domain language
   and show conflicting meanings to the human. Without a pointer, offer the
   existing BRR location or `docs/brrs/`; confirm the location and domain
   before recording. This skill needs neither setup nor discovery.
2. Interview before drafting approval. Group independent questions into
   short rounds; use interactive controls with recommendations when supported
   and concise plain questions otherwise. Reuse answers already supplied.
   Defer dependent questions until their prerequisites are answered. Cover:

   | Round | Questions to resolve |
   |---|---|
   | Vocabulary and scope | Domain, terms, actors, authority, and the trigger |
   | Behavior | Observable outcomes, invariants, policies, boundaries, and time |
   | Examples | Success, rejection, exceptions, and any applicable edge cases |

   Explain the recommendation and tradeoff for unresolved choices. Keep
   frameworks, topology, storage, protocols, vendors, and deployment choices
   out of behavior; move requested technical decisions into separate work.
   Give one rule its own BRR. Split independently governed rules and interview
   each. A conflict with approved behavior requires a successor workflow;
   never change that behavior in place in this approval release.
3. For a consequential rule (money, eligibility, obligations, or irreversible
   outcomes), offer one optional focused challenge after a coherent draft.
   Use an independent reviewer only if available and already authorized or
   explicitly authorized by the human. Otherwise use a single-agent pass.
   Review ambiguity, missing outcomes, contradictions, and exceptional
   scenarios once. Return unresolved product choices to the human, reinterview
   affected examples, and incorporate accepted findings. A review is not
   approval; declining the challenge does not block the interview.

## Draft and validate

4. Read the [authoring and registry contract](references/authoring.md),
   [metadata schema](assets/metadata.yaml), and [BRR template](assets/brr.feature).
   Reserve a stable, never-reused ID using the domain's registry prefix and
   next unused number, padding to at least three digits. Check the existing
   registry and Git history for previously used IDs; do not guess about
   unavailable history. For a new domain, confirm a unique uppercase prefix.
   Use the template as a draft in the conversation or temporary workspace.
   Do not create the durable registry, domain directory, or glossary yet.
5. Write one named Gherkin Feature with exactly one named Rule and one or
   more concrete scenarios using Given/When/Then. Use business observations,
   not implementation steps. Include resolved invariants and exceptions as
   scenarios. Leading YAML metadata is mandatory; the whole stored file is
   not Gherkin parser input. Set the reviewed draft's status to `proposed`.
6. Run the bundled [read-only validator](scripts/validate_brr.py) on the draft
   file with its ID-prefixed filename. Python 3.11+, PyYAML and the official
   Gherkin parser are required; the [runtime requirements](requirements.txt)
   pin tested versions. Use a suitable isolated environment:

   ```bash
   python -m pip install -r /installed/kata-brr/requirements.txt
   python /installed/kata-brr/scripts/validate_brr.py /temporary/BRR-ORD-001-cancellation.feature
   ```

   Report unavailable tooling as **validation incomplete**, never as passed.
   The validator cannot judge technology independence, interview completeness,
   or human authorization; review those separately. If validation cannot run,
   keep the draft proposed until validation is available.

## Approval and recording

7. Present the complete proposed BRR, glossary additions, selected storage
   location, and validation result. Confirm shared understanding of the rule,
   scenarios, invariants, and exceptions and resolve every open product choice.
   Ask explicitly whether the human approves this exact behavior for recording.
   Wait for that explicit answer. Silence, interview completion, challenge
   findings, and a generic request to implement are not approval. If declined
   or unresolved, retain a draft/proposal without initializing durable artifacts.
8. Only after explicit confirmation, change status to `approved` and record
   it at the selected root. On the first approved record, lazily create
   `registry.yaml` from the [registry template](assets/registry.yaml), the
   needed `domains/<domain>/rules/` directory, and the domain's `glossary.md`
   containing agreed terms. Preserve an existing registry, glossary, and
   unrelated records; merge additions rather than replacing them. Inspect
   destination types and refuse symlinks or path escapes before writing.
   Preserve every existing ID and domain prefix; update the registry entry
   and record together, then validate the entire root. If recording or
   validation fails, report the partial state and repair only these changes;
   do not report completion. Record no `effective_from` and no activation.
9. Approval freezes the Gherkin body and identity. Owners and description
   remain descriptive metadata; review their updates for unchanged meaning.
   Governed lifecycle/relationship changes require explicit authorization and
   audit rationale through their owning workflow. Activation, withdrawal,
   and successors are deferred capabilities in this release. Do not weaken
   validation or edit an approved body to implement a changed policy.
10. Validate integrity against an explicitly selected prior record or registry
    snapshot when updating recorded material. Follow the
    [historical-check instructions](references/authoring.md); do not infer a
    baseline or treat a same-state copy as historical evidence. Without a
    baseline, report history as **unperformed**. Structural validation alone
    cannot prove that previously approved behavior was preserved.
11. Prepare a commit message naming the BRR ID, approval transition, human
    authorization (identity only if supplied), and rationale. Leave committing
    to the repository's normal commit workflow; this skill never auto-commits.
    Report approved records as **inactive** and, until committed, as lacking
    durable audit evidence. Finish with the record/registry/glossary paths,
    validation scope, open questions, authorization evidence, and proposed
    audit message. A separate authorized commit workflow may then commit.

For changes to this skill, run the [bundled fixtures](tests/test_brr.py).
The [standalone interview fixture](tests/fixtures/interview.md) demonstrates
resolved rounds and the recording boundary without any companion skill.
