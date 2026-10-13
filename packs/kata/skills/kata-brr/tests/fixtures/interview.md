# Standalone interview-to-record fixture

Preconditions: only kata-brr is installed; no setup, pointer, or registry.
The fixture is a scripted walkthrough, not evidence of a live agent interview.

Round 1: confirm ordering domain, prefix ORD, docs/brrs/ storage, customer
actor, order-cancellation trigger, and fulfilment meaning.
Answer: fulfilment begins when preparation of the order starts.

Round 2: recommend cancellation before fulfilment, with rejection afterwards.
Answer: accept that boundary; release reserved inventory on cancellation,
leave the order unchanged on rejection. The customer must own the order.

Round 3: resolve exceptions and examples.
Answer: another customer's request is rejected without changing the order.
Add that exception to the template. No other unresolved choices remain.

Challenge: offer a focused pass; human declines. Continue in one agent.
Draft: proposed BRR-ORD-001 with the two template scenarios and ownership
exception; validate in a temporary directory. Durable root remains absent.

Approval boundary: interview completion is not approval. Present the exact
draft and agreed glossary. A declined approval leaves the root absent.
Explicit human response for the successful branch:
“I confirm our shared understanding of the rule, scenarios, invariants, and
exceptions. Approve BRR-ORD-001 for recording; do not activate it.”

Record: set approved, initialize registry and ordering glossary, validate
the full root, and prepare the audit commit message without committing.
Report: approved but inactive; uncommitted approval lacks durable audit
evidence; historical checks unperformed because this is the first record.
