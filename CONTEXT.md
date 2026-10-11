# Kata Product Engineering

Kata preserves product behavior and architecture reasoning across software
delivery and rewrites.

## Language

**Business Rule Record (BRR)**:
A durable record of one technology-independent business rule and its
observable scenarios, including relevant policies and invariants.
_Avoid_: Implementation plan, architecture decision

**Approval**:
The human's explicit acceptance of a BRR after the requirements interview
is complete and shared understanding is confirmed. Approval freezes the
record's behavioral content.
_Avoid_: Interview completion alone

**Activation**:
The human's explicit decision, separate from approval, that makes an
approved BRR effective immediately.
_Avoid_: Approval

**Effective BRR**:
A BRR whose behavior is applicable following authorized activation.
_Avoid_: Proposed BRR, approved BRR awaiting activation

**Successor BRR**:
A new BRR that changes previously approved behavior and identifies the
record it supersedes, including treatment of existing and in-flight work.
_Avoid_: Editing an approved rule's behavior

**Conformance preview**:
An explicitly requested assessment of implementation readiness for
proposed or approved rules that are not yet effective.
_Avoid_: Current compliance

**Deprecation**:
A human-authorized lifecycle transition that ends a BRR's applicability
immediately.
_Avoid_: Still enforced pending removal

**Lifecycle metadata**:
Information describing a BRR's governed status and relationships. Changes
preserve the meaning of its approved behavior and record explicit human
authorization.

**Architecture decision**:
A durable choice among technical alternatives, including criteria,
rationale, and consequences.
_Avoid_: Business rule, delivery task

**Delivery artifact**:
A temporary specification, ticket, or plan for a particular delivery.
_Avoid_: Business Rule Record
